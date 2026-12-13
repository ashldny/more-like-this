"""The private dashboard's routes: /admin, the page, and /admin/api/..., its numbers.

Only for the app's owner. The page itself holds no data (it's a shell that asks for the
numbers), so it's served to anyone who finds it, marked "noindex" and linked from nowhere. The
numbers are only given:
  - with no MLT_ADMIN_TOKEN set (running it on your own computer): to requests made on this
    computer, never through a proxy;
  - with MLT_ADMIN_TOKEN set (set it before the app runs anywhere else): to requests that send
    it, as "Authorization: Bearer <token>", from anywhere, this computer included. The page
    asks for it once and keeps it in the browser.
"""

import csv
import io
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse

from . import dashboard
from .metabrainz import LookupUnavailable
from .ratings import default_path

PAGE_DIR = Path(__file__).with_name("admin_page")
LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost"}
PROXY_HEADERS = ("forwarded", "x-forwarded-for", "x-real-ip")
NOT_LISTED = {"Cache-Control": "no-cache", "X-Robots-Tag": "noindex, nofollow"}
TZ = Query(0, ge=-14 * 60, le=14 * 60, description="the viewer's offset from UTC in minutes (east is +)")


def admin_token() -> str:
    return (os.environ.get("MLT_ADMIN_TOKEN") or "").strip()


def owner_only(request: Request) -> None:
    """Let only the owner through: see the top of this file."""
    token = admin_token()
    if token:
        given = request.headers.get("authorization", "")
        scheme, _, value = given.partition(" ")
        if scheme.lower() != "bearer" or not secrets.compare_digest(value.strip().encode(), token.encode()):
            raise HTTPException(401, "This needs the admin key.", headers={"WWW-Authenticate": "Bearer"})
        return
    host = request.client.host if request.client else ""
    if host not in LOCAL_HOSTS or any(h in request.headers for h in PROXY_HEADERS):
        raise HTTPException(403, "The dashboard only opens on the computer the app runs on. "
                                 "To open it from elsewhere, set MLT_ADMIN_TOKEN.")


@contextmanager
def database(request: Request):
    """The ratings database, read-only: the app's own connection when it has one open (tests),
    otherwise the file, opened just for this request. None when nothing has been rated yet."""
    store = request.app.state.ratings
    if store is not None:
        yield store.db
        return
    path = default_path()
    if not path.exists():
        yield None
        return
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        yield db
    finally:
        db.close()


def genre_book(request: Request) -> dashboard.GenreBook:
    state = request.app.state
    if getattr(state, "genre_book", None) is None:
        state.genre_book = dashboard.GenreBook()
    return state.genre_book


def read(request: Request) -> tuple[dashboard.Data, int | None]:
    with database(request) as db:
        if db is None:
            return dashboard.Data(), None
        return dashboard.collect(db), dashboard.training_songs(db)


router = APIRouter(include_in_schema=False)


@router.get("/admin")
def admin_page() -> FileResponse:
    return FileResponse(PAGE_DIR / "index.html", headers=NOT_LISTED)


@router.get("/admin/{name}")
def admin_file(name: str) -> FileResponse:
    if name not in {"admin.js", "admin.css"}:
        raise HTTPException(404)
    return FileResponse(PAGE_DIR / name, headers=NOT_LISTED)


@router.get("/admin/api/stats", dependencies=[Depends(owner_only)])
def stats(request: Request, response: Response, rater: str | None = Query(None, max_length=64),
          tz: int = TZ) -> dict:
    """Everything the dashboard shows (dashboard.summarize)."""
    data, training = read(request)
    response.headers["Cache-Control"] = "no-store"
    return dashboard.summarize(data, genre_book(request).genres, request.app.state.rating_pool,
                               rater=rater or None, tz_minutes=tz, training=training)


@router.get("/admin/api/detail", dependencies=[Depends(owner_only)])
def detail(request: Request, response: Response, kind: Literal["song", "suggestion"],
           key: str = Query(..., min_length=1, max_length=500, description="the song's listens.song_key")) -> dict:
    """One song from the tables in full: a looked-up song's rounds with every suggestion, or every
    rating one suggestion got."""
    book = genre_book(request).genres
    with database(request) as db:
        if db is None:
            raise HTTPException(404, "Nothing has been rated yet.")
        data = dashboard.collect(db)
        found = (dashboard.song_detail(db, data, book, key) if kind == "song"
                 else dashboard.suggestion_detail(data, book, key))
    if found is None:
        raise HTTPException(404, "No such song in the ratings.")
    response.headers["Cache-Control"] = "no-store"
    return found


@router.get("/admin/api/ratings.csv", dependencies=[Depends(owner_only)])
def ratings_csv(request: Request, tz: int = TZ) -> Response:
    """Every rating as a spreadsheet."""
    data, _ = read(request)
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(dashboard.CSV_COLUMNS)
    writer.writerows(dashboard.csv_rows(data, genre_book(request).genres, tz))
    return Response("﻿" + out.getvalue(), media_type="text/csv; charset=utf-8",  # the BOM: Excel reads it as UTF-8
                    headers={"Content-Disposition": 'attachment; filename="ratings.csv"', "Cache-Control": "no-store"})


@router.post("/admin/api/genres", dependencies=[Depends(owner_only)])
def fetch_genres(request: Request) -> dict:
    """Look up the genres of rated songs that don't have them yet (ListenBrainz, ~1 request per 50)."""
    data, _ = read(request)
    mbids = {r["mbid"] for r in data.ratings} | {r["song"].get("mbid") for r in data.ratings}
    book = genre_book(request)
    try:
        fetched = book.fill(request.app.state.names.lookup.details, mbids)
    except (LookupUnavailable, httpx.HTTPError) as e:
        raise HTTPException(503, "ListenBrainz didn't answer. Try again in a minute.") from e
    return {"fetched": fetched, "missing": len(book.missing(mbids))}
