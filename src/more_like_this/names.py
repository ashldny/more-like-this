"""Songs like one picked by name: well-known songs, from sources that answer at their own pace.

A famous song's audio isn't ours to analyse, so songs aren't compared by sound. What people
listen to stands in:
  - songs:        songs played in the same listening sessions as this very song
                  (ListenBrainz "similar recordings", free).
  - lastfm:       the same idea from Last.fm ("similar tracks"). Optional: only with
                  an API key in MLT_LASTFM_KEY, see lastfm.py.
  - listenbrainz: artists played in the same listening sessions as the song's
                  artist, and their most played songs.
  - style:        for a song outside its artist's usual style (own_style), well-known
                  songs in the song's own style: the most played songs of popular artists
                  for whom it's a main genre. "Get Lucky" is disco, unlike most of Daft
                  Punk, so this offers the Bee Gees and Donna Summer.

Every suggestion is a well-known song people can play on Spotify, YouTube or Apple Music.

Both ListenBrainz lists count shared listening sessions, and hits are played next to
everything, so the raw counts favour them whatever the song. lift() corrects for that
(popularity bias): a candidate's count is divided by how many people play its artist, to
a power between 0 (no correction) and 1 (full "lift"). Artist popularity rather than the
song's own: one song is spread over many recordings (single, album, remaster), and the
listening data can name a rarely played one. scripts/sweep_lift.py tuned the power.

The lists are merged with reciprocal rank fusion (fuse): a song found by more than one
list gets points from each, so it rises. The similar-artists list knows only the artist, not
the song: for an artist's off-style song (Taylor Swift's folk "cardigan") it offers the
artist's usual style. So it counts as starting ARTIST_OFFSET places lower than the lists
about the song itself: in practice it only fills the list when the song has too little
listening data of its own. On 21 off-style test songs that raised suggestions sharing the
song's genre from 29% to 34%, with no change on 30 typical songs.

Listening data has a limit here: it captures who listens and when, not how a song sounds.
People who played Daft Punk's disco "Get Lucky" in 2013 also played that year's radio hits,
and the Rolling Stones' disco "Miss You" brings classic rock. The style list fills that gap
when the song's own genre tags say it's off-style; it's fused with the song's own list on
equal terms (STYLE_OFFSET).

stream() yields an update each time a source finishes, so the page can show the first
results after a second or two instead of waiting for the slowest source.
"""

import re
from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass, field, replace

import httpx

from .acousticbrainz import FEATURES, AcousticBrainz, Scale
from .genres import to_audioset
from .lastfm import LastFm
from .metabrainz import LookupUnavailable, MetaBrainz, Song, _key, _plain

SIMILAR_ARTISTS = 10  # artists to take popular songs from
ARTIST_CANDIDATES = 30  # similar artists re-ranked by lift before the top SIMILAR_ARTISTS are kept
SONG_LIFT = 0.75  # popularity correction for similar songs: 0 = none, 1 = full lift (scripts/sweep_lift.py)
ARTIST_LIFT = 0.75  # the same for similar artists
SONGS_PER_ARTIST = 2
PER_ARTIST = 2  # at most this many suggestions by one artist
OWN_ARTIST = 1  # and at most this many by the artist of the song looked up: people know those already
POOL = 30  # suggestions measured by AcousticBrainz and saved with each search: more than the page shows
SOUND_FEATURES = FEATURES  # what "sounds alike" compares (see scripts/rerank_by_acousticbrainz.py)
RRF_K = 60  # the usual constant for reciprocal rank fusion: higher = ranks matter less
ARTIST_OFFSET = 1000  # places the similar-artists list starts below the others when fused: so far down that it
#                       only fills places the lists about the song itself can't (scripts/sweep_artist_offset.py)
TOO_BROAD = {  # genres too wide to pick songs by, so never a song's own style
    "singer-songwriter",  # says who made a song rather than how it sounds
    "rock",  # offered Queen and The Beatles for The Marías' dreamy "Heavy": people said none of them fit
    "latin",  # offered Pitbull for "Chan Chan"
}  # "electronic" is wide too, but its songs do fit: without it, off-style songs' genre overlap drops from 19% to 17%
STYLE_MIN_VOTES = 3  # fewer genre votes on a song and its albums than this: too few to tell its own style
STYLE_SHARE = 0.15  # a genre with at least this share of a song's votes can be its own style
ARTIST_MAIN = 0.15  # an artist's genres with at least this share of its votes are its usual styles
SEASONAL = re.compile(r"christmas|xmas|navidad|santa claus|jingle bell|holiday", re.IGNORECASE)  # a style's
#   artists' most played songs include seasonal hits ("All I Want for Christmas Is You"): not what "soul" means
STYLE_OFFSET = 0  # places the style list starts below the song's own list when fused
STYLE_CANDIDATES = 30  # artists of the song's style to choose from
STYLE_ARTISTS = 10  # of them, the ones whose songs are suggested
SOURCES = ("songs", "style", "lastfm", "listenbrainz")  # also their order on ties: most direct evidence first


