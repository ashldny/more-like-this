import io

import numpy as np
import pandas as pd
import pytest
import soundfile as sf
from fastapi.testclient import TestClient

from more_like_this.api import MAX_UPLOAD_MB, create_app
from more_like_this.index import SongIndex
from more_like_this.service import MAX_SECONDS, SearchService, middle

SR = 8000
IDS = np.arange(100, 120)


class FakeEmbedder:
    """Pretends to be a model: maps a tone's pitch to one of the catalog songs' embeddings.

    A 200 Hz tone "sounds like" song 100, 210 Hz like song 101, and so on.
    """

    model_name = "fake"
    sample_rate = SR

    def __init__(self, catalog: np.ndarray):
        self.catalog = catalog
        self.lengths = []

    def embed_audio(self, waveforms):
        self.lengths += [len(w) for w in waveforms]
        out = []
        for w in waveforms:
            spectrum = np.abs(np.fft.rfft(w))
            pitch = np.argmax(spectrum) * SR / len(w)
            out.append(self.catalog[int(round((pitch - 200) / 10))])
        return np.stack(out)


def tone(pitch=200.0, seconds=5.0, volume=0.3, fmt="WAV") -> bytes:
    t = np.arange(int(seconds * SR)) / SR
    buf = io.BytesIO()
    sf.write(buf, (volume * np.sin(2 * np.pi * pitch * t)).astype(np.float32), SR, format=fmt)
    return buf.getvalue()


@pytest.fixture
def setup():
    E = np.random.default_rng(0).normal(size=(len(IDS), 16)).astype(np.float32)
    tracks = pd.DataFrame({
        "title": [f"Song {i}" for i in IDS],
        "artist": [f"Artist {i % 5}" for i in IDS],
        "genre": "Rock",
        "license": [None] + ["CC BY"] * (len(IDS) - 1),
    }, index=pd.Index(IDS, name="track_id"))
    embedder = FakeEmbedder(E)
    service = SearchService(SongIndex(IDS, E), tracks, embedder, audio=lambda tid: b"ID3 fake mp3 %d" % tid)
    with TestClient(create_app(service)) as client:
        yield client, embedder


def upload(client, data, name="song.wav", **params):
    return client.post("/search", files={"file": (name, data)}, params=params)


def test_health(setup):
    client, _ = setup
    assert client.get("/health").json() == {"songs": 20, "model": "fake"}


def test_search_finds_the_song_that_sounds_the_same(setup):
    client, _ = setup
    r = upload(client, tone(pitch=230), k=5)  # sounds like song 103
    assert r.status_code == 200
    body = r.json()
    assert body["seconds_total"] == body["seconds_used"] == 5.0
    results = body["results"]
    assert len(results) == 5
    assert results[0]["track_id"] == 103 and results[0]["title"] == "Song 103"
    assert results[0]["similarity"] == pytest.approx(1, abs=1e-4)
    assert results[0]["audio_url"] == "/tracks/103/audio"
    assert [m["similarity"] for m in results] == sorted((m["similarity"] for m in results), reverse=True)


def test_flac_and_ogg_uploads_work(setup):
    client, _ = setup
    for fmt in ("FLAC", "OGG"):
        assert upload(client, tone(pitch=250, fmt=fmt), name=f"x.{fmt.lower()}").json()["results"][0]["track_id"] == 105


def test_long_upload_uses_only_the_middle(setup):
    client, embedder = setup
    body = upload(client, tone(pitch=200, seconds=90)).json()
    assert body["seconds_total"] == 90.0 and body["seconds_used"] == MAX_SECONDS
    assert embedder.lengths[-1] == MAX_SECONDS * SR


def test_middle_is_centred():
    w = np.arange(100)
    assert (middle(w, sample_rate=1, seconds=10) == np.arange(45, 55)).all()
    assert (middle(w, sample_rate=1, seconds=200) == w).all()


@pytest.mark.parametrize("data, status, words", [
    (b"definitely not audio", 415, "Couldn't read"),
    (tone(seconds=1.5), 422, "at least"),
    (tone(volume=0), 422, "silent"),
])
def test_unusable_uploads_get_a_helpful_error(setup, data, status, words):
    client, _ = setup
    r = upload(client, data)
    assert r.status_code == status and words in r.json()["detail"]


def test_too_large_upload_is_refused(setup):
    client, embedder = setup
    r = upload(client, b"0" * (MAX_UPLOAD_MB * 1024 * 1024 + 1))
    assert r.status_code == 413 and embedder.lengths == []


