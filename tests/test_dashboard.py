"""The private dashboard: its numbers (dashboard.py) and who may see them (admin.py)."""

import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from test_names import FakeLastFm, FakeLookup

from more_like_this import dashboard
from more_like_this.api import create_app
from more_like_this.metabrainz import Details, Song
from more_like_this.ratings import Candidate, RatingStore

ME = "0f8e4c1a-2b3d-4e5f-8a9b-0c1d2e3f4a5b"
FRIEND = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"
GENRES = {"q1": ["dream pop", "shoegaze"], "q2": ["k-pop"], "a": ["indie rock"], "b": ["hip hop"], "c": []}


def at(day: int, hour: int = 12) -> float:
    return datetime(2026, 12, day, hour, tzinfo=UTC).timestamp()


def features(shown, found_by=("songs",), same_artist=False):
    return {"shown": shown, "found_by": list(found_by), "ranks": {}, "same_artist": same_artist}


def make_round(store, rater, query, ratings, kind="rate", when=None):
    """A round for `query` (mbid, title, artist) whose candidates get `ratings`: [(mbid, title, rating, shown)]."""
    when = at(1) if when is None else when
    cands = [Candidate(Song(m, t, f"Artist {t}"), features(shown)) for m, t, _, shown in ratings]
    round_id = store.new_round(rater, Song(*query), None, cands, kind=kind)
    for i, (_, _, rating, _) in enumerate(ratings):
        if rating is not None:
            store.rate(round_id, rater, i, rating)
    store.db.execute("UPDATE ratings SET rated = ? WHERE round_id = ?", (when, round_id))
    store.db.execute("UPDATE rounds SET created = ? WHERE id = ?", (when, round_id))
    store.db.commit()
    return round_id


@pytest.fixture
def store():
    s = RatingStore(":memory:")
    make_round(s, ME, ("q1", "Fade Into You", "Mazzy Star"),
               [("a", "Alpha", 2, 1), ("b", "Beta", 0, 2), ("c", "Gamma", 1, None), ("d", "Delta", None, 3)], when=at(1))
    make_round(s, ME, ("q2", "Dynamite", "BTS"), [("a", "Alpha", 2, 1), ("b", "Beta", 2, 2)], when=at(3, 23))
    make_round(s, FRIEND, ("q1", "Fade Into You", "Mazzy Star"), [("a", "Alpha", 1, 1)], when=at(2))
    make_round(s, ME, ("q3", "Untouched", "Nobody"), [("a", "Alpha", None, 1)], when=at(3))
    yield s
    s.close()


def test_totals_and_days(store):
    s = dashboard.summarize(dashboard.collect(store.db), GENRES, now=at(4))
    t = s["totals"]
    assert (t["n"], t["fits"], t["sort_of"], t["doesnt"]) == (6, 3, 2, 1)
    assert t["songs"] == 2 and t["suggestions"] == 3  # Fade Into You twice is one song; Alpha thrice one suggestion
    assert (t["rounds"], t["rounds_finished"], t["rounds_unrated"]) == (3, 2, 1)
    assert t["days_active"] == 3 and t["streak"] == 3 and t["longest_streak"] == 3
    assert t["best_day"] == {"date": "2026-12-01", "n": 3} and t["raters"] == 2
    assert [d["date"] for d in s["by_day"]] == ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
    assert [d["cumulative"] for d in s["by_day"]] == [3, 4, 6, 6]
    assert [d["songs"] for d in s["by_day"]] == [1, 0, 1, 0]
    assert s["by_hour"][12] == 4 and s["by_hour"][23] == 2


def test_days_follow_the_viewers_time_zone(store):
    s = dashboard.summarize(dashboard.collect(store.db), GENRES, tz_minutes=120, now=at(4))
    assert s["by_day"][-2]["n"] == 0 and s["by_day"][-1] == {**s["by_day"][-1], "date": "2026-12-04", "n": 2}
    assert s["by_hour"][1] == 2  # 23:00 UTC is 01:00 two hours east


def test_one_rater(store):
    s = dashboard.summarize(dashboard.collect(store.db), GENRES, rater=FRIEND, now=at(4))
    assert s["totals"]["n"] == 1 and s["songs"][0]["raters"] == ["Rater 2"]
    assert [r["label"] for r in s["raters"]] == ["Rater 1", "Rater 2"]  # everyone stays listed, in order of starting