@dataclass
class Popular:
    """A well-known song found through listening data. It has no audio here."""
    song: Song
    found_by: list[str]  # "songs", "style", "lastfm" and/or "listenbrainz"
    vibes: dict[str, float] = field(default_factory=dict)  # from AcousticBrainz (see acousticbrainz.Scale.vibes)
    sound: float | None = None  # how alike it and the song looked up sound to AcousticBrainz, -1 to 1


@dataclass
class Update:
    song: Song  # the song that was looked up (its genres arrive with the first update after MusicBrainz answers)
    results: list[Popular] = field(default_factory=list)  # best first
    waiting_for: list[str] = field(default_factory=list)  # sources that haven't answered yet
    style: str | None = None  # the song's own genre when it's outside its artist's usual style (own_style)
    answers: dict[str, list] = field(default_factory=dict, repr=False)  # each source's own list, as it answered
    pool: list[Popular] = field(default_factory=list)  # the first POOL suggestions with how each sounds: what the ranker learns from

    @property
    def done(self) -> bool:
        return not self.waiting_for


def fuse(rankings: list[list], k: int, offsets: list[int] | None = None) -> list:
    """Reciprocal rank fusion: merge ranked lists whose scores can't be compared.

    Every list gives each of its items 1 / (RRF_K + rank) points, and items are sorted by
    their total. An item near the top of several lists beats one at the top of just one.
    Items are compared by their key (key, item) pairs; on a tie, earlier lists come first.
    offsets[i] moves list i's ranks down: with 5, its first item counts as 6th.
    """
    points: dict = {}
    items: dict = {}
    for i, ranking in enumerate(rankings):
        offset = offsets[i] if offsets else 0
        for rank, (key, item) in enumerate(ranking):
            points[key] = points.get(key, 0.0) + 1.0 / (RRF_K + offset + rank + 1)
            items.setdefault(key, item)
    order = sorted(points, key=lambda key: -points[key])  # stable: ties keep insertion order
    return [items[key] for key in order[:k]]


def lift(score: float, listeners: int, power: float) -> float:
    """Shared listening sessions, corrected for how popular the candidate is: score / listeners^power.
    power 0 keeps the raw count, 1 asks "how much more than its popularity alone explains"."""
    return score / max(listeners, 1) ** power


