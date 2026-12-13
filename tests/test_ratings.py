"""The rating page's back end: making rounds, saving ratings, and what the report works out."""

import random

import pytest
from fastapi.testclient import TestClient
from test_names import (
    MBID,
    FakeLastFm,
    FakeLookup,
)

from more_like_this.api import create_app
from more_like_this.metabrainz import Song
from more_like_this.names import Popular, Update
from more_like_this.ratings import (
    ROUND_EXTRAS,
    RatingStore,
    mean_rating,
    ndcg,
    round_candidates,
    summarize,
)

RATER = "0f8e4c1a-2b3d-4e5f-8a9b-0c1d2e3f4a5b"
QUERY = Song(MBID, "Fade Into You", "Mazzy Star", "mazzy")


def song(n, artist="Slowdive", listeners=0):
    return Song(f"s{n}", f"Song {n}", artist, artist.lower(), listeners=listeners)


def update(shown, answers, style=None):
    return Update(QUERY, [Popular(s, ["songs"]) for s in shown], [], style, answers)


def test_round_is_the_top_songs_plus_the_next_best_of_each_list():
    top = [song(i) for i in range(10)]
    answers = {"songs": [*top[:6], *(song(i) for i in range(20, 25)), QUERY],
               "style": [song(30, "Chic"), song(31, "Chic")],
               "listenbrainz": [*top[6:], *(song(i, "Cure") for i in range(40, 45))]}
    picked = round_candidates(update(top, answers, style="dream pop"), random.Random(1))
    titles = {c.song.title for c in picked}
    # ROUND_EXTRAS (10) extras, taken in turn from each list's best: songs, style, listenbrainz,
    # songs... until style runs out after two, then songs and listenbrainz take turns
    assert len(picked) == 10 + ROUND_EXTRAS == 20
    extras = {"Song 20", "Song 30", "Song 40", "Song 21", "Song 31", "Song 41", "Song 22", "Song 42", "Song 23", "Song 43"}
    assert titles == {s.title for s in top} | extras
    assert "Fade Into You" not in titles
    by_title = {c.song.title: c.features for c in picked}
    assert by_title["Song 3"]["shown"] == 4 and by_title["Song 3"]["ranks"] == {"songs": 4}
    assert by_title["Song 30"]["shown"] is None and by_title["Song 30"]["found_by"] == ["style"]
    assert by_title["Song 40"]["ranks"] == {"listenbrainz": 5}
    assert by_title["Song 40"]["query_style"] == "dream pop" and not by_title["Song 40"]["same_artist"]
    assert [c.song.title for c in picked] != [s.title for s in top] + ["Song 20"]  # shuffled


def test_round_without_suggestions_is_empty():
    assert round_candidates(update([], {})) == []


def test_store_saves_changes_and_takes_back_ratings(tmp_path):
    store = RatingStore(tmp_path / "r.sqlite3")
    picked = round_candidates(update([song(1), song(2)], {"songs": [song(1), song(2)]}))
    round_id = store.new_round(RATER, QUERY, None, picked)
    store.rate(round_id, RATER, 0, 2)
    store.rate(round_id, RATER, 1, 1)
    store.rate(round_id, RATER, 1, 0)  # changed
    rows = store.rated()
    assert [(r["index"], r["rating"]) for r in rows] == [(0, 2), (1, 0)]
    assert rows[0]["song"]["title"] == "Fade Into You" and rows[0]["settings"]["RRF_K"] == 60
    store.rate(round_id, RATER, 0, None)  # taken back
    assert [r["index"] for r in store.rated()] == [1]
    with pytest.raises(PermissionError):
        store.rate(round_id, "someone-else", 0, 2)
    with pytest.raises(KeyError):
        store.rate(round_id, RATER, 5, 2)
    with pytest.raises(KeyError):
        store.rate("0" * 32, RATER, 0, 2)
    with pytest.raises(ValueError):
        store.rate(round_id, RATER, 0, 3)
    store.close()


def test_ndcg_is_one_for_the_best_order_and_lower_otherwise():
    assert ndcg([2, 1, 0], [2, 1, 0]) == 1
    assert ndcg([0, 1, 2], [2, 1, 0]) < 1
    assert ndcg([1, 0], [2, 1, 0]) < 1  # the best song wasn't shown at all
    assert ndcg([0, 0], [0, 0]) is None


def test_summary_by_list_and_place():
    def row(round_id, rating, found_by, shown):
        return {"round": round_id, "rater": RATER, "song": {"artist": "A", "title": "T"}, "rating": rating,
                "features": {"found_by": found_by, "shown": shown, "same_artist": False}}
    rows = [row("a", 2, ["songs"], 1), row("a", 0, ["listenbrainz"], 2), row("a", 2, ["style"], None)]
    s = summarize(rows)
    assert s["all"] == mean_rating(rows) and s["all"]["n"] == 3
    assert s["by_list"]["songs"]["mean"] == 2 and s["by_list"]["listenbrainz"]["fits"] == 0
    assert s["not_shown"]["n"] == 1 and s["by_place"]["1-3"]["n"] == 2
    assert 0 < s["ndcg"]["mean"] < 1 and s["ndcg"]["rounds"] == 1  # a better song was left below the top 10


@pytest.fixture
def client(tmp_path):
    store = RatingStore(tmp_path / "ratings.sqlite3")
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ratings=store)) as c:
        c.store = store
        yield c


def test_rating_a_round_through_the_api(client):
    made = client.post("/ratings/rounds", json={"rater": RATER, "artist": "Mazzy Star", "title": "Fade Into You"})
    assert made.status_code == 200
    body = made.json()
    assert body["song"]["title"] == "Fade Into You" and body["candidates"]
    assert set(body["candidates"][0]) == {"index", "mbid", "title", "artist"}  # nothing says which list found it
    url = f"/ratings/rounds/{body['round']}/0"
    assert client.put(url, json={"rater": RATER, "rating": 2}).status_code == 204
    assert client.put(url, json={"rater": "11111111-2222-3333-4444-555555555555", "rating": 1}).status_code == 403
    assert client.put(url, json={"rater": RATER, "rating": 5}).status_code == 422
    assert client.put(f"/ratings/rounds/{body['round']}/99", json={"rater": RATER, "rating": 1}).status_code == 404
    assert [r["rating"] for r in client.store.rated()] == [2]


def test_round_needs_a_proper_rater_and_song(client):
    assert client.post("/ratings/rounds", json={"rater": "me", "mbid": MBID}).status_code == 422
    assert client.post("/ratings/rounds", json={"rater": RATER, "artist": "Mazzy Star"}).status_code == 422


def test_rating_page_is_served(client):
    page = client.get("/rate")
    assert page.status_code == 200 and "rate.js" in page.text and page.headers["cache-control"] == "no-cache"


def test_round_keeps_how_each_song_sounds():
    top = [song(1), song(2)]
    u = update(top, {"songs": top})
    u.pool = [Popular(top[0], ["songs"], vibes={"energy": 1.5}, sound=0.4)]
    by_title = {c.song.title: c.features for c in round_candidates(u)}
    assert by_title["Song 1"]["sound"] == 0.4 and by_title["Song 1"]["vibes"] == {"energy": 1.5}
    assert by_title["Song 2"]["sound"] is None and by_title["Song 2"]["vibes"] == {}