def test_genre_families_and_tables(store):
    s = dashboard.summarize(dashboard.collect(store.db), GENRES, now=at(4))
    families = {f["family"]: f for f in s["families"]}
    assert families["Indie and Alternative"]["songs"] == 1 and families["K-Pop"]["songs"] == 1
    assert families["Indie and Alternative"]["fits"] == 2 and families["Indie and Alternative"]["sort_of"] == 1  # Alpha
    assert families["Hip-Hop"]["n"] == 2 and families["Other"]["n"] == 1  # Gamma: no genres on MusicBrainz
    assert len(dashboard.FAMILY_ORDER) == len(set(dashboard.FAMILY_ORDER))
    fade = next(x for x in s["songs"] if x["title"] == "Fade Into You")
    assert (fade["n"], fade["of"], fade["rounds"], fade["raters"]) == (4, 5, 2, ["Rater 1", "Rater 2"])
    alpha = next(x for x in s["suggestions"] if x["title"] == "Alpha")
    assert (alpha["n"], alpha["fits"], alpha["sort_of"]) == (3, 2, 1) and alpha["for"] == ["Fade Into You", "Dynamite"]
    assert s["top_genres"]["suggestions"][0]["songs"] == 1
    place1 = next(p for p in s["by_place"] if p["place"] == "1")
    assert place1["n"] == 3 and next(p for p in s["by_place"] if p["place"] == "Below 10")["n"] == 1
    assert s["health"]["genres_missing"] == 0 and s["health"]["no_genres"] == 1


def test_songs_without_genres_yet_are_counted_apart(store):
    s = dashboard.summarize(dashboard.collect(store.db), {}, now=at(4))
    assert {f["family"]: f["n"] for f in s["families"]}[dashboard.NO_GENRES] == 6
    assert s["health"]["genres_missing"] == 5  # q1, q2, a, b, c


def test_rated_again_is_compared_with_the_first_time():
    s = RatingStore(":memory:")
    first = make_round(s, ME, ("q1", "Song", "Band"), [(str(i), f"S{i}", i % 3, None) for i in range(5)], when=at(1))
    again, _, cands = s.again(ME, after_days=0)
    for c in cands:
        old = int(c["title"][1:]) % 3
        s.rate(again, ME, c["index"], old if c["title"] != "S0" else 2)  # S0: 0 the first time, 2 now
    got = dashboard.summarize(dashboard.collect(s.db), {}, now=at(4))["consistency"]
    assert got == {"pairs": 5, "same": 4, "one_apart": 0, "opposite": 1, "agreement": 0.8}
    assert first


def test_pool_progress_counts_songs_looked_up_on_the_rating_page(store):
    pool = [{"mbid": "q2", "key": "x", "family": "K-Pop", "title": "Dynamite", "artist": "BTS"},
            {"mbid": "zz", "key": "y", "family": "K-Pop", "title": "Next Level", "artist": "aespa"},
            {"mbid": "q9", "key": "z", "family": "Jazz", "title": "So What", "artist": "Miles Davis"}]
    s = dashboard.summarize(dashboard.collect(store.db), GENRES, rating_pool=pool, now=at(4))
    assert s["pool"]["rated"] == 1 and s["pool"]["songs"] == 3
    assert [f["family"] for f in s["pool"]["families"]] == ["K-Pop", "Jazz"]  # the families' usual order
    nxt = {f["family"]: f for f in s["rate_next"]}
    assert [p["title"] for p in nxt["K-Pop"]["picks"]] == ["Next Level"]  # Dynamite is rated already
    assert nxt["K-Pop"]["songs"] == 1 and nxt["K-Pop"]["need"] == dashboard.TARGET_SONGS - 1
    assert nxt["Jazz"]["picks"][0]["mbid"] == "q9" and "Other" not in nxt
    order = [f["family"] for f in s["rate_next"]]
    assert order.index("Jazz") < order.index("K-Pop")  # no songs yet comes before one song


def test_streaks():
    assert dashboard.streaks([], "2026-12-05") == (0, 0)
    assert dashboard.streaks(["2026-12-01", "2026-12-02", "2026-12-04"], "2026-12-05") == (1, 2)
    assert dashboard.streaks(["2026-12-01", "2026-12-02"], "2026-12-05") == (0, 2)  # broken: nothing since the 2nd


