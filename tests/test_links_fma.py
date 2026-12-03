"""Each archive song's link to freemusicarchive.org."""

import pandas as pd
from fastapi.testclient import TestClient

from more_like_this import data
from more_like_this.api import create_app
from more_like_this.index import SongIndex
from more_like_this.service import SearchService
from test_api import FakeEmbedder, IDS

import numpy as np


def test_before_checking_every_song_gets_its_2017_page_over_https(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)
    monkeypatch.setattr(data, "METADATA_DIR", tmp_path)
    pd.DataFrame({"track_id": [2, 3], "track_url": ["http://freemusicarchive.org/music/AWOL/A/Food", None],
                  "artist_url": ["x", "y"]}).to_csv(tmp_path / "raw_tracks.csv", index=False)
    links = data.load_links("medium")
    assert links[2] == "https://freemusicarchive.org/music/AWOL/A/Food" and pd.isna(links[3])


def test_after_checking_the_checked_links_are_used(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)
    pd.DataFrame({"track_id": [2, 3, 5], "url": ["https://fma/music/A/B/C", "https://fma/music/A/", ""],
                  "kind": ["song", "artist", "none"]}).to_csv(data.links_path("medium"), index=False)
    links = data.load_links("medium")
    assert links[2] == "https://fma/music/A/B/C" and links[3] == "https://fma/music/A/" and pd.isna(links[5])


def test_tracks_and_results_carry_their_page():
    E = np.random.default_rng(0).normal(size=(len(IDS), 16)).astype(np.float32)
    tracks = pd.DataFrame({"title": [f"Song {i}" for i in IDS], "artist": "Artist", "genre": "Rock",
                           "license": "CC BY", "page_url": [f"https://fma/music/A/B/{i}" for i in IDS]},
                          index=pd.Index(IDS, name="track_id"))
    tracks.loc[101, "page_url"] = None  # no page left
    service = SearchService(SongIndex(IDS, E), tracks, FakeEmbedder(E))
    with TestClient(create_app(service)) as c:
        assert c.get("/tracks/100").json()["page_url"] == "https://fma/music/A/B/100"
        assert c.get("/tracks/101").json()["page_url"] is None
        results = c.get("/tracks/100/similar", params={"per_artist": 0}).json()["results"]
        assert all(m["page_url"] in (None, f"https://fma/music/A/B/{m['track_id']}") for m in results)
