"""Vibe sliders: vibe scores per song, and the candidate pools the web page re-sorts."""

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from more_like_this.api import create_app
from more_like_this.index import SongIndex
from more_like_this.service import PER_ARTIST, SearchService
from more_like_this.vibes import SIMILARITY_SPREAD, Vibes, similarity_units
from test_api import FakeEmbedder, IDS, tone, upload
from test_names import MBID, FakeLastFm, FakeLookup, TagEmbedder

POOL = 12


def make_vibes(n: int) -> Vibes:
    z = np.stack([np.linspace(-2, 2, n), np.linspace(2, -2, n)], axis=1).astype(np.float32)
    return Vibes(["energy", "valence"], z, step=0.05, pool=POOL)


def tracks_for(ids) -> pd.DataFrame:
    return pd.DataFrame({"title": [f"Song {i}" for i in ids], "artist": [f"Artist {i % 5}" for i in ids],
                         "genre": "Rock", "license": "CC BY"}, index=pd.Index(ids, name="track_id"))


@pytest.fixture
def client():
    E = np.random.default_rng(0).normal(size=(len(IDS), 16)).astype(np.float32)
    service = SearchService(SongIndex(IDS, E), tracks_for(IDS), FakeEmbedder(E), vibes=make_vibes(len(IDS)))
    with TestClient(create_app(service)) as c:
        yield c


def test_vibe_scores_are_z_scores_along_each_saved_direction(tmp_path):
    rng = np.random.default_rng(1)
    prepared = rng.normal(size=(50, 6)).astype(np.float32)
    directions = rng.normal(size=(2, 6)).astype(np.float32)
    raw = prepared @ directions.T
    path = tmp_path / "vibes.npz"
    np.savez(path, vibes=np.array(["energy", "valence"]), directions=directions, mean=raw.mean(0), std=raw.std(0),
             step=0.05, pool=200)
    vibes = Vibes.load(path, prepared)
    assert vibes.names == ["energy", "valence"] and vibes.step == 0.05 and vibes.pool == 200
    assert np.allclose(vibes.z.mean(0), 0, atol=1e-5) and np.allclose(vibes.z.std(0), 1, atol=1e-4)
    assert vibes.of(0) == {"energy": round(float(vibes.z[0, 0]), 2), "valence": round(float(vibes.z[0, 1]), 2)}


def test_genre_scores_get_the_spread_of_similarities():
    scaled = similarity_units(np.array([1.0, 2.0, 3.0, 10.0]))
    assert scaled.std() == pytest.approx(SIMILARITY_SPREAD) and scaled.mean() == pytest.approx(0)
    assert (similarity_units(np.ones(4)) == 0).all()  # all equal: nothing to spread


def test_vibes_endpoint_says_how_to_re_sort(client):
    assert client.get("/vibes").json() == {"vibes": ["energy", "valence"], "step": 0.05, "per_artist": PER_ARTIST}


def test_without_vibe_scores_there_are_no_sliders():
    E = np.random.default_rng(0).normal(size=(len(IDS), 16)).astype(np.float32)
    service = SearchService(SongIndex(IDS, E), tracks_for(IDS), FakeEmbedder(E))
    with TestClient(create_app(service)) as c:
        assert c.get("/vibes").json()["vibes"] == []
        body = upload(c, tone(pitch=230)).json()
        assert body["pool"] == [] and body["results"] and body["results"][0]["vibes"] == {}


def test_upload_sends_the_closest_songs_as_a_pool_with_vibe_scores(client):
    body = upload(client, tone(pitch=230), k=5).json()  # sounds like song 103
    pool = body["pool"]
    assert len(pool) == POOL and pool[0]["track_id"] == 103
    assert [m["similarity"] for m in pool] == sorted((m["similarity"] for m in pool), reverse=True)
    assert all(set(m["vibes"]) == {"energy", "valence"} and m["score"] is None for m in pool)
    # With every slider at 0, re-sorting the pool as GET /vibes describes gives back the results.
    counts, expected = {}, []
    for m in pool:
        if counts.get(m["artist"], 0) < PER_ARTIST and len(expected) < 5:
            counts[m["artist"]] = counts.get(m["artist"], 0) + 1
            expected.append(m["track_id"])
    assert [m["track_id"] for m in body["results"]] == expected


def test_similar_pool_leaves_out_the_song_and_if_asked_its_artist(client):
    body = client.get("/tracks/104/similar", params={"k": 3}).json()
    assert len(body["results"]) == 3 and len(body["pool"]) == POOL
    assert 104 not in [m["track_id"] for m in body["pool"]]
    own = client.get("/tracks/104").json()["artist"]
    body = client.get("/tracks/104/similar", params={"other_artists": True}).json()
    assert body["pool"] and own not in [m["artist"] for m in body["pool"] + body["results"]]


def test_name_search_sends_the_archive_pool_with_genre_scores():
    rng = np.random.default_rng(0)
    E = rng.normal(size=(len(IDS), 8)).astype(np.float32)
    service = SearchService(SongIndex(IDS, E), tracks_for(IDS), TagEmbedder(), embeddings=E,
                            vibes=make_vibes(len(IDS)))
    app = create_app(service, lookup=FakeLookup(), lastfm=FakeLastFm(enabled=False))
    with TestClient(app) as c:
        body = c.get("/songs/like", params={"mbid": MBID}).json()
    pool = body["pool"]
    assert len(pool) == POOL and all(m["basis"] == "genre" and m["vibes"] for m in pool)
    scores = [m["score"] for m in pool]
    assert scores == sorted(scores, reverse=True)  # best genre match first, in similarity units
    archive = [r["track_id"] for r in body["results"] if r["kind"] == "catalog"]
    assert archive and set(archive) <= {m["track_id"] for m in pool}
