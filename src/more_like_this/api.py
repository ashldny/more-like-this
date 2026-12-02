"""Web API: upload a song (or a microphone recording of one), get similar songs back.

Run with:  uv run uvicorn more_like_this.api:app --reload
Then open http://127.0.0.1:8000 for the web page, or http://127.0.0.1:8000/docs to try
every endpoint directly.

Environment variables (optional):
  MLT_SUBSET  small | medium   which catalog to load (default: the largest with an index)
  MLT_MODEL   clap | ast       which embedding model (default: clap)
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, Request, Response, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .service import PER_ARTIST, QueryError, SearchService

MAX_UPLOAD_MB = 30
WEB_DIR = Path(__file__).parent / "web"  # the web page: index.html, style.css, app.js


class Track(BaseModel):
    track_id: int
    title: str | None
    artist: str | None
    genre: str | None
    license: str | None  # Creative Commons licence: credit the artist when playing a song
    audio_url: str


class Match(Track):
    similarity: float  # cosine similarity, 1 = identical


class SearchResponse(BaseModel):
    seconds_total: float
    seconds_used: float
    results: list[Match]


class Health(BaseModel):
    songs: int
    model: str


def create_app(service: SearchService | None = None) -> FastAPI:
    """Build the app. Tests pass in their own service; normally it is loaded from disk at start-up."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Loading the model and index takes a few seconds, so it happens once, at start-up.
        app.state.service = service or SearchService.from_files(
            subset=os.environ.get("MLT_SUBSET"), model=os.environ.get("MLT_MODEL", "clap"))
        yield

    app = FastAPI(title="More Like This", summary="Find songs that sound like a song you upload.", lifespan=lifespan)

    def get_service(request: Request) -> SearchService:
        return request.app.state.service

    def track_info(svc: SearchService, track_id: int) -> dict:
        return svc.track(track_id) | {"audio_url": f"/tracks/{track_id}/audio"}

    def known(svc: SearchService, track_id: int) -> None:
        if not svc.has(track_id):
            raise HTTPException(404, f"No song with id {track_id} in the catalog")

    @app.get("/health")
    def health(request: Request) -> Health:
        svc = get_service(request)
        return Health(songs=len(svc), model=svc.embedder.model_name)

    # Plain `def` (not `async def`): FastAPI runs these in a thread pool, so a slow
    # embedding doesn't freeze the whole server.
    @app.post("/search")
    def search(request: Request, file: UploadFile = File(..., description="MP3, WAV, FLAC or OGG"),
               k: int = Query(10, ge=1, le=50),
               per_artist: int = Query(PER_ARTIST, ge=0, description="max results per artist; 0 = no limit"),
               ) -> SearchResponse:
        svc = get_service(request)
        data = file.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
        if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
            raise HTTPException(413, f"File too large: the limit is {MAX_UPLOAD_MB} MB")
        try:
            result = svc.search_audio(data, k, per_artist or None)
        except QueryError as e:
            raise HTTPException(e.status, str(e)) from e
        return SearchResponse(
            seconds_total=round(result.seconds_total, 2),
            seconds_used=round(result.seconds_used, 2),
            results=[Match(**track_info(svc, m.track_id), similarity=m.similarity) for m in result.matches],
        )

    @app.get("/tracks/{track_id}")
    def track(request: Request, track_id: int) -> Track:
        svc = get_service(request)
        known(svc, track_id)
        return Track(**track_info(svc, track_id))

    @app.get("/tracks/{track_id}/similar")
    def similar(request: Request, track_id: int, k: int = Query(10, ge=1, le=50),
                per_artist: int = Query(PER_ARTIST, ge=0, description="max results per artist; 0 = no limit"),
                other_artists: bool = Query(False, description="leave out the song's own artist")) -> list[Match]:
        svc = get_service(request)
        known(svc, track_id)
        matches = svc.similar(track_id, k, per_artist or None, other_artists)
        return [Match(**track_info(svc, m.track_id), similarity=m.similarity) for m in matches]

    @app.get("/tracks/{track_id}/audio", response_class=Response,
             responses={200: {"content": {"audio/mpeg": {}}}})
    def audio(request: Request, track_id: int) -> Response:
        svc = get_service(request)
        known(svc, track_id)
        return Response(svc.audio(track_id), media_type="audio/mpeg",
                        headers={"Cache-Control": "public, max-age=86400"})

    # The web page, served last so it never hides an API route.
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
    return app


app = create_app()
