import numpy as np
import pandas as pd
import pytest

from more_like_this.evaluate import nearest_neighbours, precision_at_k, prepare, score


def brute_force(E, k, groups=None):
    S = E @ E.T
    np.fill_diagonal(S, -np.inf)
    if groups is not None:
        groups = np.asarray(groups)
        S[groups[:, None] == groups[None, :]] = -np.inf
    return np.argsort(-S, axis=1)[:, :k]


@pytest.fixture
def E():
    return prepare(np.random.default_rng(0).normal(size=(50, 8)))


def test_prepare_gives_unit_rows():
    X = np.random.default_rng(1).normal(loc=5, scale=[1, 100, 0.01], size=(20, 3))
    for standardize in (False, True):
        assert np.allclose(np.linalg.norm(prepare(X, standardize), axis=1), 1, atol=1e-5)


def test_standardize_equalizes_scales():
    X = np.random.default_rng(1).normal(scale=[1, 1000], size=(500, 2))
    # Without standardizing, the large dimension dominates every vector.
    assert np.abs(prepare(X)[:, 1]).mean() > 0.99
    assert np.abs(prepare(X, standardize=True)[:, 1]).mean() < 0.9


@pytest.mark.parametrize("block", [7, 50, 1024])
def test_nearest_neighbours_matches_brute_force(E, block):
    assert (nearest_neighbours(E, 5, block=block) == brute_force(E, 5)).all()


def test_nearest_neighbours_never_returns_query(E):
    nn = nearest_neighbours(E, 10)
    assert not (nn == np.arange(len(E))[:, None]).any()


def test_excluded_groups_never_appear(E):
    artists = np.array(list("abcde") * 10)
    nn = nearest_neighbours(E, 5, exclude_groups=artists, block=13)
    assert (nn == brute_force(E, 5, artists)).all()
    assert not (artists[nn] == artists[:, None]).any()


def test_precision_at_k():
    neighbours = np.array([[1, 2], [0, 2], [0, 1]])
    labels = np.array(["rock", "rock", "pop"])
    assert precision_at_k(neighbours, labels).tolist() == [0.5, 0.5, 0.0]


def test_score_on_perfectly_separated_genres():
    # Two tight clusters, one per genre, each with two artists.
    rng = np.random.default_rng(0)
    centres = np.array([[1, 0, 0], [0, 1, 0]])
    X = np.repeat(centres, 20, axis=0) + rng.normal(scale=0.01, size=(40, 3))
    songs = pd.DataFrame({"genre": ["rock"] * 20 + ["pop"] * 20, "artist": list("ab" * 10 + "cd" * 10)})
    result = score(prepare(X), songs, k=5)
    assert result["genre precision@5"] == 1
    assert result["genre precision@5, other artists only"] == 1


def test_query_robustness_clean_queries_are_perfect_and_noise_is_not():
    from more_like_this.evaluate import query_robustness
    from more_like_this.index import SongIndex

    rng = np.random.default_rng(7)
    E = rng.normal(size=(200, 16)).astype(np.float32)
    ids = np.arange(1000, 1200)
    songs = pd.DataFrame({"artist": [f"a{i % 50}" for i in range(200)], "genre": [f"g{i % 4}" for i in range(200)]}, index=ids)
    index = SongIndex(ids, E)

    clean = query_robustness(index, songs, ids[:20], E[:20], depth=50)
    assert (clean["rank"] == 0).all() and (clean["overlap"] == 1).all()

    slightly = query_robustness(index, songs, ids[:20], E[:20] + 0.05 * rng.normal(size=(20, 16)), depth=50)
    assert (slightly["rank"] == 0).all() and slightly["overlap"].mean() > 0.7

    noise = query_robustness(index, songs, ids[:20], rng.normal(size=(20, 16)), depth=50)
    assert noise["rank"].mean() > 10 and noise["overlap"].mean() < 0.3
    assert noise["genre precision"].between(0, 1).all()
