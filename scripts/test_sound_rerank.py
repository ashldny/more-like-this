"""Experiment: re-rank name-search suggestions by how they sound, offline.

Run with:  uv run python scripts/test_sound_rerank.py
           uv run python scripts/test_sound_rerank.py --sets off-style      (one test set)

Listening data says who listens and when, not how a song sounds: Daft Punk's disco "Get
Lucky" brings 2013 radio hits. This asks whether the sound model can fix that. For each test
song it takes the 30 candidates the listening lists offer (in the order the page shows them),
gets the 30-second iTunes preview of the song and of every candidate, embeds them with AST
(the upload-search model), and compares these top-10 lists:

  - listening:        what the page shows now
  - sound:            the candidates that sound most like the song
  - blend:            listening and sound orders fused (reciprocal rank fusion)
  - drop-unlike:      the listening order, without the third that sounds least like the song

each in two sound spaces: AST as is ("raw") and with the learned style projection ("style").
Measured like scripts/evaluate_names.py: genre overlap with the test song (hand-labelled
genres for the off-style set). Writes eval/report_sound_rerank.md and eval/sound_rerank.json.

Previews are only listened to: the audio is decoded from a temporary file that is deleted
straight away, and only the embeddings are kept (eval/cache/, git-ignored). iTunes asks for
about 20 searches a minute, so the first run takes about 35 minutes per test set.
"""

import argparse
import csv
import json
import os
import pickle
import subprocess
import tempfile
import time
from pathlib import Path

import httpx
import numpy as np

from more_like_this import envfile
from more_like_this.data import index_path
from more_like_this.embed import AstEmbedder
from more_like_this.genres import tag_weights
from more_like_this.index import SongIndex
from more_like_this.lastfm import LastFm
from more_like_this.metabrainz import MetaBrainz, _key, _plain
from more_like_this.name_eval import (
    DiskCache,
    cache_lookups,
    genre_overlap,
    popular_genres,
)
from more_like_this.names import NameSearch, artist_family, fuse

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"
CACHE = EVAL_DIR / "cache"
TEST_SETS = {"off-style": "off_style_queries.csv", "typical": "name_queries.csv"}
K = 10
ITUNES_GAP = 3.1  # seconds between iTunes searches: it asks for about 20 a minute
USER_AGENT = os.environ.get("MLT_USER_AGENT", "song-search-dev/0.1 ( development )")


def decode(path: str, sample_rate: int) -> np.ndarray:
    """An AAC preview (.m4a) -> mono float32 waveform, through ffmpeg (soundfile can't read AAC)."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sample_rate), "-"],
                         capture_output=True, check=False)
    if out.returncode != 0 or not out.stdout:
        raise ValueError(f"ffmpeg couldn't read it: {out.stderr.decode(errors='replace')[:200]}")
    return np.frombuffer(out.stdout, dtype=np.float32).copy()


class Previews:
    """A song's iTunes preview -> its AST embedding, cached on disk."""

    def __init__(self, embedder: AstEmbedder):
        self.embedder = embedder
        self.http = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True)
        self.path = CACHE / "preview_embeddings.pickle"
        self.cache: dict = pickle.loads(self.path.read_bytes()) if self.path.exists() else {}
        self.last_search = 0.0

    def save(self) -> None:
        CACHE.mkdir(parents=True, exist_ok=True)
        self.path.write_bytes(pickle.dumps(self.cache))

    def embedding(self, artist: str, title: str) -> np.ndarray | None:
        key = (_plain(artist), _key(title))
        if key not in self.cache:
            try:
                url = self._find(artist, title)
                self.cache[key] = self._embed(url) if url else None
            except (httpx.HTTPError, ValueError, RuntimeError) as e:
                print(f"    no preview for {title} by {artist}: {e}", flush=True)
                return None  # not cached: the next run tries again
            if len(self.cache) % 20 == 0:
                self.save()
        return self.cache[key]

    def _find(self, artist: str, title: str) -> str | None:
        """The preview of this very song (same title, same lead artist), or None."""
        wait = self.last_search + ITUNES_GAP - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self.last_search = time.monotonic()
        lead = artist_family(artist)
        r = self.http.get("https://itunes.apple.com/search", params={
            "term": f"{lead} {_key(title)}", "entity": "song", "media": "music", "limit": 15})
        if r.status_code == 403 or r.status_code == 429:
            time.sleep(60)  # asked too often: back off and let this song be tried next run
            raise RuntimeError(f"iTunes said {r.status_code}")
        r.raise_for_status()
        for hit in r.json().get("results", []):
            if (hit.get("previewUrl") and _key(hit.get("trackName", "")) == _key(title)
                    and artist_family(hit.get("artistName", "")) == lead):
                return hit["previewUrl"]
        return None

    def _embed(self, url: str) -> np.ndarray:
        audio = self.http.get(url)
        audio.raise_for_status()
        fd, name = tempfile.mkstemp(suffix=Path(url.split("?")[0]).suffix or ".m4a")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(audio.content)
            waveform = decode(name, self.embedder.sample_rate)
        finally:
            os.unlink(name)  # only listened to, never kept
        return self.embedder.embed_audio([waveform])[0]