def popularity_of(keys: list, listeners: dict) -> list[int]:
    """Each key's listener count; an unknown one counts as typical (the median of those known),
    so missing data neither boosts nor buries a candidate."""
    known = sorted(v for v in listeners.values() if v)
    typical = known[len(known) // 2] if known else 1
    return [listeners.get(k) or typical for k in keys]


ENSEMBLE = re.compile(r"\s+(quartet|quintet|trio|sextet|septet|octet|orchestra|big band|band|ensemble)$")
CREDIT_JOINS = re.compile(r"\s*(?:,|&|\+|\bfeat\b\.?|\bft\b\.?|\bfeaturing\b|\bwith\b|\band\b|\bx\b)\s*", re.IGNORECASE)


def artist_family(artist: str) -> str:
    """One key for an artist and their groups and duets, for the per-artist cap:
    "Miles Davis Quintet", "Miles Davis & Gil Evans" and "Miles Davis" -> "miles davis"."""
    lead = CREDIT_JOINS.split(artist)[0] or artist
    plain = _plain(lead) or _plain(artist)
    shorter = ENSEMBLE.sub("", plain)
    return shorter if shorter and shorter != "the" else plain


def own_style(song_tags: list[tuple[str, float]], artist_tags: list[tuple[str, float]]) -> str | None:
    """The genre a song has of its own, outside its artist's usual styles: "disco" for Daft
    Punk's "Get Lucky" (Daft Punk: electronic, house). None for a song in its artist's style,
    or one with too few genre votes to tell.

    Genres are compared by family (genres.py's AudioSet tags), so "indie pop" by an "indie
    rock" band isn't off-style: Independent music is usual for them. A genre counts when it
    has at least STYLE_SHARE of the song's votes and none of its families is among the
    artist's main ones (at least ARTIST_MAIN of the artist's votes). Plain "pop"-family genres
    and those in TOO_BROAD ("rock") don't count: too broad to pick songs by. Nor does anything when the artist's usual styles can't be read (its genres
    unknown to genres.py).
    """
    total = sum(v for _, v in song_tags)
    artist_total = sum(v for _, v in artist_tags)
    if total < STYLE_MIN_VOTES:
        return None
    usual = {f for g, v in artist_tags if artist_total and v / artist_total >= ARTIST_MAIN for f in to_audioset(g)}
    if not usual:
        return None
    for genre, votes in sorted(song_tags, key=lambda gv: -gv[1]):
        families = set(to_audioset(genre))
        broad = genre in TOO_BROAD or not families - {"Pop music"}
        if votes / total >= STYLE_SHARE and not broad and not families & usual:
            return genre
    return None


def same_song(song: Song) -> str:
    """One key for every version of a song: "Jolene - 2007 Remaster" by "Dolly Parton" -> "dolly parton|jolene"."""
    return f"{_plain(song.artist)}|{_key(song.title.split(' - ')[0])}"


class NameSearch:
    def __init__(self, lookup: MetaBrainz, lastfm: LastFm | None = None, workers: int = 6,
                 sounds: AcousticBrainz | None = None, scale: Scale | None = None):
        """sounds: where to look up how songs sound (not measured without it, or without a scale:
        acousticbrainz_scale.json, made by scripts/rerank_by_acousticbrainz.py)."""
        self.lookup = lookup
        self.lastfm = lastfm or LastFm()
        self.workers = workers
        self.sounds = sounds
        if sounds and scale is None:
            try:
                scale = Scale.load()
            except (OSError, ValueError, KeyError):
                self.sounds = None
        self.scale = scale

    def search(self, text: str, limit: int = 8) -> list[Song]:
        return self.lookup.search(text.strip(), limit)

    def suggest(self, text: str, limit: int = 6) -> list[Song]:
        return self.lookup.suggest(text.strip(), limit)

    def resolve(self, artist: str | None, title: str | None, mbid: str | None) -> Song:
        """The song on MusicBrainz, with its genres. A song MusicBrainz doesn't know (or can't be
        reached for) keeps its name without genres: Last.fm may still know it."""
        if mbid:
            return self.lookup.song(mbid)  # an unknown id is the caller's mistake: let the 404 through
        try:
            found = self.lookup.find(artist, title)
        except (LookupUnavailable, httpx.HTTPError):
            found = None
        return found or Song(mbid="", title=title, artist=artist)

    def identify(self, artist: str | None, title: str | None, mbid: str | None) -> Song:
        """resolve() without waiting for the genres when the song is known by name: the
        listening sources only need its ids. stream() fetches the genres alongside them.
        When MusicBrainz can't be reached, only Last.fm can still answer: without it this raises,
        since "no suggestions" would wrongly say that nobody plays the song."""
        if mbid:
            return self.lookup.song(mbid)
        try:
            found = self.lookup.identify(artist, title)
        except (LookupUnavailable, httpx.HTTPError):
            if not self.lastfm.enabled:
                raise
            found = None
        return found or Song(mbid="", title=title, artist=artist)

    def like(self, artist: str | None = None, title: str | None = None, mbid: str | None = None,
             k: int = 10) -> Update:
        """Everything at once: the last update of stream()."""
        update = None
        for update in self.stream(artist, title, mbid, k):
            pass
        return update

    def stream(self, artist: str | None = None, title: str | None = None, mbid: str | None = None,
               k: int = 10, genres: bool = True) -> Iterator[Update]:
        """Ask every source at once and yield the merged results each time one answers.

        Last.fm only needs the name, so it starts right away. ListenBrainz needs the song's and
        the artist's MusicBrainz ids, so it starts once MusicBrainz has found the song. The
        song's genres (shown with the results) are looked up meanwhile; the last update waits
        for them, unless genres is False: then they aren't looked up.
        """
        if not mbid and not (artist and title):
            raise ValueError("Give an artist and title, or a MusicBrainz id")
        song = Song(mbid=mbid or "", title=title or "", artist=artist or "")
        answers: dict[str, list] = {}
        failed = None  # why a source couldn't answer, if one couldn't
        style = None  # the song's own style, once the style source has answered
        measured: list[Popular] = []  # the first POOL suggestions with how each sounds, once every source has answered
        measuring = False
        pool = ThreadPoolExecutor(self.workers)
        running: dict = {}

        def start(source: str, fn, *args) -> None:
            running[pool.submit(fn, *args)] = source

        try:
            if self.lastfm.enabled and artist and title:
                start("lastfm", self.lastfm.similar, artist, title)
            start("song", self.identify, artist, title, mbid)
            while running:
                finished, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in finished:
                    source = running.pop(future)
                    if source == "song":
                        song = future.result()
                        if self.lastfm.enabled and "lastfm" not in running.values() and "lastfm" not in answers:
                            start("lastfm", self.lastfm.similar, song.artist, song.title)
                        start("songs", self._songs, song, k)
                        start("listenbrainz", self._popular, song, k)
                        start("style", self._style, song, k)
                        if genres and song.mbid and not song.genres:
                            start("genres", self._genres, song)
                        continue
                    if source == "genres":
                        try:
                            song = replace(song, genres=future.result())
                        except (LookupUnavailable, httpx.HTTPError):
                            pass  # the results don't need them
                        continue
                    if source == "sound":
                        try:
                            measured = future.result()
                        except (LookupUnavailable, httpx.HTTPError):
                            measured = []  # the ranker does without
                        continue
                    try:
                        answers[source] = future.result()
                    except (LookupUnavailable, httpx.HTTPError) as e:
                        answers[source], failed = [], e  # the other sources can still answer
                    if source == "style" and answers["style"]:
                        style, answers["style"] = answers["style"]
                waiting = set(running.values())
                if "song" in waiting:  # these start once MusicBrainz has found the song
                    waiting |= {"songs", "style", "listenbrainz"} | ({"lastfm"} if self.lastfm.enabled else set())
                waiting = sorted(waiting - {"song", "genres", "sound"} - answers.keys(), key=SOURCES.index)
                if not waiting and self.sounds and not measuring:
                    measuring = True
                    start("sound", self.measure, song, self.merge(song, answers, max(k, POOL)))
                if not waiting and "genres" in running.values():
                    continue  # every source has answered: the last update comes with the genres
                # The results don't wait for AcousticBrainz (it can take seconds): what it knows comes in one more update.
                results = measured[:k] if measured else self.merge(song, answers, k)
                if failed and not waiting and not results:  # not the same as nobody playing this song
                    raise LookupUnavailable("The music database didn't answer. Try again in a moment.") from failed
                yield Update(song, results, waiting, style, dict(answers), measured)
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

    def merge(self, song: Song, answers: dict[str, list], k: int) -> list[Popular]:
        """One list from every source's answer: fused, without the song itself, at most
        PER_ARTIST songs by one artist (OWN_ARTIST by the song's own)."""
        query = same_song(song)
        popular: dict[str, Popular] = {}  # same_song key -> the song, with every source that found it
        rankings = []
        for source in SOURCES:
            ranking = []
            for s in answers.get(source, []):
                key = same_song(s)
                if key == query or any(key == k_ for k_, _ in ranking):
                    continue
                if key in popular:
                    known = popular[key]
                    known.found_by.append(source)
                    if s.listeners and not known.song.listeners:  # ListenBrainz knows how many listen
                        known.song = s
                else:
                    popular[key] = Popular(replace(s), found_by=[source])
                ranking.append((key, popular[key]))
            rankings.append(ranking)

        out, per_artist = [], {}
        own = artist_family(song.artist) if song.artist else None
        offsets = [{"listenbrainz": ARTIST_OFFSET, "style": STYLE_OFFSET}.get(source, 0) for source in SOURCES]
        for item in fuse(rankings, len(popular), offsets):
            artist = artist_family(item.song.artist)
            if per_artist.get(artist, 0) < (OWN_ARTIST if artist == own else PER_ARTIST):
                per_artist[artist] = per_artist.get(artist, 0) + 1
                out.append(item)
        return out[:k]

    def measure(self, song: Song, pool: list[Popular]) -> list[Popular]:
        """The suggestions with how each sounds (AcousticBrainz): their vibes, and how alike each
        and the song sound when AcousticBrainz has the song too (its version people play most,
        or the one MusicBrainz found)."""
        versions = [song.mbid]
        if song.artist_mbid:
            try:
                versions.insert(0, self.lookup.played_version(song.artist_mbid, song.title))
            except (LookupUnavailable, httpx.HTTPError):
                pass
        versions = [v.lower() for v in versions if v]
        found = self.sounds.sounds(versions + [p.song.mbid for p in pool if p.song.mbid])
        mine = next((found[v] for v in versions if v in found), None)
        measured = [p for p in pool if p.song.mbid.lower() in found]
        if not measured:
            return []
        heard = [found[p.song.mbid.lower()] for p in measured]
        alike = self.scale.similarity(mine, heard, SOUND_FEATURES) if mine else [None] * len(heard)
        for p, vibes, a in zip(measured, self.scale.vibes(heard), alike):
            p.vibes = vibes
            p.sound = None if a is None else round(float(a), 3)
        return pool

    def songs(self, song: Song, k: int) -> list[Song]:
        """Songs people play in the same listening sessions as this one, most similar first.

        Listening data piles up on one of a song's many MusicBrainz recordings (single, album,
        remaster...), so this asks about the version people play most, then the one MusicBrainz
        found. An obscure song with too few listeners gets nothing here.
        """
        try:
            return self._songs(song, k)
        except (LookupUnavailable, httpx.HTTPError):
            return []

    def _songs(self, song: Song, k: int) -> list[Song]:
        """songs(), but raises when nothing was found and something couldn't be asked."""
        if not song.mbid:
            return []
        versions, failed = [], None
        if song.artist_mbid:
            try:
                versions.append(self.lookup.played_version(song.artist_mbid, song.title))
            except (LookupUnavailable, httpx.HTTPError) as e:
                failed = e  # still try the version MusicBrainz found
        versions.append(song.mbid)
        tried = set()
        for mbid in versions:
            if not mbid or mbid in tried:
                continue
            tried.add(mbid)
            try:
                found = self.lookup.similar_songs(mbid)
            except (LookupUnavailable, httpx.HTTPError) as e:
                failed = e
                continue
            if found:
                return self._lift_songs(found)[: k * 3]
        if failed:
            raise failed
        return []

    def _lift_songs(self, found: list[Song]) -> list[Song]:
        """Similar songs, each with its artist's id, re-ranked by lift on the artist's popularity."""
        try:
            artists = self.lookup.recording_artists(tuple(s.mbid for s in found))
        except (LookupUnavailable, httpx.HTTPError):
            artists = {}
        found = [replace(s, artist_mbid=s.artist_mbid or artists.get(s.mbid)) for s in found]
        if SONG_LIFT == 0:
            return found
        try:
            listeners = self.lookup.artist_listeners(tuple(sorted({s.artist_mbid for s in found if s.artist_mbid})))
        except (LookupUnavailable, httpx.HTTPError):
            return found  # unranked is better than nothing
        popularity = popularity_of([s.artist_mbid for s in found], listeners)
        ranked = [replace(s, score=lift(s.score, p, SONG_LIFT)) for s, p in zip(found, popularity)]
        return sorted(ranked, key=lambda s: -s.score)

    def popular(self, song: Song, k: int) -> list[Song]:
        """The most played songs of artists whose listeners also play this song's artist.

        Round one takes each similar artist's top song, round two their second, so the
        list moves through many artists before repeating one.
        """
        try:
            return self._popular(song, k)
        except (LookupUnavailable, httpx.HTTPError):
            return []

    def _popular(self, song: Song, k: int) -> list[Song]:
        """popular(), but raises when nothing was found and something couldn't be asked."""
        if not song.artist_mbid:
            return []
        artists = self.lookup.similar_artists(song.artist_mbid, ARTIST_CANDIDATES)
        return self._top_songs_of(self._lift_artists(artists)[:SIMILAR_ARTISTS], k)

    def _top_songs_of(self, artists: list[tuple], k: int) -> list[Song]:
        """The most played songs of these artists ((mbid, ...) tuples): round one takes each
        one's top song, round two their second, so the list moves through many artists.
        Raises when not one artist could be asked."""
        failed = []

        def top(artist) -> list[Song]:
            try:
                return self.lookup.top_songs(artist[0], SONGS_PER_ARTIST)
            except (LookupUnavailable, httpx.HTTPError) as e:
                failed.append(e)
                return []  # skip this one artist rather than lose every popular song

        with ThreadPoolExecutor(4) as pool:
            tops = list(pool.map(top, artists))
        out = []
        for round_ in range(SONGS_PER_ARTIST):
            for songs in tops:
                if round_ < len(songs):
                    out.append(songs[round_])
        if failed and not out:
            raise failed[0]
        return out[:k]

    def style(self, song: Song, k: int) -> list[Song]:
        """Well-known songs in the song's own style, when it's outside its artist's usual ones:
        the most played songs of popular artists for whom that style is a main genre. [] for a
        song in its artist's usual style, or one with too few genre votes to tell."""
        return self._style(song, k)[1]

    def _tags(self, song: Song) -> tuple[list[tuple[str, float]], list[tuple[str, float]]]:
        """The song's own genres and its artist's, with votes, from the version MusicBrainz found and
        the one people play most."""
        versions = {song.mbid}
        if song.artist_mbid:
            try:
                versions.add(self.lookup.played_version(song.artist_mbid, song.title))
            except (LookupUnavailable, httpx.HTTPError):
                pass  # the version MusicBrainz found has tags too
        return self.lookup.song_tags(tuple(sorted(v for v in versions if v)))

    def _genres(self, song: Song) -> list[tuple[str, float]]:
        """The genres shown with a song, strongest first. ListenBrainz has MusicBrainz's, and _style asks
        for them anyway: MusicBrainz itself, slower and often busy, is only asked when it has none."""
        votes: dict[str, float] = {}
        for tags in self._tags(song):
            for genre, count in tags:
                votes[genre] = votes.get(genre, 0) + count
        return sorted(votes.items(), key=lambda kv: -kv[1])[:6] or self.lookup.genres(song.mbid, song.artist_mbid)

    def _style(self, song: Song, k: int) -> tuple[str | None, list[Song]]:
        """style(), and the style it found."""
        if not song.mbid:
            return None, []
        try:
            genre = own_style(*self._tags(song))
            if not genre:
                return None, []
            own = artist_family(song.artist)
            artists = [a for a in self.lookup.style_artists(genre, STYLE_CANDIDATES) if artist_family(a[1]) != own]
            tops = self._top_songs_of(artists[:STYLE_ARTISTS], k * 2)
        except (LookupUnavailable, httpx.HTTPError):
            return None, []
        return genre, [s for s in tops if not SEASONAL.search(s.title)][:k]

    def _lift_artists(self, artists: list[tuple]) -> list[tuple]:
        """Similar artists (mbid, name, score) re-ranked by lift."""
        if ARTIST_LIFT == 0 or not artists:
            return artists
        try:
            listeners = self.lookup.artist_listeners(tuple(a[0] for a in artists))
        except (LookupUnavailable, httpx.HTTPError):
            return artists
        popularity = popularity_of([a[0] for a in artists], listeners)
        lifted = {a[0]: lift(a[2], p, ARTIST_LIFT) for a, p in zip(artists, popularity)}
        return sorted(artists, key=lambda a: -lifted[a[0]])
