"""Learning the page's order from ratings: a locked dev/test split, honest error bars, and a ranker.

The rating page (ratings.py) saves, for every rated song, what the app knew about it: which lists
found it, at what rank, how well known it is. Today names.py orders songs with hand-set rules
(lift, offsets, reciprocal rank fusion). This module checks whether a model trained on people's
ratings orders them better.

Three ideas, each a standard habit in machine learning:

- **A locked test set.** Every looked-up song goes to "dev" or "test" by a hash of its name, so the
  split never changes as ratings arrive and no song is ever in both. Settings and models are chosen
  on dev songs only; test songs are looked at rarely, to report a final number that wasn't tuned on.
- **Error bars by song.** Ratings of suggestions for the same song move together (a song with no
  good candidates drags all of them down), so a confidence interval resamples whole songs (a
  "cluster bootstrap"), not single ratings.
- **Ranker evaluated by song folds.** The model is trained on some songs and judged on others
  (GroupKFold), the same reason the sound model is split by artist: otherwise it can learn the
  answers for a song instead of what makes a suggestion fit.

Two more habits for a team of one, who rates their own suggestions:

- **Self-agreement.** With one rater there is no second person to agree with, so the ceiling is how
  consistently that person rates the same suggestion twice, days apart ("Rate one again" on the
  rating page): self_agreement().
- **Implicit labels.** Plays, link clicks and "More like this" on the main page (feedback.py) are
  weaker labels than ratings, but come for free with every search. They can be added to the training
  data with a lower weight; models are still judged on ratings only.

A trained model is saved with save_ranker() and used by the app when MLT_RANKER is set (api.py).

Scripts: scripts/ratings_baseline.py (how good the app is now), scripts/train_ranker.py and
scripts/error_analysis.py. The whole routine: docs/training-guide.md.
"""

import hashlib
import math
import pickle
import random
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from .acousticbrainz import VIBE_NAMES
from .metabrainz import _key, _plain
from .names import SOURCES
from .paths import DATA_DIR
from .ratings import ROUND_SHOWN, ndcg

SPLIT_SALT = "more-like-this ratings split v1"  # never change: it would reshuffle the test set
TEST_SHARE = 0.3
TRAIN_SONGS = 15  # rated dev songs needed before training: a model trained on fewer mostly learns noise
RANKER_FILE = DATA_DIR / "ranker.pkl"  # what train_ranker.py --save writes and the app reads (MLT_RANKER_FILE)


# ---------------------------------------------------------------------------
# The split

def song_key(song: dict) -> str:
    """One key for a looked-up song and all its versions (like names.same_song), so a remaster
    can't land in dev while the original is in test."""
    return f"{_plain(song.get('artist') or '')}|{_key((song.get('title') or '').split(' - ')[0])}"


def split_of(song: dict) -> str:
    """ "dev" or "test", fixed forever by a hash of the song's key."""
    digest = hashlib.sha256(f"{SPLIT_SALT}|{song_key(song)}".encode()).digest()
    return "test" if int.from_bytes(digest[:8], "big") / 2 ** 64 < TEST_SHARE else "dev"


def first_ratings(rows: list[dict]) -> list[dict]:
    """Ratings without the second goes ("again" rounds), which only measure self-agreement: kept
    in, they'd count the same judgement twice."""
    return [r for r in rows if r.get("kind", "rate") != "again"]


def rounds_of(rows: list[dict]) -> dict[str, list[dict]]:
    """Rated rows grouped by round (one person rating suggestions for one song)."""
    out: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        out[r["round"]].append(r)
    return dict(out)


# ---------------------------------------------------------------------------
# Measures per round

def page_order(rated: list[dict]) -> list[dict]:
    """The rated songs the page showed, in the page's order (the app as it is today)."""
    return sorted((r for r in rated if r["features"]["shown"]), key=lambda r: r["features"]["shown"])


