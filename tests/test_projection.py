"""The learned projection for upload search, on a tiny made-up catalog."""

import numpy as np

from more_like_this.projection import Settings, project, train


def made_up_catalog(rng):
    """Two genres that differ only slightly in dimension 0, buried under a big shared direction
    (dimension 1) that every song has a random amount of, like a loudness the model cares about,
    and 14 dimensions of noise."""
    n = 200
    genre = np.repeat([0, 1], n // 2)
    Z = rng.normal(scale=0.05, size=(n, 16))
    Z[:, 0] += np.where(genre == 0, -0.05, 0.05)
    Z[:, 1] += rng.normal(scale=1.0, size=n)
    Z /= np.linalg.norm(Z, axis=1, keepdims=True)
    artists = np.arange(n) // 4  # four songs per artist, each artist in one genre
    return Z.astype(np.float32), [{int(g)} for g in genre], artists, genre


def neighbours_in_genre(X, genre, artists):
    """How often a song's closest match by another artist is in its genre."""
    S = X @ X.T
    S[artists[:, None] == artists[None, :]] = -np.inf
    return np.mean(genre[S.argmax(axis=1)] == genre)


def test_training_brings_songs_of_a_genre_together():
    Z, genres, artists, genre = made_up_catalog(np.random.default_rng(0))
    W = train(Z, genres, artists, Settings(steps=300, batch=128, learning_rate=1e-2, stay_close=0, temperature=0.3))
    assert W.shape == (16, 16)
    before, after = neighbours_in_genre(Z, genre, artists), neighbours_in_genre(project(Z, W), genre, artists)
    assert after > before + 0.07, (before, after)  # about 0.72 -> 0.82


def test_project_keeps_rows_at_length_one():
    Z, *_ = made_up_catalog(np.random.default_rng(1))
    out = project(Z, np.diag(np.linspace(0.5, 3, 16)).astype(np.float32))
    assert np.allclose(np.linalg.norm(out, axis=1), 1, atol=1e-5)
