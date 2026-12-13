"""Web API: name a song, get well-known songs that its listeners also play.

Run with:  uv run uvicorn more_like_this.api:app --reload
Then open http://127.0.0.1:8000 for the web page, or http://127.0.0.1:8000/docs to try
every endpoint directly.

Environment variables (optional):
  MLT_USER_AGENT               who is asking, sent to MusicBrainz and ListenBrainz:
                               "AppName/version ( contact-url-or-email )". Set it before
                               running the app for other people.
  MLT_LISTENBRAINZ_TOKEN       a free ListenBrainz token (listenbrainz.org/settings): without
                               it, fewer well-known songs can be shown. Keep it out of git.
  MLT_LASTFM_KEY               optional Last.fm API key (new keys reportedly need Last.fm Pro):
                               adds Last.fm's similar tracks as a further source. Keep it out of git.
  MLT_RATINGS_DB               where the rating page saves ratings, and logged searches go
                               (default: data/ratings.sqlite3)
  MLT_RANKER    off | on | interleave
                               how name search orders its suggestions: the hand-set rules
                               (off, the default), a ranker trained on your ratings (on), or
                               both merged so they can be compared (interleave). See
                               docs/training-guide.md.
  MLT_RANKER_FILE              the trained ranker (default: data/ranker.pkl)
  MLT_ADMIN_TOKEN              a key for the private dashboard at /admin. Without it the dashboard
                               only opens on this computer; set it before running the app
                               anywhere else (admin.py). Keep it out of git.
"""

import json
import os
import sqlite3
import sys
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query, Request, Response
from fastapi import Path as PathParam
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints

from . import admin, envfile, pool
from .acousticbrainz import APP_BATCH, AcousticBrainz
from .covers import CoverStore
from .feedback import EXPLORE_SHARE, MODES, Arranger, live_candidates
from .lastfm import LastFm
from .links import LinkError, LinkReader
from .listens import song_key
from .metabrainz import LookupUnavailable, MetaBrainz
from .names import NameSearch, Popular, Update
from .ranking import RANKER_FILE, Ranker
from .ratings import ROUND_SHOWN, RatingStore, default_path, round_candidates
from .saved import SavedAnswers
from .songmap import MAP_FILE

WEB_DIR = Path(__file__).parent / "web"  # the web page: index.html, style.css, app.js
MBID = r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"  # a MusicBrainz id
RATER = r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"  # the random id a rater's browser made up
ROUND = r"^[0-9a-f]{32}$"
PREPARE_TRIES = 4  # songs without suggestions to pass over when getting the next pick ready


class Song(BaseModel):
    """A song from MusicBrainz, the open music encyclopedia."""
    mbid: str | None  # MusicBrainz recording id; None for a song MusicBrainz doesn't know
    title: str
    artist: str
    year: int | None = None
    genres: list[str] = []  # most agreed on first; filled in when a song is looked up, not in search results
    style: str | None = None  # its own genre when that's outside its artist's usual style ("disco" for "Get Lucky")


class PopularMatch(BaseModel):
    mbid: str | None  # MusicBrainz recording id, when known
    title: str
    artist: str
    listeners: int | None  # ListenBrainz users who played it, when known
    # songs (ListenBrainz) and lastfm (Last.fm, optional): people who play the looked-up song also play this one.
    # listenbrainz: people who play the looked-up song's artist also play this one's artist.
    found_by: list[Literal["songs", "style", "lastfm", "listenbrainz"]]


class SongDetails(BaseModel):
    """What the page shows about a well-known song besides its name."""
    artwork: str | None = None  # its album's cover: a path on this server (GET /covers)
    genres: list[str] = []  # most agreed on first


class NameResponse(BaseModel):
    song: Song  # the song that was looked up
    results: list[PopularMatch]
    more: list[PopularMatch] = []  # the suggestions after those, in the same order, for "Show more"
    waiting_for: list[Literal["songs", "style", "lastfm", "listenbrainz"]] = []  # sources still working (streaming only)


