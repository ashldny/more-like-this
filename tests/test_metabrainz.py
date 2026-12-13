"""The MusicBrainz/ListenBrainz client, against a fake server (no network)."""

import time
from concurrent.futures import ThreadPoolExecutor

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
        if url.host == "api.listenbrainz.org" and url.path == "/1/popularity/artist":
            ids = httpx.Response(200, content=request.content).json()["artist_mbids"]
            return httpx.Response(200, json=[{"artist_mbid": i, "total_user_count": {"radiohead": 461120}.get(i)}
                                             for i in ids])
        if url.host == "api.listenbrainz.org" and url.path == "/1/metadata/recording/":
            ids = httpx.Response(200, content=request.content).json()["recording_mbids"]
            artists = {"x": "radiohead", "y": "pixies"}
            return httpx.Response(200, json={i: {"artist": {"artists": [{"artist_mbid": artists[i]}]}}
                                             for i in ids if i in artists} | {"z": {"artist": {"artists": []}}})
        if url.host == "api.listenbrainz.org" and url.path == "/1/popularity/recording":
            ids = httpx.Response(200, content=request.content).json()["recording_mbids"]
            return httpx.Response(200, json=[{"recording_mbid": i, "total_user_count": LISTENERS.get(i)} for i in ids])
        if url.host == "labs.api.listenbrainz.org" and url.path == "/similar-recordings/json":
            if q["recording_mbids"] != "a":
                return httpx.Response(200, json=[])  # too little listening data on this version
            return httpx.Response(200, json=[
                {"recording_mbid": "x", "recording_name": "Creep", "artist_credit_name": "Radiohead",
                 "artist_credit_mbids": None, "score": 40, "reference_mbid": "a"},
                {"recording_mbid": "y", "recording_name": "Where Is My Mind?", "artist_credit_name": "Pixies",
                 "artist_credit_mbids": ["pixies"], "score": 90, "reference_mbid": "a"},
                {"recording_mbid": "a", "recording_name": "Karma Police", "artist_credit_name": "Radiohead",
                 "score": 99, "reference_mbid": "a"}])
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


def test_identify_needs_one_musicbrainz_request_and_find_adds_the_genres():
    server = FakeServer()
    mb = client(server)
    song = mb.identify("Mazzy Star", "Fade Into You")
    asked = [r.url.host for r in server.requests]
    assert (song.mbid, song.artist_mbid, song.genres) == ("orig", "mazzy", [])
    assert asked.count("musicbrainz.org") == 1
    assert mb.find("Mazzy Star", "Fade Into You").genres == [("dream pop", 10), ("slowcore", 5)]


def test_unknown_song_is_an_http_404():
    with pytest.raises(httpx.HTTPStatusError):
        client(FakeServer()).song("missing")


def test_similar_artists_leave_out_the_artist_itself_most_similar_first():
    assert client(FakeServer()).similar_artists("mazzy") == [("radiohead", "Radiohead", 30.0),
                                                              ("slowdive", "Slowdive", 10.0)]


def test_artist_listener_counts():
    mb = client(FakeServer())
    assert mb.artist_listeners(("radiohead", "slowdive")) == {"radiohead": 461120, "slowdive": 0}
    assert mb.artist_listeners(()) == {}


def test_recording_artists_are_looked_up_in_one_request():
    server = FakeServer()
    mb = client(server)
    assert mb.recording_artists(("x", "y", "unknown")) == {"x": "radiohead", "y": "pixies"}
    assert mb.recording_artists(()) == {}
    assert len(server.requests) == 1


def test_top_songs_skip_other_versions_of_the_same_song():
    assert [s.title for s in client(FakeServer()).top_songs("radiohead")] == ["Karma Police", "No Surprises"]


def test_played_version_is_the_most_listened_recording_of_the_song():
    mb = client(FakeServer())
    assert mb.played_version("radiohead", "Karma Police") == "a"  # 9 listeners beat the live version's 5
    assert mb.played_version("radiohead", "Karma Police - 2009 Remaster") == "a"
    assert mb.played_version("radiohead", "Creep") is None


def test_similar_songs_most_similar_first_without_the_song_itself():
    songs = client(FakeServer()).similar_songs("a")
    assert [(s.title, s.artist, s.artist_mbid, s.score) for s in songs] == [
        ("Where Is My Mind?", "Pixies", "pixies", 90.0), ("Creep", "Radiohead", None, 40.0)]


def test_a_recording_without_listening_data_has_no_similar_songs():
    assert client(FakeServer()).similar_songs("b") == []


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


def test_suggest_asks_once_and_finishes_the_last_word():
    server = FakeServer()
    found = client(server).suggest("fade into you mazz")
    assert [s.mbid for s in found][:2] == ["orig", "cover"]  # Mazzy Star's own first, then by listeners
    musicbrainz = [r for r in server.requests if r.url.host == "musicbrainz.org"]
    assert len(musicbrainz) == 1
    assert musicbrainz[0].url.params["query"] == (
        "(recording:fade OR artist:fade) AND (recording:into OR artist:into) AND "
        "(recording:you OR artist:you) AND (recording:mazz* OR artist:mazz*)")


