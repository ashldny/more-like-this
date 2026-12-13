"""Tune names.ARTIST_OFFSET: how far below the song's own list the similar-artists list starts.

Run with:  uv run python scripts/sweep_artist_offset.py

The similar-artists list knows only the artist, so for an artist's off-style song it offers
their usual style. This measures what the page shows at each offset, on two test sets:
  - eval/name_queries.csv: 30 songs typical of their artist (genres from MusicBrainz);
  - eval/off_style_queries.csv: 21 well-known songs in another style than their artist's
    usual one ("cardigan", "Get Lucky"), with the song's own genres labelled by hand.
An offset that helps the second set shouldn't hurt the first. Saves eval/artist_offset_sweep.json.
Lookups are cached in eval/cache/, so only songs a setting newly suggests are asked about.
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
OFFSETS = [0, 3, 6, 10, 20, 1000]  # 1000: the artist list only fills places the song's own list can't
TEST_SETS = {"typical": "name_queries.csv", "off-style": "off_style_queries.csv"}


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
            for offset in OFFSETS:
                names_module.ARTIST_OFFSET = offset
                results = []
                for i, q in enumerate(queries, 1):
                    print(f"{test_set}, offset {offset}: [{i}/{len(queries)}] {q['title']}", flush=True)
                    genres = q["genres"].split(";") if q.get("genres") else None
                    results.append(evaluate_query(names, q["artist"], q["title"], q["style"], 10,
                                                  skip=("lastfm",), genres=genres))
                out[test_set][str(offset)] = {
                    "summary": summarize(results),
                    "shown": {f"{r.title} by {r.artist}": [f"{s.title} by {s.artist} [{s.source}]" for s in r.shown]
                              for r in results},
                }
                cache.save()
                for name, row in out[test_set][str(offset)]["summary"].items():
                    print(f"  {name:13s} overlap {row['genre overlap'] or 0:.0%}  share {row['share a genre'] or 0:.0%}  "
                          f"variety {row['variety'] or 0:.0%}  per song {row['suggestions per song'] or 0:.1f}  "
                          f"median artist listeners {row['median artist listeners'] or 0:,.0f}", flush=True)
    finally:
        cache.save()
        (EVAL_DIR / "artist_offset_sweep.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        # One run for the whole sweep: each setting's summary (the song lists stay in the .json).
        log_run("sweep_artist_offset", args={"swept": "ARTIST_OFFSET", "values": OFFSETS}, settings=before,
                metrics=rounded({test_set: {value: run['summary'] for value, run in runs.items()} for test_set, runs in out.items()}),
                data={"complete": all(len(runs) == len(OFFSETS) for runs in out.values()) and len(out) == len(TEST_SETS)})


if __name__ == "__main__":
    main()
