"""The rating pool: building it from the song map's facts, picking from it, and the rating page's
endpoints that use it (with the rating store's totals, which the page shows)."""

import random

import pytest
from fastapi.testclient import TestClient
from test_names import MBID, FakeLastFm, FakeLookup

from more_like_this import pool
from more_like_this.api import create_app
from more_like_this.listens import song_key
from more_like_this.metabrainz import Song
from more_like_this.names import Popular
from more_like_this.ratings import Candidate, RatingStore
from more_like_this.songmap import FAMOUS, FAMOUS_RECENT, RECENT

RATER = "0f8e4c1a-2b3d-4e5f-8a9b-0c1d2e3f4a5b"
OTHER = "1f8e4c1a-2b3d-4e5f-8a9b-0c1d2e3f4a5b"
OLD, NEW = 1990, RECENT + 1


def about(artist, title, genre, year=OLD, artist_mbid=None):
    return {"artist": artist, "title": title, "year": year, "artist_mbid": artist_mbid or artist,
            "genres": {"recording": [(genre, 1)], "release_group": [], "artist": []}}


def test_build_takes_each_familys_best_known_with_room_for_recent_songs():
    songs = {
        **{f"r{i}": about(f"Rock band {i}", f"Rock {i}", "rock") for i in range(6)},
        "r-live": about("Rock band 0", "Rock 0 (Live)", "rock"),  # another version of a song taken: left out
        "r-third": about("Rock band 1", "Another one", "rock"),
        "r-new": about("New band", "New rock", "rock", NEW),
        "r-unknown": about("Nobody", "Unheard", "rock"),
        "kpop": about("XG", "LEFT RIGHT", "k-pop", NEW),
        "none": about("Someone", "No genre", "no such genre"),
    }
    listeners = {**{f"r{i}": FAMOUS * (10 - i) for i in range(6)}, "r-live": FAMOUS * 20, "r-third": FAMOUS * 9,
                 "r-new": FAMOUS_RECENT, "r-unknown": FAMOUS - 1, "kpop": FAMOUS_RECENT * 2, "none": FAMOUS * 50}
    built = pool.build(songs, listeners, per_family=4, per_artist=1, recent=1)
    by_family = {}
    for s in built:
        by_family.setdefault(s["family"], []).append(s["title"])
    # one place kept for a recent song, though it has fewer listeners; one song per artist; famous ones only
    assert by_family == {"Rock": ["Rock 0 (Live)", "Rock 1", "New rock", "Rock 2"], "K-Pop": ["LEFT RIGHT"]}
    assert {s["mbid"] for s in built} >= {"r-live", "r-new", "kpop"}


def song(title, family, mbid=None):
    return {"mbid": mbid or title.lower(), "artist": f"{title} band", "title": title, "family": family,
            "key": song_key(f"{title} band", title)}


POOL = [song("Rock 1", "Rock"), song("Rock 2", "Rock"), song("Rock 3", "Rock"), song("Rock 4", "Rock"),
        song("Jazz 1", "Jazz"), song("Jazz 2", "Jazz")]


def test_pick_comes_from_the_family_rated_least_and_its_best_known_songs():
    rated = {POOL[0]["key"], POOL[1]["key"]}  # half of Rock, none of Jazz
    picks = {pool.pick(POOL, rated, rng=random.Random(i))["title"] for i in range(30)}
    assert picks == {"Jazz 1", "Jazz 2"}
    rated |= {POOL[4]["key"]}  # half of each: a tie, either family
    picks = {pool.pick(POOL, rated, rng=random.Random(i))["title"] for i in range(40)}
    assert picks == {"Rock 3", "Rock 4", "Jazz 2"}
    picks = {pool.pick(POOL, set(), rng=random.Random(i))["title"] for i in range(60)}
    assert "Rock 4" not in picks  # only the CHOICES best-known of a family


