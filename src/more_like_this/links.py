"""Pasted song links -> artist and title.

Only the song's name is read, never its audio, through each site's public
"oEmbed" link-preview service (what chat apps use to preview links) or, for Apple
Music, the iTunes lookup. The pasted URL itself is never fetched: only links to
known sites are accepted, and the request goes to the site's own preview service.
"""

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

import httpx

from .metabrainz import DEFAULT_USER_AGENT


@dataclass
class LinkedSong:
    title: str
    artist: str | None  # None when the site only gives the title (Spotify)
    source: str  # "spotify" | "youtube" | "apple"


class LinkError(ValueError):
    """The link can't be used. The message is shown to the user."""


YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"}
# Words YouTube titles add around the song name: "Jolene (Official Audio)", "Song [HD]".
_VIDEO_NOISE = re.compile(r"\s*[\(\[][^\)\]]*\b(official|video|audio|lyrics?|visuali[sz]er|hd|hq|4k|remaster(ed)?|"
                          r"live|mv|m/v)\b[^\)\]]*[\)\]]", re.IGNORECASE)


def youtube_title(video_title: str, channel: str) -> tuple[str | None, str]:
    """ "Dolly Parton - Jolene (Official Audio)" -> ("Dolly Parton", "Jolene").

    Music videos are usually titled "Artist - Song". Otherwise the channel name stands in
    for the artist, minus "VEVO" and " - Topic" (YouTube Music's auto-made channels)."""
    title = _VIDEO_NOISE.sub("", video_title).strip()
    for dash in (" - ", " – ", " — "):
        if dash in title:
            artist, song = title.split(dash, 1)
            return artist.strip(), song.strip()
    channel = re.sub(r"(VEVO| - Topic)$", "", channel or "").strip()
    return (channel or None), title


class LinkReader:
    def __init__(self, client: httpx.Client | None = None):
        self.http = client or httpx.Client(headers={"User-Agent": DEFAULT_USER_AGENT}, timeout=10,
                                           follow_redirects=True)

    def read(self, url: str) -> LinkedSong:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in ("http", "https") or not host:
            raise LinkError("That doesn't look like a link.")
        try:
            if host == "open.spotify.com" and "/track/" in parsed.path:
                return self._spotify(url)
            if host in YOUTUBE_HOSTS:
                return self._youtube(parsed)
            if host in ("music.apple.com", "itunes.apple.com"):
                return self._apple(parsed)
        except httpx.HTTPError as e:
            raise LinkError("Couldn't read that link. Check it opens, or type the song's name instead.") from e
        raise LinkError("Paste a song link from Spotify, YouTube or Apple Music, or type the song's name.")

    def _spotify(self, url: str) -> LinkedSong:
        r = self.http.get("https://open.spotify.com/oembed", params={"url": url})
        r.raise_for_status()
        # Spotify's preview only names the song ("Jolene"), not the artist.
        return LinkedSong(title=r.json()["title"], artist=None, source="spotify")

    def _youtube(self, parsed) -> LinkedSong:
        video = parse_qs(parsed.query).get("v", [None])[0]
        if parsed.hostname == "youtu.be":
            video = parsed.path.strip("/")
        if not video or not re.fullmatch(r"[\w-]{6,20}", video):
            raise LinkError("That YouTube link doesn't point to a video.")
        r = self.http.get("https://www.youtube.com/oembed",
                          params={"url": f"https://www.youtube.com/watch?v={video}", "format": "json"})
        r.raise_for_status()
        body = r.json()
        artist, title = youtube_title(body["title"], body.get("author_name", ""))
        return LinkedSong(title=title, artist=artist, source="youtube")

    def _apple(self, parsed) -> LinkedSong:
        # Song links are .../album/<name>/<album id>?i=<song id> or .../song/<name>/<song id>
        song_id = parse_qs(parsed.query).get("i", [None])[0]
        if not song_id and "/song/" in parsed.path:
            song_id = parsed.path.rstrip("/").rsplit("/", 1)[-1]
        if not song_id or not song_id.isdigit():
            raise LinkError("That Apple Music link isn't a song. Open the song itself and copy its link.")
        r = self.http.get("https://itunes.apple.com/lookup", params={"id": song_id, "entity": "song"})
        r.raise_for_status()
        found = [x for x in r.json().get("results", []) if x.get("kind") == "song"]
        if not found:
            raise LinkError("Apple Music doesn't know that song.")
        return LinkedSong(title=found[0]["trackName"], artist=found[0]["artistName"], source="apple")
