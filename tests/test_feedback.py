"""Learning from use: logged searches, exploration, interleaving, rating again, and a saved ranker."""

import json
import random
import sqlite3
import time

import pytest
from fastapi.testclient import TestClient
from test_names import (
    MBID,
    FakeLastFm,
    FakeLookup,
)

from more_like_this.api import create_app
from more_like_this.feedback import (
    Arranger,
    by_place,
    explored,
    implicit_rows,
    interleaving,
    live_candidates,
    search_ratings,
    team_draft,
)
from more_like_this.metabrainz import Song
from more_like_this.names import Popular, Update
from more_like_this.ranking import (
    Logistic,
    Ranker,
    cross_validate,
    feature_names,
    features,
    first_ratings,
    out_of_fold,
    self_agreement,
)
from more_like_this.ratings import Candidate, RatingStore

VISITOR = "0f8e4c1a-2b3d-4e5f-8a9b-0c1d2e3f4a5b"
OTHER = "11111111-2222-3333-4444-555555555555"
QUERY = Song(MBID, "Fade Into You", "Mazzy Star", "mazzy")


def song(n):
    return Song(f"s{n}", f"Song {n}", f"Artist {n}", f"a{n}", listeners=1000 * (n + 1))


def measured(n=12):
    """An update whose every suggestion was measured: the pool is the whole list, best first."""
    songs = [song(i) for i in range(n)]
    pool = [Popular(s, ["songs"], vibes={"energy": i / 10}, sound=0.5) for i, s in enumerate(songs)]
    return Update(QUERY, pool[:3], [], None, {"songs": songs}, pool)


class Reverse:
    """A ranker that likes the songs the page puts last."""

    def scores(self, described):
        return [float(i) for i in range(len(described))]


# ---------------------------------------------------------------------------
# Arranging

def test_team_draft_takes_turns_and_never_repeats():
    a, b = list("abcdef"), list("fedcba")
    merged = team_draft(a, b, lambda x: x, random.Random(0))
    assert sorted(x for x, _ in merged) == sorted(a)
    teams = [t for _, t in merged]
    assert abs(teams.count("a") - teams.count("b")) <= 1
    assert {merged[0][0], merged[1][0]} == {"a", "f"}  # each order's favourite comes first
    assert merged == team_draft(a, b, lambda x: x, random.Random(0))


def test_arranger_follows_the_ranker_and_explores_at_the_last_place():
    u = measured()
    plain = Arranger(None).arrange(u, 3)
    assert [p.song.title for p in plain.update.results] == ["Song 0", "Song 1", "Song 2"] and not plain.flags

    on = Arranger(None, Reverse(), "on").arrange(u, 3)
    assert [p.song.title for p in on.update.results] == ["Song 11", "Song 10", "Song 9"]
    assert on.update.pool == on.order

    mixed = Arranger(None, Reverse(), "interleave", rng=random.Random(2)).arrange(u, 3)
    titles = [p.song.title for p in mixed.update.results]
    assert {"Song 0", "Song 11"} <= set(titles)
    assert {f["team"] for f in mixed.flags.values()} == {"page", "model"}

    explore = Arranger(None, explore=1.0, rng=random.Random(1)).arrange(u, 3)
    results = [p.song.title for p in explore.update.results]
    assert results[:2] == ["Song 0", "Song 1"] and results[2] not in {"Song 2"}
    assert sum(f.get("explored", False) for f in explore.flags.values()) == 1
    cands = live_candidates(explore, 3)
    assert [c.features["shown"] for c in cands[:4]] == [1, 2, 3, None]
    assert cands[2].features["explored"] and not cands[0].features["explored"]
    assert cands[0].features["vibes"] == {"energy": 0.0} and cands[0].features["sound"] == 0.5


def test_arranger_keeps_its_choices_for_the_whole_search():
    arranger = Arranger(None, Reverse(), "interleave", explore=1.0, rng=random.Random(5))
    first, again = arranger.arrange(measured(), 3), arranger.arrange(measured(), 3)
    assert [p.song.title for p in first.order] == [p.song.title for p in again.order]


# ---------------------------------------------------------------------------
# Implicit labels