class Link(BaseModel):
    title: str
    artist: str | None  # None when the site doesn't say (Spotify links)
    source: Literal["spotify", "youtube", "apple"]


class RoundRequest(BaseModel):
    rater: str = Field(pattern=RATER)  # a random id the rater's browser keeps: it tells raters apart, not who they are
    artist: str | None = Field(None, max_length=200)
    title: str | None = Field(None, max_length=200)
    mbid: str | None = Field(None, pattern=MBID)
    fresh: bool = False  # new suggestions, even for a song this rater has rated before


class RoundSong(BaseModel):
    index: int  # its place in the round: send it back with the rating
    mbid: str | None
    title: str
    artist: str


class RoundResponse(BaseModel):
    round: str
    song: Song  # the song looked up
    candidates: list[RoundSong]  # shuffled; which list found each one isn't said, so it can't sway the rating
    ratings: dict[int, int] = {}  # index -> rating: what was said before, when this round is one they began earlier


class RatingRequest(BaseModel):
    rater: str = Field(pattern=RATER)
    rating: Literal[0, 1, 2] | None  # 2 fits, 1 sort of, 0 doesn't fit; None takes a rating back


class AgainRequest(BaseModel):
    rater: str = Field(pattern=RATER)


class Totals(BaseModel):
    songs: int  # songs with at least one suggestion rated...
    ratings: int  # ...and how many ratings that makes
    again: int  # songs rated a second time ("rate one again")...
    again_ratings: int  # ...and their ratings


class FamilyCount(BaseModel):
    family: str  # a genre family of the rating pool (pool.py)
    rated: int  # songs of it this rater has rated...
    songs: int  # ...out of this many in the pool


class Progress(BaseModel):
    totals: Totals  # everything this rater has rated on the rating page
    training: int  # rated songs a model can be trained on...
    needed: int  # ...and how many the first training needs
    families: list[FamilyCount]  # the pool's families, least rated first: "Pick one for me" picks from the first


class PickRequest(BaseModel):
    rater: str = Field(pattern=RATER)


class PoolSong(BaseModel):
    mbid: str
    artist: str
    title: str
    family: str


class Event(BaseModel):
    """Something done with a logged search's songs (see feedback.py). Only these fields are kept."""
    index: int | None = Field(None, ge=0, le=100)  # the song (from the "search" event); None for "shown"
    event: Literal["shown", "play", "link", "more"]
    seconds: float | None = Field(None, ge=0, le=3600)  # play: how far into the preview it got
    finished: bool | None = None  # play: it played to the end
    compared: bool | None = None  # play: it stopped because the song looked up was played, to compare them
    site: Literal["apple", "youtube", "spotify"] | None = None  # link: which one was opened
    order: list[int] | None = Field(None, max_length=60)  # shown: the songs' indexes, top first


class EventsRequest(BaseModel):
    visitor: str = Field(pattern=RATER)
    search: str = Field(pattern=ROUND)
    events: list[Event] = Field(max_length=50)


class Health(BaseModel):
    ranker: Literal["off", "on", "interleave"] = "off"  # how name search orders suggestions (MLT_RANKER)


class PageFiles(StaticFiles):
    """The web page's files, which browsers must check for a newer version on every load
    ("no-cache" still lets them reuse their copy after a quick "not modified" answer).
    Without it a browser may keep running an old app.js against a new index.html."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache"
        return response


def load_ranker() -> tuple[Ranker | None, str]:
    """The trained ranker and how to use it, from MLT_RANKER and MLT_RANKER_FILE. Falls back to
    the hand-set order (with a warning) when the setting is wrong or the file can't be used."""
    mode = (os.environ.get("MLT_RANKER") or "off").strip().lower()
    if mode not in MODES:
        print(f"MLT_RANKER should be one of {', '.join(MODES)}, not {mode!r}: using the hand-set order.",
              file=sys.stderr)
        return None, "off"
    if mode == "off":
        return None, "off"
    path = os.environ.get("MLT_RANKER_FILE") or RANKER_FILE
    try:
        return Ranker.load(path), mode
    except (OSError, ValueError, ImportError, AttributeError) as e:
        print(f"Can't use the ranker ({e}): using the hand-set order.", file=sys.stderr)
        return None, "off"


