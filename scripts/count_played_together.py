"""Count which songs people play together, from ListenBrainz's daily listens (public domain, CC0).

Run with:  uv run python scripts/count_played_together.py --days 7      (again to carry on after a stop)

Reads the newest daily files straight from the web (400-950 MB each) without saving them, two
at a time, and needs about 1 GB of memory. A day's file is what was *sent in* that day, including
people's imported histories, so its listens go back to 2005.

  1. The smallest of the days decides which songs are counted: those at least --min-users people
     played, plus every song the app's tests, ratings and song map know.
  2. Every day is counted on its own (more_like_this/listens.py).
  3. The days are added up. Someone who plays two songs together on two days counts twice.

Output: data/listens/played_together.npz (songs, people per song, people per pair). The days' own
counts are kept next to it until they're added up. Only counts: no user names, ids or listening
histories are written. scripts/evaluate_listens.py measures what the result is worth.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sqlite3
import tarfile
import time
from array import array
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache

import httpx
import numpy as np
import zstandard

from more_like_this import envfile
from more_like_this.listens import (
    OTHER,
    add_up,
    clean,
    key_hash,
    pair_users,
    song_key,
    song_users,
)
from more_like_this.metabrainz import DEFAULT_USER_AGENT
from more_like_this.paths import DATA_DIR, PROJECT_ROOT

DUMPS = "https://ftp.musicbrainz.org/pub/musicbrainz/listenbrainz/incremental/"
OUT = DATA_DIR / "listens"
SLICES = 16  # the pairs are added up a slice at a time, to save memory
OLDEST = 1104537600  # 2005: earlier times are clocks set wrong


def http() -> httpx.Client:
    envfile.load()
    return httpx.Client(headers={"User-Agent": os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)}, timeout=120,
                        follow_redirects=True)


def newest_days(client: httpx.Client, n: int) -> list[tuple[str, int]]:
    """(url, size) of the newest n daily listens files, newest first. Every second folder is a
    nearly empty run of the same day: skipped."""
    folders = sorted(set(re.findall(r'href="(listenbrainz-dump-\d+-\d+-\d+-incremental)/"', client.get(DUMPS).text)), reverse=True)
    days = []
    for folder in folders:
        name = re.search(r'href="(listenbrainz-listens-dump-[\w-]+\.tar\.zst)"', client.get(f"{DUMPS}{folder}/").text)
        if not name:
            continue
        url = f"{DUMPS}{folder}/{name[1]}"
        size = int(client.head(url).headers.get("content-length", 0))
        if size > 1_000_000:
            days.append((url, size))
        if len(days) == n:
            break
    return days


class Download:
    """A file being read from the web, checked against its published SHA-256 at the end."""

    def __init__(self, client: httpx.Client, url: str):
        self.expected = client.get(url + ".sha256").raise_for_status().text.split()[0]
        self.sha = hashlib.sha256()
        self._stream = client.stream("GET", url)
        self._chunks = self._stream.__enter__().raise_for_status().iter_raw(1 << 20)
        self._left = b""

    def read(self, size: int = -1) -> bytes:
        while not self._left:
            chunk = next(self._chunks, None)
            if chunk is None:
                return b""
            self.sha.update(chunk)
            self._left = chunk
        size = len(self._left) if size < 0 else size
        out, self._left = self._left[:size], self._left[size:]
        return out

    def finish(self) -> None:
        while self.read():
            pass
        self._stream.__exit__(None, None, None)
        if self.sha.hexdigest() != self.expected:
            raise OSError("the file arrived damaged")


def listens(download: Download):
    """(user, time, artist, title) of every listen in a day's file."""
    with tarfile.open(fileobj=zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(download), mode="r|") as tar:
        for member in tar:
            if not (member.isfile() and member.name.endswith(".listens")):
                continue
            for line in tar.extractfile(member):
                d = json.loads(line)
                try:
                    track = d["track_metadata"]
                    user, at = int(d["user_id"]), int(d.get("timestamp") or d.get("listened_at"))
                    artist, title = track["artist_name"], track["track_name"]
                except (KeyError, TypeError, ValueError):
                    continue
                if OLDEST <= at < 2**31 and 0 <= user < 2**31 and isinstance(artist, str) and isinstance(title, str):
                    yield user, at, artist, title


