"""Measuring how good a set of song embeddings is.

We have no ground truth for "sounds similar", so we use proxies:

- precision@k: how often a song's k nearest neighbours share its genre.
- artist-filtered precision@k: the same, but neighbours by the query's own
  artist are skipped. Songs by one artist share production, mixing and
  instruments, so a model can look great just by finding the same artist.
  An app that only recommends the artist you already know is not useful.
- linear probe: train a simple classifier to predict genre from the
  embedding, and test it on artists it has never seen. This measures how much
  genre information the embedding holds, even if it isn't the main thing
  that makes songs close together.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def prepare(E: np.ndarray, standardize: bool = False) -> np.ndarray:
    """Make embeddings ready for cosine similarity.

    standardize: shift and scale every dimension to mean 0, std 1 first.
    Essential for hand-made features whose dimensions have wildly different
    scales (one MFCC can be in the hundreds while another is near 0).
    Finally every row is scaled to length 1, so a dot product is the cosine.
    """
    E = E.astype(np.float32)
    if standardize:
        E = (E - E.mean(axis=0)) / (E.std(axis=0) + 1e-8)
    return E / np.linalg.norm(E, axis=1, keepdims=True)


def nearest_neighbours(E: np.ndarray, k: int = 10, exclude_groups=None, block: int = 1024) -> np.ndarray:
    """Indices of the k most similar rows for every row, best first, never itself.

    exclude_groups: one label per row (e.g. artist). Neighbours with the same
    label as the query are skipped.
    """
    n = len(E)
    codes = None if exclude_groups is None else pd.factorize(np.asarray(exclude_groups))[0]
    out = np.empty((n, k), dtype=np.int64)
    for start in range(0, n, block):  # in blocks, so we never hold the full n x n table
        rows = np.arange(start, min(start + block, n))
        S = E[rows] @ E.T
        S[np.arange(len(rows)), rows] = -np.inf
        if codes is not None:
            S[codes[rows][:, None] == codes[None, :]] = -np.inf
        top = np.argpartition(-S, k, axis=1)[:, :k]
        order = np.argsort(-np.take_along_axis(S, top, axis=1), axis=1)
        out[rows] = np.take_along_axis(top, order, axis=1)
    return out


def precision_at_k(neighbours: np.ndarray, labels) -> np.ndarray:
    """For each query: the fraction of its neighbours that share its label."""
    labels = np.asarray(labels)
    return (labels[neighbours] == labels[:, None]).mean(axis=1)


def shared_precision(neighbours: np.ndarray, label_sets: list[set]) -> np.ndarray:
    """For each query: the fraction of its neighbours sharing at least one of its labels
    (for songs with several specific genres)."""
    return np.array([np.mean([bool(label_sets[i] & label_sets[j]) for j in row]) for i, row in enumerate(neighbours)])


def score(E: np.ndarray, songs: pd.DataFrame, k: int = 10) -> dict:
    """The headline numbers for one set of (prepared) embeddings."""
    plain = nearest_neighbours(E, k)
    filtered = nearest_neighbours(E, k, exclude_groups=songs.artist)
    return {
        f"genre precision@{k}": precision_at_k(plain, songs.genre).mean(),
        f"same artist in top {k}": precision_at_k(plain, songs.artist).mean(),
        f"genre precision@{k}, other artists only": precision_at_k(filtered, songs.genre).mean(),
    }


def linear_probe(E: np.ndarray, songs: pd.DataFrame, Cs=(0.01, 0.1, 1.0, 10.0)) -> dict:
    """Train logistic regression to predict genre; report accuracy on unseen artists.

    Uses FMA's official split: fit on "training", pick the regularization
    strength C on "validation", report the final score once on "test".
    """
    split = songs.split.to_numpy()
    y = songs.genre.to_numpy()
    scaler = StandardScaler().fit(E[split == "training"])
    X = scaler.transform(E)
    parts = {name: split == name for name in ("training", "validation", "test")}

    val_scores = {}
    for C in Cs:
        clf = LogisticRegression(C=C, max_iter=3000).fit(X[parts["training"]], y[parts["training"]])
        val_scores[C] = clf.score(X[parts["validation"]], y[parts["validation"]])
    best_C = max(val_scores, key=val_scores.get)
    clf = LogisticRegression(C=best_C, max_iter=3000).fit(X[parts["training"]], y[parts["training"]])
    return {
        "best C": best_C,
        "validation accuracy by C": val_scores,
        "train accuracy": clf.score(X[parts["training"]], y[parts["training"]]),
        "test accuracy": clf.score(X[parts["test"]], y[parts["test"]]),
        "test true": y[parts["test"]],
        "test predicted": clf.predict(X[parts["test"]]),
        "classifier": clf,
    }


def query_robustness(index, songs: pd.DataFrame, track_ids, Q: np.ndarray, k: int = 10, depth: int = 200) -> pd.DataFrame:
    """How search results change when the query audio is degraded (e.g. recorded through a microphone).

    index: a SongIndex of the clean catalog. Q[i]: raw embedding of a degraded version of
    catalog song track_ids[i]. One row per query:
    - rank: where the original song appears in the results (0 = first, `depth` = not found)
    - overlap: how many of the clean song's top-k recommendations the degraded query also gets (0-1)
    - genre precision: genre precision@k over results by other artists, as in `score`
    """
    _, found = index.search(Q, depth)
    rows = []
    for tid, f in zip(track_ids, found):
        f = f[f >= 0]
        hits = np.flatnonzero(f == tid)
        others = f[f != tid][:k]
        clean = index.similar_to(tid, k)[1]
        other_artists = f[songs.artist.reindex(f).to_numpy() != songs.artist[tid]][:k]
        rows.append({
            "rank": int(hits[0]) if len(hits) else depth,
            "overlap": len(set(others) & set(clean)) / k,
            "genre precision": float(np.mean(songs.genre.reindex(other_artists).to_numpy() == songs.genre[tid])),
        })
    return pd.DataFrame(rows, index=pd.Index(track_ids, name="track_id"))
