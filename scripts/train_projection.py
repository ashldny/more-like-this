"""Train the projection that sharpens upload search (see more_like_this/projection.py).

Run with:  uv run python scripts/train_projection.py
Then:      uv run python scripts/build_index.py      (the index picks the projection up)

1. A fair test first. The projection is trained on FMA's "training" artists only, then
   measured on the validation and test artists, who search among themselves. Their songs
   were never seen in training, just like a song someone uploads.
2. Then the projection that ships is trained on the whole catalog with the same settings
   (more examples, and the catalog is what gets searched), and saved to
   embeddings/fma_<subset>_<model>_projection.npz with the test scores from step 1.

The settings (temperature 0.3, stay_close 1e-3, 1,500 steps) were chosen by trying a few
and comparing them on the validation artists only. The test artists were kept for the
final number.
"""

import argparse
import json
from dataclasses import asdict

import numpy as np

from more_like_this.data import (
    SUBSETS,
    load_embeddings,
    load_specific_genres,
    load_tracks,
    projection_path,
)
from more_like_this.evaluate import nearest_neighbours, precision_at_k, shared_precision
from more_like_this.projection import Settings, project, train

K = 10


def scores(E: np.ndarray, songs, subgenres) -> dict:
    others = nearest_neighbours(E, K, exclude_groups=songs.artist.to_numpy())
    anyone = nearest_neighbours(E, K)
    best = -np.sort(-(E @ E.T - 2 * np.eye(len(E))), axis=1)[:, :K]  # each song's 10 closest similarities
    return {
        "genre@10": round(float(precision_at_k(others, songs.genre).mean()), 4),
        "subgenre@10": round(float(shared_precision(others, subgenres).mean()), 4),
        "same artist in top 10": round(float(precision_at_k(anyone, songs.artist).mean()), 4),
        "1st to 10th match gap": round(float((best[:, 0] - best[:, -1]).mean()), 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subset", choices=SUBSETS, default="medium")
    parser.add_argument("--model", default="ast")
    args = parser.parse_args()

    ids, E = load_embeddings(args.model, args.subset)
    songs = load_tracks(args.subset).loc[ids]
    genres = load_specific_genres(ids)
    Z = E - E.mean(axis=0)  # standardized exactly like SongIndex does it
    Z = Z / (E.std(axis=0) + 1e-8)
    Z = (Z / np.linalg.norm(Z, axis=1, keepdims=True)).astype(np.float32)
    split = songs.split.to_numpy()
    settings = Settings()
    log = lambda step, loss: print(f"  step {step}: loss {loss:.3f}", flush=True)

    print("1. training on the training artists only...", flush=True)
    fit = split == "training"
    W = train(Z[fit], [genres[i] for i in np.flatnonzero(fit)], songs.artist.to_numpy()[fit], settings, log)
    report = {}
    for part in ("validation", "test"):
        rows = np.flatnonzero(split == part)
        part_songs, part_genres = songs.iloc[rows], [genres[i] for i in rows]
        report[part] = {"before": scores(Z[rows], part_songs, part_genres),
                        "after": scores(project(Z[rows], W), part_songs, part_genres)}
        for when in ("before", "after"):
            row = report[part][when]
            print(f"  {part:10s} {when:6s} " + "  ".join(f"{k} {v:.3f}" for k, v in row.items()), flush=True)

    print("2. training on the whole catalog...", flush=True)
    W = train(Z, genres, songs.artist.to_numpy(), settings, log)
    out = projection_path(args.model, args.subset)
    np.savez(out, projection=W, settings=json.dumps(asdict(settings)), report=json.dumps(report))
    print(f"saved {out}; rebuild the index with scripts/build_index.py to use it")


if __name__ == "__main__":
    main()
