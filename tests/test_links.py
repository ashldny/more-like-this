"""Pasted links -> song names, and Last.fm's similar tracks, against fake servers (no network)."""

import httpx
import pytest

from more_like_this.lastfm import LastFm
from more_like_this.links import LinkError, LinkReader, youtube_title
from more_like_this.metabrainz import LookupUnavailable


@pytest.mark.parametrize("video, channel, expected", [
    ("Dolly Parton - Jolene (Official Audio)", "DollyPartonVEVO", ("Dolly Parton", "Jolene")),
    ("Radiohead – Karma Police [HD]", "Radiohead", ("Radiohead", "Karma Police")),
    ("Jolene", "Dolly Parton - Topic", ("Dolly Parton", "Jolene")),
    ("Blinding Lights (Official Video)", "TheWeekndVEVO", ("TheWeeknd", "Blinding Lights")),
    ("Love Song (feat. Someone)", "", (None, "Love Song (feat. Someone)")),  # "feat." isn't noise
])
def test_youtube_titles(video, channel, expected):
    assert youtube_title(video, channel) == expected


class FakeSites:
    def __init__(self):
        self.requests = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        url = request.url
        if url.host == "open.spotify.com" and url.path == "/oembed":
            return httpx.Response(200, json={"title": "Jolene", "type": "rich"})
        if url.host == "www.youtube.com" and url.path == "/oembed":
            if "watch?v=Ixrje2rXLMA" in url.params["url"]:
                return httpx.Response(200, json={"title": "Dolly Parton - Jolene (Audio)", "author_name": "Dolly Parton"})
            return httpx.Response(404, text="Not Found")
        if url.host == "itunes.apple.com" and url.path == "/lookup":
            if url.params["id"] == "1062400330":
                return httpx.Response(200, json={"results": [
                    {"kind": "song", "trackName": "Jolene", "artistName": "Dolly Parton"}]})
            return httpx.Response(200, json={"results": []})
        return httpx.Response(404)


def reader(sites):
    return LinkReader(httpx.Client(transport=httpx.MockTransport(sites)))


@pytest.mark.parametrize("url, source, artist", [
    ("https://open.spotify.com/track/2SpEHTbUuebeLkgs9QB7Ue?si=abc", "spotify", None),
    ("https://www.youtube.com/watch?v=Ixrje2rXLMA&t=30", "youtube", "Dolly Parton"),
    ("https://youtu.be/Ixrje2rXLMA", "youtube", "Dolly Parton"),
    ("https://music.youtube.com/watch?v=Ixrje2rXLMA", "youtube", "Dolly Parton"),
    ("https://music.apple.com/us/album/jolene/1062400323?i=1062400330", "apple", "Dolly Parton"),
    ("https://music.apple.com/us/song/jolene/1062400330", "apple", "Dolly Parton"),
])
def test_song_links(url, source, artist):
    song = reader(FakeSites()).read(url)
    assert (song.title, song.artist, song.source) == ("Jolene", artist, source)


@pytest.mark.parametrize("url, message", [
    ("https://example.com/watch?v=Ixrje2rXLMA", "Paste a song link"),
    ("http://localhost:8000/admin", "Paste a song link"),
    ("not a link", "doesn't look like a link"),
    ("https://open.spotify.com/album/abc", "Paste a song link"),
    ("https://www.youtube.com/@DollyParton", "doesn't point to a video"),
    ("https://music.apple.com/us/album/jolene/1062400323", "isn't a song"),
])
def test_other_links_are_refused_without_fetching_anything(url, message):
    sites = FakeSites()
    with pytest.raises(LinkError, match=message):
        reader(sites).read(url)
    assert sites.requests == []


def test_a_link_to_a_missing_video_gives_a_friendly_error():
    with pytest.raises(LinkError, match="Couldn't read that link"):
        reader(FakeSites()).read("https://youtu.be/doesnotexist")


class FakeLastFmServer:
    def __init__(self, answer):
        self.answer = answer
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        return self.answer


def lastfm(answer, key="test-key"):
    server = FakeLastFmServer(answer)
    return LastFm(api_key=key, client=httpx.Client(transport=httpx.MockTransport(server))), server


def test_lastfm_similar_tracks():
    fm, server = lastfm(httpx.Response(200, json={"similartracks": {"track": [
        {"name": "Ring of Fire", "artist": {"name": "Johnny Cash"}, "mbid": "abc", "match": 1.0},
        {"name": "9 to 5", "artist": {"name": "Dolly Parton"}, "match": 0.8}]}}))
    songs = fm.similar("Dolly Parton", "Jolene")
    assert [(s.title, s.artist, s.mbid) for s in songs] == [("Ring of Fire", "Johnny Cash", "abc"),
                                                            ("9 to 5", "Dolly Parton", "")]
    params = server.requests[0].url.params
    assert params["method"] == "track.getsimilar" and params["api_key"] == "test-key" and params["autocorrect"] == "1"


def test_lastfm_unknown_song_is_no_songs():
    fm, _ = lastfm(httpx.Response(200, json={"error": 6, "message": "Track not found"}))
    assert fm.similar("Nobody", "Nothing") == []


def test_lastfm_busy_or_bad_key_is_lookup_unavailable():
    with pytest.raises(LookupUnavailable):
        lastfm(httpx.Response(503))[0].similar("Dolly Parton", "Jolene")
    with pytest.raises(LookupUnavailable, match="Invalid API key"):
        lastfm(httpx.Response(200, json={"error": 10, "message": "Invalid API key"}))[0].similar("a", "b")


def test_lastfm_without_a_key_asks_nothing(monkeypatch):
    monkeypatch.delenv("MLT_LASTFM_KEY", raising=False)
    fm, server = lastfm(httpx.Response(200, json={}), key=None)
    assert not fm.enabled and fm.similar("Dolly Parton", "Jolene") == [] and server.requests == []
