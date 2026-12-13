import numpy as np
import pytest

from more_like_this.evaluate import prepare
from more_like_this.index import KINDS, SongIndex, make_index


@pytest.fixture
def catalog():
    rng = np.random.default_rng(0)
    # Raw embeddings on very different scales, like real model outputs.
    E = rng.normal(loc=3, scale=rng.uniform(0.1, 10, size=16), size=(500, 16)).astype(np.float32)
    return np.arange(1000, 1500), E


def exact_top_k(X, Q, k):
    return np.argsort(-(Q @ X.T), axis=1)[:, :k]


def test_flat_index_is_exact():
    X = prepare(np.random.default_rng(1).normal(size=(300, 8)))
    _, rows = make_index(X, "flat").search(X[:20].astype(np.float32), 5)
    assert (rows == exact_top_k(X, X[:20], 5)).all()


def test_ivf_probing_every_cluster_is_exact():
    X = prepare(np.random.default_rng(2).normal(size=(400, 8)))
    _, rows = make_index(X, "ivf", nlist=10, nprobe=10).search(X[:20].astype(np.float32), 5)
    assert (rows == exact_top_k(X, X[:20], 5)).all()


@pytest.mark.parametrize("kind", ["ivf", "hnsw"])
def test_approximate_indexes_have_high_recall(kind):
    X = prepare(np.random.default_rng(3).normal(size=(2000, 16)))
    Q = X[:100].astype(np.float32)
    _, rows = make_index(X, kind, nlist=20, nprobe=5).search(Q, 10)
    truth = exact_top_k(X, Q, 10)
    recall = np.mean([len(set(a) & set(b)) / 10 for a, b in zip(rows, truth)])
    assert recall > 0.8


def test_unknown_kind_is_rejected():
    with pytest.raises(ValueError):
        make_index(np.eye(4, dtype=np.float32), "nope")


def test_search_matches_evaluate_prepare(catalog):
    """SongIndex scales queries exactly like evaluate.prepare(standardize=True) scales the catalog."""
    ids, E = catalog
    index = SongIndex(ids, E)
    X = prepare(E, standardize=True)
    scores, found = index.search(E[:10], k=5)
    rows = exact_top_k(X, X[:10], 5)
    assert (found == ids[rows]).all()
    assert found[:, 0].tolist() == ids[:10].tolist()  # a catalog song's best match is itself
    assert np.allclose(scores[:, 0], 1, atol=1e-4)


@pytest.mark.parametrize("kind", KINDS)
def test_similar_to_leaves_out_the_song_itself(catalog, kind):
    ids, E = catalog
    index = SongIndex(ids, E, kind=kind, nlist=10)
    scores, found = index.similar_to(1007, k=10)
    assert len(found) == 10 and 1007 not in found
    assert (np.diff(scores) <= 1e-6).all()  # best first


@pytest.mark.parametrize("kind", KINDS)
def test_save_and_load_give_the_same_results(catalog, tmp_path, kind):
    ids, E = catalog
    index = SongIndex(ids, E, kind=kind, nlist=10)
    index.save(tmp_path / "songs")
    loaded = SongIndex.load(tmp_path / "songs")
    assert len(loaded) == len(index) == 500 and loaded.kind == kind
    for a, b in zip(index.search(E[:5]), loaded.search(E[:5])):
        assert np.array_equal(a, b)
    assert np.array_equal(index.similar_to(1003)[1], loaded.similar_to(1003)[1])


def test_a_projection_is_applied_to_queries_and_saved_with_the_index(catalog, tmp_path):
    ids, E = catalog
    W = np.random.default_rng(4).normal(size=(8, 16)).astype(np.float32)  # may change the size too
    index = SongIndex(ids, E, projection=W)
    expected = index.standardize(E[:3]) @ W.T
    expected /= np.linalg.norm(expected, axis=1, keepdims=True)
    assert np.allclose(index.prepare(E[:3]), expected, atol=1e-5)
    assert index.search(E[:3], k=1)[1][:, 0].tolist() == ids[:3].tolist()
    assert index.similarity_scale > 0 and index.similarity_scale != 1.0
    scores, _ = index.search(E[:3], k=5)
    raw, _ = index.index.search(index.prepare(E[:3]), 5)
    assert np.allclose(scores[:, 0], 1, atol=1e-4)  # a song still matches itself fully
    assert np.allclose(1 - scores, (1 - raw) / index.similarity_scale, atol=1e-5)  # gaps stretched back

    index.save(tmp_path / "songs")
    loaded = SongIndex.load(tmp_path / "songs")
    assert np.allclose(loaded.projection, W) and loaded.similarity_scale == pytest.approx(index.similarity_scale)
    assert (loaded.search(E[:5])[1] == index.search(E[:5])[1]).all()


def test_without_a_projection_prepare_is_standardize(catalog):
    ids, E = catalog
    index = SongIndex(ids, E)
    assert index.projection is None and index.similarity_scale == 1.0
    assert np.array_equal(index.prepare(E[:3]), index.standardize(E[:3]))
