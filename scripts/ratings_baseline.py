"""How good name search is today, by people's ratings, with error bars: the baseline to beat.

Run with:  uv run python scripts/ratings_baseline.py
           uv run python scripts/ratings_baseline.py --test     (also the locked test songs: rarely!)

Reads data/ratings.sqlite3 (or MLT_RATINGS_DB), filled by the rating page (/rate).
For the page's top 10 in every rated round:
  - fits:  share of the top 10 rated "fits"   (the closest thing to real precision@10)
  - mean:  their average rating, 0-2
  - NDCG:  1 = the best-rated songs of the round came first (a round also holds a few songs
           from just below the top 10, so a low score can mean better songs were left out)
next to a random order of the same songs, the floor. The [low, high] range is a 95% interval
from resampling whole songs: two settings whose ranges overlap a lot can't be told apart yet.
Also: how often two people rate the same suggestion alike, and how often one person rates it
alike twice, days apart ("rate one again" on the rating page): the ceiling for any model.

Songs are split into dev (about 70%) and test (about 30%) by a fixed hash of their name
(more_like_this/ranking.py). Tune on dev; look at test only to report a final number.
"""

import argparse
from pathlib import Path

from more_like_this.ranking import (
    agreement,
    by_song,
    cluster_bootstrap,
    first_ratings,
    page_order,
    random_measures,
    round_measures,
    rounds_of,
    self_agreement,
    song_key,
    split_of,
)
from more_like_this.ratings import RatingStore, default_path, settings
from more_like_this.runlog import args_of, interval, log_run


def count(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


MEASURES = {"fits": 'Rated "fits"', "mean": "Mean rating (0-2)", "ndcg": "NDCG@10"}


def shown(b: dict, percent: bool) -> str:
    if b["mean"] is None:
        return "–"
    f = (lambda x: f"{x:.0%}") if percent else (lambda x: f"{x:.2f}")
    return f"{f(b['mean'])} [{f(b['low'])}, {f(b['high'])}]"


def section(name: str, rows: list[dict], logged: dict | None = None) -> list[str]:
    """The report for one set of songs; its numbers also go in `logged`, for the run log."""
    rounds = rounds_of(rows)
    songs = {song_key(r["song"]) for r in rows}
    out = [f"## {name}", "", f"{count(len(rows), 'rating')} in {count(len(rounds), 'round')} for {count(len(songs), 'song')}, "
           f"by {count(len({r['rater'] for r in rows}), 'rater')}.", ""]
    page = {i: round_measures(page_order(rated), rated) for i, rated in rounds.items()}
    rand = {i: random_measures(rated) for i, rated in rounds.items()}
    usable = sum(m is not None for m in page.values())
    if not usable:
        return out + ["No round has a song rated above \"doesn't fit\" among the page's top 10 yet.", ""]
    out += ["| Top 10 | The page today | Random order |", "|---|---|---|"]
    for m, label in MEASURES.items():
        measured = [cluster_bootstrap(by_song({i: v[m] if v else None for i, v in d.items()}, rounds))
                    for d in (page, rand)]
        if logged is not None:
            logged[m] = {"page": interval(measured[0]), "random": interval(measured[1])}
        cells = [shown(b, percent=m == "fits") for b in measured]
        out.append(f"| {label} | {cells[0]} | {cells[1]} |")
    out.append("")
    if usable < len(rounds):
        out += [f"({len(rounds) - usable} rounds with nothing rated above \"doesn't fit\" are left out: "
                "no order is better than another there.)", ""]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=None, help="ratings database")
    parser.add_argument("--test", action="store_true", help="also report the locked test songs")
    parser.add_argument("--out", type=Path, help="also write the report to this markdown file")
    parser.add_argument("--note", help="a note for the run log (eval/runs.jsonl), e.g. what you changed")
    args = parser.parse_args()
    path = args.db or default_path()
    if not path.exists():
        raise SystemExit(f"No ratings yet: {path} doesn't exist. Rate some songs at /rate first.")
    store = RatingStore(path)
    every = store.rated()
    store.close()
    rows = first_ratings(every)  # second goes ("again" rounds) only count for self-agreement
    if not rows:
        raise SystemExit("No ratings yet. Rate some songs at /rate first.")

    dev = [r for r in rows if split_of(r["song"]) == "dev"]
    test = [r for r in rows if split_of(r["song"]) == "test"]
    out = ["# Name search, rated by people", "",
           f"Dev: {count(len(dev), 'rating')} for {count(len({song_key(r['song']) for r in dev}), 'song')}. "
           f"Test (locked): {count(len(test), 'rating')} for {count(len({song_key(r['song']) for r in test}), 'song')}.", ""]
    metrics: dict = {"dev": {}}
    out += section("Dev songs", dev, metrics["dev"]) if dev else ["No ratings for dev songs yet.", ""]
    if args.test:
        metrics["test"] = {}
        out += (section("Test songs (locked: don't tune on these)", test, metrics["test"]) if test
                else ["No ratings for test songs yet.", ""])

    agree = agreement(rows)
    out.append("## Do people agree?")
    out.append("")
    if agree["pairs"]:
        kappa = f", weighted kappa {agree['kappa']:.2f}" if agree["kappa"] is not None else ""
        out.append(f"{agree['pairs']} suggestions rated by two people: same rating {agree['exact']:.0%}, "
                   f"at most one step apart {agree['close']:.0%}{kappa}. No model can agree with people "
                   "more than they agree with each other.")
    else:
        out.append("No suggestion has been rated by two different people yet. Ask someone else to rate "
                   "songs you've rated, to learn how far any model could get.")
    mine = self_agreement(every)
    out += ["", "## Do you agree with yourself?", ""]
    if mine["pairs"]:
        kappa = f", weighted kappa {mine['kappa']:.2f}" if mine["kappa"] is not None else ""
        drift = mine["drift"]
        leaning = ("about the same both times" if abs(drift) < 0.1 else
                   "stricter the second time" if drift < 0 else "kinder the second time")
        out.append(f"{mine['pairs']} suggestions rated twice by the same person, {mine['days']:.0f} days apart on "
                   f"average: same rating {mine['exact']:.0%}, at most one step apart {mine['close']:.0%}{kappa}; "
                   f"{leaning} ({drift:+.2f} on the 0-2 scale). This is the ceiling for a model of your taste: "
                   "a ranker can't match your ratings more often than you match them yourself.")
        if mine["pairs"] < 50:
            out.append(f"(Only {mine['pairs']} pairs: rate a few more rounds again for a steady number.)")
    else:
        out.append("No suggestion rated twice yet. On the rating page, \"rate one again\" brings back a round "
                   "you rated a few days ago, to see how steady your own ratings are.")
    if len(rows) < 300:
        out += ["", f"Only {count(len(rows), 'rating')}: expect wide ranges. A few hundred, from more than one "
                "person, start to tell settings apart."]

    text = "\n".join(out)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"\nWrote {args.out}")
    for name, a in (("people_agree", agree), ("self_agreement", mine)):
        if a["pairs"]:
            metrics[name] = {k: round(a[k], 4) if isinstance(a[k], float) else a[k]
                             for k in ("pairs", "exact", "close", "kappa", "drift") if k in a}
    log_run("ratings_baseline", args=args_of(args), settings=settings(), notes=args.note, metrics=metrics,
            data={"dev_ratings": len(dev), "dev_songs": len({song_key(r["song"]) for r in dev}),
                  "dev_rounds": len(rounds_of(dev)), "test_ratings": len(test),
                  "raters": len({r["rater"] for r in rows})})


if __name__ == "__main__":
    main()