def test_suggest_keeps_a_short_last_word_whole():
    server = FakeServer()
    client(server).suggest("fade into yo")
    query = next(r for r in server.requests if r.url.host == "musicbrainz.org").url.params["query"]
    assert query.endswith("(recording:yo OR artist:yo)")  # "yo*" would match far too much


def test_an_answer_cut_short_is_retried_then_busy():
    answers = []

    def garbled(request):
        answers.append(request)
        return httpx.Response(200, content=b'[{"recording_mbid": "a", "rec')

    with pytest.raises(LookupUnavailable):
        client(garbled).top_songs("radiohead", 2)
    assert len(answers) == 5  # every retry


def test_a_song_has_the_year_it_first_came_out_not_its_most_played_reissue():
    reissue = rec("orig", "Fade Into You", "Mazzy Star", "mazzy", year="2021")
    first = rec("remaster", "Fade Into You", "Mazzy Star", "mazzy", year="1993")
    undated = rec("other", "Fade Into You", "Mazzy Star", "mazzy") | {"first-release-date": ""}
    for order in ([reissue, first, undated], [undated, first, reissue]):
        (song,) = client(FakeServer())._rank(order, {"fade", "into", "you"}, limit=5)
        assert (song.mbid, song.year) == ("orig", 1993)


def test_details_are_the_cover_and_the_most_agreed_on_genres():
    def genre(tag, count, real=True):
        return {"tag": tag, "count": count} | ({"genre_mbid": "g"} if real else {})

    def server(request):
        assert httpx.Response(200, content=request.content).json() == {
            "recording_mbids": ["tagged", "bare"], "inc": "tag release"}
        return httpx.Response(200, json={
            "tagged": {"release": {"caa_id": 7, "caa_release_mbid": "album", "year": 1987},
                       "tag": {"recording": [genre("country", 2), genre("seen live", 9, real=False)],
                               "release_group": [genre("folk", 3), genre("country", 1)], "artist": [genre("pop", 50)]}},
            "bare": {"release": {"caa_id": None}, "tag": {"artist": [genre("pop", 1), genre("soul", 4)]}}})

    mb = MetaBrainz(client=httpx.Client(transport=httpx.MockTransport(server)))
    found = mb.details(("tagged", "bare"))
    assert found["tagged"].cover == ("album", 7)
    assert found["tagged"].genres == ["country", "folk"]
    assert (found["bare"].cover, found["bare"].genres) == (None, ["soul", "pop"])  # nobody tagged the song: its artist's
    assert mb.details(()) == {}


def test_threads_asking_the_same_thing_share_one_request():
    class Slow(FakeServer):
        def __call__(self, request):
            time.sleep(0.1)
            return super().__call__(request)

    server = Slow()
    mb = client(server)
    with ThreadPoolExecutor(5) as pool:
        got = list(pool.map(lambda _: mb.similar_artists("mazzy"), range(5)))
    assert len(server.requests) == 1 and all(g == got[0] for g in got)


def test_a_busy_server_is_given_the_time_it_asks_for(monkeypatch):
    waits = []
    monkeypatch.setattr("more_like_this.metabrainz.time.sleep", waits.append)
    answers = iter([httpx.Response(503, headers={"Retry-After": "1"}), httpx.Response(503, headers={"Retry-After": "99"}),
                    httpx.Response(503), httpx.Response(200, json=[])])
    http = httpx.Client(transport=httpx.MockTransport(lambda request: next(answers)))
    assert MetaBrainz(client=http, min_interval=0).similar_artists("mazzy") == []
    assert waits == [1, 10, 6.0]


def test_a_dropped_connection_is_tried_again_at_once(monkeypatch):
    waits = []
    monkeypatch.setattr("more_like_this.metabrainz.time.sleep", waits.append)
    calls = []

    def server(request):
        calls.append(request)
        if len(calls) == 1:
            raise httpx.RemoteProtocolError("Server disconnected")
        return httpx.Response(200, json=[])

    assert MetaBrainz(client=httpx.Client(transport=httpx.MockTransport(server))).similar_artists("mazzy") == []
    assert waits == [0.2]


def test_a_web_page_instead_of_data_is_tried_once_more_then_left_alone(monkeypatch):
    monkeypatch.setattr("more_like_this.metabrainz.PAGE_REST", 0.2)
    asked = []

    def server(request):
        asked.append(request)
        time.sleep(0.05)
        if "top-recordings" in request.url.path:
            return httpx.Response(200, content=b"<!DOCTYPE html><html></html>")
        return httpx.Response(200, json=[])

    mb = client(server)

    def top(artist):
        with pytest.raises(LookupUnavailable):
            mb.top_songs(artist, 2)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(top, "abc"))
    assert len(asked) == 6  # three at once, and each once more after the rest
    top("d")
    assert len(asked) == 6  # not even asked
    assert mb.similar_artists("mazzy") == []  # other kinds of request still are


def test_listenbrainz_gets_a_rest_before_its_requests_run_out(monkeypatch):
    waits = []
    monkeypatch.setattr("more_like_this.metabrainz.time.sleep", waits.append)
    left = iter(["20", "3", "29"])

    def server(request):
        return httpx.Response(200, json=[], headers={"X-RateLimit-Remaining": next(left), "X-RateLimit-Reset-In": "7"})

    mb = client(server)
    for artist in "abc":
        mb.top_songs(artist, 2)
    assert len(waits) == 1 and 6 < waits[0] <= 7
