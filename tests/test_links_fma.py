"""Each archive song's link to freemusicarchive.org."""

import pandas as pd

from more_like_this import data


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