def round_measures(order: list[dict], rated: list[dict], k: int = ROUND_SHOWN) -> dict | None:
    """How good a top k is, judged against every rated song in the round:
    ndcg (1 = best-rated songs first), fits (share of the top k rated "fits"), mean rating."""
    top = [r["rating"] for r in order[:k]]
    score = ndcg(top, [r["rating"] for r in rated], k)
    if score is None or not top:
        return None  # nothing in this round fits: no order is better than another
    return {"ndcg": score, "fits": sum(x == 2 for x in top) / len(top), "mean": sum(top) / len(top)}


def random_measures(rated: list[dict], k: int = ROUND_SHOWN, draws: int = 200, seed: int = 0) -> dict | None:
    """The same measures for a random top k: the floor any order should beat."""
    rng = random.Random(seed)
    got = [round_measures(rng.sample(rated, len(rated)), rated, k) for _ in range(draws)]
    got = [g for g in got if g]
    return {m: sum(g[m] for g in got) / len(got) for m in got[0]} if got else None


# ---------------------------------------------------------------------------
# Error bars

def cluster_bootstrap(values: dict[str, list[float]], draws: int = 2000, seed: int = 0) -> dict:
    """Mean of per-round values, with a 95% interval from resampling whole songs.
    values: song key -> that song's per-round values."""
    songs = [v for v in values.values() if v]
    flat = [x for v in songs for x in v]
    if not flat:
        return {"n": 0, "songs": 0, "mean": None, "low": None, "high": None}
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(draws):
        picked = [songs[i] for i in rng.integers(0, len(songs), len(songs))]
        means.append(np.mean([x for v in picked for x in v]))
    low, high = np.percentile(means, [2.5, 97.5])
    return {"n": len(flat), "songs": len(songs), "mean": float(np.mean(flat)), "low": float(low), "high": float(high)}


def by_song(per_round: dict[str, float | None], rounds: dict[str, list[dict]]) -> dict[str, list[float]]:
    """Per-round values regrouped by looked-up song, for cluster_bootstrap."""
    out: dict[str, list[float]] = defaultdict(list)
    for round_id, value in per_round.items():
        if value is not None:
            out[song_key(rounds[round_id][0]["song"])].append(value)
    return dict(out)


# ---------------------------------------------------------------------------
# Do people agree?

def candidate_key(row: dict) -> str:
    return f"{song_key(row['song'])}>{song_key(row)}"


def agreement(rows: list[dict]) -> dict:
    """How often two different people rate the same suggestion for the same song alike. This is
    the ceiling: no model can match people better than people match each other.
    exact: same rating; close: at most one step apart; kappa: Cohen's quadratic-weighted kappa
    (0 = no better than chance, 1 = always the same)."""
    seen: dict[str, dict[str, int]] = defaultdict(dict)  # candidate -> rater -> rating
    for r in rows:
        seen[candidate_key(r)][r["rater"]] = r["rating"]
    a, b = [], []
    for ratings in seen.values():
        raters = sorted(ratings)
        for i in range(len(raters)):
            for j in range(i + 1, len(raters)):
                a.append(ratings[raters[i]])
                b.append(ratings[raters[j]])
    if not a:
        return {"pairs": 0, "exact": None, "close": None, "kappa": None}
    kappa = None
    if len(set(a) | set(b)) > 1:
        from sklearn.metrics import cohen_kappa_score
        kappa = float(cohen_kappa_score(a, b, weights="quadratic"))
    return {"pairs": len(a), "exact": sum(x == y for x, y in zip(a, b)) / len(a),
            "close": sum(abs(x - y) <= 1 for x, y in zip(a, b)) / len(a), "kappa": kappa}


