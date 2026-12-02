"""The MusicBrainz/ListenBrainz client, against a fake server (no network)."""

import httpx
import pytest

from more_like_this.metabrainz import LookupUnavailable, MetaBrainz, lucene_escape


def rec(mbid, title, artist, artist_id, year="1993"):
    return {"id": mbid, "title": title, "first-release-date": f"{year}-01-01",
            "artist-credit": [{"name": artist, "joinphrase": "", "artist": {"id": artist_id}}]}


ORIGINAL = rec("orig", "Fade Into You", "Mazzy Star", "mazzy")
REMASTER = rec("remaster", "Fade Into You (2010 remaster)", "Mazzy Star", "mazzy")
COVER = rec("cover", "Fade Into You (Mazzy Star)", "Binary Code", "binary")
OTHER = rec("other", "Into Dust", "Mazzy Star", "mazzy")
LISTENERS = {"orig": 90000, "remaster": 300, "cover": 3, "other": 57000}


class FakeServer:
    """Answers like MusicBrainz and ListenBrainz, and remembers what it was asked."""

    def __init__(self, busy=0):
        self.busy = busy  # answer "busy" (503) this many times first
        self.requests = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.busy:
            self.busy -= 1
            return httpx.Response(503, json={"error": "busy"})
        url, q = request.url, request.url.params
        if url.host == "musicbrainz.org":
            if url.path == "/ws/2/recording" and "work" in q:
                return httpx.Response(200, json={"recordings": [COVER, ORIGINAL]})
            if url.path == "/ws/2/recording":
                return httpx.Response(200, json={"recordings": [COVER, OTHER, REMASTER, ORIGINAL]})
            if url.path == "/ws/2/work":
                return httpx.Response(200, json={"works": [{"id": "w1", "title": "Fade Into You", "score": 100}]})
            if url.path == "/ws/2/recording/orig":
                return httpx.Response(200, json=ORIGINAL | {"genres": [{"name": "dream pop", "count": 3}]})
            if url.path == "/ws/2/artist/mazzy":
                return httpx.Response(200, json={"genres": [{"name": "dream pop", "count": 4},
                                                            {"name": "slowcore", "count": 5}]})
            if url.path == "/ws/2/recording/missing":
                return httpx.Response(404, json={"error": "Not Found"})
        if url.host == "api.listenbrainz.org" and url.path == "/1/popularity/recording":
            ids = httpx.Response(200, content=request.content).json()["recording_mbids"]
            return httpx.Response(200, json=[{"recording_mbid": i, "total_user_count": LISTENERS.get(i)} for i in ids])
        if url.host == "labs.api.listenbrainz.org":
            return httpx.Response(200, json=[{"artist_mbid": "slowdive", "name": "Slowdive", "score": 10},
                                             {"artist_mbid": "radiohead", "name": "Radiohead", "score": 30},
                                             {"artist_mbid": "mazzy", "name": "Mazzy Star", "score": 99}])
        if url.path.startswith("/1/popularity/top-recordings-for-artist/"):
            return httpx.Response(200, json=[
                {"recording_mbid": "a", "recording_name": "Karma Police", "artist_name": "Radiohead", "total_user_count": 9},
                {"recording_mbid": "b", "recording_name": "Karma Police (live)", "artist_name": "Radiohead", "total_user_count": 5},
                {"recording_mbid": "c", "recording_name": "No Surprises", "artist_name": "Radiohead", "total_user_count": 8}])
        return httpx.Response(404, json={"error": "no such fake route"})


def client(server, **kwargs):
    http = httpx.Client(transport=httpx.MockTransport(server), headers={"User-Agent": "test/1.0 ( test )"})
    return MetaBrainz(client=http, min_interval=0, backoff=0, **kwargs)


def test_search_puts_the_original_first_and_merges_versions():
    found = client(FakeServer()).search("fade into you mazzy star")
    # The remaster is the same song, less played, so it's merged into the original. The cover has
    # the title typed, so it beats "Into Dust", which is played more but matches fewer words.
    assert [s.mbid for s in found] == ["orig", "cover", "other"]
    assert found[0].title == "Fade Into You" and found[0].artist == "Mazzy Star" and found[0].year == 1993
    assert found[0].listeners == 90000


def test_a_closer_title_beats_a_more_played_song():
    # "Into Dust" is played more than the cover but doesn't match the words typed.
    found = client(FakeServer()).search("fade into you")
    assert found.index(next(s for s in found if s.mbid == "cover")) < found.index(next(s for s in found if s.mbid == "other"))


def test_search_is_cached():
    server = FakeServer()
    mb = client(server)
    mb.search("fade into you")
    asked = len(server.requests)
    mb.search("fade into you")
    assert len(server.requests) == asked


def test_blank_search_asks_nothing():
    server = FakeServer()
    assert client(server).search("  !! ") == [] and server.requests == []


def test_busy_server_is_retried():
    server = FakeServer(busy=2)
    assert client(server).similar_artists("mazzy")
    assert len(server.requests) == 3


def test_server_busy_for_too_long_gives_a_friendly_error():
    with pytest.raises(LookupUnavailable, match="busy"):
        client(FakeServer(busy=10), retries=3).similar_artists("mazzy")


def test_song_collects_genres_from_recording_and_artist():
    song = client(FakeServer()).song("orig")
    # The recording's own genres count double: they're about this very song.
    assert song.genres == [("dream pop", 10), ("slowcore", 5)]
    assert song.artist_mbid == "mazzy"


def test_unknown_song_is_an_http_404():
    with pytest.raises(httpx.HTTPStatusError):
        client(FakeServer()).song("missing")


def test_similar_artists_leave_out_the_artist_itself_most_similar_first():
    assert client(FakeServer()).similar_artists("mazzy") == [("radiohead", "Radiohead"), ("slowdive", "Slowdive")]


def test_top_songs_skip_other_versions_of_the_same_song():
    assert [s.title for s in client(FakeServer()).top_songs("radiohead")] == ["Karma Police", "No Surprises"]


def test_every_request_says_who_is_asking():
    server = FakeServer()
    client(server).similar_artists("mazzy")
    assert server.requests[0].headers["user-agent"] == "test/1.0 ( test )"


def test_listenbrainz_token_goes_to_listenbrainz_only():
    server = FakeServer()
    client(server, listenbrainz_token="secret").search("fade into you")
    for r in server.requests:
        expected = "Token secret" if r.url.host.endswith("listenbrainz.org") else None
        assert r.headers.get("authorization") == expected, r.url


def test_typed_text_cant_inject_search_operators():
    assert lucene_escape('AC/DC: "Back" (in) black!') == r'AC\/DC\: \"Back\" \(in\) black\!'
    assert lucene_escape("rock AND roll") == "rock and roll"
