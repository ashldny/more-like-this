"""How well-known songs sound, from AcousticBrainz: no audio needed.

AcousticBrainz (another MetaBrainz project, 2014-2022) asked people to run Essentia, an audio
analysis library, over their own music files and send in what it measured, keyed by
MusicBrainz recording id. It stopped taking new songs in 2022, but its data stays online and
public domain (CC0): about 7 million recordings, so most well-known songs from before 2022.
86% of the songs name search suggested on the test sets have it.

Two kinds of measurement are used:
  - high level: small classifiers (support vector machines trained on hand-labelled song
    collections) give probabilities such as danceable, acoustic, happy, sad, aggressive,
    party, relaxed, instrumental, a bright or dark timbre, a female or male voice, and a few
    genre guesses. The genre guesses are poor as genres ("Jolene" comes out jazz), but they
    still describe how a song sounds, so they are kept as sound features;
  - low level: tempo (beats per minute), loudness and how much the loudness changes.

Requests: at most 25 songs each (the app asks for 5 at a time, see APP_BATCH); the site allows
100 requests per 10 seconds.
"""

import json
import math
import os
import threading
import time
from collections import OrderedDict
from collections.abc import MutableMapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import numpy as np

from .metabrainz import DEFAULT_USER_AGENT, LookupUnavailable

ACOUSTICBRAINZ = "https://acousticbrainz.org/api/v1"
BATCH = 25  # songs per request, the most the API takes
# The high-level answer takes the server about 0.15 s per song, so 25 at once take ~4 s: the app
# asks in smaller batches, side by side (12 requests for 30 songs, against a limit of 100 per 10 s).
APP_BATCH = 5
WORKERS = 8

# The high-level classifiers kept, with their classes. For a classifier with two classes, one
# probability says it all, so only the first class listed is kept. ismir04_rhythm (ballroom
# dance styles) is left out: it means little for most music.
CLASSIFIERS = {
    "danceability": ["danceable"],
    "mood_acoustic": ["acoustic"],
    "mood_aggressive": ["aggressive"],
    "mood_electronic": ["electronic"],
    "mood_happy": ["happy"],
    "mood_party": ["party"],
    "mood_relaxed": ["relaxed"],
    "mood_sad": ["sad"],
    "voice_instrumental": ["instrumental"],
    "gender": ["female"],
    "timbre": ["bright"],
    "tonal_atonal": ["tonal"],
    "moods_mirex": ["Cluster1", "Cluster2", "Cluster3", "Cluster4", "Cluster5"],
    "genre_dortmund": ["alternative", "blues", "electronic", "folkcountry", "funksoulrnb", "jazz", "pop",
                       "raphiphop", "rock"],
    "genre_rosamerica": ["cla", "dan", "hip", "jaz", "pop", "rhy", "roc", "spe"],
    "genre_tzanetakis": ["blu", "cla", "cou", "dis", "hip", "jaz", "met", "pop", "reg", "roc"],
    "genre_electronic": ["ambient", "dnb", "house", "techno", "trance"],
}
LOW_LEVEL = {"bpm": "rhythm.bpm", "loudness": "lowlevel.average_loudness",
             "dynamics": "lowlevel.dynamic_complexity"}
FEATURES = [f"{c}.{k}" for c, classes in CLASSIFIERS.items() for k in classes] + list(LOW_LEVEL)


@dataclass(frozen=True)
class Sound:
    """What AcousticBrainz measured for one recording: FEATURES name -> value."""
    features: dict[str, float]

    def __getitem__(self, name: str) -> float:
        return self.features[name]

    def vector(self) -> np.ndarray:
        """The features in FEATURES order. Tempo is on a log scale, so 60 -> 120 bpm is as far as
        120 -> 240; a missing low-level value is NaN (see standardize)."""
        out = np.array([self.features.get(f, math.nan) for f in FEATURES], dtype=np.float64)
        bpm = FEATURES.index("bpm")
        out[bpm] = math.log2(out[bpm]) if out[bpm] > 0 else math.nan
        return out


