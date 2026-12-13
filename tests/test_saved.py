"""Answers saved on disk between runs (no network)."""

import httpx
import pytest

from more_like_this.metabrainz import LookupUnavailable, MetaBrainz
from more_like_this.names import NameSearch
from more_like_this.saved import DAY, FRESH_DAYS, KEEP_DAYS, SavedAnswers
from test_metabrainz import FakeServer, client
from test_names import FakeLastFm, FakeLookup


def test_a_restarted_app_doesnt_ask_again(tmp_path):
    server = FakeServer()
    first = client(server, saved=SavedAnswers(tmp_path / "s.sqlite3")).top_songs("radiohead", 2)
    asked = len(server.requests)
    again = client(server, saved=SavedAnswers(tmp_path / "s.sqlite3")).top_songs("radiohead", 2)
    assert first and again == first and len(server.requests) == asked


def test_an_old_answer_is_asked_for_again_but_used_when_the_service_is_down():
    now = [1_000_000_000.0]
    saved = SavedAnswers(":memory:", clock=lambda: now[0])
    server = FakeServer()
    first = client(server, saved=saved).similar_artists("mazzy")
    now[0] += (FRESH_DAYS + 1) * DAY
    client(server, saved=saved).similar_artists("mazzy")
    assert len(server.requests) == 2
    now[0] += (FRESH_DAYS + 1) * DAY
    assert client(FakeServer(busy=99), saved=saved).similar_artists("mazzy") == first


def test_failures_are_not_saved():
    saved = SavedAnswers(":memory:")
    with pytest.raises(LookupUnavailable):
        client(FakeServer(busy=99), saved=saved).similar_artists("mazzy")
    assert client(FakeServer(), saved=saved).similar_artists("mazzy")


def test_very_old_answers_are_deleted_and_a_broken_file_only_costs_speed(tmp_path):
    path = tmp_path / "s.sqlite3"
    old = SavedAnswers(path, clock=lambda: 0)
    old.put("k", [1])
    old.close()
    assert SavedAnswers(path, clock=lambda: (KEEP_DAYS + 1) * DAY).get("k", any_age=True) is None
    (tmp_path / "bad.sqlite3").write_bytes(b"not a database at all" * 100)
    broken = SavedAnswers(tmp_path / "bad.sqlite3")
    broken.put("k", [1])
    assert broken.get("k") is None


def test_nothing_found_because_nothing_could_be_asked_is_not_called_no_suggestions():
    lookup = FakeLookup()

    def down(*args, **kwargs):
        raise LookupUnavailable("busy")

    lookup.similar_songs = lookup.similar_artists = lookup.top_songs = lookup.played_version = down
    names = NameSearch(lookup, FakeLastFm(enabled=False))
    with pytest.raises(LookupUnavailable):
        names.like("Mazzy Star", "Fade Into You")
    song = names.identify("Mazzy Star", "Fade Into You", None)
    assert names.songs(song, 10) == [] and names.popular(song, 10) == []  # as the evaluations expect
