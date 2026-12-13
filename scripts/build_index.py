"""Build a FAISS search index from saved embeddings (run scripts/embed_fma.py first).

Run with:  uv run python scripts/build_index.py                          (FMA medium, AST, exact search)
           uv run python scripts/build_index.py --subset small --kind hnsw

Output: embeddings/fma_<subset>_<model>_<kind>.faiss and .ids.npz, loaded with
more_like_this.index.SongIndex.load(index_path(...)).

If scripts/train_projection.py has saved a projection for this model and subset, the index
uses it (searches happen in the projected space); --no-projection builds without it.
"""

import argparse
import time

import numpy as np

from more_like_this.data import SUBSETS, index_path, load_embeddings, projection_path
from more_like_this.embed import EMBEDDERS
from more_like_this.index import KINDS, SongIndex


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subset", choices=SUBSETS, default="medium")
    parser.add_argument("--model", choices=EMBEDDERS, default="ast")
    parser.add_argument("--kind", choices=KINDS, default="flat")
    parser.add_argument("--no-projection", action="store_true", help="ignore a saved learned projection")
    args = parser.parse_args()

    projection = None
    saved = projection_path(args.model, args.subset)
    if saved.exists() and not args.no_projection:
        projection = np.load(saved)["projection"]
        print(f"Using the learned projection in {saved.name}")

    track_ids, embeddings = load_embeddings(args.model, args.subset)
    start = time.time()
    index = SongIndex(track_ids, embeddings, kind=args.kind, projection=projection)
    out = index_path(args.model, args.subset, args.kind)
    index.save(out)
    print(f"Indexed {len(index)} songs ({args.kind}) in {time.time() - start:.1f} s -> {out}.faiss")


if __name__ == "__main__":
    main()
