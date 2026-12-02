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
  - answers are cached, so the same song isn't looked up twice.
"""

import os
import re
import threading
import time
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache

import httpx

MUSICBRAINZ = "https://musicbrainz.org/ws/2"
LISTENBRAINZ = "https://api.listenbrainz.org/1"
LISTENBRAINZ_LABS = "https://labs.api.listenbrainz.org"
# ListenBrainz's similar-artist data set: artists people play in the same listening sessions.
SIMILAR_ARTISTS = "session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30"
DEFAULT_USER_AGENT = "song-search-dev/0.1 ( development )"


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
    genres: list[tuple[str, float]] = field(default_factory=list)  # (genre, how many people agree)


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


def _relevance(typed: set[str], song: Song) -> int:
    """How well a song fits the words typed: 2 = title and artist explain every word and the
    whole title was typed, 1 = one of the two, 0 = neither. A cover titled "Fade Into You
    (Mazzy Star)" by someone else scores lower than the original for "fade into you mazzy star"."""
    title = set(_key(song.title).split())
    explained = typed <= title | _tokens(song.artist)
    whole_title = bool(title) and title <= typed
    return int(explained) + int(whole_title)


class MetaBrainz:
    def __init__(self, user_agent: str | None = None, client: httpx.Client | None = None,
                 min_interval: float = 1.0, retries: int = 4, backoff: float = 2.0,
                 listenbrainz_token: str | None = None):
        agent = user_agent or os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)
        self.http = client or httpx.Client(headers={"User-Agent": agent}, timeout=15)
        token = listenbrainz_token or os.environ.get("MLT_LISTENBRAINZ_TOKEN")
        # Sent to ListenBrainz only, never to MusicBrainz.
        self._listenbrainz_headers = {"Authorization": f"Token {token}"} if token else {}
        self.min_interval = min_interval
        self.retries = retries
        self.backoff = backoff  # seconds to wait after a busy answer, times the attempt number
        self._lock = threading.Lock()
        self._last = 0.0
        # Caches per instance (a module-level lru_cache would be shared by every test client).
        self.search = lru_cache(maxsize=1024)(self._search)
        self.song = lru_cache(maxsize=1024)(self._song)
        self.find = lru_cache(maxsize=1024)(self._find)
        self.similar_artists = lru_cache(maxsize=1024)(self._similar_artists)
        self.top_songs = lru_cache(maxsize=1024)(self._top_songs)

    # -- HTTP ------------------------------------------------------------------------------

    def _get(self, url: str, params: dict | None = None, json: object = None, spaced: bool = False):
        """GET (or POST when `json` is given), retrying when the server is busy.

        spaced=True keeps MusicBrainz requests at least min_interval apart, as it asks.
        """
        headers = self._listenbrainz_headers if "listenbrainz.org" in url else {}
        for attempt in range(self.retries):
            if spaced:
                with self._lock:
                    wait = self._last + self.min_interval - time.monotonic()
                    if wait > 0:
                        time.sleep(wait)
                    self._last = time.monotonic()
            try:
                r = (self.http.post(url, params=params, json=json, headers=headers) if json is not None
                     else self.http.get(url, params=params, headers=headers))
            except httpx.HTTPError as e:
                error = e
            else:
                if r.status_code == 429 or r.status_code >= 500:  # busy or hiccuping: wait a little longer each time
                    error = None
                else:
                    r.raise_for_status()
                    return r.json()
            if attempt < self.retries - 1:
                time.sleep(self.backoff * (attempt + 1))
        raise LookupUnavailable("The music database is busy right now. Try again in a moment.") from error

    def _musicbrainz(self, path: str, **params):
        return self._get(f"{MUSICBRAINZ}/{path}", {"fmt": "json", **params}, spaced=True)

    # -- Lookups ---------------------------------------------------------------------------

    def _search(self, text: str, limit: int = 8) -> list[Song]:
        """Songs matching what the user typed ("jolene", "fade into you mazzy star"), best first.

        MusicBrainz finds every recording with those words, covers and karaoke versions
        included, and can't tell which one people mean. So candidates come from two places:
          - the words spread over title and artist ("fade into you" + "mazzy star");
          - the text as a song title: MusicBrainz "works" are songs as written, and the
            best matching work lists its recordings, originals included;
        and ListenBrainz breaks ties: the original is the version most people listen to.
        Three MusicBrainz requests, so about three seconds.
        """
        words = lucene_escape(text.strip())
        if not _tokens(text):
            return []
        candidates = self._musicbrainz("recording", query=f"recording:({words}) AND artist:({words})",
                                       limit=100).get("recordings", [])
        phrase = lucene_escape(text.strip().replace('"', " "))
        works = self._musicbrainz("work", query=f'work:"{phrase}"', limit=1).get("works", [])
        if works and works[0].get("score", 0) >= 90:
            candidates += self._musicbrainz("recording", work=works[0]["id"], limit=100,
                                            inc="artist-credits").get("recordings", [])
        return self._rank(candidates, _tokens(text), limit)

    def _find(self, artist: str, title: str) -> Song | None:
        """The MusicBrainz recording for a song known by artist and title (e.g. from iTunes or a
        pasted link), with its genres. None if MusicBrainz doesn't have it."""
        title_words = lucene_escape(_key(title) or title)
        artist_words = lucene_escape(artist)
        if not _tokens(title) or not _tokens(artist):
            return None
        candidates = self._musicbrainz("recording", query=f"recording:({title_words}) AND artist:({artist_words})",
                                       limit=50).get("recordings", [])
        best = self._rank(candidates, _tokens(_key(title) + " " + artist), limit=1)
        if not best or _relevance(_tokens(_key(title) + " " + artist), best[0]) == 0:
            return None  # only loose matches: better no genres than the wrong song's
        song = self.song(best[0].mbid)
        song.listeners = best[0].listeners
        return song

    def _rank(self, candidates: list[dict], typed: set[str], limit: int) -> list[Song]:
        """MusicBrainz recordings -> one Song per (title, artist), the most played version,
        best match for the typed words first, then most listened to."""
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
            if key not in songs or song.listeners > songs[key].listeners:
                songs[key] = song
        return sorted(songs.values(), key=lambda s: (-_relevance(typed, s), -s.listeners))[:limit]

    def _listeners(self, mbids: list[str]) -> dict[str, int]:
        """How many ListenBrainz users played each recording."""
        rows = self._get(f"{LISTENBRAINZ}/popularity/recording", json={"recording_mbids": mbids})
        return {r["recording_mbid"]: r.get("total_user_count") or 0 for r in rows}

    def _song(self, mbid: str) -> Song:
        """One recording with its genres: the recording's own, then its artist's."""
        r = self._musicbrainz(f"recording/{mbid}", inc="artist-credits genres")
        credit = r.get("artist-credit") or [{}]
        artist_mbid = credit[0].get("artist", {}).get("id")
        date = r.get("first-release-date") or ""
        genres: dict[str, float] = {}
        for g in r.get("genres", []):
            genres[g["name"]] = genres.get(g["name"], 0) + 2 * g.get("count", 1)  # about this very song
        if artist_mbid:
            a = self._musicbrainz(f"artist/{artist_mbid}", inc="genres")
            for g in a.get("genres", []):
                genres[g["name"]] = genres.get(g["name"], 0) + g.get("count", 1)
        top = sorted(genres.items(), key=lambda kv: -kv[1])[:6]
        return Song(mbid=mbid, title=r.get("title", "Untitled"), artist=_credit(credit), artist_mbid=artist_mbid,
                    year=int(date[:4]) if date[:4].isdigit() else None, genres=top)

    def _similar_artists(self, artist_mbid: str, n: int = 10) -> list[tuple[str, str]]:
        """Artists people play in the same listening sessions: [(artist mbid, name)], most similar first."""
        rows = self._get(f"{LISTENBRAINZ_LABS}/similar-artists/json",
                         {"artist_mbids": artist_mbid, "algorithm": SIMILAR_ARTISTS})
        rows = sorted(rows, key=lambda r: -r.get("score", 0))
        return [(r["artist_mbid"], r["name"]) for r in rows if r.get("artist_mbid") != artist_mbid][:n]

    def _top_songs(self, artist_mbid: str, n: int = 3) -> list[Song]:
        """An artist's most played songs on ListenBrainz."""
        rows = self._get(f"{LISTENBRAINZ}/popularity/top-recordings-for-artist/{artist_mbid}")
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
