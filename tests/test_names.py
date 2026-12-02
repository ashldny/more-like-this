"""Songs like one picked by name: merging the three sources, streaming, and the API around it."""

import json

import httpx
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from more_like_this.api import create_app
from more_like_this.index import SongIndex
from more_like_this.links import LinkedSong, LinkError
from more_like_this.metabrainz import LookupUnavailable, Song
from more_like_this.names import NameSearch, Popular, fuse, same_song
from more_like_this.service import SearchService

IDS = np.arange(100, 120)
MBID = "11111111-2222-3333-4444-555555555555"


def test_fuse_alternates_between_lists_that_share_nothing():
    a = [(k, k) for k in "abc"]
    b = [(k, k) for k in "xyz"]
    assert fuse([a, b], k=5) == ["a", "x", "b", "y", "c"]


def test_fuse_lifts_an_item_both_lists_rank():
    a = [(k, k) for k in "abc"]
    b = [(k, k) for k in "xyc"]
    assert fuse([a, b], k=6)[0] == "c"  # 3rd in both beats 1st in one


def test_versions_of_a_song_share_a_key():
    a = Song("", "Jolene - 2007 Remaster", "Dolly Parton")
    b = Song("", "Jolene (Live)", "DOLLY PARTON")
    assert same_song(a) == same_song(b) == "dolly parton|jolene"


class TagEmbedder:
    """A stand-in for AST: dimension i of a song's embedding is how much it has tag i."""

    model_name = "fake"
    sample_rate = 8000
    tag_names = ["Music", "Rock music", "Pop music", "Jazz", "Sad music"]

    def tag_probs(self, embeddings):
        return 1 / (1 + np.exp(-3 * np.asarray(embeddings)[:, : len(self.tag_names)]))


class FakeLookup:
    """Answers like MusicBrainz and ListenBrainz."""

    def __init__(self, genres=(("grunge", 5),), busy=False):
        self.genres = list(genres)
        self.busy = busy

    def search(self, text, limit=8):
        if self.busy:
            raise LookupUnavailable("The music database is busy right now. Try again in a moment.")
        return [Song(MBID, "Fade Into You", "Mazzy Star", "mazzy", 1993)][:limit]

    def song(self, mbid):
        if mbid != MBID:
            request = httpx.Request("GET", "https://musicbrainz.org")
            raise httpx.HTTPStatusError("404", request=request, response=httpx.Response(404, request=request))
        return Song(MBID, "Fade Into You", "Mazzy Star", "mazzy", 1993, genres=self.genres)

    def find(self, artist, title):
        return self.song(MBID) if title.lower() == "fade into you" else None

    def similar_artists(self, artist_mbid, n=10):
        if self.busy:
            raise LookupUnavailable("busy")
        return [("radiohead", "Radiohead"), ("slowdive", "Slowdive")][:n]

    def top_songs(self, artist_mbid, n=3):
        name = {"radiohead": "Radiohead", "slowdive": "Slowdive"}[artist_mbid]
        return [Song(f"{artist_mbid}-{i}", f"{name} hit {i}", name, artist_mbid, listeners=100 - i) for i in range(n)]


class FakeLastFm:
    """Answers like Last.fm's similar tracks."""

    def __init__(self, enabled=True, fails=False):
        self.enabled = enabled
        self.fails = fails
        self.asked = []

    def similar(self, artist, title, n=30):
        self.asked.append((artist, title))
        if self.fails:
            raise LookupUnavailable("Last.fm is busy.")
        return [Song("", "When the Sun Hits", "Slowdive"),
                Song("", "Slowdive hit 0", "Slowdive"),  # ListenBrainz finds this one too
                Song("", "Fade Into You - Remastered", "Mazzy Star"),  # the song itself: left out
                Song("", "Cherry-coloured Funk", "Cocteau Twins"),
                Song("", "Alison", "Slowdive")]  # a third Slowdive song: one too many


