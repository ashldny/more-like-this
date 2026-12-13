"""Build the rating page's pool of songs to rate (pool.py) from the song map's facts.

Run with:  uv run python scripts/build_rating_pool.py
Needs data/song_map_source.pickle (scripts/gather_songs.py). Writes src/more_like_this/rating_pool.json,
which the app reads: names and MusicBrainz ids of well-known songs, nothing about anyone.
"""

import argparse
import json
import pickle
from collections import Counter

from more_like_this.paths import DATA_DIR
from more_like_this.pool import PER_ARTIST, PER_FAMILY, POOL_FILE, build


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-family", type=int, default=PER_FAMILY)
    parser.add_argument("--per-artist", type=int, default=PER_ARTIST)
    args = parser.parse_args()
    source = pickle.loads((DATA_DIR / "song_map_source.pickle").read_bytes())
    pool = build(source["about"], source["listeners"], args.per_family, args.per_artist)
    POOL_FILE.write_text(json.dumps(pool, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(pool)} songs in {POOL_FILE}")
    for family, n in Counter(s["family"] for s in pool).most_common():
        firsts = ", ".join(f"{s['title']} ({s['artist']})" for s in pool if s["family"] == family)
        print(f"  {family:22} {n:3}  {firsts[:150]}")


if __name__ == "__main__":
    main()
