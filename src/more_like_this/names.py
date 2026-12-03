"""Songs like one picked by name, from three sources that answer at their own pace.

A song picked by name comes without audio, so the sound model can't compare it.
Three other signals stand in:
  - lastfm:       what people play around this very song (Last.fm "similar tracks",
                  per song; needs a free API key, see lastfm.py).
  - listenbrainz: artists played in the same listening sessions as the song's
                  artist, and their most played songs.
  - archive:      the genres MusicBrainz users gave the song, translated into AST's
                  genre tags (genres.py), matched against what AST hears in each
                  Free Music Archive song. These are the songs you can play here.

The lists are merged with reciprocal rank fusion (fuse). A song found by both
Last.fm and ListenBrainz gets points from both lists, so it rises.

stream() yields an update each time a source finishes, so the page can show the
first results after a second or two instead of waiting for the slowest source.
"""

from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass, field, replace

import httpx
import numpy as np

from .genres import tag_weights
from .lastfm import LastFm
from .metabrainz import LookupUnavailable, MetaBrainz, Song, _key, _plain
from .service import PER_ARTIST, Match, SearchService
from .tags import MIN_STANDOUT, display_name
from .vibes import similarity_units

SIMILAR_ARTISTS = 10  # artists to take popular songs from
SONGS_PER_ARTIST = 2
RRF_K = 60  # the usual constant for reciprocal rank fusion: higher = ranks matter less
SOURCES = ("lastfm", "listenbrainz", "archive")  # also their order on ties: most direct evidence first


@dataclass
class Popular:
    """A well-known song found through listening data. It has no audio here."""
    song: Song
    found_by: list[str]  # "lastfm" and/or "listenbrainz"


@dataclass
class Update:
    song: Song  # the song that was looked up (its genres arrive with the first update after MusicBrainz answers)
    results: list = field(default_factory=list)  # Popular and Match, best first
    waiting_for: list[str] = field(default_factory=list)  # sources that haven't answered yet
    pool: list = field(default_factory=list)  # archive candidates vibe sliders may re-sort (Match)

    @property
    def done(self) -> bool:
        return not self.waiting_for


def fuse(rankings: list[list], k: int) -> list:
    """Reciprocal rank fusion: merge ranked lists whose scores can't be compared.

    Every list gives each of its items 1 / (RRF_K + rank) points, and items are sorted by
    their total. An item near the top of several lists beats one at the top of just one.
    Items are compared by their key (key, item) pairs; on a tie, earlier lists come first.
    """
    points: dict = {}
    items: dict = {}
    for ranking in rankings:
        for rank, (key, item) in enumerate(ranking):
            points[key] = points.get(key, 0.0) + 1.0 / (RRF_K + rank + 1)
            items.setdefault(key, item)
    order = sorted(points, key=lambda key: -points[key])  # stable: ties keep insertion order
    return [items[key] for key in order[:k]]


def same_song(song: Song) -> str:
    """One key for every version of a song: "Jolene - 2007 Remaster" by "Dolly Parton" -> "dolly parton|jolene"."""
    return f"{_plain(song.artist)}|{_key(song.title.split(' - ')[0])}"


