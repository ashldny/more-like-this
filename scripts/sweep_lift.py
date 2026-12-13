"""Tune the popularity correction (names.SONG_LIFT and ARTIST_LIFT) on the test songs.

Run with:  uv run python scripts/sweep_lift.py

For each power from 0 (raw counts) to 1 (full lift) it measures every list the way
scripts/evaluate_names.py does, and saves the summaries to eval/lift_sweep.json
(read by notebooks/06_popularity_bias.ipynb). Lookups are cached in eval/cache/, so
only songs a setting newly suggests are asked about.
"""

import csv
import json
from pathlib import Path

from more_like_this import envfile
from more_like_this import names as names_module
from more_like_this.lastfm import LastFm
from more_like_this.metabrainz import MetaBrainz
from more_like_this.name_eval import DiskCache, cache_lookups, evaluate_query, summarize
from more_like_this.names import NameSearch
from more_like_this.ratings import settings
from more_like_this.runlog import log_run, rounded

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"
POWERS = [0.0, 0.25, 0.5, 0.75, 1.0]


def main() -> None:
    envfile.load()
    before = settings()  # the settings the sweep starts from: it changes one of them as it goes
    with (EVAL_DIR / "name_queries.csv").open(encoding="utf-8") as f:
        queries = list(csv.DictReader(f))
    names = NameSearch(MetaBrainz(), LastFm())
    cache = DiskCache(EVAL_DIR / "cache" / "lookups.pickle")
    cache_lookups(names, cache)
    out = {}
    try:
        for power in POWERS:
            names_module.SONG_LIFT = names_module.ARTIST_LIFT = power
            results = []
            for i, q in enumerate(queries, 1):
                print(f"power {power}: [{i}/{len(queries)}] {q['title']}", flush=True)
                results.append(evaluate_query(names, q["artist"], q["title"], q["style"], 10, skip=("lastfm",)))
            out[str(power)] = {
                "summary": summarize(results),
                "shown": {f"{r.title} by {r.artist}": [f"{s.title} by {s.artist}" for s in r.shown] for r in results},
            }
            cache.save()
            for name, row in out[str(power)]["summary"].items():
                print(f"  {name:13s} overlap {row['genre overlap']:.0%}  share {row['share a genre']:.0%}  "
                      f"variety {row['variety']:.0%}  median artist listeners {row['median artist listeners'] or 0:,.0f}",
                      flush=True)
    finally:
        cache.save()
        (EVAL_DIR / "lift_sweep.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        # One run for the whole sweep: each setting's summary (the song lists stay in the .json).
        log_run("sweep_lift", args={"swept": "SONG_LIFT and ARTIST_LIFT", "values": POWERS}, settings=before,
                metrics=rounded({value: run['summary'] for value, run in out.items()}),
                data={"complete": len(out) == len(POWERS)})


if __name__ == "__main__":
    main()
