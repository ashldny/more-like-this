"""Fast nearest-neighbour search over song embeddings with FAISS.

FAISS (Facebook AI Similarity Search) stores vectors in an *index* and finds the
closest ones to a query. Three kinds of index are offered here:

- "flat": exact. Compares the query with every song. Simple and always correct;
  fast enough for tens of thousands of songs.
- "ivf": approximate. Groups the songs into `nlist` clusters (k-means) and only
  searches the `nprobe` clusters closest to the query.
- "hnsw": approximate. Links each song to a few near neighbours, forming a graph,
  and walks the graph towards the query. `ef_search` sets how widely it looks.

Approximate indexes trade a little accuracy (recall) for a lot of speed, which only
starts to matter at hundreds of thousands to millions of songs.
"""

from pathlib import Path

import faiss
import numpy as np

from .projection import project

KINDS = ("flat", "ivf", "hnsw")


def make_index(X: np.ndarray, kind: str = "flat", nlist: int = 100, nprobe: int = 8,
               m: int = 32, ef_search: int = 64) -> faiss.Index:
    """Build a FAISS index over the rows of X (unit vectors, so inner product = cosine similarity)."""
    X = np.ascontiguousarray(X, dtype=np.float32)
    d = X.shape[1]
    if kind == "flat":
        index = faiss.IndexFlatIP(d)
    elif kind == "ivf":
        quantizer = faiss.IndexFlatIP(d)  # finds the clusters closest to a query
        index = faiss.IndexIVFFlat(quantizer, d, nlist, faiss.METRIC_INNER_PRODUCT)
        index.train(X)  # k-means: learn the cluster centres
        index.nprobe = nprobe
    elif kind == "hnsw":
        index = faiss.IndexHNSWFlat(d, m, faiss.METRIC_INNER_PRODUCT)
        index.hnsw.efSearch = ef_search
    else:
        raise ValueError(f"kind must be one of {KINDS}, got {kind!r}")
    index.add(X)
    _allow_lookup(index)
    return index


def _gap(X: np.ndarray, sample: int = 1000, k: int = 10) -> float:
    """How much more similar a song's closest match is than its k-th, on average (rows of length 1).

    A projection can squeeze or stretch similarities: the learned one squeezes them towards 1.
    SongIndex.similarity_scale is this gap after the projection divided by the gap before it,
    and searches undo the squeeze (see SongIndex.similarities), so whatever is tuned in
    similarity units (the match meter) works the same with or without it.
    """
    if len(X) <= k:
        return 1.0
    rows = np.random.default_rng(0).choice(len(X), min(sample, len(X)), replace=False)
    S = X[rows] @ X.T
    S[np.arange(len(rows)), rows] = -np.inf
    best = -np.sort(-S, axis=1)[:, :k]
    return float((best[:, 0] - best[:, -1]).mean())


def _allow_lookup(index: faiss.Index) -> None:
    """IVF indexes can only return a stored vector by row number after building a lookup table."""
    ivf = faiss.try_extract_index_ivf(index)
    if ivf is not None:
        ivf.make_direct_map()


class SongIndex:
    """A searchable catalog: FAISS index + track ids + the scaling applied to every embedding.

    Queries must be treated exactly like the catalog was, so the standardization
    mean and std learned from the catalog are stored with it, and so is the learned
    projection (see projection.py) when there is one.
    """

    def __init__(self, track_ids, embeddings, kind: str = "flat", standardize: bool = True,
                 projection: np.ndarray | None = None, **params):
        embeddings = np.asarray(embeddings, dtype=np.float32)
        self.track_ids = np.asarray(track_ids)
        self.kind = kind
        if standardize:
            self.mean = embeddings.mean(axis=0)
            self.std = embeddings.std(axis=0) + 1e-8
        else:
            self.mean = np.zeros(embeddings.shape[1], np.float32)
            self.std = np.ones(embeddings.shape[1], np.float32)
        self.projection = None if projection is None else np.asarray(projection, dtype=np.float32)
        prepared = self.prepare(embeddings)
        self.similarity_scale = 1.0 if projection is None else _gap(prepared) / _gap(self.standardize(embeddings))
        self.index = make_index(prepared, kind, **params)
        self._row = {tid: i for i, tid in enumerate(self.track_ids)}

    def __len__(self) -> int:
        return self.index.ntotal

    def standardize(self, X: np.ndarray) -> np.ndarray:
        """Standardize with the catalog's statistics, then scale each row to length 1."""
        X = (np.atleast_2d(X).astype(np.float32) - self.mean) / self.std
        return X / np.linalg.norm(X, axis=1, keepdims=True)

    def prepare(self, X: np.ndarray) -> np.ndarray:
        """What the index stores and searches with: standardized, then through the projection if any."""
        Z = self.standardize(X)
        return Z if self.projection is None else project(Z, self.projection)

    def similarities(self, scores: np.ndarray) -> np.ndarray:
        """Cosine similarities in the index's space, stretched back to the spread they'd have
        without the projection: 1 stays 1 (the same song), and gaps grow by 1 / similarity_scale."""
        return scores if self.similarity_scale == 1.0 else 1 - (1 - scores) / self.similarity_scale

    def search(self, queries: np.ndarray, k: int = 10) -> tuple[np.ndarray, np.ndarray]:
        """Top-k catalog songs for each query embedding: (similarities, track_ids), best first."""
        scores, rows = self.index.search(self.prepare(queries), k)
        scores = self.similarities(scores)
        # FAISS marks "not enough results" with row -1 (possible with approximate indexes).
        ids = np.where(rows >= 0, self.track_ids[rows], -1)
        return scores, ids

    def similar_to(self, track_id: int, k: int = 10) -> tuple[np.ndarray, np.ndarray]:
        """Top-k songs like a catalog song, leaving out the song itself."""
        query = self.index.reconstruct(self._row[track_id])  # its stored, already-prepared vector
        scores, rows = self.index.search(query[None], k + 1)
        scores = self.similarities(scores)
        keep = (rows[0] >= 0) & (self.track_ids[rows[0]] != track_id)
        return scores[0][keep][:k], self.track_ids[rows[0][keep]][:k]

    def save(self, path: Path | str) -> None:
        """Writes <path>.faiss (the index) and <path>.ids.npz (track ids and scaling)."""
        faiss.write_index(self.index, f"{path}.faiss")
        extra = {} if self.projection is None else {"projection": self.projection,
                                                     "similarity_scale": self.similarity_scale}
        np.savez(f"{path}.ids.npz", track_ids=self.track_ids, mean=self.mean, std=self.std, kind=self.kind, **extra)

    @classmethod
    def load(cls, path: Path | str) -> "SongIndex":
        saved = np.load(f"{path}.ids.npz")
        self = cls.__new__(cls)
        self.track_ids, self.mean, self.std = saved["track_ids"], saved["mean"], saved["std"]
        self.kind = str(saved["kind"])
        self.projection = saved["projection"] if "projection" in saved.files else None
        self.similarity_scale = float(saved["similarity_scale"]) if "similarity_scale" in saved.files else 1.0
        self.index = faiss.read_index(f"{path}.faiss")
        _allow_lookup(self.index)
        self._row = {tid: i for i, tid in enumerate(self.track_ids)}
        return self
