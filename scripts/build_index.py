"""Build a FAISS search index from saved embeddings (run scripts/embed_fma.py first).

Run with:  uv run python scripts/build_index.py                          (FMA medium, CLAP, exact search)
           uv run python scripts/build_index.py --subset small --kind hnsw

Output: embeddings/fma_<subset>_<model>_<kind>.faiss and .ids.npz, loaded with
more_like_this.index.SongIndex.load(index_path(...)).
"""

import argparse
import time

from more_like_this.data import SUBSETS, index_path, load_embeddings
from more_like_this.embed import EMBEDDERS
from more_like_this.index import KINDS, SongIndex


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subset", choices=SUBSETS, default="medium")
    parser.add_argument("--model", choices=EMBEDDERS, default="clap")
    parser.add_argument("--kind", choices=KINDS, default="flat")
    args = parser.parse_args()

    track_ids, embeddings = load_embeddings(args.model, args.subset)
    start = time.time()
    index = SongIndex(track_ids, embeddings, kind=args.kind)
    out = index_path(args.model, args.subset, args.kind)
    index.save(out)
    print(f"Indexed {len(index)} songs ({args.kind}) in {time.time() - start:.1f} s -> {out}.faiss")


if __name__ == "__main__":
    main()