def create_app(lookup: MetaBrainz | None = None,
               lastfm: LastFm | None = None, links: LinkReader | None = None,
               ratings: RatingStore | None = None, sounds: AcousticBrainz | None = None,
               ranker: Ranker | None = None, ranker_mode: str | None = None,
               covers: CoverStore | None = None, song_map: Path | None = None,
               rating_pool: list[dict] | None = None) -> FastAPI:
    """Build the app. Tests pass in their own lookups; normally they talk to MusicBrainz,
    ListenBrainz and Last.fm."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # How well-known songs sound: facts the ranker learns from. Tests that pass their own
        # lookup pass their own sounds too (or none).
        saved = SavedAnswers() if lookup is None else None
        app.state.names = NameSearch(lookup or MetaBrainz(saved=saved), lastfm or LastFm(),
                                     sounds=sounds or (AcousticBrainz(timeout=5, retries=1, batch=APP_BATCH) if lookup is None else None))
        app.state.links = links or LinkReader()
        app.state.covers = covers or CoverStore()
        app.state.opened = {}  # rater -> the key of the song they opened last, so it isn't picked again
        app.state.ready = {}  # rater -> the song "Pick one for me" gives them next, looked up already
        app.state.no_suggestions = set()  # keys of pool songs that had nothing to rate: not picked again
        app.state.ratings = ratings  # opened on first use: most visits never rate
        app.state.rating_pool = pool.load() if rating_pool is None else rating_pool
        app.state.song_map = song_map or MAP_FILE
        if ranker_mode is None:
            app.state.ranker, app.state.ranker_mode = load_ranker()
        else:
            app.state.ranker, app.state.ranker_mode = ranker, ranker_mode if ranker else "off"
        yield
        app.state.covers.close()
        if saved:
            saved.close()
        if app.state.ratings:
            app.state.ratings.close()

    app = FastAPI(title="More Like This", summary="Name a song, get well-known songs its listeners also play.", lifespan=lifespan)

    def popular(p: Popular) -> PopularMatch:
        return PopularMatch(mbid=p.song.mbid or None, title=p.song.title, artist=p.song.artist,
                            listeners=p.song.listeners or None, found_by=p.found_by)

    def name_response(u: Update, more: list | None = None) -> NameResponse:
        s = u.song
        return NameResponse(
            song=Song(mbid=s.mbid or None, title=s.title, artist=s.artist, year=s.year,
                      genres=[g for g, _ in s.genres], style=u.style),
            results=[popular(r) for r in u.results],
            more=[popular(r) for r in more or []],
            waiting_for=u.waiting_for,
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

    opening = threading.Lock()

    def rating_store(request: Request) -> RatingStore:
        with opening:
            if request.app.state.ratings is None:
                request.app.state.ratings = RatingStore(default_path())
            return request.app.state.ratings

    @app.get("/health")
    def health(request: Request) -> Health:
        return Health(ranker=request.app.state.ranker_mode)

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

    @app.get("/songs/suggest")
    def suggest_songs(request: Request, q: str = Query(..., min_length=2, max_length=200,
                                                        description="what's typed so far, e.g. 'summer brockham'"),
                      limit: int = Query(6, ge=1, le=10)) -> list[Song]:
        """Songs on MusicBrainz for the suggestions while someone types, when iTunes has none that
        fit (it lacks some catalogues). One MusicBrainz request; the last word may be half typed."""
        try:
            found = request.app.state.names.suggest(q, limit)
        except LookupUnavailable as e:
            raise HTTPException(503, str(e)) from e
        return [Song(mbid=s.mbid, title=s.title, artist=s.artist, year=s.year) for s in found]

    @app.get("/songs/details")
    def song_details(request: Request, mbid: list[Annotated[str, StringConstraints(pattern=MBID)]] = Query(
            ..., min_length=1, max_length=60, description="MusicBrainz recording ids")) -> dict[str, SongDetails]:
        """Album covers and genres for songs already on the page, by id. Asked for after the results,
        so they never wait for it; a song nothing is known about is left out."""
        try:
            found = request.app.state.names.lookup.details(tuple(dict.fromkeys(m.lower() for m in mbid)))
        except (LookupUnavailable, httpx.HTTPError) as e:
            raise HTTPException(503, "The music database didn't answer. Try again in a moment.") from e
        return {m: SongDetails(artwork=d.cover and f"/covers/{d.cover[0]}/{d.cover[1]}.jpg", genres=d.genres)
                for m, d in found.items()}

    @app.get("/covers/{release}/{cover}.jpg", response_class=FileResponse)
    def album_cover(request: Request, release: str = PathParam(..., pattern=MBID),
                    cover: int = PathParam(..., ge=1, le=10**15)) -> Response:
        """An album cover: this server's copy, or a redirect to the Cover Art Archive the first
        time, while the server fetches its own. See covers.py."""
        store = request.app.state.covers
        path = store.get(release.lower(), cover)
        if path is None:
            return RedirectResponse(store.address(release.lower(), cover), headers={"Cache-Control": "no-store"})
        # A picture never changes under its id, so browsers needn't ask again.
        return FileResponse(path, media_type="image/jpeg",
                            headers={"Cache-Control": "public, max-age=31536000, immutable"})

    Artist = Query(None, max_length=200, description="e.g. 'Dolly Parton'")
    Title = Query(None, max_length=200, description="e.g. 'Jolene'")
    Mbid = Query(None, pattern=MBID, description="a MusicBrainz recording id, instead of artist and title")

    @app.get("/songs/like")
    def songs_like(request: Request, artist: str | None = Artist, title: str | None = Title,
                   mbid: str | None = Mbid, k: int = Query(10, ge=1, le=50)) -> NameResponse:
        """Well-known songs that listeners play around this one."""
        check_song(request, artist, title, mbid)
        state = request.app.state
        try:
            update = state.names.like(artist, title, mbid and mbid.lower(), k)
        except (LookupUnavailable, httpx.HTTPError) as e:
            raise HTTPException(503, "The music database didn't answer. Try again in a moment.") from e
        # Interleaving needs logging to mean anything, and this isn't logged: the model's order only with "on".
        arranger = Arranger(state.names, state.ranker, "on" if state.ranker_mode == "on" else "off")
        arranged = arranger.arrange(update, k)
        return name_response(arranged.update, arranged.order[k:])

    @app.get("/songs/like/stream", response_class=StreamingResponse,
             responses={200: {"content": {"text/event-stream": {}}}})
    def songs_like_stream(request: Request, artist: str | None = Artist, title: str | None = Title,
                          mbid: str | None = Mbid, k: int = Query(10, ge=1, le=50),
                          visitor: str | None = Query(None, pattern=RATER, description=(
                              "the browser's random id: when given, the search is saved (with no name or "
                              "address) so what's done with its songs can be learned from, see POST /events"))
                          ) -> StreamingResponse:
        """The same as /songs/like, sent as server-sent events: an "update" event each time a
        source answers (so results show up as they come), then "done". Each update has every
        result so far, not just the new ones. With a visitor id, a "search" event before "done"
        gives the saved search's id and its songs' indexes, for POST /events."""
        check_song(request, artist, title, mbid)
        state = request.app.state
        names = state.names
        # Unlogged searches get the plain order: exploring or interleaving them would teach nothing.
        mode = state.ranker_mode if visitor or state.ranker_mode == "on" else "off"
        arranger = Arranger(names, state.ranker, mode, explore=EXPLORE_SHARE if visitor else 0.0)

        def events():
            try:
                last = None
                for update in names.stream(artist, title, mbid and mbid.lower(), k):
                    last = arranger.arrange(update, k)
                    more = [] if update.waiting_for else last.order[k:]  # once every list is in
                    yield f"event: update\ndata: {name_response(last.update, more).model_dump_json()}\n\n"
                if visitor and last and last.order:
                    saved = save_search(request, visitor, last, k)
                    if saved:
                        yield f"event: search\ndata: {json.dumps(saved)}\n\n"
                yield "event: done\ndata: {}\n\n"
            except (LookupUnavailable, httpx.HTTPError):
                message = "The music database didn't answer. Try again in a moment."
                yield f"event: failed\ndata: {json.dumps({'detail': message})}\n\n"

        # no-cache, and no buffering by proxies, so each event reaches the page as soon as it's sent
        return StreamingResponse(events(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    def save_search(request: Request, visitor: str, arranged, k: int) -> dict | None:
        candidates = live_candidates(arranged, k)
        u = arranged.update
        try:
            search = rating_store(request).new_round(visitor, u.song, u.style, candidates, kind="live")
        except sqlite3.Error:
            return None  # the search still worked; it just won't be learned from
        return {"search": search, "songs": [{"index": i, "mbid": c.song.mbid or None, "title": c.song.title,
                                             "artist": c.song.artist} for i, c in enumerate(candidates)]}

    @app.post("/events", status_code=204)
    def log_events(request: Request, body: EventsRequest) -> Response:
        """What was done with a saved search's songs: shown (their order on the page), play (how
        long), link (which site was opened), more ("More like this"). See feedback.py."""
        events = [(e.index, e.event, e.model_dump(exclude={"index", "event"}, exclude_none=True)) for e in body.events]
        if any((i is None) != (event == "shown") for i, event, _ in events):
            raise HTTPException(422, "Every event but \"shown\" is about one song: give its index")
        try:
            rating_store(request).log(body.search, body.visitor, events)
        except KeyError as e:
            raise HTTPException(404, "No such search or song") from e
        except PermissionError as e:
            raise HTTPException(403, "That search was made by someone else") from e
        return Response(status_code=204)

    @app.get("/links")
    def read_link(request: Request, url: str = Query(..., max_length=500,
                                                       description="a Spotify, YouTube or Apple Music song link")) -> Link:
        """The song a pasted link points to (title and, when the site says, artist)."""
        try:
            song = request.app.state.links.read(url)
        except LinkError as e:
            raise HTTPException(422, str(e)) from e
        return Link(title=song.title, artist=song.artist, source=song.source)

    def finish_round(store: RatingStore, round_id: str, updates) -> None:
        """Save how a round's songs sound, once AcousticBrainz has said."""
        measured = []
        for u in updates:
            measured = u.pool or measured
        if measured:
            store.add_sounds(round_id, measured)

    def earlier_round(store: RatingStore, r: dict) -> RoundResponse:
        candidates, given = store.reopen(r["round"])
        s = r["song"]
        return RoundResponse(round=r["round"], ratings=given, candidates=[RoundSong(**c) for c in candidates],
                             song=Song(mbid=s.get("mbid"), title=s["title"], artist=s["artist"], year=s.get("year"),
                                       style=s.get("style")))

    @app.post("/ratings/rounds")
    def new_round(request: Request, body: RoundRequest, later: BackgroundTasks) -> RoundResponse:
        """Songs to rate for one song: the page's top suggestions plus a few each list ranks just
        below them, shuffled. Saved, so each rating can be matched to what the app knew. A song this
        rater has rated before gives that round back with its ratings, unless `fresh`."""
        try:
            check_song(request, body.artist, body.title, body.mbid)
        except HTTPException as e:
            if e.status_code == 404:  # MusicBrainz doesn't know the id: a pool song not to pick again
                request.app.state.no_suggestions.add(body.mbid.lower())
            raise
        store = rating_store(request)
        asked = song_key(body.artist or "", body.title or "")
        if body.mbid:
            known = request.app.state.names.lookup.song(body.mbid.lower())  # cached by check_song
            asked = song_key(known.artist, known.title)
        request.app.state.opened[body.rater] = asked
        earlier = {} if body.fresh else store.song_rounds(body.rater)
        if asked in earlier:
            return earlier_round(store, earlier[asked])
        try:
            # The round is shown as soon as every list has answered; how its songs sound is added later.
            updates = request.app.state.names.stream(body.artist, body.title, body.mbid and body.mbid.lower(),
                                                     ROUND_SHOWN, genres=False)
            update = next(u for u in updates if u.done)
        except (LookupUnavailable, httpx.HTTPError) as e:
            raise HTTPException(503, "The music database didn't answer. Try again in a moment.") from e
        candidates = round_candidates(update)
        s = update.song
        if not candidates:
            request.app.state.no_suggestions.update({asked, song_key(s.artist, s.title), (body.mbid or "").lower()} - {""})
            raise HTTPException(404, "Too few listeners have played this song for suggestions. Try another.")
        if song_key(s.artist, s.title) in earlier:  # asked for under another name
            return earlier_round(store, earlier[song_key(s.artist, s.title)])
        round_id = store.new_round(body.rater, s, update.style, candidates)
        later.add_task(finish_round, store, round_id, updates)
        return RoundResponse(
            round=round_id,
            song=Song(mbid=s.mbid or None, title=s.title, artist=s.artist, year=s.year,
                      genres=[g for g, _ in s.genres], style=update.style),
            candidates=[RoundSong(index=i, mbid=c.song.mbid or None, title=c.song.title, artist=c.song.artist)
                        for i, c in enumerate(candidates)])

    @app.post("/ratings/rounds/again")
    def again_round(request: Request, body: AgainRequest) -> RoundResponse:
        """A round this rater rated a few days ago, again, reshuffled: rating the same songs twice
        shows how consistent the ratings are (ranking.self_agreement)."""
        made = rating_store(request).again(body.rater)
        if made is None:
            raise HTTPException(404, "Nothing to rate again yet: a round comes back a few days after you rate it.")
        round_id, song, candidates = made
        return RoundResponse(
            round=round_id,
            song=Song(mbid=song.get("mbid"), title=song["title"], artist=song["artist"], year=song.get("year"),
                      style=song.get("style")),
            candidates=[RoundSong(**c) for c in candidates])

    @app.put("/ratings/rounds/{round_id}/{index}", status_code=204)
    def rate(request: Request, body: RatingRequest, round_id: str = PathParam(..., pattern=ROUND),
             index: int = PathParam(..., ge=0, le=100)) -> Response:
        """Save, change or (rating: null) take back one rating: of a song in a round from the rating
        page, or in a saved search (its id and indexes come in the stream's "search" event)."""
        try:
            rating_store(request).rate(round_id, body.rater, index, body.rating)
        except KeyError as e:
            raise HTTPException(404, "No such song to rate") from e
        except PermissionError as e:
            raise HTTPException(403, "That round was started by someone else") from e
        return Response(status_code=204)

    def rated_songs(request: Request, rater: str) -> set[str]:
        """The keys and MusicBrainz ids of the songs this rater has rated, for pool.taken()."""
        rounds = rating_store(request).song_rounds(rater)
        return set(rounds) | {r["song"]["mbid"].lower() for r in rounds.values() if r["song"].get("mbid")}

    def skipped(request: Request, rater: str) -> set[str]:
        """Keys and ids of pool songs not to pick: ones with no suggestions, and the one that's open,
        which counts as not rated until its first rating."""
        state = request.app.state
        return state.no_suggestions | {state.opened.get(rater)}

    @app.get("/ratings/progress")
    def progress(request: Request, rater: str = Query(..., pattern=RATER)) -> Progress:
        """How much this rater has rated, in all and in each of the pool's families."""
        store = rating_store(request)
        return Progress(totals=Totals(**store.totals(rater)), training=pool.training_songs(store), needed=pool.NEEDED,
                        families=[FamilyCount(**c) for c in pool.coverage(request.app.state.rating_pool,
                                                                          rated_songs(request, rater))])

    preparing: set[str] = set()

    def get_ready(request: Request, rater: str) -> None:
        """Choose this rater's next song and look it up, so that picking it later is quick: the answers
        stay in the lookups' memory. A pick made meanwhile gets this song and shares the lookups."""
        state = request.app.state
        with opening:
            if rater in preparing:
                return
            preparing.add(rater)
        try:
            for _ in range(PREPARE_TRIES):
                rated, skip = rated_songs(request, rater), skipped(request, rater)
                ready = state.ready.get(rater)
                if ready and not pool.taken(ready, rated | skip):
                    return  # still waiting to be picked
                song = pool.pick(state.rating_pool, rated, skip)
                state.ready.pop(rater, None)
                if song is None:
                    return
                state.ready[rater] = song
                update = None
                try:
                    for update in state.names.stream(None, None, song["mbid"], ROUND_SHOWN, genres=False):
                        pass
                except httpx.HTTPStatusError as e:
                    if e.response.status_code not in (400, 404):
                        raise
                if update and round_candidates(update):
                    return
                state.no_suggestions |= {song["key"], song["mbid"]}  # unknown, or nothing to rate: another one
                if state.ready.get(rater) is song:
                    del state.ready[rater]
        except (LookupUnavailable, httpx.HTTPError):
            state.ready.pop(rater, None)  # picking will try again
        finally:
            preparing.discard(rater)

    @app.post("/ratings/prepare", status_code=204)
    def prepare(request: Request, body: PickRequest, later: BackgroundTasks) -> Response:
        """Start looking up this rater's next song before they ask for it. Answers at once."""
        later.add_task(get_ready, request, body.rater)
        return Response(status_code=204, background=later)

    @app.post("/ratings/pick")
    def pick(request: Request, body: PickRequest) -> PoolSong:
        """A well-known song for this rater to rate next: from the pool's family they've rated least,
        one of its best-known songs they haven't rated (pool.pick). The one that's ready, if any."""
        state = request.app.state
        rated, skip = rated_songs(request, body.rater), skipped(request, body.rater)
        ready = state.ready.pop(body.rater, None)
        fine = ready and not pool.taken(ready, rated | skip)
        song = ready if fine else pool.pick(state.rating_pool, rated, skip)
        if song is None:
            raise HTTPException(404, "You've rated every song there is to pick. Type one instead.")
        return PoolSong(mbid=song["mbid"], artist=song["artist"], title=song["title"], family=song["family"])

    @app.get("/rate", include_in_schema=False)
    def rate_page() -> FileResponse:
        return FileResponse(WEB_DIR / "rate.html", headers={"Cache-Control": "no-cache"})

    @app.get("/map", include_in_schema=False)
    def map_page() -> FileResponse:
        return FileResponse(WEB_DIR / "map.html", headers={"Cache-Control": "no-cache"})

    @app.get("/map/songs.{kind}", include_in_schema=False)
    def map_songs(request: Request, kind: Literal["bin", "json"]) -> FileResponse:
        """Where every song is on the song map, and what it's linked to (songmap.py)."""
        path = Path(f"{request.app.state.song_map}.{kind}")
        if not path.exists():
            raise HTTPException(404, "The song map hasn't been made yet. Run scripts/build_map.py, then reload.")
        return FileResponse(path, media_type="application/json" if kind == "json" else "application/octet-stream",
                            headers={"Cache-Control": "no-cache"})

    app.include_router(admin.router)  # the owner's private dashboard: admin.py

    # The web page, served last so it never hides an API route.
    app.mount("/", PageFiles(directory=WEB_DIR, html=True), name="web")
    return app


envfile.load()  # secrets from the project's .env, if there is one
app = create_app()