def test_pick_knows_a_song_by_its_id_and_skips_what_it_is_told_to():
    assert pool.taken(POOL[4], {"jazz 1"})  # rated under another name, same MusicBrainz id
    assert pool.pick(POOL, {s["key"] for s in POOL[:4]} | {"jazz 1"})["title"] == "Jazz 2"
    assert pool.pick(POOL, {s["key"] for s in POOL[:5]}, skip={POOL[5]["key"]}) is None
    assert pool.pick([], set()) is None


def test_coverage_lists_families_least_rated_first():
    assert pool.coverage(POOL, {POOL[0]["key"]}) == [
        {"family": "Jazz", "rated": 0, "songs": 2}, {"family": "Rock", "rated": 1, "songs": 4}]


def test_the_shipped_pool_covers_every_family():
    shipped = pool.load()
    families = {s["family"] for s in shipped}
    assert len(shipped) > 300 and len(families) >= 12 and "Other" not in families
    assert len({s["key"] for s in shipped}) == len(shipped)


@pytest.fixture
def store(tmp_path):
    s = RatingStore(tmp_path / "r.sqlite3")
    yield s
    s.close()


def rate(store, artist, title, rated, of=3, rater=RATER):
    made = store.new_round(rater, Song("m", title, artist, "a"), None,
                           [Candidate(Song(f"c{i}", f"C{i}", "X", "x"), {}) for i in range(of)])
    for i in range(rated):
        store.rate(made, rater, i, 2)
    return made


def test_totals_count_every_rated_song_and_the_ones_rated_again(store):
    rate(store, "XG", "LEFT RIGHT", 2)
    rate(store, "Goo Goo Dolls", "Iris", 5, of=6)  # enough to come back
    rate(store, "Goo Goo Dolls", "Iris", 1)  # a second round for the same song: still one song
    rate(store, "Nobody", "Unrated", 0)  # opened but nothing rated: not counted
    rate(store, "Mazzy Star", "Fade Into You", 3, rater=OTHER)  # someone else's
    # make every round old enough to come back, and rate one again
    store.db.execute("UPDATE ratings SET rated = rated - 10 * 86400")
    made, _, _ = store.again(RATER)
    store.rate(made, RATER, 0, 1)
    store.again(RATER)  # brought back, but nothing rated yet: not counted
    assert store.totals(RATER) == {"songs": 2, "ratings": 8, "again": 1, "again_ratings": 1}
    assert store.totals(OTHER) == {"songs": 1, "ratings": 3, "again": 0, "again_ratings": 0}


def test_how_songs_sound_is_added_after_the_round_is_shown(store):
    made = rate(store, "XG", "LEFT RIGHT", 1)
    heard = Popular(Song("c0", "C0", "X", "x"), ["songs"])
    heard.sound, heard.vibes = 0.5, {"energy": 1.2}
    store.add_sounds(made, [heard])
    assert store.rated()[0]["features"] == {"sound": 0.5, "vibes": {"energy": 1.2}}


FADE = {"mbid": MBID, "artist": "Mazzy Star", "title": "Fade Into You", "family": "Indie and Alternative",
        "key": song_key("Mazzy Star", "Fade Into You")}
UNKNOWN = {"mbid": "99999999-2222-3333-4444-555555555555", "artist": "Nobody", "title": "Unheard", "family": "Jazz",
           "key": song_key("Nobody", "Unheard")}


def app_with(tmp_path, songs, lastfm=True):
    return create_app(lookup=FakeLookup(), lastfm=FakeLastFm(enabled=lastfm), ratings=RatingStore(tmp_path / "r.sqlite3"),
                      ranker_mode="off", rating_pool=songs)


