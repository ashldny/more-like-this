"""The song map's files: genre groups, links between songs, the layout's scale, and the routes that serve them."""

import json

import numpy as np
import pytest
from fastapi.testclient import TestClient
from test_names import FakeLastFm, FakeLookup

from more_like_this.api import create_app
from more_like_this.songmap import NONE, REACH, family, famous, fit, heart, links, save


def test_genres_are_grouped_by_their_votes():
    assert family([("hip hop", 3), ("pop", 2), ("trap", 1)]) == "Hip-Hop"
    assert family([("rock", 2), ("alternative metal", 1), ("nu metal", 2)]) == "Metal"
    assert family([("country rock", 1)]) == "Folk and Country"
    assert family([("rock", 3), ("indie rock", 2)]) == "Indie and Alternative"  # "rock" alone says little
    assert family([("post-punk", 2), ("rock", 1)]) == "Indie and Alternative"
    assert family([("trap", 1), ("pop punk", 5)]) == "Punk"
    assert family([("k-pop", 1), ("dance-pop", 1), ("pop", 0.5)]) == "K-Pop"
    assert family([("spoken word", 4)]) == family([]) == "Other"


def test_recent_hits_need_fewer_listeners_to_count_as_famous():
    assert famous(3_770, 2012) and not famous(3_770, 1999) and not famous(3_770, None)
    assert famous(22_000, 1975) and not famous(1_500, 2020)


def test_links_join_each_song_to_its_closest_matches_once():
    matches = np.array([[1, 2], [0, 2], [1, -1], [-1, -1]])
    assert links(matches, per_song=1).tolist() == [[0, 1], [1, 2]]
    assert links(matches, per_song=2).tolist() == [[0, 1], [0, 2], [1, 2]]


def test_fit_keeps_the_shape_and_pulls_strays_in():
    cloud = np.random.default_rng(0).normal(size=(2000, 3)) + 50
    cloud[0] = [5000, 50, 50]
    P = fit(cloud)
    r = np.linalg.norm(P, axis=1)
    assert r.max() <= REACH + 1e-9 and r[0] == pytest.approx(REACH)
    assert np.mean(r <= 1) >= 0.99
    assert np.abs(np.median(P, axis=0)).max() < 0.05


def test_heart_is_in_the_crowd_not_between_two_groups():
    rng = np.random.default_rng(0)
    crowd, few = rng.normal(0, 0.05, (300, 3)), rng.normal(0, 0.05, (100, 3)) + [10, 0, 0]
    assert np.linalg.norm(heart(np.vstack([crowd, few]))) < 0.3


@pytest.fixture
def served(tmp_path):
    path = tmp_path / "map"
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), song_map=path)) as client:
        yield client, path


def test_the_map_is_served_as_the_page_reads_it(served):
    client, path = served
    P = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
    matches = np.array([[1, -1], [0, -1], [3, 0], [2, -1]])
    save(path, P, matches, ["m0", "m1", "m2", "m3"], ["Á", "b", "c", "d"], ["w", "x", "y", "z"], ["Folk", "Rock", "Rock", "Rock"])

    about = client.get("/map/songs.json").json()
    assert (about["songs"], about["links"], about["matches"]) == (4, 3, 2)
    assert about["ids"] == ["m0", "m1", "m2", "m3"] and about["titles"][0] == "Á"
    assert [(g["name"], g["songs"]) for g in about["genres"]] == [("Rock", 3), ("Folk", 1)]

    data = client.get("/map/songs.bin").content
    assert len(data) == 3 * 8 + 4 * 2 * 4 + 4 * 6 + 4
    assert np.frombuffer(data, "<u4", 6).reshape(3, 2).tolist() == [[0, 1], [0, 2], [2, 3]]
    assert np.frombuffer(data, "<u4", 8, offset=24).reshape(4, 2).tolist() == [[1, NONE], [0, NONE], [3, 0], [2, NONE]]
    xyz = np.frombuffer(data, "<i2", 12, offset=56).reshape(4, 3) / 32767 * about["reach"]
    assert np.abs(xyz - fit(P)).max() < 1e-4
    assert list(data[-4:]) == [1, 0, 0, 0]


def test_a_missing_map_says_how_to_make_it(served):
    client, _ = served
    answer = client.get("/map/songs.json")
    assert answer.status_code == 404 and "build_map.py" in json.dumps(answer.json())
    assert client.get("/map/songs.exe").status_code == 422