def test_genre_book_fills_and_keeps_what_it_found(tmp_path):
    path = tmp_path / "genres.json"
    book = dashboard.GenreBook(path)
    asked = []

    def details(mbids):
        asked.append(mbids)
        return {m: Details(None, ["dream pop"]) for m in mbids if m != "unknown"}

    assert book.fill(details, {"a", "b", "unknown", None}, batch=2) == 3 and len(asked) == 2
    again = dashboard.GenreBook(path)
    assert again.genres == {"a": ["dream pop"], "b": ["dream pop"], "unknown": []}
    assert again.fill(details, {"a", "unknown"}) == 0 and len(asked) == 2  # nothing asked twice


def test_family_of_genres():
    assert dashboard.family(None) == dashboard.NO_GENRES
    assert dashboard.family([]) == "Other"
    assert dashboard.family(["k-pop", "pop"]) == "K-Pop"


def test_csv_has_every_rating(store):
    rows = dashboard.csv_rows(dashboard.collect(store.db), GENRES)
    assert len(rows) == 6 and all(len(r) == len(dashboard.CSV_COLUMNS) for r in rows)
    assert rows[0][1] == "Rater 1" and rows[0][10] in {"fits", "sort of", "doesn't fit"}


# ---------------------------------------------------------------------------
# Who may see it


@pytest.fixture
def client(store, tmp_path, monkeypatch):
    monkeypatch.delenv("MLT_ADMIN_TOKEN", raising=False)
    app = create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ranker_mode="off", ratings=store, rating_pool=[])
    with TestClient(app) as c:
        app.state.genre_book = dashboard.GenreBook(tmp_path / "genres.json")
        yield c


def test_the_page_is_a_shell_that_search_engines_skip(client):
    page = client.get("/admin")
    assert page.status_code == 200 and "/admin/admin.js" in page.text
    assert "noindex" in page.headers["x-robots-tag"] and "noindex" in page.text
    assert client.get("/admin/admin.js").status_code == 200 and client.get("/admin/admin.css").status_code == 200
    assert client.get("/admin/secrets.txt").status_code == 404


def test_numbers_only_on_this_computer_without_a_token(client):
    assert client.get("/admin/api/stats").status_code == 403  # the test client isn't 127.0.0.1


def test_numbers_with_the_token(client, monkeypatch):
    monkeypatch.setenv("MLT_ADMIN_TOKEN", "s3cret")
    assert client.get("/admin/api/stats").status_code == 401
    assert client.get("/admin/api/stats", headers={"Authorization": "Bearer nope"}).status_code == 401
    ok = client.get("/admin/api/stats", headers={"Authorization": "Bearer s3cret"}, params={"tz": 60})
    assert ok.status_code == 200 and ok.json()["totals"]["n"] == 6 and ok.headers["cache-control"] == "no-store"
    csv = client.get("/admin/api/ratings.csv", headers={"Authorization": "Bearer s3cret"})
    assert csv.status_code == 200 and csv.text.lstrip("﻿").startswith("rated_at,rater")
    fetched = client.post("/admin/api/genres", headers={"Authorization": "Bearer s3cret"})
    assert fetched.status_code == 200 and fetched.json() == {"fetched": 5, "missing": 0}


def test_local_requests_pass_but_not_through_a_proxy(client):
    local = TestClient(client.app, client=("127.0.0.1", 50000))
    assert local.get("/admin/api/stats").status_code == 200
    assert local.get("/admin/api/stats", headers={"X-Forwarded-For": "203.0.113.9"}).status_code == 403


# ---------------------------------------------------------------------------
# Quality and detail


def quality_round(store, query, answers, when):
    """A rating-page round whose top 10 got `answers` (place 1 first) and one extra song got a 0."""
    ratings = [(f"m{query}{i}", f"T{query}{i}", a, i + 1) for i, a in enumerate(answers)]
    return make_round(store, ME, (f"q{query}", f"Song {query}", "Band"), [*ratings, (f"x{query}", f"X{query}", 0, None)],
                      when=when)