class NameSearch:
    def __init__(self, lookup: MetaBrainz, service: SearchService, lastfm: LastFm | None = None, workers: int = 6):
        self.lookup = lookup
        self.service = service
        self.lastfm = lastfm or LastFm()
        self.workers = workers

    def search(self, text: str, limit: int = 8) -> list[Song]:
        return self.lookup.search(text.strip(), limit)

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

    def like(self, artist: str | None = None, title: str | None = None, mbid: str | None = None,
             k: int = 10) -> Update:
        """Everything at once: the last update of stream()."""
        update = None
        for update in self.stream(artist, title, mbid, k):
            pass
        return update

    def stream(self, artist: str | None = None, title: str | None = None, mbid: str | None = None,
               k: int = 10) -> Iterator[Update]:
        """Ask every source at once and yield the merged results each time one answers.

        Last.fm only needs the name, so it starts right away. ListenBrainz needs the artist's
        MusicBrainz id and the archive needs the song's genres, so they start once MusicBrainz
        has found the song.
        """
        if not mbid and not (artist and title):
            raise ValueError("Give an artist and title, or a MusicBrainz id")
        song = Song(mbid=mbid or "", title=title or "", artist=artist or "")
        answers: dict[str, list] = {}
        pool = ThreadPoolExecutor(self.workers)
        running: dict = {}

        def start(source: str, fn, *args) -> None:
            running[pool.submit(fn, *args)] = source

        try:
            if self.lastfm.enabled and artist and title:
                start("lastfm", self.lastfm.similar, artist, title)
            start("song", self.resolve, artist, title, mbid)
            while running:
                finished, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in finished:
                    source = running.pop(future)
                    if source == "song":
                        song = future.result()
                        if self.lastfm.enabled and "lastfm" not in running.values() and "lastfm" not in answers:
                            start("lastfm", self.lastfm.similar, song.artist, song.title)
                        start("listenbrainz", self.popular, song, k)
                        start("archive", self.catalog, song, k)
                        continue
                    try:
                        answers[source] = future.result()
                    except (LookupUnavailable, httpx.HTTPError):
                        answers[source] = []  # the other sources can still answer
                waiting = set(running.values())
                if "song" in waiting:  # these start once MusicBrainz has found the song
                    waiting |= {"listenbrainz", "archive"} | ({"lastfm"} if self.lastfm.enabled else set())
                waiting = sorted(waiting - {"song"} - answers.keys(), key=SOURCES.index)
                yield Update(song, self.merge(song, answers, k), waiting, self.service.pool(answers.get("archive", [])))
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

    def merge(self, song: Song, answers: dict[str, list], k: int) -> list:
        """One list from every source's answer: fused, without the song itself, at most
        PER_ARTIST songs by one artist."""
        query = same_song(song)
        popular: dict[str, Popular] = {}  # same_song key -> the song, with every source that found it
        rankings = []
        for source in ("lastfm", "listenbrainz"):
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
        archive = self.service.diverse(answers.get("archive", []), k, PER_ARTIST)
        rankings.append([(("archive", m.track_id), m) for m in archive])

        out, per_artist = [], {}
        for item in fuse(rankings, k * 3):
            artist = _plain(item.song.artist) if isinstance(item, Popular) else None
            if artist is not None:
                if per_artist.get(artist, 0) >= PER_ARTIST:
                    continue
                per_artist[artist] = per_artist.get(artist, 0) + 1
            out.append(item)
        return out[:k]

    def popular(self, song: Song, k: int) -> list[Song]:
        """The most played songs of artists whose listeners also play this song's artist.

        Round one takes each similar artist's top song, round two their second, so the
        list moves through many artists before repeating one.
        """
        if not song.artist_mbid:
            return []
        try:
            artists = self.lookup.similar_artists(song.artist_mbid, SIMILAR_ARTISTS)
        except (LookupUnavailable, httpx.HTTPError):
            return []  # the other sources can still be shown

        def top(artist) -> list[Song]:
            try:
                return self.lookup.top_songs(artist[0], SONGS_PER_ARTIST)
            except (LookupUnavailable, httpx.HTTPError):
                return []  # skip this one artist rather than lose every popular song

        with ThreadPoolExecutor(4) as pool:
            tops = list(pool.map(top, artists))
        out = []
        for round_ in range(SONGS_PER_ARTIST):
            for songs in tops:
                if round_ < len(songs):
                    out.append(songs[round_])
        return out[:k]

    def catalog(self, song: Song, k: int) -> list[Match]:
        """Catalog songs that clearly have the song's genres, as AST hears them, best first.

        Returns every candidate, not only the top k: merge() picks the top k (at most PER_ARTIST
        per artist), and vibe sliders re-sort the rest.
        """
        svc = self.service
        if svc.tags is None:
            return []
        names = list(svc.embedder.tag_names)
        weights = {t: w for t, w in tag_weights(song.genres).items() if t in names}
        if not weights:
            return []
        cols = [names.index(t) for t in weights]
        w = np.array(list(weights.values()))
        standout = svc.tags[:, cols] - svc.typical[cols]  # (songs, tags): how much more than a typical song
        score = standout @ w
        order = np.argsort(-score)[: svc.depth(k, PER_ARTIST)]
        ids = np.asarray(svc.index.track_ids)[order]
        # The match bar: how strongly a song has those genres, relative to the catalog song that has
        # them most (raw tag probabilities are small, so unscaled bars would all look nearly empty).
        strength = svc.tags[:, cols] @ w
        strength = strength / strength.max()
        matches = svc.candidates(strength[order], ids, basis="genre", score=similarity_units(score[order]))
        for m in matches:
            row = svc._row[m.track_id]
            fits = [(w[j] * standout[row, j], cols[j]) for j in range(len(cols)) if standout[row, j] >= MIN_STANDOUT]
            m.reasons = [display_name(names[c]) for _, c in sorted(fits, reverse=True)[:3]]
        return matches
