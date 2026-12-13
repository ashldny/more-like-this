"""Ratings: people say whether suggestions fit, the answer key that genre overlap only stands in for.

On the rating page (web/rate.html) someone picks a song they know and rates a round of songs
the app might suggest for it: fits (2), sort of (1) or doesn't fit (0). A round holds:
  - the page's current top 10, so ratings measure what people actually see, and
  - a few songs each list ranks just below that (ROUND_EXTRAS), so a model trained on the
    ratings later also learns about songs the current order leaves out,
shuffled, without saying which list found each one, so that doesn't sway the rating.

Each candidate is saved with what the app knew about it when it was rated (its features:
which lists found it and at what rank, its place on the page, how well known it is), so the
ratings can later tune the settings in names.py or train a ranking model. Nothing about the
person is kept: a rater is a random id their browser makes up, so one person's ratings can be
told apart (and only they can change them), not who they are.

Two more kinds of round share the same tables:
  - "again": a round someone rated a few days ago, shown to them once more (same songs, new
    shuffle), to measure how consistent their own ratings are (ranking.self_agreement);
  - "live": a search on the main page, saved with the songs it showed and what was done with
    them (plays, link clicks, "More like this", and "Fits" / "Doesn't fit" clicked next to a
    song): see feedback.py. Only when the browser sends its random id, and never when it asks not
    to be tracked. Ratings made there are kept apart (live(), not rated()): the person saw the
    app's order and chose what to rate, so they train models but never judge them.

Songs to rate come from the rating pool (pool.py) or whatever the rater types. Databases from before
that also hold a my_songs table, from the lists raters used to paste or upload: no longer used.

Kept in an SQLite file: data/ratings.sqlite3 (git-ignored), or MLT_RATINGS_DB.
"""

import json
import math
import os
import random
import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from . import names as names_module
from .listens import song_key
from .metabrainz import Song
from .names import SOURCES, Update, artist_family, same_song
from .paths import DATA_DIR

ROUND_SHOWN = 10  # the page's top 10
ROUND_EXTRAS = 10  # plus this many more, taken in turn from the lists' next-best songs (4 before 2026-12-13)
RATINGS = {0: "doesn't fit", 1: "sort of", 2: "fits"}
KINDS = ("rate", "again", "live")
AGAIN_AFTER_DAYS = 3  # a round comes back to be rated again after this long, once its songs are half forgotten
AGAIN_MIN_RATED = 5  # ...when at least this many of its songs were rated
EVENTS = ("shown", "play", "link", "more")

SCHEMA = """
CREATE TABLE IF NOT EXISTS rounds (
    id TEXT PRIMARY KEY,
    rater TEXT NOT NULL,
    created REAL NOT NULL,
    song TEXT NOT NULL,      -- JSON: the song looked up (mbid, title, artist, year, style)
    settings TEXT NOT NULL,  -- JSON: names.py settings when the round was made
    kind TEXT NOT NULL DEFAULT 'rate',  -- rate, again or live: see the top of this file
    of TEXT                  -- for "again": the round it repeats
);
CREATE TABLE IF NOT EXISTS candidates (
    round_id TEXT NOT NULL REFERENCES rounds(id),
    idx INTEGER NOT NULL,    -- its place in the shuffled round
    mbid TEXT,
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    features TEXT NOT NULL,  -- JSON: see features()
    PRIMARY KEY (round_id, idx)
);
CREATE TABLE IF NOT EXISTS ratings (
    round_id TEXT NOT NULL,
    idx INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK (rating IN (0, 1, 2)),
    rated REAL NOT NULL,
    PRIMARY KEY (round_id, idx),
    FOREIGN KEY (round_id, idx) REFERENCES candidates(round_id, idx)
);
CREATE TABLE IF NOT EXISTS events (  -- what was done with a live search's songs
    round_id TEXT NOT NULL REFERENCES rounds(id),
    idx INTEGER,             -- the candidate; NULL for an event about the whole list ("shown")
    event TEXT NOT NULL,     -- shown, play, link or more: see feedback.py
    detail TEXT NOT NULL,    -- JSON, e.g. {"seconds": 24.1, "finished": false} for a play
    at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS events_round ON events(round_id);
"""


def default_path() -> Path:
    return Path(os.environ.get("MLT_RATINGS_DB") or DATA_DIR / "ratings.sqlite3")


