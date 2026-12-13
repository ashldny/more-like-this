"""Keeping album covers on the server, against a fake archive (no network)."""

import os

import httpx
import pytest
from fastapi.testclient import TestClient
from test_names import (
    FakeLastFm,
    FakeLookup,
)

from more_like_this.api import create_app
from more_like_this.covers import JPEG, MAX_BYTES, CoverStore

ALBUM = "c0684a74-bf18-4338-87ca-c6f9d25ad237"
PICTURE = JPEG + b"a cover"


def store(tmp_path, answer, asked=None, **kwargs):
    def server(request):
        if asked is not None:
            asked.append(str(request.url))
        return answer() if callable(answer) else answer

    return CoverStore(tmp_path / "covers", httpx.Client(transport=httpx.MockTransport(server)), **kwargs)


def finish(covers):
    """Wait for the covers being fetched."""
    covers.workers.shutdown(wait=True)


def test_the_first_request_goes_to_the_archive_and_the_next_is_served_here(tmp_path):
    asked = []
    covers = store(tmp_path, httpx.Response(200, content=PICTURE), asked)
    with TestClient(create_app(lookup=FakeLookup(), lastfm=FakeLastFm(), covers=covers), follow_redirects=False) as c:
        first = c.get(f"/covers/{ALBUM}/7.jpg")
        assert first.status_code == 307
        assert first.headers["location"] == f"https://coverartarchive.org/release/{ALBUM}/7-250.jpg"
        assert first.headers["cache-control"] == "no-store"  # or browsers would never come back for our copy
        finish(covers)
        second = c.get(f"/covers/{ALBUM.upper()}/7.jpg")
        assert (second.status_code, second.content) == (200, PICTURE)
        assert second.headers["content-type"] == "image/jpeg" and "immutable" in second.headers["cache-control"]
        assert asked == [f"https://coverartarchive.org/release/{ALBUM}/7-250.jpg"]
        # Only ids get through, so it can't be made to fetch or read anything else.
        for bad in ("not-an-id/7", f"{ALBUM}/0", f"{ALBUM}/..%2F7", f"{ALBUM}/x"):
            assert c.get(f"/covers/{bad}.jpg").status_code in (404, 422)


@pytest.mark.parametrize("answer", [
    httpx.Response(503), httpx.Response(200, content=b"<html>busy</html>"),
    httpx.Response(200, content=JPEG + b"x" * MAX_BYTES)])
def test_what_is_not_a_cover_is_not_kept_or_asked_for_again_straight_away(tmp_path, answer):
    asked = []
    covers = store(tmp_path, answer, asked)
    covers._fetch(covers.address(ALBUM, 7), covers.folder / f"{ALBUM}-7.jpg")
    assert covers.get(ALBUM, 7) is None
    finish(covers)
    assert len(asked) == 1
    assert not list(tmp_path.rglob("*.*"))
    covers.close()


def test_covers_not_shown_for_longest_go_first(tmp_path):
    covers = store(tmp_path, httpx.Response(200, content=PICTURE), limit=3)
    for i in range(1, 4):
        path = covers.folder / f"{ALBUM}-{i}.jpg"
        covers._fetch(covers.address(ALBUM, i), path)
        os.utime(path, (i, i))
    assert covers.get(ALBUM, 1)  # shown again, so now 2 is the oldest
    covers._fetch(covers.address(ALBUM, 4), covers.folder / f"{ALBUM}-4.jpg")
    assert {p.stem.split("-")[-1] for p in covers.folder.iterdir()} == {"1", "3", "4"}
    covers.close()
