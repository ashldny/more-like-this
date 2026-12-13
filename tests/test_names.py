"""Songs like one picked by name: merging the sources, streaming, and the API around it."""

import json

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient
from test_acousticbrainz import LOW, high_level

from more_like_this import names as names_module
from more_like_this.acousticbrainz import FEATURES, Scale, parse
from more_like_this.api import create_app
from more_like_this.links import LinkedSong, LinkError
from more_like_this.metabrainz import Details, LookupUnavailable, Song
from more_like_this.names import (
    NameSearch,
    Popular,
    artist_family,
    fuse,
    lift,
    own_style,
    popularity_of,
    same_song,
)
from more_like_this.ratings import RatingStore

MBID = "11111111-2222-3333-4444-555555555555"


def test_fuse_alternates_between_lists_that_share_nothing():
    a = [(k, k) for k in "abc"]
    b = [(k, k) for k in "xyz"]
    assert fuse([a, b], k=5) == ["a", "x", "b", "y", "c"]


def test_fuse_lifts_an_item_both_lists_rank():
    a = [(k, k) for k in "abc"]
    b = [(k, k) for k in "xyc"]
    assert fuse([a, b], k=6)[0] == "c"  # 3rd in both beats 1st in one


def test_fuse_offset_starts_a_list_lower():
    a = [(k, k) for k in "abc"]
    b = [(k, k) for k in "xyz"]
    assert fuse([a, b], k=6, offsets=[0, 1]) == ["a", "b", "x", "c", "y", "z"]  # x counts as 2nd, after b on the tie
    assert fuse([a, b], k=6, offsets=[0, 1000]) == ["a", "b", "c", "x", "y", "z"]  # b only fills


def test_versions_of_a_song_share_a_key():
    a = Song("", "Jolene - 2007 Remaster", "Dolly Parton")
    b = Song("", "Jolene (Live)", "DOLLY PARTON")
    assert same_song(a) == same_song(b) == "dolly parton|jolene"


class FakeLookup:
    """Answers like MusicBrainz and ListenBrainz."""

    def __init__(self, genres=(("grunge", 5),), busy=False, similar=None, played=None, artist_popularity=None,
                 song_artists=None, tags=None):
        self.song_genres = list(genres)
        self.asked_genres = 0
        self.busy = busy
        self.similar = similar or {}  # recording mbid -> songs played in the same sessions
        self.played = played  # the most played version's mbid of every song, or None: not among them
        self.asked_similar = []
        self.artist_popularity = artist_popularity or {}  # artist mbid -> listeners (missing: 1, so lift changes nothing)
        self.song_artists = song_artists or {}  # recording mbid -> artist mbid, for songs that come without one
        self.tags = tags or ([], [])  # the song's own genre votes, its artist's: none, so no style of its own

    def search(self, text, limit=8):
        if self.busy:
            raise LookupUnavailable("The music database is busy right now. Try again in a moment.")
        return [Song(MBID, "Fade Into You", "Mazzy Star", "mazzy", 1993)][:limit]

    def suggest(self, text, limit=6):
        return self.search(text, limit)

    def song(self, mbid):
        if mbid != MBID:
            request = httpx.Request("GET", "https://musicbrainz.org")
            raise httpx.HTTPStatusError("404", request=request, response=httpx.Response(404, request=request))
        return Song(MBID, "Fade Into You", "Mazzy Star", "mazzy", 1993, genres=self.song_genres)

    def find(self, artist, title):
        return self.song(MBID) if title.lower() == "fade into you" else None

    def identify(self, artist, title):
        found = self.find(artist, title)
        return found and Song(found.mbid, found.title, found.artist, found.artist_mbid, found.year)

    def genres(self, mbid, artist_mbid):
        self.asked_genres += 1
        if self.busy:
            raise LookupUnavailable("busy")
        return self.song_genres

    def similar_artists(self, artist_mbid, n=10):
        if self.busy:
            raise LookupUnavailable("busy")
        return [("radiohead", "Radiohead", 30.0), ("slowdive", "Slowdive", 10.0)][:n]

    def recording_artists(self, mbids):
        return {m: self.song_artists[m] for m in mbids if m in self.song_artists}

    def artist_listeners(self, mbids):
        return {m: self.artist_popularity.get(m, 1) for m in mbids}

    def played_version(self, artist_mbid, title):
        return self.played

    def similar_songs(self, mbid, n=30):
        self.asked_similar.append(mbid)
        if self.busy:
            raise LookupUnavailable("busy")
        return list(self.similar.get(mbid, []))[:n]

    def song_tags(self, mbids):
        if self.busy:
            raise LookupUnavailable("busy")
        return self.tags

    def details(self, mbids):
        if self.busy:
            raise LookupUnavailable("busy")
        return {m: Details((MBID, 7), ["dream pop"]) for m in mbids if m == MBID}

    def style_artists(self, genre, n=30):
        assert genre == "disco"
        return [("mazzy", "Mazzy Star", 99), ("bee-gees", "Bee Gees", 70), ("chic", "Chic", 50)][:n]  # most played first

    def top_songs(self, artist_mbid, n=3):
        name = {"radiohead": "Radiohead", "slowdive": "Slowdive", "chic": "Chic", "bee-gees": "Bee Gees"}[artist_mbid]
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


