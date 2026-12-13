"""Last.fm's "similar tracks": songs people play around the same song.

Unlike ListenBrainz's similar *artists*, this is per song ("people who play Jolene also
play Ring of Fire"), built from millions of listeners' scrobbles.

Optional. Needs an API key in MLT_LASTFM_KEY, an environment variable that never goes in
the code or in git; new keys reportedly need a paid Last.fm Pro account since December
2026. Without one, this source is skipped: ListenBrainz's similar songs (names.songs) give
the same kind of suggestion for free. Last.fm data may only be used non-commercially
(https://www.last.fm/api/tos).
"""

import os
from functools import lru_cache

import httpx

from .metabrainz import DEFAULT_USER_AGENT, LookupUnavailable, Song

API = "https://ws.audioscrobbler.com/2.0/"


class LastFm:
    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None):
        self.api_key = api_key or os.environ.get("MLT_LASTFM_KEY")
        agent = os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)
        self.http = client or httpx.Client(headers={"User-Agent": agent}, timeout=10)
        self.similar = lru_cache(maxsize=1024)(self._similar)

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def _similar(self, artist: str, title: str, n: int = 30) -> list[Song]:
        """Songs Last.fm listeners play around this one, most similar first ([] if Last.fm doesn't know it)."""
        if not self.enabled:
            return []
        try:
            r = self.http.get(API, params={"method": "track.getsimilar", "artist": artist, "track": title,
                                           "autocorrect": 1, "limit": n, "api_key": self.api_key, "format": "json"})
        except httpx.HTTPError as e:
            raise LookupUnavailable("Last.fm didn't answer.") from e
        if r.status_code == 429 or r.status_code >= 500:
            raise LookupUnavailable("Last.fm is busy.")
        body = r.json()
        if "error" in body:  # e.g. 6 = track not found, 10 = invalid key
            if body["error"] == 6:
                return []
            raise LookupUnavailable(f"Last.fm refused the request: {body.get('message', body['error'])}")
        out = []
        for t in body.get("similartracks", {}).get("track", []):
            name = (t.get("artist") or {}).get("name")
            if t.get("name") and name:
                out.append(Song(mbid=t.get("mbid") or "", title=t["name"], artist=name))
        return out
