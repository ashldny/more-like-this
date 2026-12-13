"""Tune names.STYLE_OFFSET: how the style list (songs in the song's own style) is fused.

Run with:  uv run python scripts/sweep_style.py

Measures what the page shows without the style list, and with it starting 0, 5 or 1000
places below the song's own list (1000: it only fills places nothing else can), on both
test sets (see scripts/sweep_artist_offset.py). Saves eval/style_sweep.json.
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
SETTINGS = ["off", 0, 5, 1000]
TEST_SETS = {"off-style": "off_style_queries.csv", "typical": "name_queries.csv"}


def main() -> None:
    envfile.load()
    before = settings()  # the settings the sweep starts from: it changes one of them as it goes
    names = NameSearch(MetaBrainz(), LastFm())
    cache = DiskCache(EVAL_DIR / "cache" / "lookups.pickle")
    cache_lookups(names, cache)
    out = {}
    try:
        for test_set, file in TEST_SETS.items():
            with (EVAL_DIR / file).open(encoding="utf-8") as f:
                queries = list(csv.DictReader(f))
            out[test_set] = {}
            for setting in SETTINGS:
                skip = ("lastfm", "style") if setting == "off" else ("lastfm",)
                names_module.STYLE_OFFSET = 0 if setting == "off" else setting
                results = []
                for i, q in enumerate(queries, 1):
                    print(f"{test_set}, style {setting}: [{i}/{len(queries)}] {q['title']}", flush=True)
                    genres = q["genres"].split(";") if q.get("genres") else None
                    results.append(evaluate_query(names, q["artist"], q["title"], q["style"], 10, skip=skip, genres=genres))
                out[test_set][str(setting)] = {
                    "summary": summarize(results),
                    "shown": {f"{r.title} by {r.artist}": [f"{s.title} by {s.artist} [{s.source}]" for s in r.shown]
                              for r in results},
                }
                cache.save()
                row = out[test_set][str(setting)]["summary"]["shown"]
                print(f"  shown: overlap {row['genre overlap'] or 0:.0%}  share {row['share a genre'] or 0:.0%}  "
                      f"variety {row['variety'] or 0:.0%}  median artist listeners {row['median artist listeners'] or 0:,.0f}",
                      flush=True)
    finally:
        cache.save()
        (EVAL_DIR / "style_sweep.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        # One run for the whole sweep: each setting's summary (the song lists stay in the .json).
        log_run("sweep_style", args={"swept": "STYLE_OFFSET (off: no style list)", "values": SETTINGS}, settings=before,
                metrics=rounded({test_set: {value: run['summary'] for value, run in runs.items()} for test_set, runs in out.items()}),
                data={"complete": all(len(runs) == len(SETTINGS) for runs in out.values()) and len(out) == len(TEST_SETS)})


if __name__ == "__main__":
    main()