def self_agreement(rows: list[dict]) -> dict:
    """How consistently each person rates the same suggestion when it comes back days later (an
    "again" round), the ceiling for a model trained on one person's ratings.
    exact, close, kappa as in agreement(); days: average time between the two; drift: the second
    rating minus the first, on average (below 0: stricter the second time)."""
    first: dict[tuple, dict] = {}
    pairs = []
    for r in sorted(rows, key=lambda r: r["rated"]):
        key = (r["rater"], candidate_key(r))
        if r.get("kind", "rate") != "again":
            first.setdefault(key, r)
        elif key in first:
            pairs.append((first[key], r))
    if not pairs:
        return {"pairs": 0, "exact": None, "close": None, "kappa": None, "days": None, "drift": None}
    a = [p[0]["rating"] for p in pairs]
    b = [p[1]["rating"] for p in pairs]
    kappa = None
    if len(set(a) | set(b)) > 1:
        from sklearn.metrics import cohen_kappa_score
        kappa = float(cohen_kappa_score(a, b, weights="quadratic"))
    return {"pairs": len(pairs), "exact": sum(x == y for x, y in zip(a, b)) / len(a),
            "close": sum(abs(x - y) <= 1 for x, y in zip(a, b)) / len(a), "kappa": kappa,
            "days": sum(q["rated"] - p["rated"] for p, q in pairs) / len(pairs) / 86400,
            "drift": sum(y - x for x, y in zip(a, b)) / len(a)}


# ---------------------------------------------------------------------------
# The ranker

def feature_names() -> list[str]:
    names = []
    for src in SOURCES:
        names += [f"in_{src}", f"rr_{src}"]
    return names + ["lists", "log_listeners", "no_listeners", "score", "no_score", "same_artist", "query_has_style",
                    "sound", "no_sound", *[f"vibe_{v}" for v in VIBE_NAMES], "no_vibes"]


def features(row: dict) -> list[float]:
    """What the model sees about a suggestion: the same facts the hand-set order uses, how it sounds
    (AcousticBrainz), and not its place on the page (the model is meant to replace that order, not
    copy it). rr_<list> is 1/rank in that list (1 for the top song, 0 when the list didn't find it).
    sound: how alike it and the looked-up song sound (-1 to 1). vibe_<v>: how far it is from a
    typical suggestion on that vibe; with one person's ratings these learn their taste ("I like
    livelier songs"), which is the point of training on your own ratings."""
    f = row["features"]
    out = []
    for src in SOURCES:
        rank = f["ranks"].get(src)
        out += [1.0 if rank else 0.0, 1 / rank if rank else 0.0]
    listeners, score = f.get("listeners"), f.get("score")
    sound, vibes = f.get("sound"), f.get("vibes") or {}
    return out + [float(len(f["found_by"])), math.log1p(listeners) if listeners else 0.0, 0.0 if listeners else 1.0,
                  float(score) if score else 0.0, 0.0 if score else 1.0, float(bool(f["same_artist"])),
                  1.0 if f.get("query_style") else 0.0,
                  float(sound) if sound is not None else 0.0, 0.0 if sound is not None else 1.0,
                  *[float(vibes.get(v) or 0.0) for v in VIBE_NAMES], 0.0 if vibes else 1.0]


def matrix(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    return np.array([features(r) for r in rows], dtype=float), np.array([r["rating"] for r in rows])


def weights_of(rows: list[dict]) -> np.ndarray:
    """How much each row counts in training: 1 for a rating from the rating page, less for
    one made in search results or an implicit label (feedback.py)."""
    return np.array([r.get("weight", 1.0) for r in rows], dtype=float)


class Logistic:
    """Logistic regression on "fits or not". Its weights can be read directly."""

    def __init__(self):
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        self.model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))

    def fit(self, X, y, w=None):
        self.model.fit(X, (y == 2).astype(int), logisticregression__sample_weight=w)
        return self

    def score(self, X):
        return self.model.predict_proba(X)[:, 1]

    def weights(self) -> dict[str, float]:
        return dict(zip(feature_names(), self.model[-1].coef_[0].tolist()))


class Boosted:
    """Gradient-boosted trees on the 0-2 rating (scikit-learn's version of LightGBM's method).
    Finds interactions ("well known AND found by two lists") at the cost of needing more data."""

    def __init__(self):
        from sklearn.ensemble import HistGradientBoostingRegressor
        self.model = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200,
                                                   min_samples_leaf=20, random_state=0)

    def fit(self, X, y, w=None):
        self.model.fit(X, y, sample_weight=w)
        return self

    def score(self, X):
        return self.model.predict(X)


