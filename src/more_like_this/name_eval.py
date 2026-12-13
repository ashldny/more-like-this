"""Measuring search by name: are the songs it suggests like the song asked for?

There's no answer key for "songs like Jolene", so this uses a stand-in that doesn't
come from any of the sources being measured: **genre overlap**. Every song gets the
genres MusicBrainz users gave it, translated into AudioSet genre tags by genres.py.
Two songs' overlap is how much of their genre mix they share:

    overlap = sum over tags of min(weight in song A, weight in song B)

1 means the same mix, 0 means nothing in common. It's a rough measure: a good
suggestion from another genre scores 0, and "rock" is a very wide net. So the
report also lists every suggestion, for judging by ear.

Two more numbers watch for popularity bias (hits suggested for everything):
  - variety: distinct songs among all suggestions, over all suggestions. 100% means no
    song was suggested for two different test songs;
  - median artist listeners: how well known a typical suggestion's artist is (ListenBrainz users).

scripts/evaluate_names.py runs it over the songs in eval/name_queries.csv.
"""

import copy
import pickle
import statistics
import threading
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from .genres import tag_weights
from .metabrainz import LookupUnavailable, MetaBrainz, Song, _plain
from .names import NameSearch, artist_family, same_song


def genre_overlap(a: dict[str, float], b: dict[str, float]) -> float:
    """How much two genre mixes (tag -> weight, each adding up to 1) have in common, 0 to 1."""
    return sum(min(w, b[t]) for t, w in a.items() if t in b)


class DiskCache:
    """Remembers lookups between runs, so a second run (with Last.fm, say) asks the services nothing new."""

    def __init__(self, path: Path):
        self.path = path
        self.data = pickle.loads(path.read_bytes()) if path.exists() else {}
        self.lock = threading.Lock()
        self.unsaved = 0

    def wrap(self, name: str, fn):
        def cached(*args):
            key = (name, args)
            with self.lock:
                if key in self.data:
                    return copy.deepcopy(self.data[key])
            value = fn(*args)  # errors aren't cached: the next run asks again
            with self.lock:
                self.data[key] = value
                self.unsaved += 1
                if self.unsaved >= 25:
                    self._save()
            return copy.deepcopy(value)
        return cached

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(self.data))
        tmp.replace(self.path)
        self.unsaved = 0

    def save(self) -> None:
        with self.lock:
            self._save()


def cache_lookups(names: NameSearch, cache: DiskCache) -> None:
    """Route every network lookup the search makes through the disk cache."""
    lookup = names.lookup
    lookup.song = cache.wrap("song", lookup.song)
    lookup.find = cache.wrap("find", lookup.find)
    lookup.similar_artists = cache.wrap("similar_artists", lookup.similar_artists)
    lookup.top_songs = cache.wrap("top_songs", lookup.top_songs)
    lookup.played_version = cache.wrap("played_version", lookup.played_version)
    lookup.similar_songs = cache.wrap("similar_songs", lookup.similar_songs)
    lookup.recording_artists = cache.wrap("recording_artists", lookup.recording_artists)
    lookup.artist_listeners = cache.wrap("artist_listeners", lookup.artist_listeners)
    lookup.song_tags = cache.wrap("song_tags", lookup.song_tags)
    lookup.style_artists = cache.wrap("style_artists", lookup.style_artists)
    names.lastfm.similar = cache.wrap("lastfm", names.lastfm.similar)


@dataclass
class Suggestion:
    source: str  # songs, style, lastfm or listenbrainz (or several joined by "+")
    title: str
    artist: str
    genres: dict[str, float] = field(default_factory=dict)  # AudioSet genre tags; empty: unknown
    overlap: float | None = None  # with the query song; None when either has no known genres
    same_artist: bool = False  # by the query song's own artist
    artist_mbid: str | None = None
    artist_listeners: int = 0  # ListenBrainz users who played its artist (0: unknown)


@dataclass
class QueryResult:
    artist: str
    title: str
    style: str  # what the test set calls it, for reading the report
    genres: list[str] = field(default_factory=list)  # the query song's MusicBrainz genres
    found: bool = False  # MusicBrainz knew the song
    sources: dict[str, list[Suggestion]] = field(default_factory=dict)  # each source's own top k
    shown: list[Suggestion] = field(default_factory=list)  # the merged list the page shows


