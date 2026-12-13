"""The ranking tools: a split that never moves, error bars, agreement, and a ranker that can learn."""

import random

from more_like_this.metabrainz import Song
from more_like_this.ranking import (
    agreement,
    by_song,
    cluster_bootstrap,
    cross_validate,
    feature_names,
    features,
    matrix,
    models,
    page_order,
    random_measures,
    round_measures,
    rounds_of,
    song_key,
    split_of,
)
from more_like_this.ratings import Candidate, RatingStore


def test_split_is_fixed_shares_versions_and_holds_out_about_a_third():
    a = {"artist": "Dolly Parton", "title": "Jolene"}
    assert split_of(a) == split_of(dict(a)) == split_of({"artist": "Dolly Parton", "title": "Jolene - 2007 Remaster"})
    assert song_key({"artist": "Cássia Eller!", "title": "Malandragem"}) == song_key(
        {"artist": "cassia eller", "title": "Malandragem"})
    test = sum(split_of({"artist": f"Artist {i}", "title": f"Song {i}"}) == "test" for i in range(2000))
    assert 0.25 < test / 2000 < 0.35


def row(round_id, rating, shown=None, ranks=None, rater="r1", song=("A", "T"), title=None, listeners=None):
    ranks = ranks or {}
    return {"round": round_id, "rater": rater, "song": {"artist": song[0], "title": song[1], "style": None},
            "artist": "X", "title": title or f"{round_id}-{rating}-{shown}", "rating": rating,
            "features": {"shown": shown, "found_by": list(ranks), "ranks": ranks, "listeners": listeners,
                         "score": None, "same_artist": False, "query_style": None}}


def test_round_measures_judge_the_top_against_every_rated_song():
    rated = [row("a", 0, 1), row("a", 2, 2), row("a", 2, None)]
    m = round_measures(page_order(rated), rated)
    assert m["fits"] == 0.5 and m["mean"] == 1 and 0 < m["ndcg"] < 1
    assert round_measures(page_order(rated[:1]), rated[:1]) is None  # nothing fits: can't judge an order
    best = round_measures(sorted(rated, key=lambda r: -r["rating"]), rated)
    assert best["ndcg"] == 1
    assert 0 < random_measures(rated)["ndcg"] < 1


def test_cluster_bootstrap_resamples_songs():
    same = cluster_bootstrap({"s1": [0.5, 0.5], "s2": [0.5]})
    assert same["mean"] == same["low"] == same["high"] == 0.5 and same["songs"] == 2 and same["n"] == 3
    spread = cluster_bootstrap({f"s{i}": [i % 2] for i in range(40)})
    assert spread["low"] < 0.5 < spread["high"]
    assert cluster_bootstrap({})["mean"] is None
    rounds = {"a": [row("a", 2)], "b": [row("b", 2, song=("B", "U"))]}
    assert sorted(by_song({"a": 1.0, "b": None}, rounds)) == [song_key({"artist": "A", "title": "T"})]


def test_agreement_pairs_two_people_rating_the_same_suggestion():
    rows = [row("a", 2, rater="r1", title="Same"), row("b", 1, rater="r2", title="Same"),
            row("a", 0, rater="r1", title="Other"), row("b", 0, rater="r2", title="Other"),
            row("a", 2, rater="r1", title="Only one")]
    got = agreement(rows)
    assert got["pairs"] == 2 and got["exact"] == 0.5 and got["close"] == 1
    assert agreement(rows[:1])["pairs"] == 0


def test_features_match_their_names():
    r = row("a", 2, ranks={"songs": 2, "listenbrainz": 1}, listeners=1000)
    f = dict(zip(feature_names(), features(r)))
    assert len(features(r)) == len(feature_names())
    assert f["rr_songs"] == 0.5 and f["in_style"] == 0 and f["lists"] == 2 and f["no_listeners"] == 0


def synthetic(n_songs=30, seed=0) -> list[dict]:
    """Rounds where a suggestion fits exactly when the similar-songs list found it, while the
    page's order ignores that: a model should learn it and beat the page."""
    rng = random.Random(seed)
    rows = []
    for s in range(n_songs):
        for c in range(14):
            in_songs = rng.random() < 0.5
            ranks = {"songs": rng.randint(1, 30)} if in_songs else {"listenbrainz": rng.randint(1, 30)}
            rows.append(row(f"round{s}", 2 if in_songs else 0, shown=c + 1 if c < 10 else None, ranks=ranks,
                            song=(f"Artist {s}", f"Song {s}"), title=f"cand{c}"))
    return rows


def test_ranker_learns_what_makes_a_song_fit_and_beats_the_page():
    rows = synthetic()
    rounds = rounds_of(rows)
    for name, make in models().items():
        judged = cross_validate(rows, make)
        assert len(judged) == len(rounds)
        model = sum(m["ndcg"] for m in judged.values()) / len(judged)
        page = sum(round_measures(page_order(r), r)["ndcg"] for r in rounds.values()) / len(rounds)
        assert model > 0.99 > page, name
    weights = models()["logistic"]().fit(*matrix(rows)).weights()
    assert max(weights, key=lambda n: abs(weights[n])) in {"in_songs", "rr_songs", "in_listenbrainz", "rr_listenbrainz"}


def test_store_rows_feed_the_ranking_tools(tmp_path):
    store = RatingStore(tmp_path / "r.sqlite3")
    feats = {"shown": 1, "found_by": ["songs"], "ranks": {"songs": 1}, "listeners": 5, "score": 0.3,
             "same_artist": False, "query_style": None}
    round_id = store.new_round("r1", Song("q", "Jolene", "Dolly Parton", "dp"), None,
                               [Candidate(Song("c", "Coat of Many Colors", "Dolly Parton", "dp"), feats)])
    store.rate(round_id, "r1", 0, 2)
    rows = store.rated()
    store.close()
    assert features(rows[0])[feature_names().index("score")] == 0.3
    assert round_measures(page_order(rows), rows)["fits"] == 1
