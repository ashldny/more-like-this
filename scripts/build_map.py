"""Lay out famous songs in 3D for the song map (http://127.0.0.1:8000/map).

Run with:  uv run --with umap-learn python scripts/build_map.py      (about two minutes)
after:     uv run python scripts/gather_songs.py                     (the listening data it reads)

Each song's matches are picked by name search's own code (names.NameSearch), given the facts
gather_songs.py saved instead of asking ListenBrainz: the same versions of a song, the same
correction for popularity, the same limit per artist. Left out is what name search adds around
that list: a few songs in an off-style song's own style, and artists' hits when it runs short.

UMAP is only needed here, so it isn't one of the project's own packages: --with fetches it for
this run. Output: data/song_map.bin and .json (see songmap.py).
"""

import argparse
import pickle
import time
from collections import Counter, defaultdict

import numpy as np
import scipy.sparse as sp
import umap

from more_like_this.metabrainz import Song
from more_like_this.names import NameSearch, same_song
from more_like_this.paths import DATA_DIR
from more_like_this.songmap import MAP_FILE, MATCHES, famous, genre_of, save

SOURCE = DATA_DIR / "song_map_source.pickle"


class Saved:
    """The facts gather_songs.py saved, answering as MetaBrainz would."""

    def __init__(self, got: dict):
        self.got = got

    def recording_artists(self, mbids):
        return {m: self.got["about"][m]["artist_mbid"] for m in mbids if m in self.got["about"]}

    def artist_listeners(self, mbids):
        return {a: self.got["artist_listeners"].get(a, 0) for a in mbids}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--neighbours", type=int, default=15, help="more shows the big picture, fewer the small groups")
    parser.add_argument("--spacing", type=float, default=0.3, help="0 to 1: how far apart songs with the same matches are kept")
    args = parser.parse_args()
    start = time.time()
    got = pickle.loads(SOURCE.read_bytes())
    about, listeners = got["about"], got["listeners"]
    search = NameSearch(Saved(got))

    def song(mbid: str, score: float = 0.0) -> Song:
        a = about[mbid]
        return Song(mbid, a["title"], a["artist"], a["artist_mbid"], listeners=listeners.get(mbid, 0), score=score)

    named = {m for m, a in about.items() if a["title"] and a["artist"]}
    versions = defaultdict(list)  # same_song key -> its recordings
    for m in named:
        versions[same_song(song(m))].append(m)
    # Like name search: ask about the version people play most, among those with listening data.
    asked = {}
    for key, mbids in versions.items():
        known = [m for m in mbids if got["similar"].get(m)]
        if known and any(famous(listeners.get(m, 0), about[m]["year"]) for m in mbids):
            asked[key] = max(known, key=lambda m: (listeners.get(m, 0), m))
    print(f"{len(versions)} songs, {len(asked)} of them famous and with listening data")

    found = {}  # key -> keys of its matches, closest first
    shown = kept = 0
    for key, mbid in asked.items():
        ranked = search._lift_songs([song(m, score) for m, score in got["similar"][mbid] if m in named and m != mbid])
        merged = [same_song(p.song) for p in search.merge(song(mbid), {"songs": ranked}, 3 * MATCHES)]
        shown += len(merged[:MATCHES])
        kept += sum(k in asked for k in merged[:MATCHES])
        found[key] = [k for k in merged if k in asked][:MATCHES]
    print(f"{kept / shown:.0%} of name search's top {MATCHES} are on the map themselves")

    pointed = Counter(k for ks in found.values() for k in ks)
    keys = [k for k in asked if found[k] or pointed[k]]
    keys.sort(key=lambda k: (-max(listeners.get(m, 0) for m in versions[k]), k))  # the most played first
    row = {k: i for i, k in enumerate(keys)}
    matches = np.full((len(keys), MATCHES), -1)
    for k in keys:
        for place, other in enumerate(found[k]):
            matches[row[k], place] = row[other]

    # Songs are close when they have each other, or the same songs, among their matches.
    rows, places = np.nonzero(matches >= 0)
    A = sp.csr_matrix((1 / (1 + places / 5), (rows, matches[rows, places])), shape=(len(keys), len(keys)))
    X = (A.maximum(A.T) + sp.identity(len(keys))).tocsr().astype(np.float32)
    print(f"{len(keys)} songs. Laying them out in 3D...")
    positions = umap.UMAP(n_components=3, n_neighbors=args.neighbours, min_dist=args.spacing, metric="cosine",
                          random_state=7).fit_transform(X)

    best = [asked[k] for k in keys]
    genres = [genre_of(about[m]) for m in best]
    save(MAP_FILE, positions, matches, best, [about[m]["title"] for m in best], [about[m]["artist"] for m in best], genres)
    print(Counter(genres).most_common())
    print(f"Saved {MAP_FILE}.bin and .json in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
