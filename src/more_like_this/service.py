"""The search behind the app: audio in, similar FMA songs out.

Kept free of any web code, so it can be used from a notebook and tested with a
fake embedder. more_like_this.api puts a web API around it.
"""

import io
import threading
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from .data import SUBSETS, audio_bytes, index_path, load_audio, load_embeddings, load_links, load_tracks, vibes_path
from .embed import get_embedder
from .index import SongIndex
from .tags import heard, shared
from .vibes import Vibes

MIN_SECONDS = 3  # shorter recordings don't carry enough of the song
MAX_SECONDS = 60  # longer uploads are cut to their middle minute
SILENCE_RMS = 1e-4  # quieter than this is treated as silence (e.g. a muted microphone)
PER_ARTIST = 2  # at most this many results by one artist, so results aren't one artist's album


class QueryError(ValueError):
    """The uploaded audio can't be used. The message is shown to the user."""

    def __init__(self, message: str, status: int = 422):
        super().__init__(message)
        self.status = status


@dataclass
class Match:
    track_id: int
    similarity: float
    reasons: list[str] = field(default_factory=list)  # sounds both songs share, e.g. ["acoustic guitar"]
    basis: str = "sound"  # "sound": compared by audio; "genre": matched to a named song's genres
    score: float | None = None  # what vibe sliders add to, in similarity units (None: the similarity itself)
    vibes: dict[str, float] = field(default_factory=dict)  # vibe scores, e.g. {"energy": 1.2}: see vibes.py


@dataclass
class SearchResult:
    seconds_total: float  # length of the upload
    seconds_used: float  # how much of it was listened to
    matches: list[Match]
    heard: list[str] = field(default_factory=list)  # sounds that stand out in the upload
    pool: list[Match] = field(default_factory=list)  # the candidates vibe sliders re-sort (empty: no sliders)


@dataclass
class Similar:
    matches: list[Match]
    pool: list[Match] = field(default_factory=list)


def middle(waveform: np.ndarray, sample_rate: int, seconds: float = MAX_SECONDS) -> np.ndarray:
    """The middle `seconds` of a waveform (all of it if shorter).

    The catalog holds 30-second clips, not whole songs. Intros and outros are often
    quiet or untypical, so for a full-length upload the middle is the fairest match.
    It also caps how long one search can take.
    """
    size = int(seconds * sample_rate)
    if len(waveform) <= size:
        return waveform
    start = (len(waveform) - size) // 2
    return waveform[start : start + size]