def names(lookup=None, lastfm=None):
    return NameSearch(lookup or FakeLookup(), lastfm or FakeLastFm(enabled=False))


def test_popular_songs_go_round_the_similar_artists_before_repeating_one():
    popular = names().popular(FakeLookup().song(MBID), k=10)
    assert [s.title for s in popular] == ["Radiohead hit 0", "Slowdive hit 0", "Radiohead hit 1", "Slowdive hit 1"]


def test_without_lastfm_every_result_comes_from_listenbrainz():
    result = names().like(mbid=MBID, k=6)
    assert result.results and all(isinstance(r, Popular) for r in result.results)
    assert all(r.found_by == ["listenbrainz"] for r in result.results)


def test_a_song_both_sources_found_rises_and_credits_both():
    result = names(lastfm=FakeLastFm()).like("Mazzy Star", "Fade Into You", k=10)
    first = result.results[0]
    assert first.song.title == "Slowdive hit 0" and first.found_by == ["lastfm", "listenbrainz"]
    assert first.song.listeners == 100  # ListenBrainz's copy, which knows how many listen


def test_the_song_itself_is_left_out_and_no_artist_takes_over():
    result = names(lastfm=FakeLastFm()).like("Mazzy Star", "Fade Into You", k=20)
    popular = [r.song for r in result.results]
    assert "Mazzy Star" not in {s.artist for s in popular}
    assert sum(s.artist == "Slowdive" for s in popular) == 2


def test_an_artists_groups_and_duets_share_the_per_artist_cap():
    query = Song(MBID, "So What", "Miles Davis", "miles")
    found = [Song(f"m{i}", f"Tune {i}", artist, score=10.0 - i) for i, artist in enumerate(
        ["Miles Davis Quintet", "Miles Davis", "Miles Davis & Gil Evans", "John Coltrane", "John Coltrane Quartet",
         "John Coltrane & Johnny Hartman", "Bill Evans Trio"])]
    shown = [p.song.artist for p in names().merge(query, {"songs": found}, k=10)]
    assert shown == ["Miles Davis Quintet", "John Coltrane", "John Coltrane Quartet", "Bill Evans Trio"]


def test_artist_family():
    assert artist_family("Miles Davis Quintet") == artist_family("Miles Davis") == "miles davis"
    assert artist_family("Rhythms del Mundo feat. Omara Portuondo") == "rhythms del mundo"
    assert artist_family("Bob Marley & The Wailers") == "bob marley"
    assert artist_family("Brandy") == "brandy" and artist_family("The Band") == "the band"


def test_a_song_musicbrainz_doesnt_know_still_gets_lastfm_songs():
    lastfm = FakeLastFm()
    result = names(lastfm=lastfm).like("Somebody New", "Unreleased Demo", k=10)
    assert result.song.mbid == "" and result.song.genres == []
    assert all(r.found_by == ["lastfm"] for r in result.results)
    assert lastfm.asked == [("Somebody New", "Unreleased Demo")]


def test_by_name_the_genres_are_fetched_alongside_the_sources_and_come_with_the_last_update():
    lookup = FakeLookup()
    updates = list(names(lookup).stream("Mazzy Star", "Fade Into You", k=10))
    assert lookup.asked_genres == 1
    assert [u.waiting_for for u in updates].count([]) == 1 and not updates[-1].waiting_for
    assert updates[-1].song.genres == [("grunge", 5)] and updates[-1].results


def test_genres_failing_still_gives_the_results():
    lookup = FakeLookup()

    def busy(mbid, artist_mbid):
        raise LookupUnavailable("busy")

    lookup.genres = busy
    result = names(lookup).like("Mazzy Star", "Fade Into You", k=10)
    assert result.song.genres == [] and result.results and result.done