def parse(high: dict | None, low: dict | None) -> Sound | None:
    """One recording's high- and low-level answers -> a Sound, or None without high-level data."""
    if not high or "highlevel" not in high:
        return None
    features = {}
    for classifier, classes in CLASSIFIERS.items():
        probabilities = high["highlevel"].get(classifier, {}).get("all")
        if not probabilities:
            return None  # an incomplete analysis: treat as unknown
        for k in classes:
            features[f"{classifier}.{k}"] = float(probabilities.get(k, 0.0))
    for name, path in LOW_LEVEL.items():
        value = low
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if isinstance(value, int | float):
            features[name] = float(value)
    return Sound(features)


class AcousticBrainz:
    """Looks songs up by MusicBrainz recording id, many at a time, remembering every answer
    (including "not there") so a song is asked about once."""

    def __init__(self, user_agent: str | None = None, client: httpx.Client | None = None,
                 cache: MutableMapping | None = None, cache_size: int = 50_000, timeout: float = 15,
                 retries: int = 3, batch: int = BATCH):
        agent = user_agent or os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)
        self.http = client or httpx.Client(headers={"User-Agent": agent}, timeout=timeout)
        self.cache = cache if cache is not None else OrderedDict()  # mbid -> Sound | None
        self.cache_size = cache_size
        self.retries = retries
        self.batch = min(batch, BATCH)
        self._lock = threading.Lock()

    def sounds(self, mbids: list[str]) -> dict[str, Sound]:
        """The recordings AcousticBrainz has, by id; unknown ones are left out."""
        wanted = list(dict.fromkeys(m.lower() for m in mbids if m))
        with self._lock:
            missing = [m for m in wanted if m not in self.cache]
        batches = [missing[i:i + self.batch] for i in range(0, len(missing), self.batch)]
        if batches:
            with ThreadPoolExecutor(min(len(batches), WORKERS)) as workers:  # batches side by side
                answers = list(workers.map(self._fetch_or_none, batches))
            if all(found is None for found in answers):
                raise LookupUnavailable("AcousticBrainz didn't answer.")
            with self._lock:
                for batch, found in zip(batches, answers):
                    if found is None:
                        continue  # that batch failed: not remembered, so it's asked again next time
                    for m in batch:
                        self.cache[m] = found.get(m)
                if isinstance(self.cache, OrderedDict):
                    while len(self.cache) > self.cache_size:
                        self.cache.popitem(last=False)
        with self._lock:
            return {m: self.cache[m] for m in wanted if self.cache.get(m) is not None}

    def _fetch_or_none(self, mbids: list[str]) -> dict[str, Sound] | None:
        try:
            return self._fetch(mbids)
        except LookupUnavailable:
            return None

    def _fetch(self, mbids: list[str]) -> dict[str, Sound]:
        ids = ";".join(mbids)
        with ThreadPoolExecutor(2) as both:  # both requests at once: each can take a couple of seconds
            high = both.submit(self._get, "high-level", {"recording_ids": ids})
            low = both.submit(self._get, "low-level", {"recording_ids": ids, "features": ";".join(LOW_LEVEL.values())})
            high, low = high.result(), low.result()
        have = [m for m in mbids if m in high]
        out = {}
        for m in have:
            sound = parse(high[m].get("0"), (low.get(m) or {}).get("0"))
            if sound:
                out[m] = sound
        return out

    def _get(self, path: str, params: dict) -> dict:
        error = None
        for attempt in range(self.retries):
            try:
                r = self.http.get(f"{ACOUSTICBRAINZ}/{path}", params=params)
            except httpx.HTTPError as e:
                error = e
            else:
                if r.status_code == 429 or r.status_code >= 500:
                    error = None
                else:
                    r.raise_for_status()
                    try:
                        return r.json()
                    except ValueError as e:
                        error = e
            if attempt < self.retries - 1:
                time.sleep(2 * (attempt + 1))
        raise LookupUnavailable("AcousticBrainz didn't answer.") from error


