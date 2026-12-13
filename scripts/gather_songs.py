"""Collect well-known songs and what people play with them, for the song map (scripts/build_map.py).

Run with:  uv run python scripts/gather_songs.py      (run it again to carry on after a stop)

Asks ListenBrainz, politely (one request at a time, with pauses), for:
  1. its 1,000 most played songs;
  2. for each, the songs people play in the same listening sessions ("similar recordings", the
     list name search leads with), and how many people play those;
  3. the same for the best-known songs found so far, a few rounds over: the most played songs lean
     towards a few artists with very keen fans, and following the links leads out to everyone else;
  4. the same for recent hits, which have fewer listeners here than older songs;
  5. who made each song, its genres, and how many people play its artist.

Output: data/song_map_source.pickle: plain facts about songs, nothing about the people who play them.
Set MLT_LISTENBRAINZ_TOKEN first (see the README): without it ListenBrainz may refuse some requests.
"""

import argparse
import pickle
import time

import httpx
from tqdm import tqdm

from more_like_this import envfile
from more_like_this.metabrainz import (
    LISTENBRAINZ,
    LISTENBRAINZ_LABS,
    SIMILAR_SONGS,
    LookupUnavailable,
    MetaBrainz,
)
from more_like_this.paths import DATA_DIR
from more_like_this.songmap import famous

SOURCE = DATA_DIR / "song_map_source.pickle"
PAUSE = 0.35  # seconds between requests
PAGES = range(0, 1000, 100)  # ListenBrainz lists its first 1,000


def batches(items, size):
    items = list(items)
    return [items[i:i + size] for i in range(0, len(items), size)]


class Gatherer:
    def __init__(self):
        self.lookup = MetaBrainz(retries=6, backoff=5.0)
        self.got = {"songs": None, "similar": {}, "listeners": {}, "about": {},
                    "artist_listeners": {}}
        if SOURCE.exists():
            self.got = pickle.loads(SOURCE.read_bytes())
        self._saved = time.time()

    def save(self, now: bool = False) -> None:
        if now or time.time() - self._saved > 60:
            part = SOURCE.with_suffix(".part")
            part.write_bytes(pickle.dumps(self.got))
            part.replace(SOURCE)  # never half-written
            self._saved = time.time()

    def ask(self, *args, **kwargs):
        """One request; None if ListenBrainz refuses it for good (that one is skipped)."""
        time.sleep(PAUSE)
        try:
            return self.lookup._get(*args, **kwargs)
        except (LookupUnavailable, httpx.HTTPError) as e:
            tqdm.write(f"skipped: {e}")
            return None

    def most_played(self, what: str) -> list[dict]:
        rows = []
        for offset in PAGES:
            found = self.ask(f"{LISTENBRAINZ}/stats/sitewide/{what}", {"range": "all_time", "count": 100, "offset": offset})
            rows += found["payload"][what] if found else []
        return rows

    def similar(self, mbids, desc: str) -> None:
        for part in tqdm(batches([m for m in mbids if m not in self.got["similar"]], 40), desc=desc):
            rows = self.ask(f"{LISTENBRAINZ_LABS}/similar-recordings/json",
                            json=[{"recording_mbids": part, "algorithm": SIMILAR_SONGS}])
            if rows is None:
                continue
            found = {m: [] for m in part}  # an empty list: asked, and nothing known
            for r in rows:
                if r.get("reference_mbid") in found and r.get("recording_mbid"):
                    found[r["reference_mbid"]].append((r["recording_mbid"], float(r.get("score", 0))))
            self.got["similar"].update(found)
            self.save()

    def listeners(self, mbids) -> None:
        for part in tqdm(batches([m for m in mbids if m not in self.got["listeners"]], 1000), desc="Listeners"):
            rows = self.ask(f"{LISTENBRAINZ}/popularity/recording", json={"recording_mbids": part})
            if rows is not None:
                self.got["listeners"].update({m: 0 for m in part})
                self.got["listeners"].update({r["recording_mbid"]: r.get("total_user_count") or 0 for r in rows})
            self.save()

    def about(self, mbids) -> None:
        """Title, artist, year and genre votes of each song."""
        for part in tqdm(batches([m for m in mbids if m not in self.got["about"]], 250), desc="Names and genres"):
            found = self.ask(f"{LISTENBRAINZ}/metadata/recording/", json={"recording_mbids": part, "inc": "artist tag release"})
            if found is None:
                continue
            for mbid, meta in found.items():
                artist, tags = meta.get("artist") or {}, meta.get("tag") or {}
                first = (artist.get("artists") or [{}])[0]
                votes = {level: [(t["tag"], t.get("count", 1)) for t in tags.get(level) or [] if t.get("genre_mbid")]
                         for level in ("recording", "release_group", "artist")}
                self.got["about"][mbid] = {
                    "title": (meta.get("recording") or {}).get("name"), "artist": artist.get("name"),
                    "artist_mbid": first.get("artist_mbid"), "year": (meta.get("release") or {}).get("year"), "genres": votes}
            self.save()

    def artist_listeners(self, artists) -> None:
        known = self.got["artist_listeners"]
        for part in tqdm(batches([a for a in artists if a not in known], 1000), desc="Artists' listeners"):
            rows = self.ask(f"{LISTENBRAINZ}/popularity/artist", json={"artist_mbids": part})
            if rows is not None:
                known.update({r["artist_mbid"]: r.get("total_user_count") or 0 for r in rows})
            self.save()

    def mentioned(self) -> set[str]:
        return {m for found in self.got["similar"].values() for m, _ in found}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--songs", type=int, default=18000, help="how many of the best-known songs to ask about")
    parser.add_argument("--rounds", type=int, default=4, help="how many times to follow the links outwards")
    parser.add_argument("--recent", type=int, default=30000, help="at most this many songs when recent hits are added")
    args = parser.parse_args()
    envfile.load()
    g = Gatherer()
    got = g.got
    if not got["songs"]:
        got["songs"] = [s["recording_mbid"] for s in g.most_played("recordings") if s.get("recording_mbid")]
    start = list(dict.fromkeys(got["songs"]))
    g.similar(start, "Played together")
    for r in range(1, args.rounds + 1):
        everyone = g.mentioned() | set(start)
        g.listeners(everyone)
        best = sorted(everyone, key=lambda m: (-got["listeners"].get(m, 0), m))[:args.songs * r // args.rounds]
        g.similar(best, f"Played together, round {r}")
    everyone = g.mentioned() | set(start)
    g.listeners(everyone)
    g.about(everyone)
    # Recent hits have fewer listeners here than older songs (songmap.FAMOUS), so the rounds above miss many.
    recent = [m for m in everyone if m in got["about"] and famous(got["listeners"].get(m, 0), got["about"][m]["year"])]
    g.similar(sorted(recent, key=lambda m: (-got["listeners"][m], m))[:args.recent], "Played together, recent hits")
    everyone = g.mentioned() | set(start)
    g.listeners(everyone)
    g.about(everyone)
    g.artist_listeners({a["artist_mbid"] for a in got["about"].values() if a["artist_mbid"]})
    g.save(now=True)
    print(f"Saved {SOURCE}: {len(got['similar'])} songs asked about, {len(everyone)} songs mentioned, "
          f"{sum(bool(v) for v in got['similar'].values())} with listening data")


if __name__ == "__main__":
    main()
