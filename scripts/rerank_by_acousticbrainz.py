"""Experiment: re-rank name-search suggestions by how AcousticBrainz says they sound, offline.

Run with:  uv run python scripts/rerank_by_acousticbrainz.py
           uv run python scripts/rerank_by_acousticbrainz.py --sets off-style      (one test set)

Like scripts/test_sound_rerank.py, which used the AST model on iTunes previews, but with
AcousticBrainz's measurements (acousticbrainz.py): no audio, and up to 25 songs per request,
so it could run live. For each test song it takes the candidates the page's lists offer
(similar songs, own style, similar artists; up to --pool of them, in the page's order) and
compares these top-10 lists:

  - listening:    what the page shows now
  - sound:        the candidates that sound most like the song
  - blend:        listening and sound orders fused (reciprocal rank fusion)
  - drop-unlike:  the listening order, without the third that sounds least like the song

in a few feature spaces (FEATURE_SETS). Each feature is standardized over every song looked up
in the run (z-scores), and songs are compared by cosine similarity. Measured like
scripts/evaluate_names.py: genre overlap with the test song (hand-labelled genres for the
off-style set). Writes eval/report_acousticbrainz.md and eval/acousticbrainz.json, and keeps
every measurement in eval/cache/acousticbrainz.pickle for scripts/learn_acousticbrainz_vibes.py.
"""

import argparse
import csv
import json
import pickle
from pathlib import Path

import numpy as np

from more_like_this import envfile
from more_like_this.acousticbrainz import FEATURES, AcousticBrainz, Scale, standardize
from more_like_this.genres import tag_weights
from more_like_this.lastfm import LastFm
from more_like_this.metabrainz import LookupUnavailable, MetaBrainz, _plain
from more_like_this.name_eval import (
    DiskCache,
    cache_lookups,
    genre_overlap,
    popular_genres,
)
from more_like_this.names import NameSearch, artist_family, fuse

ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = ROOT / "eval"
CACHE = EVAL_DIR / "cache"
TEST_SETS = {"off-style": "off_style_queries.csv", "typical": "name_queries.csv"}
K = 10

MOOD = [f for f in FEATURES if f.split(".")[0] in {
    "danceability", "mood_acoustic", "mood_aggressive", "mood_electronic", "mood_happy", "mood_party",
    "mood_relaxed", "mood_sad", "voice_instrumental", "timbre", "gender"}] + ["bpm", "loudness", "dynamics"]
FEATURE_SETS = {
    "all": FEATURES,
    "mood": MOOD,  # what the song feels like, without the genre guesses
    "genre guesses": [f for f in FEATURES if f.startswith("genre_")],
}


class SavedCache(dict):
    """AcousticBrainz answers kept between runs (eval/cache/, git-ignored)."""
    path = CACHE / "acousticbrainz.pickle"

    def __init__(self):
        super().__init__(pickle.loads(self.path.read_bytes()) if self.path.exists() else {})

    def save(self):
        CACHE.mkdir(parents=True, exist_ok=True)
        self.path.write_bytes(pickle.dumps(dict(self)))


def query_sound(names: NameSearch, ab: AcousticBrainz, song):
    """The song's own measurements: the version MusicBrainz found, or the one people play most."""
    versions = [song.mbid]
    if song.artist_mbid:
        try:
            versions.append(names.lookup.played_version(song.artist_mbid, song.title))
        except LookupUnavailable:
            pass
    found = ab.sounds([v for v in versions if v])
    return next((found[v.lower()] for v in versions if v and v.lower() in found), None)