# Four vibes, which the ranker learns from: the ones the old sound model (AST) found in audio. Each is
# a weighted sum of the standardized features, learned once to agree with AST's vibes on songs measured
# both ways, and kept in acousticbrainz_scale.json. The sound model and the script that learned them
# (scripts/learn_acousticbrainz_vibes.py) were removed on 2026-12-13; both are in git history (e55e3bd).
VIBE_NAMES = ["energy", "valence", "acousticness", "instrumentalness"]


def standardize(vectors: np.ndarray, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    """Each feature in units of its spread over many songs (z-scores), missing values at 0 (the
    average), so features with a wide range don't drown out the rest."""
    z = (vectors - mean) / np.where(std > 0, std, 1.0)
    return np.nan_to_num(z, nan=0.0)


SCALE_FILE = Path(__file__).parent / "acousticbrainz_scale.json"


@dataclass
class Scale:
    """What's typical, made once (see VIBE_NAMES) from the songs name search
    suggested on the test sets: each feature's average and spread, and each vibe's weights and
    the average and spread of its raw score."""
    mean: np.ndarray
    std: np.ndarray
    vibe_weights: dict[str, np.ndarray] = field(default_factory=dict)  # vibe -> one weight per feature
    vibe_mean: dict[str, float] = field(default_factory=dict)
    vibe_std: dict[str, float] = field(default_factory=dict)

    @classmethod
    def fit(cls, sounds: list[Sound]) -> "Scale":
        """Just the features' averages and spreads (no vibes yet: see with_vibes)."""
        matrix = np.stack([s.vector() for s in sounds])
        return cls(np.nanmean(matrix, axis=0), np.nanstd(matrix, axis=0))

    def with_vibes(self, weights: dict[str, np.ndarray], sounds: list[Sound]) -> "Scale":
        """This scale with vibe weights, their raw scores' average and spread taken over `sounds`."""
        raw = self.z(sounds)
        scores = {v: raw @ w for v, w in weights.items()}
        return Scale(self.mean, self.std, weights, {v: float(x.mean()) for v, x in scores.items()},
                     {v: float(x.std()) for v, x in scores.items()})

    @classmethod
    def load(cls, path: Path = SCALE_FILE) -> "Scale":
        d = json.loads(path.read_text(encoding="utf-8"))
        if d["features"] != FEATURES:
            raise ValueError(f"{path} was made for other features: remake it (scripts/learn_acousticbrainz_vibes.py, in git history)")
        return cls(np.array(d["mean"]), np.array(d["std"]), {v: np.array(w) for v, w in d["vibe_weights"].items()},
                   d["vibe_mean"], d["vibe_std"])

    def save(self, path: Path = SCALE_FILE, **about) -> None:
        path.write_text(json.dumps({
            **about, "features": FEATURES, "mean": self.mean.round(6).tolist(), "std": self.std.round(6).tolist(),
            "vibe_weights": {v: w.round(6).tolist() for v, w in self.vibe_weights.items()},
            "vibe_mean": {v: round(x, 6) for v, x in self.vibe_mean.items()},
            "vibe_std": {v: round(x, 6) for v, x in self.vibe_std.items()}}, indent=1), encoding="utf-8")

    def z(self, sounds: list[Sound]) -> np.ndarray:
        return standardize(np.stack([s.vector() for s in sounds]), self.mean, self.std)

    def similarity(self, query: Sound, others: list[Sound], features: list[str] = FEATURES) -> np.ndarray:
        """Cosine similarity of the standardized features, -1 to 1: 1 = sounds the same."""
        z = self.z([query, *others])[:, [FEATURES.index(f) for f in features]]
        z /= np.linalg.norm(z, axis=1, keepdims=True) + 1e-9
        return z[1:] @ z[0]

    def vibes(self, sounds: list[Sound]) -> list[dict[str, float]]:
        """Each song's vibes in standard deviations from a typical suggested song (like vibes.py)."""
        z = self.z(sounds)
        scores = {v: (z @ w - self.vibe_mean[v]) / (self.vibe_std[v] or 1.0) for v, w in self.vibe_weights.items()}
        return [{v: round(float(x[i]), 3) for v, x in scores.items()} for i in range(len(sounds))]