def test_quality_of_the_top_10_per_round_and_over_time():
    s = RatingStore(":memory:")
    for n in range(12):
        quality_round(s, n, [2, 2, 1, 0, 0] if n < 6 else [0, 0, 1, 2, 2], at(1, n))
    make_round(s, ME, ("q99", "Few", "Band"), [("a", "A", 2, 1)], when=at(2))  # too few rated in its top 10
    q = dashboard.summarize(dashboard.collect(s.db), {}, now=at(4))["quality"]
    assert len(q["rounds"]) == 12 and q["rounds"][0]["key"] == "band|song 0"
    assert q["top"]["fit_share"] == 0.4 and q["below"]["fit_share"] == 0
    assert q["rounds"][0]["ndcg"] == 1 and q["rounds"][-1]["ndcg"] < 1  # best songs first, then last
    assert q["recent"]["rounds"] == 10 and q["before"]["rounds"] == 2
    assert q["rounds"][-1]["rolling"] == 0.4  # the last 10 rounds' answers pooled
    assert len(q["versions"]) == 1 and q["versions"][0]["rounds"] == 12 and q["versions"][0]["changed"] == {}


def test_a_new_settings_version_says_what_changed():
    s = RatingStore(":memory:")
    quality_round(s, 1, [2, 2, 2, 2, 2], at(1))
    second = quality_round(s, 2, [0, 0, 0, 0, 0], at(2))
    settings = json.loads(s.db.execute("SELECT settings FROM rounds WHERE id = ?", (second,)).fetchone()[0])
    s.db.execute("UPDATE rounds SET settings = ? WHERE id = ?", (json.dumps({**settings, "PER_ARTIST": 3}), second))
    versions = dashboard.summarize(dashboard.collect(s.db), {}, now=at(4))["quality"]["versions"]
    assert [v["version"] for v in versions] == ["Settings 1", "Settings 2"]
    assert versions[1]["changed"] == {"PER_ARTIST": [settings["PER_ARTIST"], 3]}
    assert versions[0]["top"]["fit_share"] == 1 and versions[1]["top"]["fit_share"] == 0


def test_margin_of_error():
    assert dashboard.margin(None, 0) is None
    assert round(dashboard.margin(0.5, 100), 3) == 0.098
    assert dashboard.margin(1.0, 10) > 0  # never claims to be exact


def test_song_detail_shows_every_suggestion_in_page_order(store):
    data = dashboard.collect(store.db)
    d = dashboard.song_detail(store.db, data, GENRES, "mazzy star|fade into you")
    assert d["title"] == "Fade Into You" and d["family"] == "Indie and Alternative" and len(d["rounds"]) == 2
    mine = next(r for r in d["rounds"] if r["rater"] == "Rater 1")
    assert [c["title"] for c in mine["suggestions"]] == ["Alpha", "Beta", "Delta", "Gamma"]  # by place, then the rest
    assert [c["rating"] for c in mine["suggestions"]] == [2, 0, None, 1]
    assert mine["rated"] == 3 and mine["candidates"] == 4 and mine["top"]["n"] == 2
    assert dashboard.song_detail(store.db, data, GENRES, "nobody|nothing") is None


def test_suggestion_detail_lists_every_rating(store):
    d = dashboard.suggestion_detail(dashboard.collect(store.db), GENRES, "artist alpha|alpha")
    assert d["n"] == 3 and d["fits"] == 2 and d["family"] == "Indie and Alternative"
    assert [r["for_title"] for r in d["ratings"]] == ["Dynamite", "Fade Into You", "Fade Into You"]  # newest first
    assert d["ratings"][0]["for_key"] == "bts|dynamite"


def test_detail_endpoint(client, monkeypatch):
    monkeypatch.setenv("MLT_ADMIN_TOKEN", "s3cret")
    auth = {"Authorization": "Bearer s3cret"}
    song = client.get("/admin/api/detail", params={"kind": "song", "key": "bts|dynamite"}, headers=auth)
    assert song.status_code == 200 and song.json()["rounds"][0]["rated"] == 2
    assert client.get("/admin/api/detail", params={"kind": "suggestion", "key": "artist beta|beta"},
                      headers=auth).json()["n"] == 2
    assert client.get("/admin/api/detail", params={"kind": "song", "key": "x|y"}, headers=auth).status_code == 404
    assert client.get("/admin/api/detail", params={"kind": "song", "key": "bts|dynamite"}).status_code == 401