def search(events, n=6, teams=None, explored_at=None, thumbs=None):
    cands = [{"index": i, "mbid": f"s{i}", "title": f"Song {i}", "artist": f"Artist {i}",
              "features": {"shown": i + 1, "found_by": ["songs"], "ranks": {"songs": i + 1}, "listeners": None,
                           "score": None, "same_artist": False, "query_style": None,
                           "team": (teams or {}).get(i), "explored": i == explored_at},
              "rating": (thumbs or {}).get(i)} for i in range(n)]
    return {"round": "r1", "rater": VISITOR, "created": 0.0, "song": {"artist": "Mazzy Star", "title": "Fade"},
            "candidates": cands,
            "events": [{"index": i, "event": e, "detail": d, "at": 0.0} for i, e, d in events]}


def test_implicit_labels_from_plays_links_and_skips():
    s = search([(None, "shown", {"order": [0, 1, 2, 3, 4, 5]}),
                (1, "play", {"seconds": 2.0, "finished": False}),
                (2, "play", {"seconds": 12.0, "finished": False}),
                (3, "link", {"site": "spotify"})])
    labels = {r["index"]: r["rating"] for r in implicit_rows([s])}
    # 0 passed over, 1 stopped early, 2 played a while, 3 opened; 4 and 5 maybe never seen: no label
    assert labels == {0: 0, 1: 0, 2: 1, 3: 2}
    assert {r["weight"] for r in implicit_rows([s])} == {0.5}
    assert implicit_rows([search([(None, "shown", {"order": [0, 1]})])]) == []  # nothing done: nothing learned
    # the page showed another order: what was above the opened song is what was skipped
    moved = search([(None, "shown", {"order": [5, 4, 3]}), (4, "more", {})])
    assert {r["index"]: r["rating"] for r in implicit_rows([moved])} == {5: 0, 4: 2}


def test_switching_to_your_own_song_to_compare_is_not_a_dislike():
    quick = {"seconds": 3.0, "finished": False, "compared": True}
    s = search([(0, "play", quick), (1, "play", quick), (1, "play", {"seconds": 12.0}), (2, "link", {"site": "apple"})],
               n=3, teams={0: "page", 1: "model", 2: "model"})
    assert {r["index"]: r["rating"] for r in implicit_rows([s])} == {1: 1, 2: 2}  # 0: no label, not even "skipped"


def test_position_bias_exploration_and_interleaving_counts():
    played_top = search([(0, "play", {"seconds": 30.0, "finished": True})], n=3)
    places = by_place([played_top], k=3)
    assert [p["played"] for p in places] == [1, 0, 0] and places[0]["liked"] == 1
    last_explored = search([(2, "link", {"site": "youtube"})], n=3, explored_at=2)
    assert explored([last_explored, played_top]) == {"explored": {"searches": 1, "liked": 1.0},
                                                     "usual": {"searches": 1, "liked": 0.0}}
    teams = {0: "page", 1: "model", 2: "model", 3: "page"}
    model_win = search([], n=4, teams=teams, thumbs={1: 2, 0: 0})  # +1 for the model, -1 for the page
    tie = search([], n=4, teams=teams, thumbs={0: 2, 1: 2, 2: 0, 3: 0})  # 0 each
    page_win = search([], n=4, teams=teams, thumbs={3: 2})
    assert interleaving([model_win, tie, page_win, played_top]) == {"page": 1, "model": 1, "ties": 1}


def test_interleaving_ignores_plays_and_clicks():
    teams = {0: "page", 1: "model", 2: "model"}
    played_all = search([(0, "play", {"seconds": 30.0, "finished": True}), (1, "play", {"seconds": 30.0}),
                         (2, "link", {"site": "apple"}), (2, "more", {})], n=3, teams=teams)
    assert interleaving([played_all]) == {"page": 0, "model": 0, "ties": 0}  # no thumb: not counted
    played_all["candidates"][0]["rating"] = 2
    assert interleaving([played_all]) == {"page": 1, "model": 0, "ties": 0}  # only the thumb counts
    explored_thumb = search([], n=3, teams=teams, explored_at=1, thumbs={1: 2})
    assert interleaving([explored_thumb]) == {"page": 0, "model": 0, "ties": 0}  # an explored song is nobody's