class SearchService:
    def __init__(self, index: SongIndex, tracks: pd.DataFrame, embedder,
                 audio: Callable[[int], bytes] | None = None, embeddings: np.ndarray | None = None,
                 vibes: Vibes | None = None):
        """embeddings: the catalog's raw embeddings, in the index's order. With an embedder that
        can tag sounds (AST), they're turned into tags once, here, to explain every match.
        vibes: each song's vibe scores, for the vibe sliders (None: no sliders)."""
        self.index = index
        self.tracks = tracks.loc[index.track_ids]
        self.embedder = embedder
        self._audio = audio
        self._lock = threading.Lock()  # one embedding at a time: the model isn't shared safely
        self._row = {tid: i for i, tid in enumerate(index.track_ids)}
        self.vibes = vibes
        self.tags = None
        if embeddings is not None and hasattr(embedder, "tag_probs"):
            self.tags = embedder.tag_probs(embeddings)  # (songs, tags) probabilities
            self.typical = self.tags.mean(axis=0)  # how much of each tag an average song has

    @classmethod
    def from_files(cls, subset: str | None = None, model: str = "ast", kind: str = "flat") -> "SearchService":
        """Load a saved index (scripts/build_index.py) and the model that made its embeddings.

        Without a subset, uses the largest one that has an index.
        """
        if subset is None:
            built = [s for s in SUBSETS if index_path(model, s, kind).with_suffix(".faiss").exists()]
            if not built:
                raise FileNotFoundError("No search index found: run scripts/build_index.py first")
            subset = built[-1]
        index = SongIndex.load(index_path(model, subset, kind))
        ids, embeddings = load_embeddings(model, subset)
        order = pd.Series(np.arange(len(ids)), index=ids)[index.track_ids].to_numpy()  # line up with the index
        embeddings = embeddings[order]
        path = vibes_path(model, subset)  # made by notebooks/05_vibe_sliders.ipynb
        vibes = Vibes.load(path, index.prepare(embeddings)) if path.exists() else None
        tracks = load_tracks(subset)
        tracks["page_url"] = load_links(subset).reindex(tracks.index)  # the song on freemusicarchive.org
        return cls(index, tracks, get_embedder(model), audio=lambda tid: audio_bytes(tid, subset),
                   embeddings=embeddings, vibes=vibes)

    def __len__(self) -> int:
        return len(self.index)

    def has(self, track_id: int) -> bool:
        return track_id in self.tracks.index

    def track(self, track_id: int) -> dict:
        row = self.tracks.loc[track_id]
        info = {"track_id": int(track_id)}
        for field in ("title", "artist", "genre", "license", "page_url"):
            value = row.get(field)
            info[field] = None if value is None or pd.isna(value) else str(value)
        return info

    def audio(self, track_id: int) -> bytes:
        return self._audio(track_id)

    def decode(self, data: bytes) -> np.ndarray:
        try:
            waveform = load_audio(io.BytesIO(data), self.embedder.sample_rate)
        except Exception as e:
            raise QueryError("Couldn't read that file. Try MP3, WAV, FLAC or OGG.", status=415) from e
        seconds = len(waveform) / self.embedder.sample_rate
        if seconds < MIN_SECONDS:
            raise QueryError(f"That's only {seconds:.1f} seconds. Please use at least {MIN_SECONDS} seconds of the song.")
        if np.sqrt(np.mean(waveform**2)) < SILENCE_RMS:
            raise QueryError("That recording is silent. Is the microphone muted?")
        return waveform

    def candidates(self, scores, ids, skip_artist=None, basis: str = "sound", score=None) -> list[Match]:
        """Search hits as matches, best first, leaving out `skip_artist` and FAISS's "no result" (-1).
        score: what vibe sliders add to, when that isn't the similarity (genre matches)."""
        out = []
        for i, (s, t) in enumerate(zip(scores, ids)):
            if t < 0 or (skip_artist is not None and self.tracks.artist.get(t) == skip_artist):
                continue
            row = self._row[t]
            out.append(Match(int(t), float(s), basis=basis, score=None if score is None else float(score[i]),
                             vibes=self.vibes.of(row) if self.vibes else {}))
        return out

    def diverse(self, matches: list[Match], k: int, per_artist: int | None) -> list[Match]:
        """The first k matches, with at most `per_artist` songs by any one artist (None: no limit)."""
        counts, out = {}, []
        for m in matches:
            artist = self.tracks.artist.get(m.track_id)
            if per_artist is not None:
                if counts.get(artist, 0) >= per_artist:
                    continue
                counts[artist] = counts.get(artist, 0) + 1
            out.append(m)
            if len(out) == k:
                break
        return out

    def pool(self, matches: list[Match]) -> list[Match]:
        """The candidates vibe sliders may re-sort: the closest `vibes.pool`, or none without sliders."""
        return matches[: self.vibes.pool] if self.vibes else []

    def _explain(self, query_tags: np.ndarray | None, *lists: list[Match]) -> None:
        """Fill in each match's reasons: the sounds it shares with the query."""
        if query_tags is not None:
            for m in {id(m): m for ms in lists for m in ms}.values():
                m.reasons = shared(query_tags, self.tags[self._row[m.track_id]], self.typical, self.embedder.tag_names)

    def depth(self, k: int, per_artist: int | None) -> int:
        """How many candidates to fetch: enough for k after the per-artist limit, and for the sliders' pool."""
        wanted = k if per_artist is None else k * 10
        return min(len(self), max(wanted, self.vibes.pool if self.vibes else 0))

    def search_audio(self, data: bytes, k: int = 10, per_artist: int | None = PER_ARTIST) -> SearchResult:
        """Songs that sound like the uploaded audio file, most similar first. per_artist=None: no limit."""
        waveform = self.decode(data)
        clip = middle(waveform, self.embedder.sample_rate)
        with self._lock:
            embedding = self.embedder.embed_audio([clip])
            query_tags = self.embedder.tag_probs(embedding)[0] if self.tags is not None else None
        scores, ids = self.index.search(embedding, self.depth(k, per_artist))
        found = self.candidates(scores[0], ids[0])
        matches, pool = self.diverse(found, k, per_artist), self.pool(found)
        self._explain(query_tags, matches, pool)
        sr = self.embedder.sample_rate
        return SearchResult(
            seconds_total=len(waveform) / sr,
            seconds_used=len(clip) / sr,
            matches=matches,
            heard=[] if query_tags is None else heard(query_tags, self.typical, self.embedder.tag_names),
            pool=pool,
        )

    def similar(self, track_id: int, k: int = 10, per_artist: int | None = PER_ARTIST,
                other_artists: bool = False) -> Similar:
        """Songs like a catalog song (for a "more like this" button on a result).

        other_artists=True leaves out the song's own artist entirely.
        """
        skip = self.tracks.artist.get(track_id) if other_artists else None
        depth = self.depth(k, per_artist)
        if skip is not None:  # the artist's own songs are the closest, so look further
            depth = min(len(self), depth + int((self.tracks.artist == skip).sum()))
        scores, ids = self.index.similar_to(track_id, depth)
        found = self.candidates(scores, ids, skip_artist=skip)
        matches, pool = self.diverse(found, k, per_artist), self.pool(found)
        self._explain(None if self.tags is None else self.tags[self._row[track_id]], matches, pool)
        return Similar(matches, pool)

    def heard_in(self, track_id: int) -> list[str]:
        """Sounds that stand out in a catalog song."""
        if self.tags is None:
            return []
        return heard(self.tags[self._row[track_id]], self.typical, self.embedder.tag_names)