def test_picking_by_id_asks_lastfm_once_musicbrainz_names_the_song():
    lastfm = FakeLastFm()
    names(lastfm=lastfm).like(mbid=MBID, k=5)
    assert lastfm.asked == [("Mazzy Star", "Fade Into You")]


def test_stream_sends_an_update_per_source_until_none_is_left():
    updates = list(names(lastfm=FakeLastFm()).stream("Mazzy Star", "Fade Into You", k=10))
    assert len(updates) >= 3
    assert updates[0].waiting_for and not updates[-1].waiting_for
    assert all(set(u.waiting_for) <= {"songs", "style", "lastfm", "listenbrainz"} for u in updates)
    assert updates[-1].song.genres == [("grunge", 5)]
    counts = [len(u.results) for u in updates]
    assert counts == sorted(counts)  # results only ever get added


SESSION_SONGS = [Song("p1", "Slowdive hit 0", "Slowdive", "slowdive"),  # ListenBrainz's artist list finds it too
                 Song("p2", "Lovesong", "The Cure", "cure"),
                 Song("p3", "Fade Into You - Live", "Mazzy Star", "mazzy")]  # the song itself: left out


def test_similar_songs_come_from_the_most_played_version():
    lookup = FakeLookup(similar={"played": SESSION_SONGS, MBID: [Song("q", "Other", "Someone")]}, played="played")
    assert [s.title for s in names(lookup).songs(lookup.song(MBID), k=10)] == [
        "Slowdive hit 0", "Lovesong", "Fade Into You - Live"]
    assert lookup.asked_similar == ["played"]


def test_similar_songs_fall_back_to_the_version_musicbrainz_found():
    lookup = FakeLookup(similar={MBID: SESSION_SONGS}, played="played")  # no data on "played"
    assert len(names(lookup).songs(lookup.song(MBID), k=10)) == 3
    assert lookup.asked_similar == ["played", MBID]
    assert names(FakeLookup()).songs(Song("", "Unreleased Demo", "Somebody New"), k=10) == []


def test_a_song_found_by_session_songs_and_similar_artists_credits_both():
    lookup = FakeLookup(similar={MBID: SESSION_SONGS})
    result = names(lookup).like("Mazzy Star", "Fade Into You", k=10)
    first = result.results[0]
    assert first.song.title == "Slowdive hit 0" and first.found_by == ["songs", "listenbrainz"]
    popular = result.results
    assert "Mazzy Star" not in {r.song.artist for r in popular}
    assert any(r.found_by == ["songs"] and r.song.title == "Lovesong" for r in popular)


def test_lift_divides_by_popularity_to_a_power():
    assert lift(100, 10_000, 0) == 100  # no correction
    assert lift(100, 10_000, 0.5) == 1
    assert lift(100, 10_000, 1) == 0.01
    assert lift(5, 0, 0.5) == 5  # unknown popularity counts as 1


HIT = Song("hit", "Everybody's Song", "Megastar", "mega", score=100.0)
NICHE = Song("niche", "Deep Cut", "Small Band", "small", score=40.0)


def test_lift_puts_a_specific_song_above_a_hit_everyone_plays(monkeypatch):
    lookup = FakeLookup(similar={MBID: [HIT, NICHE]}, artist_popularity={"mega": 1_000_000, "small": 10_000})
    found = names(lookup).songs(lookup.song(MBID), k=10)
    assert [s.title for s in found] == ["Deep Cut", "Everybody's Song"]  # 40/100 beats 100/1000
    monkeypatch.setattr(names_module, "SONG_LIFT", 0)
    assert [s.title for s in names(lookup).songs(lookup.song(MBID), k=10)] == ["Everybody's Song", "Deep Cut"]
    assert HIT.score == 100.0  # the looked-up songs (cached) keep their raw counts


def test_lift_uses_the_artists_popularity_not_one_recordings():
    """A rarely played copy of a hit must not pass for a niche song: popularity is the artist's."""
    rare_copy = Song("rare-copy", "Everybody's Song - Remaster", "Megastar", None, score=100.0)
    lookup = FakeLookup(similar={MBID: [rare_copy, NICHE]}, artist_popularity={"mega": 1_000_000, "small": 10_000}, song_artists={"rare-copy": "mega"})
    found = names(lookup).songs(lookup.song(MBID), k=10)
    assert [s.title for s in found] == ["Deep Cut", "Everybody's Song - Remaster"]
    assert found[1].artist_mbid == "mega"  # filled in from the recording's metadata


