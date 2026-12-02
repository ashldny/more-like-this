"""Compute embeddings for FMA clips and save them to embeddings/.

Run with:  uv run python scripts/embed_fma.py                          (CLAP, 125 per genre = 1,000 clips)
           uv run python scripts/embed_fma.py --per-genre 0            (CLAP, all 8,000 clips)
           uv run python scripts/embed_fma.py --model ast --per-genre 0
           uv run python scripts/embed_fma.py --model mfcc --per-genre 0
           uv run python scripts/embed_fma.py --subset medium --per-genre 0   (25,000 clips, read from the zip)

Output: embeddings/fma_<subset>_<model>.npz with `track_ids` and `embeddings`
(one row per track, in the same order).
"""

import argparse
import itertools
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from tqdm import tqdm

from more_like_this.data import EMBEDDINGS_DIR, SUBSETS, audio_file, embeddings_path, load_audio, load_tracks
from more_like_this.embed import EMBEDDERS, get_embedder

BATCH = 8  # clips per GPU batch (8 clips x 3 windows fits easily in 6 GB)
AHEAD = 64  # clips decoded in advance; decoding is faster than the GPU, so this caps RAM use


def bounded_map(pool, fn, items, ahead=AHEAD):
    """Like pool.map, but runs at most `ahead` items in advance of the consumer.

    pool.map would decode every clip as fast as it can and keep the results
    waiting in memory: 8,000 clips at 48 kHz is ~46 GB.
    """
    items = iter(items)
    pending = deque(pool.submit(fn, x) for x in itertools.islice(items, ahead))
    while pending:
        yield pending.popleft().result()
        for x in itertools.islice(items, 1):
            pending.append(pool.submit(fn, x))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=EMBEDDERS, default="clap")
    parser.add_argument("--subset", choices=SUBSETS, default="small")
    parser.add_argument("--per-genre", type=int, default=125, help="clips per genre; 0 = all")
    args = parser.parse_args()

    tracks = load_tracks(args.subset)
    if args.per_genre:
        tracks = tracks.groupby("genre").head(args.per_genre)
    print(f"Embedding {len(tracks)} clips with {args.model}")

    embedder = get_embedder(args.model)

    def safe_load(track_id):
        try:
            wav = load_audio(audio_file(track_id, args.subset), embedder.sample_rate)
        except Exception:  # a handful of FMA files are known to be corrupt
            return None
        if len(wav) < embedder.sample_rate:  # under 1 second: unusable
            return None
        # CPU-only embedders (MFCC) do all their work here, in parallel threads.
        return wav if embedder.on_gpu else embedder.embed_one(wav)

    ids, embs, skipped = [], [], []
    start = time.time()
    # Decode audio on CPU threads while the GPU embeds the previous batch.
    with ThreadPoolExecutor(6) as pool:
        results = bounded_map(pool, safe_load, tracks.index)
        batch_ids, batch_wavs = [], []
        for track_id, result in tqdm(zip(tracks.index, results), total=len(tracks), mininterval=10):
            if result is None:
                skipped.append(track_id)
            elif not embedder.on_gpu:
                ids.append(track_id)
                embs.append(result[None])
            else:
                batch_ids.append(track_id)
                batch_wavs.append(result)
                if len(batch_wavs) == BATCH:
                    embs.append(embedder.embed_audio(batch_wavs))
                    ids += batch_ids
                    batch_ids, batch_wavs = [], []
        if batch_wavs:
            embs.append(embedder.embed_audio(batch_wavs))
            ids += batch_ids

    EMBEDDINGS_DIR.mkdir(exist_ok=True)
    out = embeddings_path(args.model, args.subset)
    np.savez(out, track_ids=np.array(ids), embeddings=np.concatenate(embs), model=embedder.model_name)
    print(f"Saved {len(ids)} embeddings to {out} in {time.time() - start:.0f} s")
    if skipped:
        print(f"Skipped {len(skipped)} unreadable clips: {skipped}")


if __name__ == "__main__":
    main()
