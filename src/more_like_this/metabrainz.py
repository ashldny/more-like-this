"""Looking songs up by name: MusicBrainz (what a song is) and ListenBrainz (what people play).

Both are run by the non-profit MetaBrainz Foundation and are free. MusicBrainz's core data
and ListenBrainz's listening statistics are public domain (CC0); MusicBrainz genres and tags
are CC BY-NC-SA, fine for a non-commercial app.

ListenBrainz asks for a (free) account token on some endpoints, because of AI scrapers.
Without one, an artist's top songs are often refused, so fewer well-known songs are shown.
Put the token from https://listenbrainz.org/settings/ in MLT_LISTENBRAINZ_TOKEN (an
environment variable, never in the code or in git).

House rules this client follows:
  - every request says who is asking (User-Agent). Set MLT_USER_AGENT to
    "AppName/version ( contact-url-or-email )" before running the app for others;
  - at most about one MusicBrainz request a second, retrying politely when it's busy;
  - a busy server says how long to wait, and gets that long;
  - ListenBrainz says how many requests are left (30 in 10 seconds), and gets a rest before they
    run out. When it sends a web page instead of data (it has checks against scrapers), that kind
    of request is tried once more after a rest and then left alone for a while;
  - answers are cached, so the same song isn't looked up twice, not even by two threads at once.

Speed: all three addresses are one busy server, where setting up a secure connection can take
seconds while an answer takes tenths. So each address gets one shared connection (HTTP/2), kept as
long as the server allows and opened ahead of need (_warm).
"""

import os
import re
import threading
import time
import unicodedata
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from functools import lru_cache

import httpx

from .saved import SavedAnswers

MUSICBRAINZ = "https://musicbrainz.org/ws/2"
LISTENBRAINZ = "https://api.listenbrainz.org/1"
LISTENBRAINZ_LABS = "https://labs.api.listenbrainz.org"
# ListenBrainz's similar-artist data set: artists people play in the same listening sessions.
SIMILAR_ARTISTS = "session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30"
# ListenBrainz's similar-song data set: songs people play in the same listening sessions as a song.
SIMILAR_SONGS = "session_based_days_7500_session_300_contribution_5_threshold_15_limit_50_skip_30"
DEFAULT_USER_AGENT = "song-search-dev/0.1 ( development )"
KEEP_OPEN = 14  # seconds an idle connection is kept: the server closes its end after 15
LONGEST_WAIT = 10  # seconds, whatever a busy server asks for
SPARE = 5  # requests left when ListenBrainz gets a rest: other threads may have some on the way
PAGE_REST, PAGE_LEFT_ALONE = 4, 60  # seconds without that kind of request after one web page, and after two in a row


class LookupUnavailable(RuntimeError):
    """MusicBrainz or ListenBrainz didn't answer. The message is shown to the user."""


@dataclass
class Song:
    mbid: str  # MusicBrainz recording id
    title: str
    artist: str
    artist_mbid: str | None = None
    year: int | None = None
    listeners: int = 0  # ListenBrainz users who played it: how well known it is
    score: float = 0.0  # how strongly a source links it to the song looked up (e.g. listening sessions shared)
    genres: list[tuple[str, float]] = field(default_factory=list)  # (genre, how many people agree)


@dataclass
class Details:
    """What a page shows about a song besides its name."""
    cover: tuple[str, int] | None = None  # its album's cover on the Cover Art Archive: (release id, picture id)
    genres: list[str] = field(default_factory=list)  # most agreed on first


MAIN_TAG_SHARE = 0.75  # style_artists(): a genre this close to an artist's top tag is one of its main ones

_LUCENE_SPECIAL = re.compile(r'([+\-&|!(){}\[\]^"~*?:\\/])')


def lucene_escape(text: str) -> str:
    """User text -> safe MusicBrainz search words (no accidental search operators)."""
    words = _LUCENE_SPECIAL.sub(r"\\\1", text)
    return re.sub(r"\b(AND|OR|NOT)\b", lambda m: m.group(0).lower(), words)