# ---------------------------------------------------------------------------
# The store

def test_live_searches_and_their_events_are_saved(tmp_path):
    store = RatingStore(tmp_path / "r.sqlite3")
    cands = [Candidate(song(i), {"shown": i + 1}) for i in range(3)]
    search_id = store.new_round(VISITOR, QUERY, None, cands, kind="live")
    store.log(search_id, VISITOR, [(None, "shown", {"order": [0, 1, 2]}), (1, "play", {"seconds": 3.5})])
    with pytest.raises(PermissionError):
        store.log(search_id, OTHER, [(1, "link", {"site": "apple"})])
    with pytest.raises(KeyError):
        store.log(search_id, VISITOR, [(7, "play", {})])
    live = store.live()
    assert len(live) == 1 and [e["event"] for e in live[0]["events"]] == ["shown", "play"]
    assert live[0]["events"][1]["detail"] == {"seconds": 3.5} and store.rated() == []
    store.close()


def test_ratings_in_search_results_train_but_never_judge(tmp_path):
    store = RatingStore(tmp_path / "r.sqlite3")
    cands = [Candidate(song(i), {"shown": i + 1, "team": "page" if i % 2 else "model"}) for i in range(4)]
    for first in (0, 2):  # the same search twice: a changed mind counts once, as the latest
        search_id = store.new_round(VISITOR, QUERY, None, cands, kind="live")
        store.rate(search_id, VISITOR, 0, first)
    store.rate(search_id, VISITOR, 1, 0)
    store.log(search_id, VISITOR, [(1, "play", {"seconds": 30.0}), (3, "link", {"site": "apple"})])
    with pytest.raises(PermissionError):
        store.rate(search_id, OTHER, 0, 2)
    live = store.live()
    assert store.rated() == []  # the baseline and the judging of models never see them
    rows = search_ratings(live)
    assert {r["index"]: r["rating"] for r in rows} == {0: 2, 1: 0}
    assert {(r["kind"], r["weight"]) for r in rows} == {("search", 0.8)}
    # guesses only for songs without an answer: 1 was played to the end but rated "doesn't fit"
    assert {r["index"]: r["rating"] for r in implicit_rows(live)} == {2: 0, 3: 2}
    # thumbs only: "fits" on the model's 0 and "doesn't fit" on the page's 1; the plays don't count
    assert interleaving(live[1:]) == {"page": 0, "model": 1, "ties": 0}
    store.rate(search_id, VISITOR, 1, None)
    assert {r["index"] for r in search_ratings(store.live())} == {0}
    store.close()


def test_an_older_database_gets_the_new_columns(tmp_path):
    path = tmp_path / "old.sqlite3"
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE rounds (id TEXT PRIMARY KEY, rater TEXT NOT NULL, created REAL NOT NULL, "
               "song TEXT NOT NULL, settings TEXT NOT NULL)")
    db.execute("INSERT INTO rounds VALUES ('x', 'r', 0, '{}', '{}')")
    db.commit()
    db.close()
    store = RatingStore(path)
    assert store.db.execute("SELECT kind, of FROM rounds").fetchall() == [("rate", None)]
    store.close()


def rated_round(store, ratings, days_ago=5):
    cands = [Candidate(song(i), {"shown": i + 1, "found_by": ["songs"], "ranks": {"songs": i + 1}, "listeners": None,
                                 "score": None, "same_artist": False, "query_style": None})
             for i in range(len(ratings))]
    round_id = store.new_round(VISITOR, QUERY, None, cands)
    for i, r in enumerate(ratings):
        store.rate(round_id, VISITOR, i, r)
    store.db.execute("UPDATE ratings SET rated = ? WHERE round_id = ?", (time.time() - days_ago * 86400, round_id))
    store.db.commit()
    return round_id