def models() -> dict:
    """Two models, simplest first. Both predict a score; the page would sort by it."""
    return {"logistic": Logistic, "boosted": Boosted}


def model_order(model, rated: list[dict]) -> list[dict]:
    """The round's rated songs sorted by the model's score, best first."""
    scores = model.score(matrix(rated)[0])
    return [r for _, r in sorted(zip(scores, rated), key=lambda sr: -sr[0])]


def cross_validate(rows: list[dict], make, folds: int = 5, extra: list[dict] | None = None) -> dict[str, dict]:
    """Train on some songs, judge the order on the others, for every song once.
    extra: more training rows (feedback.py's); only those for the training songs are used, and
    they're never judged on. Returns round id -> measures of the model's top 10 on that round."""
    from sklearn.model_selection import GroupKFold

    rounds = rounds_of(rows)
    ids = list(rounds)
    groups = [song_key(rounds[i][0]["song"]) for i in ids]
    out = {}
    for train, held in GroupKFold(n_splits=min(folds, len(set(groups)))).split(ids, groups=groups):
        train_rows = [r for i in train for r in rounds[ids[i]]]
        held_songs = {groups[i] for i in held}
        train_rows += [r for r in extra or [] if song_key(r["song"]) not in held_songs]
        X, y = matrix(train_rows)
        if len(set((y == 2).tolist())) < 2:
            continue  # every training rating the same: nothing to learn in this fold
        model = make().fit(X, y, weights_of(train_rows))
        for i in held:
            out[ids[i]] = round_measures(model_order(model, rounds[ids[i]]), rounds[ids[i]])
    return out


# ---------------------------------------------------------------------------
# A trained ranker, saved for the app

class Ranker:
    """A model trained by scripts/train_ranker.py --save, for the app to order suggestions with.
    about: when it was trained and on what (shown by the training script and /health)."""

    def __init__(self, model, name: str, about: dict):
        self.model, self.name, self.about = model, name, about

    def scores(self, described: list[dict]) -> list[float]:
        """A score for each suggestion, higher = better. described: ratings.describe() dicts."""
        if not described:
            return []
        X = np.array([features({"features": f}) for f in described], dtype=float)
        return [float(x) for x in self.model.score(X)]

    def save(self, path: Path | str = RANKER_FILE) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump({"model": self.model, "name": self.name, "features": feature_names(),
                         "about": self.about | {"saved": time.time()}}, f)

    @classmethod
    def load(cls, path: Path | str = RANKER_FILE) -> "Ranker":
        """Only load a file you trained yourself: pickle files can run code when loaded.
        ValueError: it was trained on other features than the code has now (train it again)."""
        with Path(path).open("rb") as f:
            saved = pickle.load(f)
        if saved.get("features") != feature_names():
            raise ValueError(f"{path} was trained on other features than the app uses now: "
                             "run scripts/train_ranker.py --save again")
        return cls(saved["model"], saved["name"], saved["about"])


def out_of_fold(rows: list[dict], make, folds: int = 5) -> list[float | None]:
    """Each row's score from a model that never saw its song rated (GroupKFold by song), for error
    analysis: the suggestions the model likes most that were rated "doesn't fit" show what it misses.
    None for rows of a fold where there was nothing to learn."""
    from sklearn.model_selection import GroupKFold

    groups = [song_key(r["song"]) for r in rows]
    out: list[float | None] = [None] * len(rows)
    if len(set(groups)) < 2:
        return out
    for train, held in GroupKFold(n_splits=min(folds, len(set(groups)))).split(rows, groups=groups):
        train_rows = [rows[i] for i in train]
        X, y = matrix(train_rows)
        if len(set((y == 2).tolist())) < 2:
            continue
        model = make().fit(X, y, weights_of(train_rows))
        for i, score in zip(held, model.score(matrix([rows[i] for i in held])[0])):
            out[i] = float(score)
    return out