def known_songs() -> dict[str, str]:
    """Songs to count whoever plays them: the test songs, the rated ones and the song map's."""
    songs = []
    for name in ("name_queries.csv", "off_style_queries.csv"):
        with (PROJECT_ROOT / "eval" / name).open(encoding="utf-8") as f:
            songs += [(q["artist"], q["title"]) for q in csv.DictReader(f)]
    ratings = DATA_DIR / "ratings.sqlite3"
    if ratings.exists():
        db = sqlite3.connect(f"{ratings.as_uri()}?mode=ro", uri=True)
        songs += [(s.get("artist") or "", s.get("title") or "") for (row,) in db.execute("SELECT song FROM rounds") for s in [json.loads(row)]]
        songs += list(db.execute("SELECT artist, title FROM candidates"))
        db.close()
    song_map = DATA_DIR / "song_map.json"
    if song_map.exists():
        m = json.loads(song_map.read_text(encoding="utf-8"))
        songs += list(zip(m["artists"], m["titles"]))
    return {k: f"{a}\t{t}" for a, t in songs if (k := song_key(a, t))}


def choose_songs(url: str, min_users: int) -> None:
    """The vocabulary: songs at least min_users people played in this day's file, and known_songs()."""
    hashed = lru_cache(200_000)(lambda artist, title: key_hash(song_key(artist, title) or " "))
    users, songs = array("i"), array("q")
    seen = np.zeros(1 << 26, np.uint8)  # roughly how often each song came by, so rare songs' names aren't kept
    names: dict[int, str] = {}
    with http() as client:
        download = Download(client, url)
        for user, _, artist, title in listens(download):
            h = hashed(artist, title)
            users.append(user)
            songs.append(h)
            slot = h & ((1 << 26) - 1)
            if seen[slot] < min_users:
                seen[slot] += 1
                if seen[slot] == min_users:
                    names[h] = f"{artist}\t{title}"
        download.finish()
    user, song = np.frombuffer(users, np.int32), np.frombuffer(songs, np.int64)
    order = np.lexsort((user, song))
    user, song = user[order], song[order]
    first = np.r_[True, (song[1:] != song[:-1]) | (user[1:] != user[:-1])]
    ids, people = np.unique(song[first], return_counts=True)
    blank = key_hash(" ")
    chosen = {int(h): names.get(int(h)) for h in ids[people >= min_users] if h != blank}
    chosen = {h: n for h, n in chosen.items() if n}
    for key, name in known_songs().items():
        chosen.setdefault(key_hash(key), name)
    hashes = np.array(sorted(chosen), np.int64)
    np.savez(OUT / "songs.part.npz", hashes=hashes, names=np.array([chosen[int(h)] for h in hashes]), source=np.array(url))
    (OUT / "songs.part.npz").replace(OUT / "songs.npz")


def count_day(url: str) -> dict:
    """One day's counts, saved as data/listens/<day>.npz."""
    started = time.time()
    vocabulary = {int(h): i for i, h in enumerate(np.load(OUT / "songs.npz")["hashes"])}
    n = len(vocabulary)
    index = lru_cache(200_000)(lambda artist, title: vocabulary.get(key_hash(song_key(artist, title) or " "), OTHER))
    users, times, songs = array("i"), array("i"), array("i")
    with http() as client:
        download = Download(client, url)
        for user, at, artist, title in listens(download):
            users.append(user)
            times.append(at)
            songs.append(index(artist, title))
        download.finish()
    total = len(users)
    plays = clean(np.frombuffer(users, np.int32), np.frombuffer(times, np.int32), np.frombuffer(songs, np.int32))
    del users, times, songs
    codes, counts = np.zeros(0, np.int64), np.zeros(0, np.int64)
    waiting: list = []
    for c in pair_users(plays, n):
        waiting.append(c)
        if sum(len(w[0]) for w in waiting) > 10_000_000:
            codes, counts = add_up([codes, *(w[0] for w in waiting)], [counts, *(w[1] for w in waiting)])
            waiting = []
    codes, counts = add_up([codes, *(w[0] for w in waiting)], [counts, *(w[1] for w in waiting)])
    path = day_file(url)
    part = path.with_suffix(".part.npz")
    people = len(np.unique(plays.user))
    facts = {"listens": total, "kept": len(plays.song), "counted": int((plays.song >= 0).sum()), "people": people}
    np.savez(part, codes=codes, counts=counts.astype(np.int32), users=song_users(plays, n), n_songs=n, **facts)
    part.replace(path)
    return {**facts, "pairs": len(codes), "minutes": round((time.time() - started) / 60, 1)}


