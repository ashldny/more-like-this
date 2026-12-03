"""Web API: upload a song or pick one by name, get similar songs back.

Run with:  uv run uvicorn more_like_this.api:app --reload
Then open http://127.0.0.1:8000 for the web page, or http://127.0.0.1:8000/docs to try
every endpoint directly.

Environment variables (optional):
  MLT_SUBSET  small | medium   which catalog to load (default: the largest with an index)
  MLT_MODEL   ast | clap       which embedding model (default: ast, which can also name
                               the sounds it hears, used to explain matches)
  MLT_USER_AGENT               who is asking, sent to MusicBrainz and ListenBrainz:
                               "AppName/version ( contact-url-or-email )". Set it before
                               running the app for other people.
  MLT_LISTENBRAINZ_TOKEN       a free ListenBrainz token (listenbrainz.org/settings): without
                               it, fewer well-known songs can be shown. Keep it out of git.
  MLT_LASTFM_KEY               a free Last.fm API key (last.fm/api/account/create): adds
                               "people who play this song also play" results. Keep it out of git.
"""

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import httpx
from fastapi import FastAPI, File, HTTPException, Query, Request, Response, UploadFile
from fastapi import Path as PathParam
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .lastfm import LastFm
from .links import LinkError, LinkReader
from .metabrainz import LookupUnavailable, MetaBrainz
from .names import NameSearch, Popular, Update
from .service import PER_ARTIST, QueryError, SearchService

MAX_UPLOAD_MB = 30
WEB_DIR = Path(__file__).parent / "web"  # the web page: index.html, style.css, app.js
MBID = r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"  # a MusicBrainz id


class Track(BaseModel):
    track_id: int
    title: str | None
    artist: str | None
    genre: str | None
    license: str | None  # Creative Commons licence: credit the artist when playing a song
    audio_url: str
    # The song's page on freemusicarchive.org, where it plays in full; its artist's page when the
    # song's own page is gone; None when neither is (see scripts/check_fma_links.py).
    page_url: str | None = None
    sounds: list[str] = []  # sounds that stand out in this song, e.g. ["acoustic guitar", "sad music"]


class Match(Track):
    kind: Literal["catalog"] = "catalog"  # a Free Music Archive song: it can be played here
    similarity: float  # 0-1, higher = closer (cosine similarity for sound, genre strength for genre)
    basis: Literal["sound", "genre"] = "sound"  # compared by audio, or matched to a named song's genres
    reasons: list[str] = []  # sounds shared with the query (sound), or the query's genres it has (genre)
    # For vibe sliders (see GET /vibes): how far above the catalog average the song is on each vibe,
    # in standard deviations, and the score a slider adds to (similarity units; None: the similarity).
    vibes: dict[str, float] = {}
    score: float | None = None


class Song(BaseModel):
    """A song from MusicBrainz, the open music encyclopedia."""
    mbid: str | None  # MusicBrainz recording id; None for a song MusicBrainz doesn't know
    title: str
    artist: str
    year: int | None = None
    genres: list[str] = []  # most agreed on first; filled in when a song is looked up, not in search results


class PopularMatch(BaseModel):
    kind: Literal["popular"] = "popular"  # a well-known song, found through what listeners play: no audio here
    mbid: str | None  # MusicBrainz recording id, when known
    title: str
    artist: str
    listeners: int | None  # ListenBrainz users who played it, when known
    # lastfm: people who play the looked-up song also play this one.
    # listenbrainz: people who play the looked-up song's artist also play this one's artist.
    found_by: list[Literal["lastfm", "listenbrainz"]]


class NameResponse(BaseModel):
    song: Song  # the song that was looked up
    results: list[Annotated[Match | PopularMatch, Field(discriminator="kind")]]
    waiting_for: list[Literal["lastfm", "listenbrainz", "archive"]] = []  # sources still working (streaming only)
    pool: list[Match] = []  # archive candidates for the vibe sliders: see GET /vibes


class Link(BaseModel):
    title: str
    artist: str | None  # None when the site doesn't say (Spotify links)
    source: Literal["spotify", "youtube", "apple"]


class SearchResponse(BaseModel):
    seconds_total: float
    seconds_used: float
    heard: list[str] = []  # sounds that stand out in the upload
    results: list[Match]
    pool: list[Match] = []  # candidates for the vibe sliders: see GET /vibes