def test_k_is_limited(setup):
    client, _ = setup
    assert upload(client, tone(), k=0).status_code == 422
    assert upload(client, tone(), k=51).status_code == 422


def test_track_details_and_missing_licence(setup):
    client, _ = setup
    assert client.get("/tracks/101").json() == {
        "track_id": 101, "title": "Song 101", "artist": "Artist 1", "genre": "Rock",
        "license": "CC BY", "audio_url": "/tracks/101/audio", "page_url": None, "sounds": []}
    assert client.get("/tracks/100").json()["license"] is None


def test_similar_leaves_out_the_song_itself(setup):
    client, _ = setup
    results = client.get("/tracks/104/similar", params={"k": 3}).json()["results"]
    assert len(results) == 3 and 104 not in [m["track_id"] for m in results]


def test_audio_is_served_as_mp3(setup):
    client, _ = setup
    r = client.get("/tracks/107/audio")
    assert r.status_code == 200 and r.headers["content-type"] == "audio/mpeg"
    assert r.content == b"ID3 fake mp3 107"


@pytest.mark.parametrize("path", ["/tracks/999", "/tracks/999/similar", "/tracks/999/audio"])
def test_unknown_track_is_404(setup, path):
    client, _ = setup
    assert client.get(path).status_code == 404


def artists(results):
    return [m["artist"] for m in results]


def test_at_most_two_songs_per_artist_by_default(setup):
    client, _ = setup
    results = upload(client, tone(pitch=200), k=10).json()["results"]
    assert len(results) == 10
    assert max(artists(results).count(a) for a in set(artists(results))) == 2


def test_per_artist_zero_means_no_limit(setup):
    client, _ = setup
    limited = upload(client, tone(pitch=200), k=20).json()["results"]
    unlimited = upload(client, tone(pitch=200), k=20, per_artist=0).json()["results"]
    assert len(limited) == 10 and len(unlimited) == 20  # 5 artists x 2 songs, versus every song


def test_similar_can_leave_out_the_songs_own_artist(setup):
    client, _ = setup
    own = client.get("/tracks/104").json()["artist"]
    for per_artist in (0, 1):
        results = client.get("/tracks/104/similar", params={"k": 10, "other_artists": True, "per_artist": per_artist}).json()["results"]
        assert own not in artists(results)


def test_web_page_is_served_without_hiding_the_api(setup):
    client, _ = setup
    page = client.get("/")
    assert page.status_code == 200 and "More Like This" in page.text and "/app.js" in page.text
    assert client.get("/app.js").status_code == 200 and client.get("/style.css").status_code == 200
    assert client.get("/health").json()["model"] == "fake"  # API routes still win


class TaggingEmbedder(FakeEmbedder):
    """Like FakeEmbedder, and can also tag sounds, as AST does: tag i is "on" when dimension i is high."""

    tag_names = ["Music", "Acoustic guitar", "Drum", "Female singing", "Sad music"]

    def tag_probs(self, embeddings):
        return 1 / (1 + np.exp(-3 * np.asarray(embeddings)[:, : len(self.tag_names)]))


@pytest.fixture
def tagging(setup):
    client, embedder = setup
    service = client.app.state.service
    tagger = TaggingEmbedder(embedder.catalog)
    tagged = SearchService(service.index, service.tracks, tagger, audio=service._audio, embeddings=embedder.catalog)
    with TestClient(create_app(tagged)) as tagged_client:
        yield tagged_client, tagged


def test_untagged_model_gives_no_reasons(setup):
    client, _ = setup
    body = upload(client, tone(pitch=230)).json()
    assert body["heard"] == [] and all(m["reasons"] == [] for m in body["results"])


def test_search_says_what_it_heard_and_why_each_song_matches(tagging):
    client, service = tagging
    body = upload(client, tone(pitch=230)).json()  # sounds like song 103
    names = {"acoustic guitar", "drum", "female singing", "sad music"}
    assert body["heard"] and set(body["heard"]) <= names  # "music" is never a reason
    best = body["results"][0]
    assert best["track_id"] == 103
    # A song shares with itself every sound that stands out in it (up to 3).
    assert best["reasons"] == service.heard_in(103)[:3]
    assert all(set(m["reasons"]) <= names for m in body["results"])


def test_similar_and_track_details_include_sounds(tagging):
    client, service = tagging
    assert client.get("/tracks/104").json()["sounds"] == service.heard_in(104)
    results = client.get("/tracks/104/similar").json()["results"]
    assert any(m["reasons"] for m in results)