def rerankings(pool: list, sims: dict[str, list[float | None]]) -> dict[str, list]:
    """Top-K lists from the candidates, in the page's order, and each sound space's similarities."""
    out = {"listening": pool[:K]}
    for space, sim in sims.items():
        heard = [i for i in range(len(pool)) if sim[i] is not None]
        unheard = [i for i in range(len(pool)) if sim[i] is None]
        by_sound = sorted(heard, key=lambda i: -sim[i]) + unheard  # no preview: after every heard one
        out[f"sound ({space})"] = [pool[i] for i in by_sound[:K]]
        listening_rank = [(i, i) for i in range(len(pool))]
        sound_rank = [(i, i) for i in sorted(heard, key=lambda i: -sim[i])]
        out[f"blend ({space})"] = [pool[i] for i in fuse([listening_rank, sound_rank], K)]
        unlike = set(sorted(heard, key=lambda i: sim[i])[: len(heard) // 3])
        out[f"drop-unlike ({space})"] = [p for i, p in enumerate(pool) if i not in unlike][:K]
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sets", nargs="*", default=list(TEST_SETS), choices=list(TEST_SETS))
    parser.add_argument("--pool", type=int, default=30, help="candidates per song to re-rank")
    args = parser.parse_args()

    envfile.load()
    names = NameSearch(MetaBrainz(), LastFm())
    lookups = DiskCache(CACHE / "lookups.pickle")
    cache_lookups(names, lookups)
    index = SongIndex.load(index_path("ast", "medium"))
    previews = Previews(AstEmbedder())
    spaces = {"raw": index.standardize, "style": index.prepare}

    results = {}
    try:
        for test_set in args.sets:
            with (EVAL_DIR / TEST_SETS[test_set]).open(encoding="utf-8") as f:
                queries = list(csv.DictReader(f))
            results[test_set] = []
            for n, q in enumerate(queries, 1):
                print(f"{test_set} [{n}/{len(queries)}] {q['title']} by {q['artist']}", flush=True)
                song = names.resolve(q["artist"], q["title"], None)
                if not song.mbid:
                    continue
                labels = q["genres"].split(";") if q.get("genres") else None
                query_tags = tag_weights([(g, 1.0) for g in labels] if labels else song.genres)
                answers = {"songs": names.songs(song, K), "listenbrainz": names.popular(song, K)}
                pool = names.merge(song, answers, args.pool)
                me = previews.embedding(song.artist, song.title)
                heard = [previews.embedding(p.song.artist, p.song.title) for p in pool]
                sims = {}
                for space, prepare in spaces.items():
                    if me is None:
                        sims[space] = [None] * len(pool)
                        continue
                    vectors = prepare(np.stack([me] + [h if h is not None else me for h in heard]))
                    scores = vectors[1:] @ vectors[0]
                    sims[space] = [float(s) if h is not None else None for s, h in zip(scores, heard)]
                lists = rerankings(pool, sims)
                row = {"title": q["title"], "artist": q["artist"], "style": q["style"],
                       "query preview": me is not None, "previews": sum(h is not None for h in heard),
                       "pool": len(pool), "lists": {}}
                for name, items in lists.items():
                    entries = []
                    for p in items:
                        tags = popular_genres(names.lookup, p.song)
                        i = pool.index(p)
                        entries.append({
                            "title": p.song.title, "artist": p.song.artist, "found_by": p.found_by,
                            "rank": i + 1, "overlap": genre_overlap(query_tags, tags) if tags and query_tags else None,
                            "sound raw": sims["raw"][i], "sound style": sims["style"][i],
                            "same artist": artist_family(p.song.artist) == artist_family(song.artist)})
                    row["lists"][name] = entries
                results[test_set].append(row)
            lookups.save()
            previews.save()
    finally:
        lookups.save()
        previews.save()
        (EVAL_DIR / "sound_rerank.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    (EVAL_DIR / "report_sound_rerank.md").write_text(report(results, args.pool), encoding="utf-8")
    print(f"wrote {EVAL_DIR / 'report_sound_rerank.md'}")


def mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def summary(rows: list[dict]) -> dict[str, dict]:
    table = {}
    for name in rows[0]["lists"]:
        per_song = [r["lists"][name] for r in rows]
        every = [e for q in per_song for e in q]
        table[name] = {
            "genre overlap": mean(mean(e["overlap"] for e in q) for q in per_song if q),
            "share a genre": mean(mean(None if e["overlap"] is None else float(e["overlap"] > 0) for e in q)
                                  for q in per_song if q),
            "variety": len({(_plain(e["artist"]), _plain(e["title"])) for e in every}) / len(every) if every else None,
            "from deep in the pool": mean(float(e["rank"] > K) for e in every),
        }
    return table


def pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.0%}"


def report(results: dict, pool: int) -> str:
    lines = ["# Re-ranking name search by sound (experiment)", "",
             (f"For each test song: the {pool} candidates the listening lists offer, re-ranked by how their 30-second "
             "iTunes previews sound to AST, compared with the page's current top 10. Made by "
             "`scripts/test_sound_rerank.py`. **From deep in the pool**: suggestions the page wouldn't show now "
             f"(below its top {K})."), ""]
    for test_set, rows in results.items():
        if not rows:
            continue
        found = sum(r["query preview"] for r in rows)
        heard = sum(r["previews"] for r in rows) / max(sum(r["pool"] for r in rows), 1)
        lines += [f"## {test_set} ({len(rows)} songs)", "",
                  f"Previews: {found} of {len(rows)} test songs, {heard:.0%} of candidates.", "",
                  "| List | genre overlap | share a genre | variety | from deep in the pool |", "|---|---|---|---|---|"]
        for name, row in summary(rows).items():
            lines.append(f"| {name} | {pct(row['genre overlap'])} | {pct(row['share a genre'])} | "
                         f"{pct(row['variety'])} | {pct(row['from deep in the pool'])} |")
        lines.append("")
    for test_set, rows in results.items():
        lines += [f"## Every song: {test_set}", ""]
        for r in rows:
            lines += [f"### {r['title']} by {r['artist']} ({r['style']})", ""]
            if not r["query preview"]:
                lines += ["No iTunes preview of the song itself: nothing to compare by sound.", ""]
            lines += ["| # | Now shown | Sound (style) |", "|---|---|---|"]
            now, sound = r["lists"]["listening"], r["lists"]["sound (style)"]
            for i in range(max(len(now), len(sound))):
                def cell(entries, i=i):
                    if i >= len(entries):
                        return ""
                    e = entries[i]
                    mark = "?" if e["overlap"] is None else ("✓" if e["overlap"] > 0 else "✗")
                    return f"{mark} {e['title']} by {e['artist']}"
                lines.append(f"| {i + 1} | {cell(now)} | {cell(sound)} |")
            lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