@dataclass
class Candidate:
    song: Song
    features: dict


def settings() -> dict:
    """The names.py settings that shape suggestions, saved with each round."""
    keys = ["SONG_LIFT", "ARTIST_LIFT", "ARTIST_OFFSET", "STYLE_OFFSET", "PER_ARTIST", "OWN_ARTIST", "RRF_K"]
    return {k: getattr(names_module, k) for k in keys}


def list_ranks(update: Update) -> tuple[dict[str, dict[str, int]], dict[str, Song]]:
    """Each suggestion's rank in every list that found it (same_song key -> {list: rank}), and the
    songs by key."""
    query = same_song(update.song)
    ranks: dict[str, dict[str, int]] = {}
    songs: dict[str, Song] = {}
    for source in SOURCES:
        rank = 0
        for s in update.answers.get(source, []):
            key = same_song(s)
            if key == query or source in ranks.get(key, {}):
                continue
            rank += 1
            ranks.setdefault(key, {})[source] = rank
            songs.setdefault(key, s)
    return ranks, songs


def describe(update: Update, s: Song, ranks: dict[str, int], shown: int | None, heard=None) -> dict:
    """What the app knew about one suggestion: saved with it, and what ranking.features reads.
    heard: the suggestion as measured by AcousticBrainz (a names.Popular from update.pool), if it was."""
    return {
        "shown": shown,  # its place on the page, or None: not in the top ROUND_SHOWN
        "found_by": [src for src in SOURCES if src in ranks],
        "ranks": ranks,  # its rank in each list that found it
        "listeners": s.listeners or None,  # ListenBrainz users who played it (when the list said)
        "score": s.score or None,  # the similar-songs list's score after lift
        "same_artist": artist_family(s.artist) == artist_family(update.song.artist),
        "query_style": update.style,
        "sound": heard.sound if heard else None,  # how alike it and the song sound (-1 to 1), when known
        "vibes": heard.vibes if heard else {},  # energy, valence...: see acousticbrainz.py
    }


def round_candidates(update: Update, rng: random.Random | None = None) -> list[Candidate]:
    """The songs to rate for one looked-up song: the page's top ROUND_SHOWN, then ROUND_EXTRAS
    more taken in turn from each list's best songs not already in, shuffled."""
    ranks, songs = list_ranks(update)
    picked: list[str] = []
    shown: dict[str, int] = {}
    for place, p in enumerate(update.results[:ROUND_SHOWN], 1):
        key = same_song(p.song)
        shown[key] = place
        songs[key] = p.song
        picked.append(key)
    queues = {source: [k for k, r in sorted(((k, r[source]) for k, r in ranks.items() if source in r),
                                            key=lambda kr: kr[1]) if k not in shown]
              for source in SOURCES}
    while len(picked) < len(shown) + ROUND_EXTRAS and any(queues.values()):
        for source in SOURCES:
            while queues[source] and queues[source][0] in picked:
                queues[source].pop(0)
            if queues[source] and len(picked) < len(shown) + ROUND_EXTRAS:
                picked.append(queues[source].pop(0))

    measured = {same_song(p.song): p for p in update.pool}  # how they sound, from AcousticBrainz
    out = [Candidate(songs[key], describe(update, songs[key], ranks.get(key, {}), shown.get(key), measured.get(key)))
           for key in picked]
    (rng or random.Random()).shuffle(out)
    return out


