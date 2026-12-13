"""Measure search by name over the test songs in eval/name_queries.csv.

Run with:  uv run python scripts/evaluate_names.py --label songs
           uv run python scripts/evaluate_names.py --label off_style --queries off_style_queries.csv
           uv run python scripts/evaluate_names.py --label baseline --skip songs   (without similar songs)

The first run asks MusicBrainz about every suggestion (about one request a second, so
20-40 minutes). Every answer is kept in eval/cache/, so later runs only ask about
what's new: adding a source costs only its own suggestions.

A test set with a "genres" column (songs in another style than their artist's usual one)
is measured against those hand-labelled genres instead of MusicBrainz's.

Writes eval/report_<label>.md: a summary table, then every song's suggestions.
See more_like_this/name_eval.py for what "genre overlap" measures.
"""

import argparse
import csv
import time
from pathlib import Path

from more_like_this import envfile
from more_like_this.lastfm import LastFm
from more_like_this.metabrainz import MetaBrainz
from more_like_this.name_eval import (
    DiskCache,
    QueryResult,
    cache_lookups,
    evaluate_query,
    summarize,
)
from more_like_this.names import NameSearch
from more_like_this.ratings import settings
from more_like_this.runlog import args_of, log_run, rounded

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"

LIST_NAMES = {"songs": "ListenBrainz similar songs", "style": "Songs in its own style", "lastfm": "Last.fm", "listenbrainz": "ListenBrainz similar artists",
              "shown": "**Shown on the page**"}


def fmt(value: float | None, percent: bool = True) -> str:
    if value is None:
        return "–"
    if percent:
        return f"{value:.0%}"
    return f"{value:,.0f}" if value >= 100 else f"{value:.1f}"


def report(label: str, results: list[QueryResult], k: int, seconds: float, queries: str) -> str:
    table = summarize(results)
    labelled = queries != "name_queries.csv"
    columns = ["songs answered", "suggestions per song", "genre overlap", "share a genre", "genres unknown",
               "by the same artist", "variety", "median artist listeners"]
    lines = [
        f"# Search by name: {label}",
        "",
        f"{len(results)} test songs from `eval/{queries}`, top {k} suggestions each, "
        f"{sum(r.found for r in results)} found on MusicBrainz. Made by `scripts/evaluate_names.py` "
        f"in {seconds / 60:.0f} minutes.",
        "",
        "**Genre overlap**: how much of the test song's genre mix a suggestion shares (MusicBrainz genres as "
        "AudioSet tags), averaged over suggestions with known genres. "
        "**Share a genre**: suggestions with any overlap. A rough guide: a fitting song from another genre scores 0.",
        "",
        "| List | " + " | ".join(columns) + " |",
        "|---|" + "---|" * len(columns),
    ]
    for name, row in table.items():
        cells = [fmt(row[c], percent=c not in ("suggestions per song", "median artist listeners")) for c in columns]
        lines.append(f"| {LIST_NAMES.get(name, name)} | " + " | ".join(cells) + " |")
    lines += ["", "## Every song", ""]
    for r in results:
        genres = ", ".join(r.genres[:5]) or "no genres on MusicBrainz"
        source = "Genres (labelled by hand)" if labelled else "MusicBrainz genres"
        lines += [f"### {r.title} by {r.artist} ({r.style})", "", f"{source}: {genres}.", ""]
        if not r.shown:
            lines += ["Nothing found.", ""]
            continue
        lines += ["| # | Suggestion | Found by | Genre overlap | Artist listeners |", "|---|---|---|---|---|"]
        for i, s in enumerate(r.shown, 1):
            mark = "" if s.overlap is None else f"{s.overlap:.0%}"
            same = " (same artist)" if s.same_artist else ""
            heard = f"{s.artist_listeners:,}" if s.artist_listeners else "unknown"
            lines.append(f"| {i} | {s.title} by {s.artist}{same} | {s.source} | {mark or 'unknown'} | {heard} |")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, help="names the report, e.g. baseline or lastfm")
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0, help="only the first N test songs (0: all)")
    parser.add_argument("--queries", default="name_queries.csv", help="the test set, a CSV file in eval/")
    parser.add_argument("--skip", nargs="*", default=[], choices=["songs", "style", "lastfm"], help="sources to leave out")
    parser.add_argument("--note", help="a note for the run log (eval/runs.jsonl), e.g. what you changed")
    args = parser.parse_args()

    with (EVAL_DIR / args.queries).open(encoding="utf-8") as f:
        queries = list(csv.DictReader(f))
    if args.limit:
        queries = queries[: args.limit]

    envfile.load()  # MLT_LISTENBRAINZ_TOKEN, if it is in .env
    names = NameSearch(MetaBrainz(), LastFm())
    cache = DiskCache(EVAL_DIR / "cache" / "lookups.pickle")
    cache_lookups(names, cache)
    print(f"Last.fm {'on' if names.lastfm.enabled else 'off (no MLT_LASTFM_KEY)'}; skipping: {args.skip or 'nothing'}")

    start = time.monotonic()
    results = []
    try:
        for i, q in enumerate(queries, 1):
            print(f"[{i}/{len(queries)}] {q['title']} by {q['artist']}", flush=True)
            genres = q["genres"].split(";") if q.get("genres") else None
            results.append(evaluate_query(names, q["artist"], q["title"], q["style"], args.k, tuple(args.skip), genres))
    finally:
        cache.save()

    path = EVAL_DIR / f"report_{args.label}.md"
    path.write_text(report(args.label, results, args.k, time.monotonic() - start, args.queries), encoding="utf-8")
    for name, row in summarize(results).items():
        print(f"{name:14s} overlap {fmt(row['genre overlap'])}  share a genre {fmt(row['share a genre'])}  "
              f"unknown {fmt(row['genres unknown'])}  variety {fmt(row['variety'])}  "
              f"median artist listeners {fmt(row['median artist listeners'], percent=False)}")
    print(f"wrote {path}")
    summary = summarize(results)
    log_run("evaluate_names", args=args_of(args), settings=settings(), notes=args.note,
            metrics=rounded(summary),
            data={"queries": len(results), "found": sum(r.found for r in results),
                  "lastfm": names.lastfm.enabled})


if __name__ == "__main__":
    main()