def rerankings(pool: list, sims: dict[str, list[float | None]]) -> dict[str, list]:
    out = {"listening": pool[:K]}
    for space, sim in sims.items():
        heard = [i for i in range(len(pool)) if sim[i] is not None]
        unheard = [i for i in range(len(pool)) if sim[i] is None]
        by_sound = sorted(heard, key=lambda i: -sim[i])
        out[f"sound ({space})"] = [pool[i] for i in (by_sound + unheard)[:K]]
        out[f"blend ({space})"] = [pool[i] for i in fuse([[(i, i) for i in range(len(pool))],
                                                          [(i, i) for i in by_sound]], K)]
        unlike = set(by_sound[::-1][: len(heard) // 3])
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
    saved = SavedCache()
    ab = AcousticBrainz(cache=saved)

    # First pass: every test song's candidates and measurements.
    gathered = {}
    try:
        for test_set in args.sets:
            with (EVAL_DIR / TEST_SETS[test_set]).open(encoding="utf-8") as f:
                queries = list(csv.DictReader(f))
            gathered[test_set] = []
            for n, q in enumerate(queries, 1):
                print(f"{test_set} [{n}/{len(queries)}] {q['title']} by {q['artist']}", flush=True)
                song = names.resolve(q["artist"], q["title"], None)
                if not song.mbid:
                    continue
                style, style_songs = names._style(song, K)
                answers = {"songs": names.songs(song, K), "style": style_songs, "listenbrainz": names.popular(song, K)}
                pool = names.merge(song, answers, args.pool)
                me = query_sound(names, ab, song)
                found = ab.sounds([p.song.mbid for p in pool])
                gathered[test_set].append((q, song, style, pool, me, [found.get(p.song.mbid.lower()) for p in pool]))
                saved.save()
    finally:
        lookups.save()
        saved.save()

    # The scale: each feature's average and spread over every song measured in this run.
    every = [s for rows in gathered.values() for row in rows for s in [row[4], *row[5]] if s is not None]
    scale = Scale.fit(every)
    mean, std = scale.mean, scale.std

    results = {}
    for test_set, rows in gathered.items():
        results[test_set] = []
        for q, song, style, pool, me, heard in rows:
            labels = q["genres"].split(";") if q.get("genres") else None
            query_tags = tag_weights([(g, 1.0) for g in labels] if labels else song.genres)
            sims = {}
            for space, features in FEATURE_SETS.items():
                if me is None:
                    sims[space] = [None] * len(pool)
                    continue
                cols = [FEATURES.index(f) for f in features]
                vectors = standardize(np.stack([me.vector()] + [h.vector() if h else me.vector() for h in heard]),
                                      mean, std)[:, cols]
                vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-9
                scores = vectors[1:] @ vectors[0]
                sims[space] = [float(s) if h else None for s, h in zip(scores, heard)]
            lists = rerankings(pool, sims)
            row = {"title": q["title"], "artist": q["artist"], "style": q["style"], "own style": style,
                   "query measured": me is not None, "measured": sum(h is not None for h in heard),
                   "pool": len(pool), "lists": {}}
            for name, items in lists.items():
                entries = []
                for p in items:
                    tags = popular_genres(names.lookup, p.song)
                    i = pool.index(p)
                    entries.append({
                        "title": p.song.title, "artist": p.song.artist, "found_by": p.found_by, "rank": i + 1,
                        "overlap": genre_overlap(query_tags, tags) if tags and query_tags else None,
                        "sound": {space: sims[space][i] for space in sims},
                        "same artist": artist_family(p.song.artist) == artist_family(song.artist)})
                row["lists"][name] = entries
            results[test_set].append(row)
    lookups.save()
    (EVAL_DIR / "acousticbrainz.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    (EVAL_DIR / "report_acousticbrainz.md").write_text(report(results, args.pool), encoding="utf-8")
    print(f"wrote {EVAL_DIR / 'report_acousticbrainz.md'}")


def mean_of(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def summary(rows: list[dict]) -> dict[str, dict]:
    table = {}
    for name in rows[0]["lists"]:
        per_song = [r["lists"][name] for r in rows]
        every = [e for q in per_song for e in q]
        table[name] = {
            "genre overlap": mean_of(mean_of(e["overlap"] for e in q) for q in per_song if q),
            "share a genre": mean_of(mean_of(None if e["overlap"] is None else float(e["overlap"] > 0) for e in q)
                                     for q in per_song if q),
            "variety": len({(_plain(e["artist"]), _plain(e["title"])) for e in every}) / len(every) if every else None,
            "from deep in the pool": mean_of(float(e["rank"] > K) for e in every),
        }
    return table


def pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.0%}"


def report(results: dict, pool: int) -> str:
    lines = ["# Re-ranking name search by AcousticBrainz sound (experiment)", "",
             (f"For each test song: up to {pool} candidates from the page's lists, re-ranked by how AcousticBrainz "
              f"says they sound, compared with the page's current top {K}. Made by `scripts/rerank_by_acousticbrainz.py`. "
              f"**From deep in the pool**: suggestions the page wouldn't show now."), ""]
    for test_set, rows in results.items():
        if not rows:
            continue
        found = sum(r["query measured"] for r in rows)
        measured = sum(r["measured"] for r in rows) / max(sum(r["pool"] for r in rows), 1)
        lines += [f"## {test_set} ({len(rows)} songs)", "",
                  f"Measured by AcousticBrainz: {found} of {len(rows)} test songs, {measured:.0%} of candidates.", "",
                  "| List | genre overlap | share a genre | variety | from deep in the pool |", "|---|---|---|---|---|"]
        for name, row in summary(rows).items():
            lines.append(f"| {name} | {pct(row['genre overlap'])} | {pct(row['share a genre'])} | "
                         f"{pct(row['variety'])} | {pct(row['from deep in the pool'])} |")
        lines.append("")
    for test_set, rows in results.items():
        lines += [f"## Every song: {test_set}", ""]
        for r in rows:
            lines += [f"### {r['title']} by {r['artist']} ({r['style']})", ""]
            if not r["query measured"]:
                lines += ["AcousticBrainz doesn't have the song itself: nothing to compare.", ""]
                continue
            lines += ["| # | Now shown | Blend (mood) |", "|---|---|---|"]
            now, blend = r["lists"]["listening"], r["lists"]["blend (mood)"]
            for i in range(max(len(now), len(blend))):
                def cell(entries, i=i):
                    if i >= len(entries):
                        return ""
                    e = entries[i]
                    mark = "?" if e["overlap"] is None else ("✓" if e["overlap"] > 0 else "✗")
                    return f"{mark} {e['title']} by {e['artist']}"
                lines.append(f"| {i + 1} | {cell(now)} | {cell(blend)} |")
            lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
