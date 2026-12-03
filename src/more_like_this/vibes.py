"""Vibe sliders: calmer or more energetic, sadder or happier, and so on.

notebooks/05_vibe_sliders.ipynb learned one direction in embedding space per vibe
(a linear probe trained on the Echo Nest scores that come with FMA) and saved them.
A song's vibe score is its prepared embedding times the direction, turned into a
z-score: how many standard deviations above the catalog average it is.

A slider adds `strength x step x vibe score` to each candidate's similarity and
re-sorts the candidates. Only the `pool` songs most similar to the query compete,
so results keep sounding like the query song. The web page does that re-sorting
itself, so moving a slider is instant: the server sends each search's pool with
every song's vibe scores.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

# How much a genre match's score varies, in similarity units: the typical standard deviation of
# similarity among an upload's 200 closest songs (measured on FMA medium with AST). Genre matches
# are scaled to it, so a slider step moves them about as much as it moves songs matched by sound.
SIMILARITY_SPREAD = 0.043


@dataclass
class Vibes:
    names: list[str]  # e.g. ["energy", "valence", "acousticness", "instrumentalness"]
    z: np.ndarray  # (songs, vibes): each catalog song's vibe scores, rows in the search index's order
    step: float  # similarity added per slider step, per standard deviation of vibe
    pool: int  # how many of the most similar songs compete when a slider moves

    @classmethod
    def load(cls, path: Path | str, prepared: np.ndarray) -> "Vibes":
        """prepared: the catalog's embeddings after SongIndex.prepare, in the index's order."""
        saved = np.load(path)
        z = (prepared @ saved["directions"].T - saved["mean"]) / saved["std"]
        return cls([str(v) for v in saved["vibes"]], z.astype(np.float32), float(saved["step"]), int(saved["pool"]))

    def of(self, row: int) -> dict[str, float]:
        return {name: round(float(v), 2) for name, v in zip(self.names, self.z[row])}


def similarity_units(score: np.ndarray) -> np.ndarray:
    """Rescale scores that aren't similarities (genre fit) so they spread like similarities do."""
    std = score.std()
    return (score - score.mean()) / std * SIMILARITY_SPREAD if std > 0 else np.zeros_like(score)