def day_file(url: str):
    return OUT / f"day-{re.search(r'dump-(\d+-\d+)', url)[1]}.npz"


def add_days(urls: list[str], min_together: int) -> None:
    days = [np.load(day_file(u)) for u in urls]
    songs = np.load(OUT / "songs.npz")
    n, names = len(songs["hashes"]), songs["names"]
    songs.close()
    loaded = [(d["codes"], d["counts"]) for d in days]
    edges = np.linspace(0, n**2, SLICES + 1).astype(np.int64)
    codes, counts = [], []
    for low, high in zip(edges, edges[1:]):
        cut = [(c[i:j], k[i:j]) for c, k in loaded for i, j in [np.searchsorted(c, (low, high))]]
        c, k = add_up([x for x, _ in cut], [x for _, x in cut])
        codes.append(c[k >= min_together])
        counts.append(k[k >= min_together].astype(np.int32))
    facts = {name: sum(int(d[name]) for d in days) for name in ("listens", "kept", "counted", "people")}
    part = OUT / "played_together.part.npz"
    np.savez(part, names=names, users=sum(d["users"] for d in days), codes=np.concatenate(codes),
             counts=np.concatenate(counts), days=np.array([day_file(u).stem for u in urls]), **facts)
    part.replace(OUT / "played_together.npz")
    loaded.clear()
    for day in days:
        day.close()
    for used in [*(day_file(u) for u in urls), OUT / "days.json", OUT / "songs.npz"]:
        used.unlink(missing_ok=True)  # about 600 MB; the next run starts with the newest days
    print(f"{len(days)} days: {facts['listens']:,} listens, {n:,} songs, {sum(map(len, codes)):,} pairs "
          f"played together by {min_together}+ people")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--min-users", type=int, default=8, help="people who must play a song on the smallest day")
    parser.add_argument("--min-together", type=int, default=2, help="leave out pairs fewer people played together")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    plan = OUT / "days.json"  # so that a run carried on tomorrow still means the same days
    if plan.exists() and len(json.loads(plan.read_text())) == args.days:
        days = json.loads(plan.read_text())
    else:
        with http() as client:
            days = newest_days(client, args.days)
        plan.write_text(json.dumps(days, indent=1))
        (OUT / "songs.npz").unlink(missing_ok=True)
        for old in OUT.glob("day-*.npz"):
            old.unlink()
    print(f"{len(days)} days, {sum(s for _, s in days) / 1e9:.1f} GB to read", flush=True)

    def patiently(fn, *a):
        for attempt in range(3):
            try:
                return fn(*a)
            except (httpx.HTTPError, OSError, tarfile.TarError, zstandard.ZstdError) as e:
                print(f"  {type(e).__name__}: {e}; trying again", flush=True)
                time.sleep(20)
        return fn(*a)

    if not (OUT / "songs.npz").exists():
        started = time.time()
        patiently(choose_songs, min(days, key=lambda d: d[1])[0], args.min_users)
        print(f"songs chosen: {len(np.load(OUT / 'songs.npz')['hashes']):,} ({(time.time() - started) / 60:.1f} min)", flush=True)
    todo = [u for u, _ in days if not day_file(u).exists()]
    with ProcessPoolExecutor(args.workers) as pool:
        running = {pool.submit(count_day, u): u for u in todo}
        failed = []
        for future in as_completed(running):
            try:
                print(day_file(running[future]).stem, future.result(), flush=True)
            except Exception as e:  # noqa: BLE001 - the other days still count
                failed.append(running[future])
                print(day_file(running[future]).stem, "failed:", type(e).__name__, e, flush=True)
    for url in failed:
        print(day_file(url).stem, patiently(count_day, url), flush=True)
    add_days([u for u, _ in days], args.min_together)


if __name__ == "__main__":
    main()