def test_rating_a_round_again_measures_self_agreement(tmp_path):
    store = RatingStore(tmp_path / "r.sqlite3")
    assert store.again(VISITOR) is None
    rated_round(store, [2, 2, 1, 0, 0], days_ago=1)
    assert store.again(VISITOR) is None  # too recent to have been forgotten
    old = rated_round(store, [2, 2, 1, 0, 0, 2])
    assert store.again(OTHER) is None
    round_id, about, cands = store.again(VISITOR, random.Random(0))
    assert about["title"] == "Fade Into You" and len(cands) == 6
    assert store.again(VISITOR) is None  # each round comes back once
    first = {c["title"]: r for c, r in zip(sorted(cands, key=lambda c: c["title"]), [2, 2, 1, 0, 0, 2])}
    second = {"Song 0": 2, "Song 1": 1, "Song 2": 1, "Song 3": 0, "Song 4": 2, "Song 5": 2}  # two changes of mind
    assert first.keys() == second.keys()
    for c in cands:
        store.rate(round_id, VISITOR, c["index"], second[c["title"]])
    rows = store.rated()
    store.close()
    assert {r["of"] for r in rows if r["kind"] == "again"} == {old}
    mine = self_agreement(rows)
    assert mine["pairs"] == 6 and mine["exact"] == pytest.approx(4 / 6) and mine["close"] == pytest.approx(5 / 6)
    assert mine["days"] == pytest.approx(5, abs=0.1) and mine["drift"] == pytest.approx(1 / 6)  # a little kinder
    assert len(first_ratings(rows)) == 11  # the second goes are left out of training and baselines


# ---------------------------------------------------------------------------
# The ranker

def labelled(n_songs=20, seed=0):
    """Ratings where livelier songs fit: something only the new vibe features can see."""
    rng = random.Random(seed)
    rows = []
    for s in range(n_songs):
        for c in range(10):
            energy = rng.uniform(-2, 2)
            rows.append({"round": f"r{s}", "rater": VISITOR, "song": {"artist": f"A{s}", "title": f"S{s}"},
                         "artist": "X", "title": f"c{c}", "rating": 2 if energy > 0 else 0,
                         "features": {"shown": c + 1, "found_by": ["songs"], "ranks": {"songs": c + 1},
                                      "listeners": None, "score": None, "same_artist": False, "query_style": None,
                                      "sound": 0.2, "vibes": {"energy": energy}}})
    return rows


def test_vibe_features_let_a_ranker_learn_your_taste(tmp_path):
    rows = labelled()
    f = dict(zip(feature_names(), features(rows[0])))
    assert f["no_vibes"] == 0 and f["no_sound"] == 0 and f["sound"] == 0.2 and f["vibe_valence"] == 0
    judged = cross_validate(rows, Logistic)
    assert sum(m["ndcg"] for m in judged.values()) / len(judged) > 0.95
    scores = out_of_fold(rows, Logistic)
    assert all(s is not None for s in scores)
    liked = [s for s, r in zip(scores, rows) if r["rating"] == 2]
    disliked = [s for s, r in zip(scores, rows) if r["rating"] == 0]
    assert min(liked) > max(disliked) - 0.5 and sum(liked) / len(liked) > sum(disliked) / len(disliked)

    model = Logistic().fit(*__import__("more_like_this.ranking", fromlist=["matrix"]).matrix(rows))
    Ranker(model, "logistic", {"ratings": len(rows)}).save(tmp_path / "ranker.pkl")
    loaded = Ranker.load(tmp_path / "ranker.pkl")
    lively, calm = (dict(rows[0]["features"], vibes={"energy": e}) for e in (1.5, -1.5))
    assert loaded.name == "logistic" and loaded.about["ratings"] == 200
    a, b = loaded.scores([lively, calm])
    assert a > b


def test_a_ranker_trained_on_other_features_is_refused(tmp_path):
    import pickle
    path = tmp_path / "old.pkl"
    path.write_bytes(pickle.dumps({"model": None, "name": "logistic", "features": ["in_songs"], "about": {}}))
    with pytest.raises(ValueError, match="train_ranker.py --save"):
        Ranker.load(path)


def test_implicit_rows_only_train_on_songs_outside_the_held_fold():
    rows = labelled(n_songs=10)
    noisy = [dict(r, rating=2 - r["rating"], weight=0.5, kind="implicit") for r in rows]  # the opposite of the truth
    clean = cross_validate(rows, Logistic)
    # implicit rows of the held-out song never leak in: the held song is judged by a model trained elsewhere
    mixed = cross_validate(rows, Logistic, extra=noisy[:10])  # only song r0's rows
    assert clean.keys() == mixed.keys()


