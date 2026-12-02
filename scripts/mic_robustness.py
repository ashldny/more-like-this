"""Embed simulated microphone recordings of FMA small songs (see more_like_this.degrade).

Run with:  uv run python scripts/mic_robustness.py --model clap
           uv run python scripts/mic_robustness.py --model ast
           uv run python scripts/mic_robustness.py --model mfcc

Every chosen song gets one recording per condition in degrade.CONDITIONS
(a 15 s excerpt, small speaker, room echo, noise...). notebooks/04 compares
the results with the clean songs.

Output: embeddings/mic_<model>.npz with `track_ids` (n), `conditions` (c)
and `embeddings` (c, n, dim).
"""

import argparse
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from tqdm import tqdm

from more_like_this.data import EMBEDDINGS_DIR, audio_file, load_audio, load_embeddings, load_tracks
from more_like_this.degrade import CONDITIONS, simulate
from more_like_this.embed import EMBEDDERS, get_embedder
from more_like_this.parallel import bounded_map


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=EMBEDDERS, default="clap")
    parser.add_argument("--per-genre", type=int, default=100, help="songs per genre (8 genres)")
    args = parser.parse_args()

    # Songs every model managed to embed (a few FMA files are corrupt), the same sample for every model.
    ids = sorted(set.intersection(*(set(load_embeddings(m)[0]) for m in EMBEDDERS)))
    songs = load_tracks("small").loc[ids].groupby("genre").sample(args.per_genre, random_state=0)
    print(f"{len(songs)} songs x {len(CONDITIONS)} conditions with {args.model}")

    embedder = get_embedder(args.model)
    sr = embedder.sample_rate

    def recordings(track_id):
        versions = simulate(load_audio(audio_file(track_id, "small"), sr), sr, track_id)
        waves = list(versions.values())
        return waves if embedder.on_gpu else embedder.embed_audio(waves)  # CPU models: embed here, in threads

    out = []
    start = time.time()
    with ThreadPoolExecutor(6) as pool:
        for result in tqdm(bounded_map(pool, recordings, songs.index, ahead=16), total=len(songs), mininterval=10):
            out.append(embedder.embed_audio(result) if embedder.on_gpu else result)

    embeddings = np.stack(out, axis=1)  # (conditions, songs, dim)
    path = EMBEDDINGS_DIR / f"mic_{args.model}.npz"
    np.savez(path, track_ids=songs.index.to_numpy(), conditions=np.array(list(CONDITIONS)), embeddings=embeddings)
    print(f"Saved {embeddings.shape} to {path} in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
