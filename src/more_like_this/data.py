"""Loading Free Music Archive (FMA) metadata and audio."""

from pathlib import Path

import librosa
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
METADATA_DIR = DATA_DIR / "fma_metadata"
EMBEDDINGS_DIR = PROJECT_ROOT / "embeddings"


def load_tracks(subset: str = "small") -> pd.DataFrame:
    """One row per track in the subset, with the columns we care about.

    Index is the FMA track id. Columns: title, artist, genre, license, split, path.
    `split` is FMA's official training/validation/test split, which keeps each
    artist in only one part (so a model can't score well just by recognising artists).
    """
    # tracks.csv has a two-row header, e.g. ("track", "title"), ("artist", "name").
    raw = pd.read_csv(METADATA_DIR / "tracks.csv", index_col=0, header=[0, 1])
    raw = raw[raw[("set", "subset")] == subset]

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


def audio_path(track_id: int, subset: str = "small") -> Path:
    """FMA stores track 2 as fma_small/000/000002.mp3."""
    name = f"{track_id:06d}"
    return DATA_DIR / f"fma_{subset}" / name[:3] / f"{name}.mp3"


def load_audio(path: Path | str, sample_rate: int) -> np.ndarray:
    """Decode an audio file to a mono float32 waveform at the given sample rate."""
    waveform, _ = librosa.load(path, sr=sample_rate, mono=True)
    return waveform.astype(np.float32)


def embeddings_path(model: str, subset: str = "small") -> Path:
    return EMBEDDINGS_DIR / f"fma_{subset}_{model}.npz"


def load_embeddings(model: str, subset: str = "small") -> tuple[np.ndarray, np.ndarray]:
    """Saved (track_ids, embeddings) from scripts/embed_fma.py; row i belongs to track_ids[i]."""
    saved = np.load(embeddings_path(model, subset))
    return saved["track_ids"], saved["embeddings"]