class SimilarResponse(BaseModel):
    results: list[Match]
    pool: list[Match] = []  # candidates for the vibe sliders: see GET /vibes


class VibeInfo(BaseModel):
    """How to re-sort results with vibe sliders, which the web page does itself so a slider moves instantly.

    With a slider at strength s (from -2 to 2) for each vibe v, every song in a response's `pool`
    scores  score + step * sum(s_v * vibes[v])  (score: the song's `score`, or its `similarity` when
    that's None). Sort by that, keep at most `per_artist` songs per artist, and show as many as there
    were archive songs in `results`, in the places they had.
    """
    vibes: list[str]  # empty when the catalog has no vibe scores: show no sliders
    step: float
    per_artist: int


class Health(BaseModel):
    songs: int
    model: str


def create_app(service: SearchService | None = None, lookup: MetaBrainz | None = None,
               lastfm: LastFm | None = None, links: LinkReader | None = None) -> FastAPI:
    """Build the app. Tests pass in their own service and lookups; normally the service is
    loaded from disk at start-up and the lookups talk to MusicBrainz, ListenBrainz and Last.fm."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Loading the model and index takes a few seconds, so it happens once, at start-up.
        app.state.service = service or SearchService.from_files(
            subset=os.environ.get("MLT_SUBSET"), model=os.environ.get("MLT_MODEL", "ast"))
        app.state.names = NameSearch(lookup or MetaBrainz(), app.state.service, lastfm or LastFm())
        app.state.links = links or LinkReader()
        yield

    app = FastAPI(title="More Like This", summary="Find songs that sound like a song you upload.", lifespan=lifespan)

    def get_service(request: Request) -> SearchService:
        return request.app.state.service

    def track_info(svc: SearchService, track_id: int) -> dict:
        return svc.track(track_id) | {"audio_url": f"/tracks/{track_id}/audio"}

    def match(svc: SearchService, m) -> Match:
        return Match(**track_info(svc, m.track_id), similarity=m.similarity, basis=m.basis, reasons=m.reasons,
                     vibes=m.vibes, score=m.score)

    def popular(p: Popular) -> PopularMatch:
        return PopularMatch(mbid=p.song.mbid or None, title=p.song.title, artist=p.song.artist,
                            listeners=p.song.listeners or None, found_by=p.found_by)

    def name_response(svc: SearchService, u: Update) -> NameResponse:
        s = u.song
        return NameResponse(
            song=Song(mbid=s.mbid or None, title=s.title, artist=s.artist, year=s.year,
                      genres=[g for g, _ in s.genres]),
            results=[popular(r) if isinstance(r, Popular) else match(svc, r) for r in u.results],
            waiting_for=u.waiting_for,
            pool=[match(svc, m) for m in u.pool],
        )

    def check_song(request: Request, artist: str | None, title: str | None, mbid: str | None) -> None:
        """Fail early, with a proper status, before a stream has started."""
        if not mbid and not (artist and artist.strip() and title and title.strip()):
            raise HTTPException(422, "Give an artist and a title, or a MusicBrainz id (mbid)")
        if mbid:
            try:
                request.app.state.names.lookup.song(mbid.lower())  # cached: the search won't ask again
            except LookupUnavailable as e:
                raise HTTPException(503, str(e)) from e
            except httpx.HTTPStatusError as e:
                if e.response.status_code in (400, 404):
                    raise HTTPException(404, "No song with that id on MusicBrainz") from e
                raise HTTPException(502, "The music database gave an error. Try again later.") from e

    def known(svc: SearchService, track_id: int) -> None:
        if not svc.has(track_id):
            raise HTTPException(404, f"No song with id {track_id} in the catalog")

    @app.get("/health")
    def health(request: Request) -> Health:
        svc = get_service(request)
        return Health(songs=len(svc), model=svc.embedder.model_name)

    @app.get("/vibes")
    def vibes(request: Request) -> VibeInfo:
        svc = get_service(request)
        v = svc.vibes
        return VibeInfo(vibes=v.names if v else [], step=v.step if v else 0.0, per_artist=PER_ARTIST)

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
            heard=result.heard,
            results=[match(svc, m) for m in result.matches],
            pool=[match(svc, m) for m in result.pool],
        )

    @app.get("/tracks/{track_id}")
    def track(request: Request, track_id: int) -> Track:
        svc = get_service(request)
        known(svc, track_id)
        return Track(**track_info(svc, track_id), sounds=svc.heard_in(track_id))

    @app.get("/tracks/{track_id}/similar")
    def similar(request: Request, track_id: int, k: int = Query(10, ge=1, le=50),
                per_artist: int = Query(PER_ARTIST, ge=0, description="max results per artist; 0 = no limit"),
                other_artists: bool = Query(False, description="leave out the song's own artist")) -> SimilarResponse:
        svc = get_service(request)
        known(svc, track_id)
        found = svc.similar(track_id, k, per_artist or None, other_artists)
        return SimilarResponse(results=[match(svc, m) for m in found.matches], pool=[match(svc, m) for m in found.pool])

    @app.get("/tracks/{track_id}/audio", response_class=Response,
             responses={200: {"content": {"audio/mpeg": {}}}})
    def audio(request: Request, track_id: int) -> Response:
        svc = get_service(request)
        known(svc, track_id)
        return Response(svc.audio(track_id), media_type="audio/mpeg",
                        headers={"Cache-Control": "public, max-age=86400"})

    @app.get("/songs/search")
    def find_songs(request: Request, q: str = Query(..., min_length=2, max_length=200,
                                                     description="title and/or artist, e.g. 'jolene dolly parton'"),
                   limit: int = Query(8, ge=1, le=20)) -> list[Song]:
        """Songs on MusicBrainz matching the words, best known version first."""
        try:
            found = request.app.state.names.search(q, limit)
        except LookupUnavailable as e:
            raise HTTPException(503, str(e)) from e
        return [Song(mbid=s.mbid, title=s.title, artist=s.artist, year=s.year) for s in found]

    Artist = Query(None, max_length=200, description="e.g. 'Dolly Parton'")
    Title = Query(None, max_length=200, description="e.g. 'Jolene'")
    Mbid = Query(None, pattern=MBID, description="a MusicBrainz recording id, instead of artist and title")

    @app.get("/songs/like")
    def songs_like(request: Request, artist: str | None = Artist, title: str | None = Title,
                   mbid: str | None = Mbid, k: int = Query(10, ge=1, le=50)) -> NameResponse:
        """Well-known songs that listeners play around this one, mixed with archive songs in its genres."""
        check_song(request, artist, title, mbid)
        update = request.app.state.names.like(artist, title, mbid and mbid.lower(), k)
        return name_response(get_service(request), update)

    @app.get("/songs/like/stream", response_class=StreamingResponse,
             responses={200: {"content": {"text/event-stream": {}}}})
    def songs_like_stream(request: Request, artist: str | None = Artist, title: str | None = Title,
                          mbid: str | None = Mbid, k: int = Query(10, ge=1, le=50)) -> StreamingResponse:
        """The same as /songs/like, sent as server-sent events: an "update" event each time a
        source answers (so results show up as they come), then "done". Each update has every
        result so far, not just the new ones."""
        check_song(request, artist, title, mbid)
        svc, names = get_service(request), request.app.state.names

        def events():
            try:
                for update in names.stream(artist, title, mbid and mbid.lower(), k):
                    yield f"event: update\ndata: {name_response(svc, update).model_dump_json()}\n\n"
                yield "event: done\ndata: {}\n\n"
            except (LookupUnavailable, httpx.HTTPError):
                message = "The music database didn't answer. Try again in a moment."
                yield f"event: failed\ndata: {json.dumps({'detail': message})}\n\n"

        # no-cache, and no buffering by proxies, so each event reaches the page as soon as it's sent
        return StreamingResponse(events(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.get("/links")
    def read_link(request: Request, url: str = Query(..., max_length=500,
                                                       description="a Spotify, YouTube or Apple Music song link")) -> Link:
        """The song a pasted link points to (title and, when the site says, artist)."""
        try:
            song = request.app.state.links.read(url)
        except LinkError as e:
            raise HTTPException(422, str(e)) from e
        return Link(title=song.title, artist=song.artist, source=song.source)

    # The web page, served last so it never hides an API route.
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
    return app


app = create_app()