@pytest.fixture
def service():
    rng = np.random.default_rng(0)
    E = rng.normal(size=(len(IDS), 8)).astype(np.float32)
    E[3, 1] = 4.0  # song 103 is the most "rock" song of all
    tracks = pd.DataFrame({"title": [f"Song {i}" for i in IDS], "artist": [f"Artist {i % 5}" for i in IDS],
                           "genre": "Rock", "license": "CC BY"}, index=pd.Index(IDS, name="track_id"))
    return SearchService(SongIndex(IDS, E), tracks, TagEmbedder(), embeddings=E)


def names(service, lookup=None, lastfm=None):
    return NameSearch(lookup or FakeLookup(), service, lastfm or FakeLastFm(enabled=False))


def kinds(results):
    return ["popular" if isinstance(r, Popular) else "catalog" for r in results]


def test_popular_songs_go_round_the_similar_artists_before_repeating_one(service):
    popular = names(service).popular(FakeLookup().song(MBID), k=10)
    assert [s.title for s in popular] == ["Radiohead hit 0", "Slowdive hit 0", "Radiohead hit 1", "Slowdive hit 1"]


def test_catalog_songs_have_the_named_songs_genres(service):
    matches = names(service).catalog(FakeLookup().song(MBID), k=5)
    # "grunge" -> AST's "Grunge" (not in this fake model, so skipped) and "Rock music".
    assert matches[0].track_id == 103 and matches[0].reasons == ["rock music"]
    assert all(m.basis == "genre" and 0 <= m.similarity <= 1 for m in matches)


def test_genres_the_model_cant_hear_give_no_catalog_songs(service):
    lookup = FakeLookup(genres=[("cowboy poetry", 3)])
    assert names(service, lookup).catalog(lookup.song(MBID), 5) == []


def test_without_lastfm_popular_and_catalog_songs_alternate(service):
    result = names(service).like(mbid=MBID, k=6)
    assert kinds(result.results) == ["popular", "catalog"] * 3
    assert all(r.found_by == ["listenbrainz"] for r in result.results if isinstance(r, Popular))


def test_a_song_both_sources_found_rises_and_credits_both(service):
    result = names(service, lastfm=FakeLastFm()).like("Mazzy Star", "Fade Into You", k=10)
    first = result.results[0]
    assert first.song.title == "Slowdive hit 0" and first.found_by == ["lastfm", "listenbrainz"]
    assert first.song.listeners == 100  # ListenBrainz's copy, which knows how many listen


def test_the_song_itself_is_left_out_and_no_artist_takes_over(service):
    result = names(service, lastfm=FakeLastFm()).like("Mazzy Star", "Fade Into You", k=20)
    popular = [r.song for r in result.results if isinstance(r, Popular)]
    assert "Mazzy Star" not in {s.artist for s in popular}
    assert sum(s.artist == "Slowdive" for s in popular) == 2


def test_a_song_musicbrainz_doesnt_know_still_gets_lastfm_songs(service):
    lastfm = FakeLastFm()
    result = names(service, lastfm=lastfm).like("Somebody New", "Unreleased Demo", k=10)
    assert result.song.mbid == "" and result.song.genres == []
    assert set(kinds(result.results)) == {"popular"}
    assert all(r.found_by == ["lastfm"] for r in result.results)
    assert lastfm.asked == [("Somebody New", "Unreleased Demo")]


def test_picking_by_id_asks_lastfm_once_musicbrainz_names_the_song(service):
    lastfm = FakeLastFm()
    names(service, lastfm=lastfm).like(mbid=MBID, k=5)
    assert lastfm.asked == [("Mazzy Star", "Fade Into You")]


def test_stream_sends_an_update_per_source_until_none_is_left(service):
    updates = list(names(service, lastfm=FakeLastFm()).stream("Mazzy Star", "Fade Into You", k=10))
    assert len(updates) >= 3
    assert updates[0].waiting_for and not updates[-1].waiting_for
    assert all(set(u.waiting_for) <= {"lastfm", "listenbrainz", "archive"} for u in updates)
    assert updates[-1].song.genres == [("grunge", 5)]
    counts = [len(u.results) for u in updates]
    assert counts == sorted(counts)  # results only ever get added


