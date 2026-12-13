"""Compare ways of turning the saved sound embeddings into a search space (upload search).

Run with:  uv run python scripts/compare_spaces.py

Every method is fitted on FMA's "training" artists only and scored on songs by the other
artists (validation + test), which search among themselves. That keeps the comparison fair
for methods that learn from genre labels: they never see the songs they're scored on.

Scores (higher is better unless noted), with neighbours by the query's own artist skipped:
  - genre@10:     share of the 10 nearest songs with the query's main genre (Rock, Folk...)
  - subgenre@10:  share that have at least one of the query's specific genres (Shoegaze,
                  Krautrock...). The learned methods only see the 16 main genres, so this
                  checks they didn't just learn to sort songs into 16 boxes.
  - same artist:  share of the 10 nearest songs by the query's own artist (not skipped
                  here). Lower means more variety; the app caps it anyway.

Saves the table to eval/sound_spaces.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

from more_like_this.data import load_embeddings, load_specific_genres, load_tracks
from more_like_this.evaluate import nearest_neighbours, shared_precision

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"
K = 10


def unit(X: np.ndarray) -> np.ndarray:
    return (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)


class Standardize:
    """The app's current recipe: every dimension to mean 0, std 1, then length 1."""

    def fit(self, X, y=None):
        self.mean, self.std = X.mean(axis=0), X.std(axis=0) + 1e-8
        return self

    def __call__(self, X):
        return unit((X - self.mean) / self.std)


class AllButTheTop:
    """Standardize, then remove the few directions every song shares the most.

    The top principal components of an embedding often carry "how loud / how dense the
    mix is" rather than musical style, and they dominate cosine similarity.
    """

    def __init__(self, drop: int):
        self.drop = drop

    def fit(self, X, y=None):
        self.std = Standardize().fit(X)
        Z = (X - self.std.mean) / self.std.std
        self.top = PCA(self.drop).fit(Z).components_
        return self

    def __call__(self, X):
        Z = (X - self.std.mean) / self.std.std
        return unit(Z - (Z @ self.top.T) @ self.top)


class Whiten:
    """PCA whitening: keep `dims` principal directions and give each the same weight,
    softened by `shrink` so the noisy small directions don't get blown up."""

    def __init__(self, dims: int, shrink: float = 0.5):
        self.dims, self.shrink = dims, shrink

    def fit(self, X, y=None):
        self.pca = PCA(self.dims).fit(X)
        self.scale = self.pca.explained_variance_ ** -self.shrink
        return self

    def __call__(self, X):
        return unit(self.pca.transform(X) * self.scale)


class GenreBoost:
    """Standardized embedding plus `weight` times the directions that best separate genres
    (linear discriminant analysis, learned from the training artists). weight 0 = baseline."""

    def __init__(self, weight: float):
        self.weight = weight

    def fit(self, X, y):
        self.std = Standardize().fit(X)
        Z = self.std(X)
        self.lda = LinearDiscriminantAnalysis(solver="eigen", shrinkage="auto").fit(Z, y)
        self.lda_unit = Standardize().fit(self.lda.transform(Z))
        return self

    def __call__(self, X):
        Z = self.std(X)
        return unit(np.hstack([Z, self.weight * self.lda_unit(self.lda.transform(Z))]))


class Concat:
    """Two models side by side, each prepared on its own; `weight` sets the second one's share."""

    def __init__(self, first, second, weight: float):
        self.first, self.second, self.weight = first, second, weight

    def fit(self, X, y=None):
        a, b = X
        self.first.fit(a, y)
        self.second.fit(b, y)
        return self

    def __call__(self, X):
        a, b = X
        return unit(np.hstack([np.sqrt(1 - self.weight) * self.first(a), np.sqrt(self.weight) * self.second(b)]))


def score(E: np.ndarray, songs: pd.DataFrame, subgenres: list[set]) -> dict:
    others = nearest_neighbours(E, K, exclude_groups=songs.artist.to_numpy())
    anyone = nearest_neighbours(E, K)
    genre = songs.genre.to_numpy()
    artist = songs.artist.to_numpy()
    return {
        "genre@10": (genre[others] == genre[:, None]).mean(),
        "subgenre@10": shared_precision(others, subgenres).mean(),
        "same artist": (artist[anyone] == artist[:, None]).mean(),
    }


def main() -> None:
    songs = load_tracks("medium")
    ids, ast_E = load_embeddings("ast", "medium")
    clap_ids, clap_E = load_embeddings("clap", "medium")
    clap_E = pd.DataFrame(clap_E, index=clap_ids).loc[ids].to_numpy()
    songs = songs.loc[ids]
    fit = (songs.split == "training").to_numpy()
    held = ~fit
    y = songs.genre.to_numpy()
    held_songs = songs[held]
    subgenres = load_specific_genres(held_songs.index)
    print(f"{fit.sum():,} training songs, {held.sum():,} held-out songs by other artists", flush=True)

    methods = {
        "AST, standardized (now)": (Standardize(), "ast"),
        "CLAP, standardized": (Standardize(), "clap"),
        **{f"AST, all but the top {d}": (AllButTheTop(d), "ast") for d in (1, 3, 10)},
        **{f"AST, whitened to {d}, shrink {s}": (Whiten(d, s), "ast") for d in (128, 256) for s in (0.25, 0.5)},
        **{f"AST + CLAP, CLAP share {w}": (Concat(Standardize(), Standardize(), w), "both") for w in (0.3, 0.5)},
        **{f"AST + genre directions x{w}": (GenreBoost(w), "ast") for w in (0.5, 1.0, 2.0)},
        **{f"AST + CLAP {w} + genre x1": (Concat(GenreBoost(1.0), GenreBoost(1.0), w), "both") for w in (0.3, 0.5)},
    }
    data = {"ast": ast_E, "clap": clap_E}
    rows = []
    for name, (method, model) in methods.items():
        if model == "both":
            method.fit((ast_E[fit], clap_E[fit]), y[fit])
            E = method((ast_E[held], clap_E[held]))
        else:
            method.fit(data[model][fit], y[fit])
            E = method(data[model][held])
        row = {"method": name, **score(E, held_songs, subgenres)}
        rows.append(row)
        print(f"{name:36s} genre@10 {row['genre@10']:.3f}  subgenre@10 {row['subgenre@10']:.3f}  "
              f"same artist {row['same artist']:.3f}", flush=True)
    table = pd.DataFrame(rows).set_index("method").round(4)
    EVAL_DIR.mkdir(exist_ok=True)
    table.to_csv(EVAL_DIR / "sound_spaces.csv")
    print(f"wrote {EVAL_DIR / 'sound_spaces.csv'}")


if __name__ == "__main__":
    main()