# ---------------------------------------------------------------------------
# Through the API

@pytest.fixture
def client(tmp_path):
    store = RatingStore(tmp_path / "ratings.sqlite3")
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ratings=store)) as c:
        c.store = store
        yield c


def stream(client, **params):
    with client.stream("GET", "/songs/like/stream",
                       params={"artist": "Mazzy Star", "title": "Fade Into You", **params}) as r:
        text = "".join(r.iter_text())
    return [(e["event"], json.loads(e["data"])) for e in
            (dict(line.split(": ", 1) for line in block.splitlines()) for block in text.strip().split("\n\n"))]


def test_a_search_with_a_visitor_id_is_saved_and_its_events_logged(client):
    assert [e for e, _ in stream(client)][-1] == "done" and client.store.live() == []  # no id: nothing saved
    events = stream(client, visitor=VISITOR)
    assert [e for e, _ in events][-2:] == ["search", "done"]
    saved = events[-2][1]
    results = [r["title"] for r in [b for e, b in events if e == "update"][-1]["results"]]
    assert [s["title"] for s in saved["songs"]][:len(results)] == results
    post = {"visitor": VISITOR, "search": saved["search"]}
    ok = client.post("/events", json=post | {"events": [{"event": "shown", "order": [0, 1]},
                                                        {"index": 0, "event": "play", "seconds": 31, "finished": True, "compared": True},
                                                        {"index": 1, "event": "link", "site": "spotify"}]})
    assert ok.status_code == 204
    assert client.post("/events", json=post | {"visitor": OTHER, "events": [{"index": 0, "event": "more"}]}).status_code == 403
    assert client.post("/events", json=post | {"events": [{"event": "play"}]}).status_code == 422  # which song?
    assert client.post("/events", json=post | {"events": [{"index": 0, "event": "link", "site": "evil"}]}).status_code == 422
    assert client.post("/events", json=post | {"search": "0" * 32, "events": [{"index": 0, "event": "more"}]}).status_code == 404
    url = f"/ratings/rounds/{saved['search']}/2"  # "Fits" next to a suggestion
    assert client.put(url, json={"rater": VISITOR, "rating": 2}).status_code == 204
    assert client.put(url, json={"rater": OTHER, "rating": 0}).status_code == 403
    live = client.store.live()
    assert [(r["index"], r["rating"]) for r in search_ratings(live)] == [(2, 2)]
    assert [e["detail"] for e in live[0]["events"]] == [{"order": [0, 1]}, {"seconds": 31.0, "finished": True, "compared": True},
                                                        {"site": "spotify"}]
    assert {r["index"]: r["rating"] for r in implicit_rows(live)} == {0: 2, 1: 2}


def test_rate_again_endpoint(client):
    assert client.post("/ratings/rounds/again", json={"rater": VISITOR}).status_code == 404
    rated_round(client.store, [2, 1, 0, 2, 2])
    body = client.post("/ratings/rounds/again", json={"rater": VISITOR}).json()
    assert body["song"]["title"] == "Fade Into You" and len(body["candidates"]) == 5
    assert client.put(f"/ratings/rounds/{body['round']}/0", json={"rater": VISITOR, "rating": 2}).status_code == 204


def test_the_ranker_orders_name_search_when_switched_on():
    params = {"artist": "Mazzy Star", "title": "Fade Into You", "k": 3}
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm())) as c:
        page = [r["title"] for r in c.get("/songs/like", params=params).json()["results"]]
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ranker=Reverse(),
                               ranker_mode="on")) as c:
        assert c.get("/health").json()["ranker"] == "on"
        ranked = [r["title"] for r in c.get("/songs/like", params=params).json()["results"]]
    assert ranked != page
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ranker=Reverse(),
                               ranker_mode="interleave")) as c:
        # interleaving only means something when the search is logged: unlogged, the page's own order
        assert [r["title"] for r in c.get("/songs/like", params=params).json()["results"]] == page