def test_unknown_popularity_counts_as_typical():
    assert popularity_of(["a", "b", "c", "x"], {"a": 10, "b": 1000, "c": 100}) == [10, 1000, 100, 100]
    assert popularity_of(["x"], {}) == [1]


def test_lift_re_ranks_similar_artists_too():
    lookup = FakeLookup(artist_popularity={"radiohead": 1_000_000, "slowdive": 10_000})
    popular = names(lookup).popular(lookup.song(MBID), k=10)
    assert [s.artist for s in popular][:2] == ["Slowdive", "Radiohead"]  # 10/100 beats 30/1000


def test_one_artist_failing_doesnt_lose_the_others():
    lookup = FakeLookup()
    real_top_songs = lookup.top_songs

    def flaky(artist_mbid, n=3):
        if artist_mbid == "radiohead":
            raise LookupUnavailable("busy")
        return real_top_songs(artist_mbid, n)

    lookup.top_songs = flaky
    popular = names(lookup).popular(lookup.song(MBID), k=10)
    assert [s.artist for s in popular] == ["Slowdive", "Slowdive"]


def test_one_source_failing_leaves_the_others():
    lookup = FakeLookup(similar={MBID: SESSION_SONGS})
    lookup.similar_artists = lambda *a: (_ for _ in ()).throw(LookupUnavailable("busy"))
    result = names(lookup, FakeLastFm(fails=True)).like("Mazzy Star", "Fade Into You", k=4)
    assert [r.song.title for r in result.results] == ["Slowdive hit 0", "Lovesong"] and result.done


def test_every_source_failing_says_so_instead_of_finding_nothing():
    lookup = FakeLookup()
    lookup.similar_artists = lambda *a: (_ for _ in ()).throw(LookupUnavailable("busy"))
    with pytest.raises(LookupUnavailable):
        names(lookup, FakeLastFm(fails=True)).like("Mazzy Star", "Fade Into You", k=4)


class FakeLinks:
    def read(self, url):
        if "spotify" in url:
            return LinkedSong("Jolene", None, "spotify")
        raise LinkError("Paste a song link from Spotify, YouTube or Apple Music, or type the song's name.")


@pytest.fixture
def client():
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), links=FakeLinks())) as c:
        yield c


def test_song_search_endpoint(client):
    assert client.get("/songs/search", params={"q": "fade into you"}).json() == [
        {"mbid": MBID, "title": "Fade Into You", "artist": "Mazzy Star", "year": 1993, "genres": [], "style": None}]
    assert client.get("/songs/search", params={"q": "x"}).status_code == 422  # too short


def test_song_suggest_endpoint(client):
    assert client.get("/songs/suggest", params={"q": "fade into y"}).json() == [
        {"mbid": MBID, "title": "Fade Into You", "artist": "Mazzy Star", "year": 1993, "genres": [], "style": None}]
    assert client.get("/songs/suggest", params={"q": "x"}).status_code == 422


def test_musicbrainz_being_busy_is_not_reported_as_an_unplayed_song():
    class Busy(FakeLookup):
        def identify(self, artist, title):
            raise LookupUnavailable("busy")

    song = {"artist": "Mazzy Star", "title": "Fade Into You"}
    with TestClient(create_app(lookup=Busy(), lastfm=FakeLastFm(enabled=False))) as c:
        assert c.get("/songs/like", params=song).status_code == 503
        assert "event: failed" in c.get("/songs/like/stream", params=song).text
    with TestClient(create_app(lookup=Busy(), lastfm=FakeLastFm())) as c:  # Last.fm can still answer
        assert c.get("/songs/like", params=song).json()["results"]


def test_song_details_endpoint(client):
    unknown = MBID[:-1] + ("0" if MBID[-1] != "0" else "1")
    assert client.get("/songs/details", params={"mbid": [MBID.upper(), unknown]}).json() == {
        MBID: {"artwork": f"/covers/{MBID}/7.jpg", "genres": ["dream pop"]}}
    assert client.get("/songs/details", params={"mbid": "not-an-id"}).status_code == 422
    assert client.get("/songs/details").status_code == 422
    with TestClient(create_app(lookup=FakeLookup(busy=True), lastfm=FakeLastFm(enabled=False))) as busy:
        assert busy.get("/songs/details", params={"mbid": MBID}).status_code == 503