def test_pick_and_progress_through_the_api(tmp_path):
    with TestClient(app_with(tmp_path, [FADE])) as client:
        picked = client.post("/ratings/pick", json={"rater": RATER}).json()
        assert picked == {k: FADE[k] for k in ("mbid", "artist", "title", "family")}
        made = client.post("/ratings/rounds", json={"rater": RATER, "mbid": picked["mbid"]}).json()
        client.put(f"/ratings/rounds/{made['round']}/0", json={"rater": RATER, "rating": 2})
        got = client.get("/ratings/progress", params={"rater": RATER}).json()
        assert got["totals"] == {"songs": 1, "ratings": 1, "again": 0, "again_ratings": 0}
        assert got["families"] == [{"family": "Indie and Alternative", "rated": 1, "songs": 1}]
        assert got["needed"] == pool.NEEDED and got["training"] in (0, 1)  # 0 if it's kept for the final test
        assert client.post("/ratings/pick", json={"rater": RATER}).status_code == 404  # all rated
        assert client.post("/ratings/pick", json={"rater": OTHER}).json()["title"] == "Fade Into You"
        assert client.get("/ratings/mine", params={"rater": RATER}).status_code == 404  # the old lists are gone


@pytest.mark.parametrize("again", [{"artist": "Mazzy Star", "title": "Fade Into You"}, {"mbid": MBID}])
def test_song_rated_before_comes_back_with_its_ratings(tmp_path, again):
    with TestClient(app_with(tmp_path, [])) as client:
        ask = lambda **more: client.post("/ratings/rounds", json={"rater": RATER, **again, **more}).json()
        first = ask()
        assert first["ratings"] == {} and ask()["round"] != first["round"]  # nothing rated yet: nothing to come back to
        client.put(f"/ratings/rounds/{first['round']}/1", json={"rater": RATER, "rating": 2})
        back = ask()
        assert back["round"] == first["round"] and back["candidates"] == first["candidates"] and back["ratings"] == {"1": 2}
        assert ask(fresh=True)["round"] != first["round"]
        assert client.post("/ratings/rounds", json={"rater": OTHER, **again}).json()["ratings"] == {}


def test_song_musicbrainz_does_not_know_is_not_picked_again(tmp_path):
    with TestClient(app_with(tmp_path, [UNKNOWN])) as client:
        song = client.post("/ratings/pick", json={"rater": RATER}).json()
        assert client.post("/ratings/rounds", json={"rater": RATER, "mbid": song["mbid"]}).status_code == 404
        assert client.post("/ratings/pick", json={"rater": RATER}).status_code == 404


def test_next_pick_is_looked_up_ahead_and_the_open_song_is_not_picked(tmp_path):
    with TestClient(app_with(tmp_path, [FADE, UNKNOWN])) as client:
        client.post("/ratings/rounds", json={"rater": RATER, "mbid": MBID})  # open, not rated
        names = client.app.state.names
        asked = []
        stream = names.stream
        names.stream = lambda *a, **kw: asked.append(a[2]) or stream(*a, **kw)
        assert client.post("/ratings/prepare", json={"rater": RATER}).status_code == 204
        assert asked == [UNKNOWN["mbid"]]  # MusicBrainz doesn't know it: passed over
        assert client.app.state.ready == {} and UNKNOWN["mbid"] in client.app.state.no_suggestions
        assert client.post("/ratings/pick", json={"rater": RATER}).status_code == 404  # only the open song is left
        client.app.state.no_suggestions.clear()
        client.post("/ratings/prepare", json={"rater": RATER})
        assert client.app.state.ready == {}  # tried again, and passed over again
        client.app.state.no_suggestions.clear()
        names.stream = stream
        client.app.state.names.lookup.song = lambda mbid: Song(mbid, "Unheard", "Nobody", "x")  # now it's known
        client.post("/ratings/prepare", json={"rater": RATER})
        assert client.app.state.ready.get(RATER, {}).get("title") == "Unheard"  # looked up ahead, waiting
        assert client.post("/ratings/pick", json={"rater": RATER}).json()["title"] == "Unheard"
        assert client.app.state.ready == {}
