"""What people said on the rating page (/rate): which lists' songs fit, and how good the page's order is.

Run with:  uv run python scripts/ratings_report.py
           uv run python scripts/ratings_report.py --csv eval/ratings.csv   (every rating, one per row)

Reads data/ratings.sqlite3 (or MLT_RATINGS_DB). Ratings: 2 fits, 1 sort of, 0 doesn't fit.
A handful of rounds says little: differences start to mean something after a few hundred
ratings from more than one person.
"""

import argparse
import csv
from pathlib import Path

from more_like_this.acousticbrainz import VIBE_NAMES
from more_like_this.names import SOURCES
from more_like_this.ranking import first_ratings
from more_like_this.ratings import RatingStore, default_path, summarize

LIST_NAMES = {"songs": "Similar songs (ListenBrainz)", "style": "Songs in its own style",
              "lastfm": "Last.fm", "listenbrainz": "Similar artists (ListenBrainz)"}


def line(name: str, m: dict) -> str:
    if not m["n"]:
        return f"| {name} | 0 | | |"
    return f"| {name} | {m['n']} | {m['mean']:.2f} | {m['fits']:.0%} |"


def report(s: dict) -> str:
    out = [(f"{s['all']['n']} ratings of songs for {s['songs']} songs, in {s['rounds']} rounds, "
            f"by {s['raters']} raters."), "",
           "| Songs | Ratings | Mean (0-2) | Fits |", "|---|---|---|---|",
           line("All", s["all"]), line("Shown on the page (top 10)", s["shown"]),
           line("Just below the top 10", s["not_shown"])]
    out += [line(f"Places {k}", m) for k, m in s["by_place"].items()]
    out += [line(f"Found by: {LIST_NAMES[src]}", s["by_list"][src]) for src in SOURCES]
    out += [line(f"Found only by: {LIST_NAMES[src]}", s["only_list"][src]) for src in SOURCES]
    out += [line("By the song's own artist", s["same_artist"]), line("By other artists", s["other_artist"]), ""]
    if s["ndcg"]["mean"] is not None:
        out.append(f"Order of the page (NDCG@10, 1 = best-rated songs first): {s['ndcg']['mean']:.2f} "
                   f"over {s['ndcg']['rounds']} rounds.")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=None, help="ratings database (default: %(default)s)")
    parser.add_argument("--csv", type=Path, help="also write every rating to this CSV file")
    args = parser.parse_args()
    path = args.db or default_path()
    if not path.exists():
        raise SystemExit(f"No ratings yet: {path} doesn't exist. Rate some songs at /rate first.")
    store = RatingStore(path)
    rows = first_ratings(store.rated())  # second goes ("again" rounds) would count the same judgement twice
    store.close()
    if not rows:
        raise SystemExit("No ratings yet. Rate some songs at /rate first.")
    print(report(summarize(rows)))
    if args.csv:
        fields = ["round", "rater", "query_artist", "query_title", "query_style", "artist", "title", "mbid", "rating",
                  "shown", "found_by", *[f"rank_{src}" for src in SOURCES], "listeners", "score", "same_artist", "sound", *VIBE_NAMES]
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            for r in rows:
                feat = r["features"]
                w.writerow({"round": r["round"], "rater": r["rater"], "query_artist": r["song"]["artist"],
                            "query_title": r["song"]["title"], "query_style": r["song"]["style"],
                            "artist": r["artist"], "title": r["title"], "mbid": r["mbid"], "rating": r["rating"],
                            "shown": feat["shown"], "found_by": ";".join(feat["found_by"]),
                            **{f"rank_{src}": feat["ranks"].get(src) for src in SOURCES},
                            "listeners": feat["listeners"], "score": feat["score"], "same_artist": feat["same_artist"],
                            "sound": feat.get("sound"), **{v: feat.get("vibes", {}).get(v) for v in VIBE_NAMES}})
        print(f"\nWrote {len(rows)} ratings to {args.csv}")


if __name__ == "__main__":
    main()