def test_songs_like_endpoint(client):
    body = client.get("/songs/like", params={"artist": "Mazzy Star", "title": "Fade Into You", "k": 6}).json()
    assert body["song"] == {"mbid": MBID, "title": "Fade Into You", "artist": "Mazzy Star", "year": 1993,
                            "genres": ["grunge"], "style": None}
    assert body["results"][0] == {"mbid": "slowdive-0", "title": "Slowdive hit 0",
                                  "artist": "Slowdive", "listeners": 100, "found_by": ["lastfm", "listenbrainz"]}
    assert body["waiting_for"] == []
    assert body["more"] == []  # the fake lists have only 5 songs: none left for "Show more"
    # with a smaller k, the suggestions after the first k, in the same order, with none repeated
    body = client.get("/songs/like", params={"artist": "Mazzy Star", "title": "Fade Into You", "k": 3}).json()
    titles = [r["title"] for r in body["results"] + body["more"]]
    assert len(body["results"]) == 3 and len(body["more"]) == 2 and len(set(titles)) == 5


def test_songs_like_by_id(client):
    assert client.get("/songs/like", params={"mbid": MBID}).json()["song"]["title"] == "Fade Into You"


def test_songs_like_needs_a_song_and_rejects_bad_and_unknown_ids(client):
    assert client.get("/songs/like", params={"artist": "Mazzy Star"}).status_code == 422
    assert client.get("/songs/like", params={"mbid": "not-an-id"}).status_code == 422
    assert client.get("/songs/like", params={"mbid": "99999999-2222-3333-4444-555555555555"}).status_code == 404
    assert client.get("/songs/like/stream", params={"mbid": "99999999-2222-3333-4444-555555555555"}).status_code == 404