def test_one_artist_failing_doesnt_lose_the_others(service):
    lookup = FakeLookup()
    real_top_songs = lookup.top_songs

    def flaky(artist_mbid, n=3):
        if artist_mbid == "radiohead":
            raise LookupUnavailable("busy")
        return real_top_songs(artist_mbid, n)

    lookup.top_songs = flaky
    popular = names(service, lookup).popular(lookup.song(MBID), k=10)
    assert [s.artist for s in popular] == ["Slowdive", "Slowdive"]


def test_sources_failing_still_give_catalog_songs(service):
    lookup = FakeLookup()
    lookup.similar_artists = lambda *a: (_ for _ in ()).throw(LookupUnavailable("busy"))
    result = names(service, lookup, FakeLastFm(fails=True)).like("Mazzy Star", "Fade Into You", k=4)
    assert kinds(result.results) == ["catalog"] * 4 and result.done


class FakeLinks:
    def read(self, url):
        if "spotify" in url:
            return LinkedSong("Jolene", None, "spotify")
        raise LinkError("Paste a song link from Spotify, YouTube or Apple Music, or type the song's name.")


@pytest.fixture
def client(service):
    with TestClient(create_app(service, lookup=FakeLookup(), lastfm=FakeLastFm(), links=FakeLinks())) as c:
        yield c


def test_song_search_endpoint(client):
    assert client.get("/songs/search", params={"q": "fade into you"}).json() == [
        {"mbid": MBID, "title": "Fade Into You", "artist": "Mazzy Star", "year": 1993, "genres": []}]
    assert client.get("/songs/search", params={"q": "x"}).status_code == 422  # too short


def test_songs_like_endpoint(client):
    body = client.get("/songs/like", params={"artist": "Mazzy Star", "title": "Fade Into You", "k": 6}).json()
    assert body["song"] == {"mbid": MBID, "title": "Fade Into You", "artist": "Mazzy Star", "year": 1993,
                            "genres": ["grunge"]}
    assert body["results"][0] == {"kind": "popular", "mbid": "slowdive-0", "title": "Slowdive hit 0",
                                  "artist": "Slowdive", "listeners": 100, "found_by": ["lastfm", "listenbrainz"]}
    catalog = [r for r in body["results"] if r["kind"] == "catalog"]
    assert catalog and catalog[0]["basis"] == "genre" and catalog[0]["audio_url"].startswith("/tracks/")
    assert body["waiting_for"] == []


def test_songs_like_by_id(client):
    assert client.get("/songs/like", params={"mbid": MBID}).json()["song"]["title"] == "Fade Into You"


def test_songs_like_needs_a_song_and_rejects_bad_and_unknown_ids(client):
    assert client.get("/songs/like", params={"artist": "Mazzy Star"}).status_code == 422
    assert client.get("/songs/like", params={"mbid": "not-an-id"}).status_code == 422
    assert client.get("/songs/like", params={"mbid": "99999999-2222-3333-4444-555555555555"}).status_code == 404
    assert client.get("/songs/like/stream", params={"mbid": "99999999-2222-3333-4444-555555555555"}).status_code == 404


def test_stream_endpoint_sends_updates_then_done(client):
    with client.stream("GET", "/songs/like/stream", params={"artist": "Mazzy Star", "title": "Fade Into You"}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        text = "".join(r.iter_text())
    events = [dict(line.split(": ", 1) for line in block.splitlines()) for block in text.strip().split("\n\n")]
    assert [e["event"] for e in events][-1] == "done"
    updates = [json.loads(e["data"]) for e in events if e["event"] == "update"]
    assert len(updates) >= 3 and updates[-1]["waiting_for"] == [] and updates[0]["waiting_for"]


def test_link_endpoint(client):
    assert client.get("/links", params={"url": "https://open.spotify.com/track/abc"}).json() == {
        "title": "Jolene", "artist": None, "source": "spotify"}
    r = client.get("/links", params={"url": "https://example.com/song"})
    assert r.status_code == 422 and "Spotify, YouTube or Apple Music" in r.json()["detail"]


def test_busy_database_is_a_503_with_a_message(service):
    with TestClient(create_app(service, lookup=FakeLookup(busy=True), lastfm=FakeLastFm(enabled=False))) as c:
        r = c.get("/songs/search", params={"q": "jolene"})
    assert r.status_code == 503 and "busy" in r.json()["detail"]