def _plain(text: str) -> str:
    """Lower case without accents or punctuation: "Cássia Eller!" -> "cassia eller"."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\W+", " ", text).strip()


def _key(title: str) -> str:
    """Title without "(remastered)"-style notes, to spot versions of the same song."""
    return _plain(re.sub(r"\s*[\(\[].*?[\)\]]", "", title))


def _tokens(text: str) -> set[str]:
    return set(_plain(text).split())


def _credit(credit: list[dict]) -> str:
    """MusicBrainz artist credit -> "Kanye West & Rihanna"."""
    return "".join(c.get("name", "") + c.get("joinphrase", "") for c in credit) or "Unknown artist"


def _relevance(typed: set[str], song: Song, prefix: str = "") -> int:
    """How well a song fits the words typed: 2 = title and artist explain every word and the
    whole title was typed, 1 = one of the two, 0 = neither. A cover titled "Fade Into You
    (Mazzy Star)" by someone else scores lower than the original for "fade into you mazzy star".
    `prefix` is a word still being typed: it counts if a word of the title or artist starts with it."""
    title = set(_key(song.title).split())
    words = title | _tokens(song.artist)
    explained = typed <= words and (not prefix or any(w.startswith(prefix) for w in words))
    untyped = title - typed
    whole_title = bool(title) and (not untyped or (bool(prefix) and len(untyped) == 1
                                                   and next(iter(untyped)).startswith(prefix)))
    return int(explained) + int(whole_title)


def remembered(fn, maxsize: int):
    """lru_cache that also makes threads asking the same thing at the same time share one answer
    (or one failure, which isn't kept): name search's sources often need the same artist."""
    cached = lru_cache(maxsize=maxsize)(fn)
    running: dict[tuple, Future] = {}
    lock = threading.Lock()

    def ask(*args, **kwargs):
        key = (args, tuple(sorted(kwargs.items())))
        with lock:
            answer = running.get(key)
            mine = answer is None
            if mine:
                answer = running[key] = Future()
        if not mine:
            return answer.result()
        try:
            answer.set_result(cached(*args, **kwargs))
        except BaseException as e:
            answer.set_exception(e)
        finally:
            with lock:
                del running[key]
        return answer.result()

    return ask


class MetaBrainz:
    def __init__(self, user_agent: str | None = None, client: httpx.Client | None = None,
                 min_interval: float = 1.0, retries: int = 5, backoff: float = 2.0,
                 listenbrainz_token: str | None = None, saved: SavedAnswers | None = None):
        """saved: where answers are kept between runs (saved.py). The app has one; evaluations always ask."""
        self.saved = saved
        agent = user_agent or os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)
        self.http = client or httpx.Client(headers={"User-Agent": agent}, timeout=httpx.Timeout(8, connect=12), http2=True,
                                           limits=httpx.Limits(keepalive_expiry=KEEP_OPEN))
        self._warms = client is None
        self._used: dict[str, float] = {}  # address -> when it was last asked something
        self._rests: dict[str, float] = {}  # address, or kind of request -> when it may be asked again
        self._pages: dict[str, int] = {}  # kind of request -> web pages in a row instead of data
        token = listenbrainz_token or os.environ.get("MLT_LISTENBRAINZ_TOKEN")
        # Sent to ListenBrainz only, never to MusicBrainz.
        self._listenbrainz_headers = {"Authorization": f"Token {token}"} if token else {}
        self.min_interval = min_interval
        self.retries = retries
        self.backoff = backoff  # seconds to wait after a busy answer that doesn't say how long, times the attempt number
        self._lock = threading.Lock()
        self._last = 0.0
        # Caches per instance (a module-level lru_cache would be shared by every test client).
        self.search = remembered(self._search, 1024)
        self.suggest = remembered(self._suggest, 1024)
        self.song = remembered(self._song, 1024)
        self.find = remembered(self._find, 1024)
        self.identify = remembered(self._identify, 1024)
        self.genres = remembered(self._genres, 1024)
        self.similar_artists = remembered(self._similar_artists, 1024)
        self.recording_artists = remembered(self._recording_artists, 1024)
        self.song_tags = remembered(self._song_tags, 1024)
        self.details = remembered(self._details, 1024)
        self.style_artists = remembered(self._style_artists, 256)
        self.artist_listeners = remembered(self._artist_listeners, 1024)
        self.top_songs = remembered(self._top_songs, 1024)
        self.artist_songs = remembered(self._artist_songs, 256)
        self.played_version = remembered(self._played_version, 1024)
        self.similar_songs = remembered(self._similar_songs, 1024)

    # -- HTTP ------------------------------------------------------------------------------

    def _get(self, url: str, params: dict | None = None, json: object = None, spaced: bool = False, trim=None):
        """_ask(), unless the answer is saved: then that, or an old one when the service can't be reached.
        trim: cuts an answer down to what's needed before it's saved and returned."""
        key = self.saved and self.saved.key(url, params, json)
        if key and (known := self.saved.get(key)):
            return known[0]
        try:
            answer = self._ask(url, params, json, spaced)
        except (LookupUnavailable, httpx.TransportError):
            if key and (known := self.saved.get(key, any_age=True)):
                return known[0]
            raise
        answer = trim(answer) if trim else answer
        if key:
            self.saved.put(key, answer)
        return answer

    def _ask(self, url: str, params: dict | None, json: object, spaced: bool):
        """GET (or POST when `json` is given), retrying when the server is busy.

        spaced=True keeps MusicBrainz requests at least min_interval apart, as it asks.
        """
        headers = self._listenbrainz_headers if "listenbrainz.org" in url else {}
        parts = url.split("/")
        address, kind = "/".join(parts[:3]), "/".join(parts[:6])  # kind: without the artist or song asked about
        error: Exception | None = None
        for attempt in range(self.retries):
            pause = self.backoff * (attempt + 1)
            if self._pages.get(kind, 0) > 1 and self._rests.get(kind, 0) > time.monotonic():
                break  # it keeps sending web pages: do without
            rest = max(self._rests.get(address, 0), self._rests.get(kind, 0)) - time.monotonic()
            if rest > 0:
                time.sleep(min(rest, LONGEST_WAIT))
            if spaced:
                with self._lock:
                    wait = self._last + self.min_interval - time.monotonic()
                    if wait > 0:
                        time.sleep(wait)
                    self._last = time.monotonic()
            self._used[address] = time.monotonic()
            try:
                r = (self.http.post(url, params=params, json=json, headers=headers) if json is not None
                     else self.http.get(url, params=params, headers=headers))
            except httpx.HTTPError as e:
                error = e
                if attempt == 0 and isinstance(e, httpx.TransportError) and not isinstance(e, httpx.TimeoutException):
                    pause = min(pause, 0.2)  # most likely an old connection that was just closed: a new one will do
            else:
                left, resets = (r.headers.get(f"X-RateLimit-{h}", "") for h in ("Remaining", "Reset-In"))
                if left.isdigit() and resets.isdigit() and (int(left) <= SPARE or r.status_code == 429):
                    self._rests[address] = time.monotonic() + min(int(resets), LONGEST_WAIT)
                if r.status_code == 429 or r.status_code >= 500:  # busy or hiccuping: wait a little longer each time
                    error = None
                    asked = r.headers.get("Retry-After", "")
                    if asked.isdigit():
                        pause = min(max(int(asked), 1) * (attempt + 1), LONGEST_WAIT)
                else:
                    r.raise_for_status()
                    if r.content.lstrip()[:1] == b"<":
                        with self._lock:
                            if self._rests.get(kind, 0) <= time.monotonic():  # else another thread's page counted already
                                self._pages[kind] = self._pages.get(kind, 0) + 1
                                self._rests[kind] = time.monotonic() + (
                                    PAGE_REST if self._pages[kind] == 1 else PAGE_LEFT_ALONE)
                        error = ValueError(f"A web page instead of data from {kind}")
                        continue
                    try:
                        answer = r.json()
                        self._pages.pop(kind, None)
                        return answer
                    except ValueError as e:  # a half-sent answer or an error page: like busy, try again
                        error = e
            if attempt < self.retries - 1:
                time.sleep(pause)
        raise LookupUnavailable("The music database is busy right now. Try again in a moment.") from error

    def _musicbrainz(self, path: str, **params):
        return self._get(f"{MUSICBRAINZ}/{path}", {"fmt": "json", **params}, spaced=True)

    def _warm(self) -> None:
        """Open the connections to ListenBrainz that are about to be needed, while MusicBrainz is
        still finding the song. Does nothing for one that's open already."""
        if not self._warms:
            return

        def knock(address: str) -> None:
            try:
                self.http.head(address)
            except httpx.HTTPError:
                pass  # the real request will try again, and say so if it fails

        for address in (LISTENBRAINZ.removesuffix("/1"), LISTENBRAINZ_LABS):
            if time.monotonic() - self._used.get(address, -KEEP_OPEN) >= KEEP_OPEN:
                self._used[address] = time.monotonic()
                threading.Thread(target=knock, args=(address,), daemon=True).start()

    # -- Lookups ---------------------------------------------------------------------------

    def _search(self, text: str, limit: int = 8) -> list[Song]:
        """Songs matching what the user typed ("jolene", "fade into you mazzy star"), best first.

        MusicBrainz finds every recording with those words, covers and karaoke versions
        included, and can't tell which one people mean. So candidates come from two places:
          - the words spread over title and artist ("fade into you" + "mazzy star");
          - the text as a song title: MusicBrainz "works" are songs as written, and the
            best matching work lists its recordings, originals included;
        and ListenBrainz breaks ties: the original is the version most people listen to.
        Three MusicBrainz requests, the first two side by side, so about two seconds.
        """
        words = lucene_escape(text.strip())
        if not _tokens(text):
            return []
        self._warm()
        phrase = lucene_escape(text.strip().replace('"', " "))
        with ThreadPoolExecutor(2) as pool:
            recordings = pool.submit(self._musicbrainz, "recording", limit=100,
                                     query=f"recording:({words}) AND artist:({words})")
            works = pool.submit(self._musicbrainz, "work", query=f'work:"{phrase}"', limit=1)
            candidates, works = recordings.result().get("recordings", []), works.result().get("works", [])
        if works and works[0].get("score", 0) >= 90:
            candidates += self._musicbrainz("recording", work=works[0]["id"], limit=100,
                                            inc="artist-credits").get("recordings", [])
        return self._rank(candidates, _tokens(text), limit)

    def _suggest(self, text: str, limit: int = 6) -> list[Song]:
        """search() made light enough to run while someone types: one MusicBrainz request
        instead of three, and the last word counts as the start of a word ("summer brockham"
        finds BROCKHAMPTON's "SUMMER"). The page only asks when iTunes has nothing that fits."""
        typed = _plain(text).split()
        if not typed:
            return []
        *whole, last = typed
        if len(last) < 3:  # "a*" would match half the database
            whole, last = typed, ""
        # Every word must be in the title or the artist. Looser, "summer" in an artist's name
        # (Summer Cannibals) outscores BROCKHAMPTON's "SUMMER".
        terms = [lucene_escape(w) for w in whole] + ([f"{lucene_escape(last)}*"] if last else [])
        query = " AND ".join(f"(recording:{t} OR artist:{t})" for t in terms)
        candidates = self._musicbrainz("recording", query=query, limit=50).get("recordings", [])
        return self._rank(candidates, set(whole), limit, prefix=last)

    def _find(self, artist: str, title: str) -> Song | None:
        """The MusicBrainz recording for a song known by artist and title (e.g. from iTunes or a
        pasted link), with its genres. None if MusicBrainz doesn't have it."""
        song = self.identify(artist, title)
        return song and replace(song, genres=self.genres(song.mbid, song.artist_mbid))

    def _identify(self, artist: str, title: str) -> Song | None:
        """find() without the genres: one MusicBrainz request instead of three, enough to know
        the song's and its artist's ids."""
        title_words = lucene_escape(_key(title) or title)
        artist_words = lucene_escape(artist)
        if not _tokens(title) or not _tokens(artist):
            return None
        self._warm()
        candidates = self._musicbrainz("recording", query=f"recording:({title_words}) AND artist:({artist_words})",
                                       limit=50).get("recordings", [])
        best = self._rank(candidates, _tokens(_key(title) + " " + artist), limit=1)
        if not best or _relevance(_tokens(_key(title) + " " + artist), best[0]) == 0:
            return None  # only loose matches: better no genres than the wrong song's
        return best[0]

    def _rank(self, candidates: list[dict], typed: set[str], limit: int, prefix: str = "") -> list[Song]:
        """MusicBrainz recordings -> one Song per (title, artist), the most played version,
        best match for the typed words first, then most listened to. Its year is the earliest of
        its versions': the most played one is often a reissue."""
        if not candidates:
            return []
        listeners = self._listeners(list({r["id"] for r in candidates}))
        songs: dict[tuple, Song] = {}
        for r in candidates:
            credit = r.get("artist-credit") or [{}]
            date = r.get("first-release-date") or ""
            song = Song(mbid=r["id"], title=r.get("title", "Untitled"), artist=_credit(credit),
                        artist_mbid=credit[0].get("artist", {}).get("id"),
                        year=int(date[:4]) if date[:4].isdigit() else None, listeners=listeners.get(r["id"], 0))
            key = (_key(song.title), song.artist_mbid)
            known = songs.get(key)
            year = min((s.year for s in (song, known) if s and s.year), default=None)
            songs[key] = replace(song if known is None or song.listeners > known.listeners else known, year=year)
        return sorted(songs.values(), key=lambda s: (-_relevance(typed, s, prefix), -s.listeners))[:limit]

    def _listeners(self, mbids: list[str]) -> dict[str, int]:
        """How many ListenBrainz users played each recording."""
        rows = self._get(f"{LISTENBRAINZ}/popularity/recording", json={"recording_mbids": mbids})
        return {r["recording_mbid"]: r.get("total_user_count") or 0 for r in rows}

    def _song(self, mbid: str) -> Song:
        """One recording with its genres: the recording's own, then its artist's."""
        self._warm()
        r = self._musicbrainz(f"recording/{mbid}", inc="artist-credits genres")
        credit = r.get("artist-credit") or [{}]
        artist_mbid = credit[0].get("artist", {}).get("id")
        date = r.get("first-release-date") or ""
        return Song(mbid=mbid, title=r.get("title", "Untitled"), artist=_credit(credit), artist_mbid=artist_mbid,
                    year=int(date[:4]) if date[:4].isdigit() else None,
                    genres=self._top_genres(r.get("genres", []), artist_mbid))

    def _genres(self, mbid: str, artist_mbid: str | None) -> list[tuple[str, float]]:
        """A recording's genres, then its artist's, strongest first (two MusicBrainz requests)."""
        r = self._musicbrainz(f"recording/{mbid}", inc="genres")
        return self._top_genres(r.get("genres", []), artist_mbid)

    def _top_genres(self, recording_genres: list[dict], artist_mbid: str | None) -> list[tuple[str, float]]:
        genres: dict[str, float] = {}
        for g in recording_genres:
            genres[g["name"]] = genres.get(g["name"], 0) + 2 * g.get("count", 1)  # about this very song
        if artist_mbid:
            a = self._musicbrainz(f"artist/{artist_mbid}", inc="genres")
            for g in a.get("genres", []):
                genres[g["name"]] = genres.get(g["name"], 0) + g.get("count", 1)
        return sorted(genres.items(), key=lambda kv: -kv[1])[:6]

    def _similar_artists(self, artist_mbid: str, n: int = 10) -> list[tuple[str, str, float]]:
        """Artists people play in the same listening sessions: [(artist mbid, name, score)], most similar
        first. The score counts shared listening sessions, so very popular artists score high for everyone."""
        rows = self._get(f"{LISTENBRAINZ_LABS}/similar-artists/json",
                         {"artist_mbids": artist_mbid, "algorithm": SIMILAR_ARTISTS})
        rows = sorted(rows, key=lambda r: -r.get("score", 0))
        return [(r["artist_mbid"], r["name"], float(r.get("score", 0)))
                for r in rows if r.get("artist_mbid") != artist_mbid][:n]

    def _recording_artists(self, mbids: tuple[str, ...]) -> dict[str, str]:
        """The (first) artist of each recording: {recording mbid: artist mbid}, in one request."""
        if not mbids:
            return {}
        found = self._get(f"{LISTENBRAINZ}/metadata/recording/", json={"recording_mbids": list(mbids), "inc": "artist"})
        out = {}
        for mbid, meta in found.items():
            artists = (meta.get("artist") or {}).get("artists") or []
            if artists and artists[0].get("artist_mbid"):
                out[mbid] = artists[0]["artist_mbid"]
        return out

    def _song_tags(self, mbids: tuple[str, ...]) -> tuple[list[tuple[str, float]], list[tuple[str, float]]]:
        """The genres people gave a song (these recordings: versions of it) and its albums, and the
        genres of its artist: ([(genre, votes)], [(genre, votes)]), strongest first, from one
        ListenBrainz request (it passes on MusicBrainz's tags). A recording's own votes count
        double: they are about this very song, an album's about all of its songs."""
        if not mbids:
            return [], []
        found = self._get(f"{LISTENBRAINZ}/metadata/recording/", json={"recording_mbids": list(mbids), "inc": "tag"})
        song: dict[str, float] = {}
        artist: dict[str, float] = {}
        for meta in found.values():
            tags = meta.get("tag") or {}
            for weight, level in ((2, "recording"), (1, "release_group")):
                for t in tags.get(level) or []:
                    if t.get("genre_mbid"):  # genres only, not free tags like "seen live"
                        song[t["tag"]] = song.get(t["tag"], 0) + weight * t.get("count", 1)
            for t in tags.get("artist") or []:
                if t.get("genre_mbid"):
                    artist[t["tag"]] = max(artist.get(t["tag"], 0), t.get("count", 1))  # the same on every version
        return (sorted(song.items(), key=lambda kv: -kv[1]), sorted(artist.items(), key=lambda kv: -kv[1]))

    def _details(self, mbids: tuple[str, ...], n: int = 5) -> dict[str, Details]:
        """The album cover and genres of each recording, in one ListenBrainz request. The genres are
        the song's own and its album's, or its artist's when nobody tagged those. (The release year
        is left out: it's the year of whichever release ListenBrainz picked, often a reissue.)"""
        if not mbids:
            return {}
        found = self._get(f"{LISTENBRAINZ}/metadata/recording/",
                          json={"recording_mbids": list(mbids), "inc": "tag release"})
        out = {}
        for mbid, meta in found.items():
            tags = meta.get("tag") or {}
            votes: dict[str, float] = {}
            for weight, level in ((2, "recording"), (1, "release_group")):
                for t in tags.get(level) or []:
                    if t.get("genre_mbid"):  # genres only, not free tags like "seen live"
                        votes[t["tag"]] = votes.get(t["tag"], 0) + weight * t.get("count", 1)
            if not votes:
                votes = {t["tag"]: t.get("count", 1) for t in tags.get("artist") or [] if t.get("genre_mbid")}
            release = meta.get("release") or {}
            cover, album = release.get("caa_id"), release.get("caa_release_mbid")
            out[mbid] = Details(cover=(album, cover) if cover and album else None,
                                genres=sorted(votes, key=lambda g: -votes[g])[:n])
        return out

    def _style_artists(self, genre: str, n: int = 30) -> list[tuple[str, str, int]]:
        """Well-known artists whose main genres include this one: [(artist mbid, name, listeners)],
        most listened to first. One MusicBrainz search for artists tagged with it, keeping those
        where it has at least MAIN_TAG_SHARE of the votes of their top tag (ABBA's top tag is
        disco; Queen has a few "disco" votes too, and Elvis enough "country" votes to pass at
        half, though his best-known songs aren't country), then ListenBrainz says how many
        people play each."""
        found = self._musicbrainz("artist", query=f'tag:"{lucene_escape(genre)}"', limit=100).get("artists", [])
        main = []
        for a in found:
            votes = {t.get("name", ""): t.get("count", 0) for t in a.get("tags") or []}
            top = max(votes.values(), default=0)
            if top > 0 and votes.get(genre, 0) >= MAIN_TAG_SHARE * top:
                main.append(a)
        listeners = self.artist_listeners(tuple(sorted(a["id"] for a in main))) if main else {}
        ranked = sorted((a for a in main if listeners.get(a["id"])), key=lambda a: -listeners[a["id"]])
        return [(a["id"], a.get("name", ""), listeners[a["id"]]) for a in ranked[:n]]

    def _artist_listeners(self, mbids: tuple[str, ...]) -> dict[str, int]:
        """How many ListenBrainz users played each artist."""
        if not mbids:
            return {}
        rows = self._get(f"{LISTENBRAINZ}/popularity/artist", json={"artist_mbids": list(mbids)})
        return {r["artist_mbid"]: r.get("total_user_count") or 0 for r in rows}

    def _artist_songs(self, artist_mbid: str) -> list[dict]:
        """Every recording of an artist that ListenBrainz users played, most played first."""
        keep = ("recording_mbid", "recording_name", "artist_name", "total_user_count")  # a star's list is over 1 MB
        return self._get(f"{LISTENBRAINZ}/popularity/top-recordings-for-artist/{artist_mbid}",
                         trim=lambda rows: [{k: r.get(k) for k in keep} for r in rows])

    def _top_songs(self, artist_mbid: str, n: int = 3) -> list[Song]:
        """An artist's most played songs on ListenBrainz."""
        rows = self.artist_songs(artist_mbid)
        out, seen = [], set()
        for r in rows:
            title = r.get("recording_name") or "Untitled"
            if not r.get("recording_mbid") or _key(title) in seen:
                continue  # the same song again (a live or remastered version)
            seen.add(_key(title))
            out.append(Song(mbid=r["recording_mbid"], title=title, artist=r.get("artist_name") or "Unknown artist",
                            artist_mbid=artist_mbid, listeners=r.get("total_user_count") or 0))
            if len(out) == n:
                break
        return out

    def _played_version(self, artist_mbid: str, title: str) -> str | None:
        """The recording id of the version of a song that people play most.

        One song has many MusicBrainz recordings (single, album, remaster, compilation), and
        listening data piles up on one of them. None if the artist's played songs don't include it.
        """
        wanted = _key(title.split(" - ")[0])
        versions = [r for r in self.artist_songs(artist_mbid)
                    if r.get("recording_mbid") and _key((r.get("recording_name") or "").split(" - ")[0]) == wanted]
        if not versions:
            return None
        return max(versions, key=lambda r: r.get("total_user_count") or 0)["recording_mbid"]

    def _similar_songs(self, mbid: str, n: int = 100) -> list[Song]:
        """Songs people play in the same listening sessions as this recording, most similar first, with
        the number of sessions shared as their score. [] when ListenBrainz has too little listening data
        on that recording."""
        rows = self._get(f"{LISTENBRAINZ_LABS}/similar-recordings/json",
                         {"recording_mbids": mbid, "algorithm": SIMILAR_SONGS})
        rows = sorted(rows, key=lambda r: -r.get("score", 0))
        out = []
        for r in rows:
            if not r.get("recording_mbid") or r["recording_mbid"] == mbid:
                continue
            artists = r.get("artist_credit_mbids") or [None]
            out.append(Song(mbid=r["recording_mbid"], title=r.get("recording_name") or "Untitled",
                            artist=r.get("artist_credit_name") or "Unknown artist", artist_mbid=artists[0],
                            score=float(r.get("score", 0))))
            if len(out) == n:
                break
        return out
