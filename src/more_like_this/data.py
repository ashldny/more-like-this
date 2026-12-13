"""Loading Free Music Archive (FMA) metadata and audio, for the notebooks and scripts (the website doesn't use it)."""

import ast
import io
import zipfile
from functools import cache
from pathlib import Path

import librosa
import numpy as np
import pandas as pd

from .paths import DATA_DIR, PROJECT_ROOT

METADATA_DIR = DATA_DIR / "fma_metadata"
EMBEDDINGS_DIR = PROJECT_ROOT / "embeddings"
RAW_DIR = DATA_DIR / "raw"

# Each FMA subset contains the smaller ones: medium = small + 17,000 more tracks.
SUBSETS = ("small", "medium")


def load_tracks(subset: str = "small") -> pd.DataFrame:
    """One row per track in the subset (smaller subsets included), with the columns we care about.

    Index is the FMA track id. Columns: title, artist, genre, license, split, path.
    `split` is FMA's official training/validation/test split, which keeps each
    artist in only one part (so a model can't score well just by recognising artists).
    """
    # tracks.csv has a two-row header, e.g. ("track", "title"), ("artist", "name").
    raw = pd.read_csv(METADATA_DIR / "tracks.csv", index_col=0, header=[0, 1])
    # tracks.csv labels each track with the *smallest* subset it belongs to.
    raw = raw[raw[("set", "subset")].isin(SUBSETS[: SUBSETS.index(subset) + 1])]

    tracks = pd.DataFrame(
        {
            "title": raw[("track", "title")],
            "artist": raw[("artist", "name")],
            "genre": raw[("track", "genre_top")],
            "license": raw[("track", "license")],
            "split": raw[("set", "split")],
        }
    )
    tracks.index.name = "track_id"
    tracks["path"] = [audio_path(tid, subset) for tid in tracks.index]
    return tracks


def load_specific_genres(track_ids) -> list[set[int]]:
    """Each track's specific genres as FMA genre ids (e.g. Shoegaze, Krautrock), not just its
    main genre. FMA's genres.csv names them. Tracks without any get an empty set."""
    raw = pd.read_csv(METADATA_DIR / "tracks.csv", index_col=0, header=[0, 1])
    found = raw[("track", "genres")].reindex(track_ids)
    return [set(ast.literal_eval(g)) if isinstance(g, str) else set() for g in found]


def links_path(subset: str = "medium") -> Path:
    """Each song's checked page link, saved by scripts/check_fma_links.py."""
    return DATA_DIR / f"fma_{subset}_links.csv"


def load_links(subset: str = "medium") -> pd.Series:
    """The page to send listeners to for each song on freemusicarchive.org (track_id -> URL, or missing).

    After scripts/check_fma_links.py has run: the song's own page if it still exists, else its
    artist's page, else None. Before that: every song's page as listed in 2017, unchecked.
    """
    path = links_path(subset)
    if path.exists():
        links = pd.read_csv(path, index_col="track_id", keep_default_na=False).url
    else:
        raw = pd.read_csv(METADATA_DIR / "raw_tracks.csv", usecols=["track_id", "track_url"], index_col="track_id")
        links = raw.track_url.fillna("").str.replace(r"^http://", "https://", regex=True)
    return links.mask(links == "")  # no link: missing (NaN)


def audio_path(track_id: int, subset: str = "small") -> Path:
    """FMA stores track 2 as fma_small/000/000002.mp3."""
    name = f"{track_id:06d}"
    return DATA_DIR / f"fma_{subset}" / name[:3] / f"{name}.mp3"


@cache
def _zip(subset: str) -> zipfile.ZipFile:
    return zipfile.ZipFile(RAW_DIR / f"fma_{subset}.zip")


def audio_file(track_id: int, subset: str = "small") -> Path | io.BytesIO:
    """Where to read a track's audio from: the unzipped folder if it exists, else straight from the zip.

    FMA medium is 22 GB; reading songs out of the zip means we never need a second, unzipped copy.
    """
    path = audio_path(track_id, subset)
    if path.exists():
        return path
    name = f"{track_id:06d}"
    return io.BytesIO(_zip(subset).read(f"fma_{subset}/{name[:3]}/{name}.mp3"))


def audio_bytes(track_id: int, subset: str = "small") -> bytes:
    """The track's mp3 file contents, e.g. to play it in a notebook or send it to a browser."""
    source = audio_file(track_id, subset)
    return source.read_bytes() if isinstance(source, Path) else source.read()


def load_audio(source: Path | str | io.BytesIO, sample_rate: int) -> np.ndarray:
    """Decode an audio file (a path or an in-memory file) to a mono float32 waveform at the given sample rate."""
    waveform, _ = librosa.load(source, sr=sample_rate, mono=True)
    return waveform.astype(np.float32)


def embeddings_path(model: str, subset: str = "small") -> Path:
    return EMBEDDINGS_DIR / f"fma_{subset}_{model}.npz"


def index_path(model: str, subset: str = "medium", kind: str = "flat") -> Path:
    """Base path of a saved SongIndex; the files are <base>.faiss and <base>.ids.npz."""
    return EMBEDDINGS_DIR / f"fma_{subset}_{model}_{kind}"


def projection_path(model: str, subset: str = "medium") -> Path:
    """The learned projection for upload search, saved by scripts/train_projection.py."""
    return EMBEDDINGS_DIR / f"fma_{subset}_{model}_projection.npz"


def vibes_path(model: str, subset: str = "medium") -> Path:
    """Vibe directions saved by notebooks/05_vibe_sliders.ipynb (for scripts/learn_acousticbrainz_vibes.py)."""
    return EMBEDDINGS_DIR / f"fma_{subset}_{model}_vibes.npz"


def load_embeddings(model: str, subset: str = "small") -> tuple[np.ndarray, np.ndarray]:
    """Saved (track_ids, embeddings) from scripts/embed_fma.py; row i belongs to track_ids[i]."""
    saved = np.load(embeddings_path(model, subset))
    return saved["track_ids"], saved["embeddings"]