def popular_genres(lookup: MetaBrainz, song: Song) -> dict[str, float]:
    """A well-known song's genre tags, looked up on MusicBrainz (by id, or else by name)."""
    try:
        found = lookup.song(song.mbid) if song.mbid else lookup.find(song.artist, song.title)
    except (LookupUnavailable, httpx.HTTPError):  # a song MusicBrainz can't give: unknown, not a failure
        return {}
    return tag_weights(found.genres) if found else {}


def evaluate_query(names: NameSearch, artist: str, title: str, style: str, k: int = 10,
                   skip: tuple[str, ...] = (), genres: list[str] | None = None) -> QueryResult:
    """One test song: each source's own suggestions, and the merged list the page shows.
    skip leaves sources out (e.g. ("songs",) to measure the search without them).
    genres: the song's own genres, labelled by hand, instead of MusicBrainz's. MusicBrainz
    mostly has genres for the artist, which miss the point for an artist's off-style song."""
    out = QueryResult(artist, title, style)
    song = names.resolve(artist, title, None)
    out.found = bool(song.mbid)
    out.genres = list(genres) if genres else [g for g, _ in song.genres]
    query_tags = tag_weights([(g, 1.0) for g in genres] if genres else song.genres)
    query_key, query_artist = same_song(song), artist_family(song.artist)

    def suggestion(source: str, item: Song) -> Suggestion:
        s = Suggestion(source, item.title, item.artist, popular_genres(names.lookup, item), artist_mbid=item.artist_mbid)
        s.same_artist = artist_family(s.artist) == query_artist
        if s.genres and query_tags:
            s.overlap = genre_overlap(query_tags, s.genres)
        return s

    def own_top(songs: list[Song]) -> list[Song]:
        """A source's suggestions as the page would take them: without the song itself or repeats."""
        seen, top = set(), []
        for s in songs:
            key = same_song(s)
            if key != query_key and key not in seen:
                seen.add(key)
                top.append(s)
        return top[:k]

    answers: dict[str, list] = {}
    if names.lastfm.enabled and "lastfm" not in skip:
        try:
            answers["lastfm"] = names.lastfm.similar(song.artist or artist, song.title or title)
        except (LookupUnavailable, httpx.HTTPError):
            answers["lastfm"] = []
        out.sources["lastfm"] = [suggestion("lastfm", s) for s in own_top(answers["lastfm"])]
    if song.mbid:
        if "songs" not in skip:
            answers["songs"] = names.songs(song, k)
            out.sources["songs"] = [suggestion("songs", s) for s in own_top(answers["songs"])]
        if "style" not in skip:
            answers["style"] = names.style(song, k)
            out.sources["style"] = [suggestion("style", s) for s in own_top(answers["style"])]
        answers["listenbrainz"] = names.popular(song, k)
        out.sources["listenbrainz"] = [suggestion("listenbrainz", s) for s in own_top(answers["listenbrainz"])]

    for item in names.merge(song, answers, k):
        out.shown.append(suggestion("+".join(item.found_by), item.song))

    every = [s for q in [*out.sources.values(), out.shown] for s in q]
    try:
        listeners = names.lookup.artist_listeners(tuple(sorted({s.artist_mbid for s in every if s.artist_mbid})))
    except (LookupUnavailable, httpx.HTTPError):
        listeners = {}
    for s in every:
        s.artist_listeners = listeners.get(s.artist_mbid, 0) if s.artist_mbid else 0
    return out


def mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def summarize(results: list[QueryResult]) -> dict[str, dict[str, float | None]]:
    """Per list (each source, and what the page shows): averages over the test songs."""
    lists = sorted({s for r in results for s in r.sources}) + ["shown"]
    table = {}
    for name in lists:
        per_query = [(r.shown if name == "shown" else r.sources.get(name)) for r in results]
        per_query = [q for q in per_query if q is not None]
        every = [s for q in per_query for s in q]
        known = [s.artist_listeners for s in every if s.artist_listeners]
        table[name] = {
            "songs answered": sum(bool(q) for q in per_query) / len(results),
            "suggestions per song": mean(len(q) for q in per_query),
            "genre overlap": mean(mean(s.overlap for s in q) for q in per_query if q),
            "share a genre": mean(mean(None if s.overlap is None else float(s.overlap > 0) for s in q)
                                  for q in per_query if q),
            "genres unknown": mean(mean(float(s.overlap is None) for s in q) for q in per_query if q),
            "by the same artist": mean(mean(float(s.same_artist) for s in q) for q in per_query if q),
            "variety": len({(_plain(s.artist), _plain(s.title)) for s in every}) / len(every) if every else None,
            "median artist listeners": statistics.median(known) if known else None,
        }
    return table