class RatingStore:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        if str(path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), check_same_thread=False)
        self.db.execute("PRAGMA foreign_keys = ON")
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(rounds)")}
        if columns and "kind" not in columns:  # a database from before "again" and "live" rounds
            with self.db:
                self.db.execute("ALTER TABLE rounds ADD COLUMN kind TEXT NOT NULL DEFAULT 'rate'")
                self.db.execute("ALTER TABLE rounds ADD COLUMN of TEXT")
        self.db.executescript(SCHEMA)
        self.lock = threading.Lock()  # one writer at a time: the API answers from several threads

    def new_round(self, rater: str, song: Song, style: str | None, candidates: list[Candidate],
                  kind: str = "rate") -> str:
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}")
        round_id = uuid.uuid4().hex
        about = {"mbid": song.mbid or None, "title": song.title, "artist": song.artist, "year": song.year,
                 "style": style}
        with self.lock, self.db:
            self.db.execute("INSERT INTO rounds VALUES (?, ?, ?, ?, ?, ?, NULL)",
                            (round_id, rater, time.time(), json.dumps(about), json.dumps(settings()), kind))
            self.db.executemany("INSERT INTO candidates VALUES (?, ?, ?, ?, ?, ?)", [
                (round_id, i, c.song.mbid or None, c.song.title, c.song.artist, json.dumps(c.features))
                for i, c in enumerate(candidates)])
        return round_id

    def add_sounds(self, round_id: str, measured: list) -> None:
        """Add how a round's songs sound to what's saved about them (names.Popular from update.pool):
        AcousticBrainz takes seconds, so this comes after the round has been shown."""
        heard = {same_song(p.song): p for p in measured}
        with self.lock, self.db:
            rows = self.db.execute("SELECT idx, title, artist, features FROM candidates WHERE round_id = ?",
                                   (round_id,)).fetchall()
            for idx, title, artist, features in rows:
                p = heard.get(same_song(Song("", title, artist)))
                if p:
                    features = json.dumps(json.loads(features) | {"sound": p.sound, "vibes": p.vibes})
                    self.db.execute("UPDATE candidates SET features = ? WHERE round_id = ? AND idx = ?",
                                    (features, round_id, idx))

    def again(self, rater: str, rng: random.Random | None = None,
              after_days: float = AGAIN_AFTER_DAYS) -> tuple[str, dict, list[dict]] | None:
        """A round this rater rated at least after_days ago, made again with its songs reshuffled,
        so they can rate them once more without looking at their old answers. Oldest first; each
        round comes back once. Returns (new round id, the song, its candidates), or None when no
        round is old enough yet."""
        cutoff = time.time() - after_days * 86400
        with self.lock, self.db:
            row = self.db.execute("""
                SELECT r.id, r.song, r.settings FROM rounds r
                WHERE r.rater = ? AND r.kind = 'rate'
                  AND NOT EXISTS (SELECT 1 FROM rounds a WHERE a.of = r.id)
                  AND (SELECT COUNT(*) FROM ratings x WHERE x.round_id = r.id) >= ?
                  AND (SELECT MAX(x.rated) FROM ratings x WHERE x.round_id = r.id) <= ?
                ORDER BY r.created LIMIT 1""", (rater, AGAIN_MIN_RATED, cutoff)).fetchone()
            if row is None:
                return None
            old, song, saved = row
            cands = self.db.execute("SELECT mbid, title, artist, features FROM candidates WHERE round_id = ? "
                                    "ORDER BY idx", (old,)).fetchall()
            (rng or random.Random()).shuffle(cands)
            round_id = uuid.uuid4().hex
            self.db.execute("INSERT INTO rounds VALUES (?, ?, ?, ?, ?, 'again', ?)",
                            (round_id, rater, time.time(), song, saved, old))
            self.db.executemany("INSERT INTO candidates VALUES (?, ?, ?, ?, ?, ?)",
                                [(round_id, i, *c) for i, c in enumerate(cands)])
        return round_id, json.loads(song), [{"index": i, "mbid": c[0], "title": c[1], "artist": c[2]}
                                            for i, c in enumerate(cands)]

    def log(self, round_id: str, visitor: str, events: list[tuple[int | None, str, dict]]) -> None:
        """Save what was done with a live search's songs: (candidate index or None, event, detail).
        KeyError: no such live search or candidate; PermissionError: it's someone else's."""
        with self.lock, self.db:
            row = self.db.execute("SELECT rater, kind FROM rounds WHERE id = ?", (round_id,)).fetchone()
            if row is None or row[1] != "live":
                raise KeyError(round_id)
            if row[0] != visitor:
                raise PermissionError(round_id)
            count = self.db.execute("SELECT COUNT(*) FROM candidates WHERE round_id = ?", (round_id,)).fetchone()[0]
            for idx, event, _ in events:
                if event not in EVENTS:
                    raise ValueError(f"event must be one of {EVENTS}")
                if idx is not None and not 0 <= idx < count:
                    raise KeyError(idx)
            now = time.time()
            self.db.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                                [(round_id, idx, event, json.dumps(detail), now) for idx, event, detail in events])

    def live(self) -> list[dict]:
        """Every live search with its candidates and what was done with them, oldest first:
        {"round", "rater", "created", "song", "settings", "candidates": [{"index", "mbid", "title",
        "artist", "features", "rating": 0-2 or None}], "events": [{"index", "event", "detail", "at"}]}."""
        rounds = self.db.execute("SELECT id, rater, created, song, settings FROM rounds WHERE kind = 'live' "
                                 "ORDER BY created").fetchall()
        out = []
        for round_id, rater, created, song, saved in rounds:
            cands = self.db.execute("SELECT idx, mbid, title, artist, features, rating FROM candidates "
                                    "LEFT JOIN ratings USING (round_id, idx) WHERE round_id = ? ORDER BY idx",
                                    (round_id,)).fetchall()
            events = self.db.execute("SELECT idx, event, detail, at FROM events WHERE round_id = ? ORDER BY at, rowid",
                                     (round_id,)).fetchall()
            out.append({"round": round_id, "rater": rater, "created": created, "song": json.loads(song),
                        "settings": json.loads(saved),
                        "candidates": [{"index": c[0], "mbid": c[1], "title": c[2], "artist": c[3],
                                        "features": json.loads(c[4]), "rating": c[5]} for c in cands],
                        "events": [{"index": e[0], "event": e[1], "detail": json.loads(e[2]), "at": e[3]}
                                   for e in events]})
        return out

    def rate(self, round_id: str, rater: str, index: int, rating: int | None) -> None:
        """Save (or change) one rating; None takes it back. KeyError: no such round or song in
        it; PermissionError: the round is someone else's."""
        if rating is not None and rating not in RATINGS:
            raise ValueError(f"rating must be one of {sorted(RATINGS)}")
        with self.lock, self.db:
            row = self.db.execute("SELECT rater FROM rounds WHERE id = ?", (round_id,)).fetchone()
            if row is None or not self.db.execute(
                    "SELECT 1 FROM candidates WHERE round_id = ? AND idx = ?", (round_id, index)).fetchone():
                raise KeyError(round_id)
            if row[0] != rater:
                raise PermissionError(round_id)
            if rating is None:
                self.db.execute("DELETE FROM ratings WHERE round_id = ? AND idx = ?", (round_id, index))
            else:
                self.db.execute("INSERT INTO ratings VALUES (?, ?, ?, ?) ON CONFLICT (round_id, idx) "
                                "DO UPDATE SET rating = excluded.rating, rated = excluded.rated",
                                (round_id, index, rating, time.time()))

    def song_rounds(self, rater: str) -> dict[str, dict]:
        """Every song this rater has rated something for on the rating page (song_key -> its round: "round",
        "song", "rated": how many of its "of" suggestions). With several rounds, the one rated most."""
        rows = self.db.execute("""
            SELECT r.id, r.song, (SELECT COUNT(*) FROM ratings x WHERE x.round_id = r.id),
                   (SELECT COUNT(*) FROM candidates c WHERE c.round_id = r.id)
            FROM rounds r WHERE r.rater = ? AND r.kind = 'rate' ORDER BY r.created""", (rater,)).fetchall()
        out: dict[str, dict] = {}
        for round_id, song, rated, of in rows:
            song = json.loads(song)
            key = song_key(song["artist"], song["title"])
            if rated and rated >= out.get(key, {"rated": 0})["rated"]:
                out[key] = {"round": round_id, "song": song, "rated": rated, "of": of}
        return out

    def totals(self, rater: str) -> dict[str, int]:
        """How much this rater has done on the rating page, whatever list the songs came from:
        "songs" with at least one suggestion rated and the "ratings" given for them, and the songs
        rated a second time ("again" rounds, at least one rating) with their "again_ratings"."""
        rows = self.db.execute("""
            SELECT r.kind, r.song, COUNT(*) FROM rounds r JOIN ratings x ON x.round_id = r.id
            WHERE r.rater = ? AND r.kind IN ('rate', 'again') GROUP BY r.id""", (rater,)).fetchall()
        songs = {"rate": set(), "again": set()}
        ratings = {"rate": 0, "again": 0}
        for kind, song, count in rows:
            song = json.loads(song)
            songs[kind].add(song_key(song["artist"], song["title"]))
            ratings[kind] += count
        return {"songs": len(songs["rate"]), "ratings": ratings["rate"],
                "again": len(songs["again"]), "again_ratings": ratings["again"]}

    def reopen(self, round_id: str) -> tuple[list[dict], dict[int, int]]:
        """A round's songs as they were shown, and the ratings given so far (index -> rating)."""
        rows = self.db.execute("SELECT idx, mbid, title, artist, rating FROM candidates LEFT JOIN ratings "
                               "USING (round_id, idx) WHERE round_id = ? ORDER BY idx", (round_id,)).fetchall()
        return ([{"index": r[0], "mbid": r[1], "title": r[2], "artist": r[3]} for r in rows],
                {r[0]: r[4] for r in rows if r[4] is not None})

    def rated(self) -> list[dict]:
        """Every rating from the rating page with its round's song and the candidate's features,
        oldest first. "kind" is "rate", or "again" for a round rated a second time ("of": the first
        round). Ratings made in search results aren't here: see live()."""
        rows = self.db.execute("""
            SELECT r.id, r.rater, r.song, r.settings, c.idx, c.mbid, c.title, c.artist, c.features, x.rating, x.rated,
                   r.kind, r.of
            FROM ratings x JOIN candidates c USING (round_id, idx) JOIN rounds r ON r.id = x.round_id
            WHERE r.kind != 'live' ORDER BY x.rated""").fetchall()
        return [{"round": r[0], "rater": r[1], "song": json.loads(r[2]), "settings": json.loads(r[3]),
                 "index": r[4], "mbid": r[5], "title": r[6], "artist": r[7], "features": json.loads(r[8]),
                 "rating": r[9], "rated": r[10], "kind": r[11], "of": r[12]} for r in rows]

    def close(self) -> None:
        self.db.close()