def test_stream_endpoint_sends_updates_then_done(client):
    with client.stream("GET", "/songs/like/stream",
                       params={"artist": "Mazzy Star", "title": "Fade Into You", "k": 3}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        text = "".join(r.iter_text())
    events = [dict(line.split(": ", 1) for line in block.splitlines()) for block in text.strip().split("\n\n")]
    assert [e["event"] for e in events][-1] == "done"
    updates = [json.loads(e["data"]) for e in events if e["event"] == "update"]
    assert len(updates) >= 3 and updates[-1]["waiting_for"] == [] and updates[0]["waiting_for"]
    assert updates[-1]["more"] and not updates[0]["more"]  # "Show more" comes once every list is in


def test_link_endpoint(client):
    assert client.get("/links", params={"url": "https://open.spotify.com/track/abc"}).json() == {
        "title": "Jolene", "artist": None, "source": "spotify"}
    r = client.get("/links", params={"url": "https://example.com/song"})
    assert r.status_code == 422 and "Spotify, YouTube or Apple Music" in r.json()["detail"]


def test_busy_database_is_a_503_with_a_message():
    with TestClient(create_app(lookup=FakeLookup(busy=True), lastfm=FakeLastFm(enabled=False))) as c:
        r = c.get("/songs/search", params={"q": "jolene"})
    assert r.status_code == 503 and "busy" in r.json()["detail"]


DISCO_TAGS = ([("disco", 10), ("funk", 5), ("electronic", 4)], [("electronic", 40), ("house", 20)])


def test_own_style_is_a_genre_outside_the_artists_usual_ones():
    assert own_style(*DISCO_TAGS) == "disco"  # "Get Lucky": disco, by an electronic/house act
    assert own_style([("house", 9), ("electronic", 5)], [("electronic", 40), ("house", 20)]) is None  # usual
    assert own_style([("indie pop", 9)], [("indie rock", 40)]) is None  # same family: Independent music
    assert own_style([("pop", 9), ("rock", 1)], [("rock", 40)]) is None  # "pop" is too broad to pick songs by
    assert own_style([("singer-songwriter", 9), ("indie folk", 5)], [("pop", 40)]) == "indie folk"
    assert own_style([("disco", 2)], [("rock", 40)]) is None  # too few votes to tell
    assert own_style([("disco", 9)], [("son cubano", 40)]) is None  # artist's style unknown to genres.py


def test_a_genre_that_covers_everything_is_not_a_style():
    # "Heavy" by The Marías: one "rock" vote brought Queen and The Beatles to a dream pop song.
    heavy = [("indie pop", 2), ("rock", 1), ("pop", 1), ("alternative rock", 1), ("bedroom pop", 1)]
    assert own_style(heavy, [("dream pop", 3), ("indie pop", 3), ("lo-fi", 2)]) is None
    # "Chan Chan": "latin" brought Pitbull to Cuban son.
    assert own_style([("latin", 11), ("son cubano", 7)], [("jazz", 8)]) is None
    assert own_style([("rock", 9), ("punk", 5)], [("pop", 40)]) == "punk"  # a narrower one still counts
    assert own_style([("hard rock", 9)], [("pop", 40)]) == "hard rock"


def test_style_suggests_well_known_songs_in_the_songs_own_style():
    search = names(FakeLookup(tags=DISCO_TAGS), FakeLastFm(enabled=False))
    update = search.like("Mazzy Star", "Fade Into You", k=10)
    assert update.style == "disco"
    style = [p for p in update.results if "style" in p.found_by]
    assert {p.song.artist for p in style} == {"Bee Gees", "Chic"}  # not the song's own artist
    assert [p.song.artist for p in style][:2] == ["Bee Gees", "Chic"]  # the best known first


def test_a_song_in_its_artists_style_gets_no_style_list():
    update = names(FakeLookup(), FakeLastFm(enabled=False)).like("Mazzy Star", "Fade Into You", k=10)
    assert update.style is None and not any("style" in p.found_by for p in update.results)


class FakeSounds:
    """Answers like AcousticBrainz: knows the song looked up and some of the suggestions."""

    def __init__(self, happy):
        self.happy = happy  # mbid -> how happy it sounds
        self.asked = []

    def sounds(self, mbids):
        self.asked.append(list(mbids))
        return {m: parse(high_level(happy=self.happy[m]), LOW) for m in mbids if m in self.happy}


def happy_scale():
    """A scale whose one vibe, valence, is how happy a song sounds."""
    typical = [parse(high_level(happy=h), LOW) for h in (0.1, 0.5, 0.9)]
    happy = np.array([float(f == "mood_happy.happy") for f in FEATURES])
    return Scale.fit(typical).with_vibes({"valence": happy}, typical)


def test_suggestions_get_vibes_and_sound_from_acousticbrainz():
    happy = {MBID: 0.9, "slowdive-0": 0.8, "radiohead-1": 0.1, "radiohead-0": 0.5}
    sounds = FakeSounds(happy)
    scale = happy_scale()
    search = NameSearch(FakeLookup(), FakeLastFm(enabled=False), sounds=sounds, scale=scale)
    result = search.like("Mazzy Star", "Fade Into You", k=3)
    assert result.done and len(result.pool) >= len(result.results)
    assert [p.song.title for p in result.results] == [p.song.title for p in result.pool[:3]]
    by_mbid = {p.song.mbid: p for p in result.pool}
    assert by_mbid["slowdive-0"].vibes["valence"] > by_mbid["radiohead-1"].vibes["valence"]
    assert by_mbid["slowdive-0"].sound > by_mbid["radiohead-1"].sound  # sounds more like the (happy) song
    assert all(not p.vibes and p.sound is None for p in result.pool if p.song.mbid not in happy)
    assert len(sounds.asked) == 1  # one lookup for the whole pool, after every list has answered


def test_without_acousticbrainz_there_is_no_pool():
    assert names().like("Mazzy Star", "Fade Into You", k=3).pool == []


def test_acousticbrainz_failing_still_gives_the_results():
    class Down:
        def sounds(self, mbids):
            raise LookupUnavailable("down")
    search = NameSearch(FakeLookup(), FakeLastFm(enabled=False), sounds=Down(), scale=happy_scale())
    result = search.like("Mazzy Star", "Fade Into You", k=3)
    assert result.done and result.results and result.pool == []


def test_how_songs_sound_is_saved_with_a_search_not_sent_to_the_page(tmp_path):
    sounds = FakeSounds({MBID: 0.9, "slowdive-0": 0.8, "radiohead-0": 0.2})
    store = RatingStore(tmp_path / "ratings.sqlite3")
    params = {"artist": "Mazzy Star", "title": "Fade Into You", "k": 2, "visitor": "0" * 8 + "-0000-4000-8000-" + "0" * 12}
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(enabled=False), sounds=sounds,
                               ratings=store)) as c:
        text = c.get("/songs/like/stream", params=params).text
        (search,) = store.live()
    assert "valence" not in text and "pool" not in text
    features = next(s["features"] for s in search["candidates"] if s["mbid"] == "slowdive-0")
    assert set(features["vibes"]) == {"energy", "valence", "acousticness", "instrumentalness"}
    assert features["sound"] is not None
