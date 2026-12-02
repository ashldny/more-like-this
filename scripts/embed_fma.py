"""Compute CLAP embeddings for FMA small clips and save them to embeddings/.

Run with:  uv run python scripts/embed_fma.py                 (125 per genre = 1,000 clips)
           uv run python scripts/embed_fma.py --per-genre 0   (all 8,000 clips)

Output: embeddings/fma_small_clap.npz with `track_ids` and `embeddings`
(one 512-number row per track, in the same order).
"""

import argparse
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from tqdm import tqdm

from more_like_this.data import EMBEDDINGS_DIR, load_audio, load_tracks
from more_like_this.embed import ClapEmbedder

BATCH = 8  # clips per GPU batch (8 clips x 3 windows fits easily in 6 GB)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-genre", type=int, default=125, help="clips per genre; 0 = all")
    args = parser.parse_args()

    tracks = load_tracks("small")
    if args.per_genre:
        tracks = tracks.groupby("genre").head(args.per_genre)
    print(f"Embedding {len(tracks)} clips")

    embedder = ClapEmbedder()

    def safe_load(path):
        try:
            return load_audio(path, embedder.sample_rate)
        except Exception:  # a handful of FMA files are known to be corrupt
            return None

    ids, embs, skipped = [], [], []
    start = time.time()
    # Decode audio on CPU threads while the GPU embeds the previous batch.
    with ThreadPoolExecutor(6) as pool:
        waveforms = pool.map(safe_load, tracks.path)
        batch_ids, batch_wavs = [], []
        for track_id, wav in tqdm(zip(tracks.index, waveforms), total=len(tracks), mininterval=10):
            if wav is None or len(wav) < embedder.sample_rate:
                skipped.append(track_id)
                continue
            batch_ids.append(track_id)
            batch_wavs.append(wav)
            if len(batch_wavs) == BATCH:
                embs.append(embedder.embed_audio(batch_wavs))
                ids += batch_ids
                batch_ids, batch_wavs = [], []
        if batch_wavs:
            embs.append(embedder.embed_audio(batch_wavs))
            ids += batch_ids

    EMBEDDINGS_DIR.mkdir(exist_ok=True)
    out = EMBEDDINGS_DIR / "fma_small_clap.npz"
    np.savez(out, track_ids=np.array(ids), embeddings=np.concatenate(embs), model=embedder.model_name)
    print(f"Saved {len(ids)} embeddings to {out} in {time.time() - start:.0f} s")
    if skipped:
        print(f"Skipped {len(skipped)} unreadable clips: {skipped}")


if __name__ == "__main__":
    main()
