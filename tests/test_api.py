"""The server as a whole: its health check, its pages, and what it loads to run."""

import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from test_names import FakeLastFm, FakeLookup

from more_like_this.api import create_app


@pytest.fixture
def client():
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), ranker_mode="off")) as c:
        yield c


def test_health(client):
    assert client.get("/health").json() == {"ranker": "off"}


def test_web_page_is_served_without_hiding_the_api(client):
    page = client.get("/")
    assert page.status_code == 200 and "More Like This" in page.text and "/app.js" in page.text
    assert client.get("/app.js").status_code == 200 and client.get("/style.css").status_code == 200
    assert client.get("/health").json()["ranker"] == "off"  # API routes still win


def test_page_files_are_checked_for_updates_on_every_load(client):
    for path in ("/", "/app.js", "/style.css"):
        r = client.get(path)
        assert r.status_code == 200 and r.headers["cache-control"] == "no-cache"


def test_uploads_and_archive_songs_are_gone(client):
    assert client.post("/search", files={"file": b"x"}).status_code in (404, 405)
    assert client.get("/tracks/2").status_code == 404


def test_the_site_runs_without_the_sound_model_or_audio_libraries():
    """They're large: without them the site fits on a small, free server."""
    heavy = "{'torch', 'transformers', 'librosa', 'faiss', 'pandas', 'soundfile'}"
    code = f"import sys, more_like_this.api; print(sorted({heavy} & set(sys.modules)))"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "[]"