# ---------------------------------------------------------------------------
# What the ratings say (scripts/ratings_report.py)

def mean_rating(rows: list[dict]) -> dict:
    """How many ratings, their average (0-2) and the share rated "fits"."""
    n = len(rows)
    return {"n": n, "mean": sum(r["rating"] for r in rows) / n if n else None,
            "fits": sum(r["rating"] == 2 for r in rows) / n if n else None}


def ndcg(ratings_in_order: list[int], all_ratings: list[int], k: int = ROUND_SHOWN) -> float | None:
    """Normalised discounted cumulative gain: how close an order comes to putting the best-rated
    songs first. Each song's gain is 2^rating - 1, discounted by log2(1 + place); the result is
    that sum divided by the best order's (1 = the best order there is). None when nothing fits."""
    def dcg(ratings):
        return sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(ratings[:k]))
    best = dcg(sorted(all_ratings, reverse=True))
    return dcg(ratings_in_order) / best if best else None


def summarize(rows: list[dict]) -> dict:
    """Ratings by list, by place on the page and by artist, and how good the page's order is.
    rows: RatingStore.rated()."""
    out = {
        "rounds": len({r["round"] for r in rows}),
        "raters": len({r["rater"] for r in rows}),
        "songs": len({(r["song"]["artist"], r["song"]["title"]) for r in rows}),
        "all": mean_rating(rows),
        "by_list": {src: mean_rating([r for r in rows if src in r["features"]["found_by"]]) for src in SOURCES},
        "only_list": {src: mean_rating([r for r in rows if r["features"]["found_by"] == [src]]) for src in SOURCES},
        "shown": mean_rating([r for r in rows if r["features"]["shown"]]),
        "not_shown": mean_rating([r for r in rows if not r["features"]["shown"]]),
        "by_place": {f"{a}-{b}": mean_rating([r for r in rows if a <= (r["features"]["shown"] or 0) <= b])
                     for a, b in [(1, 3), (4, 6), (7, 10)]},
        "same_artist": mean_rating([r for r in rows if r["features"]["same_artist"]]),
        "other_artist": mean_rating([r for r in rows if not r["features"]["same_artist"]]),
    }
    # The page's order, scored against every rated song in its round: a low score means some
    # better-rated songs sat lower down, or outside the top 10 altogether.
    scores = []
    for round_id in {r["round"] for r in rows}:
        rated = [r for r in rows if r["round"] == round_id]
        shown = sorted((r for r in rated if r["features"]["shown"]), key=lambda r: r["features"]["shown"])
        score = ndcg([r["rating"] for r in shown], [r["rating"] for r in rated])
        if score is not None:
            scores.append(score)
    out["ndcg"] = {"rounds": len(scores), "mean": sum(scores) / len(scores) if scores else None}
    return out
