"""Where name search goes wrong, by your ratings, and what plays and clicks on the main page say.

Run with:  uv run python scripts/error_analysis.py
           uv run python scripts/error_analysis.py --out eval/error_analysis.md

Error analysis is reading the mistakes, not just counting them: the suggestions placed high that
you said don't fit, the ones you said fit that the page left out, and which kinds of suggestion
(found by which list, how well known, how alike they sound) do worst. A pattern there ("songs
found only through similar artists rarely fit") says what to change next, in names.py or in the
ranker's features. Dev songs only: the locked test songs are never looked at this closely.

The second half reads the logged searches (feedback.py): how quickly plays fall off with the place
on the page (position bias), whether explored songs from further down do as well as the songs
normally shown last, and, with MLT_RANKER=interleave, whether the model's picks or the page's get
more thumbs up than down (plays and clicks don't decide that).
"""

import argparse
from collections import defaultdict
from pathlib import Path

from more_like_this.feedback import (
    by_place,
    explored,
    implicit_rows,
    interleaving,
    outcomes,
    search_ratings,
)
from more_like_this.ranking import (
    Logistic,
    first_ratings,
    out_of_fold,
    song_key,
    split_of,
)
from more_like_this.ratings import RatingStore, default_path, mean_rating, settings
from more_like_this.runlog import args_of, log_run

LIST_WORDS = {"songs": "similar songs", "style": "own style", "lastfm": "Last.fm",
              "listenbrainz": "similar artists"}
SHOW = 12  # rows in each list of mistakes


def table(groups: dict[str, list[dict]]) -> list[str]:
    out = ["| Suggestions | Ratings | Mean (0-2) | Fits |", "|---|---|---|---|"]
    for name, rows in groups.items():
        m = mean_rating(rows)
        out.append(f"| {name} | {m['n']} | {m['mean']:.2f} | {m['fits']:.0%} |" if m["n"] else f"| {name} | 0 | | |")
    return out


def listeners_bucket(n: int | None) -> str:
    if not n:
        return "listeners unknown"
    for limit, name in [(1_000, "under 1,000 listeners"), (10_000, "1,000-10,000"), (100_000, "10,000-100,000")]:
        if n < limit:
            return name
    return "100,000 or more"


def sound_bucket(x: float | None) -> str:
    if x is None:
        return "sound unknown"
    if x < 0:
        return "sounds unlike it (below 0)"
    if x < 0.3:
        return "sounds a little like it (0-0.3)"
    if x < 0.6:
        return "sounds like it (0.3-0.6)"
    return "sounds very like it (0.6+)"


def found_by(r: dict) -> str:
    return " + ".join(LIST_WORDS[s] for s in r["features"]["found_by"]) or "no list"


def about(r: dict) -> str:
    f = r["features"]
    bits = [found_by(r)]
    if f.get("listeners"):
        bits.append(f"{f['listeners']:,} listeners")
    if f.get("sound") is not None:
        bits.append(f"sound {f['sound']:+.2f}")
    if f.get("same_artist"):
        bits.append("same artist")
    return ", ".join(bits)


def pair(r: dict) -> str:
    return f"“{r['title']}” by {r['artist']}, for “{r['song']['title']}”"


def ratings_section(dev: list[dict]) -> list[str]:
    songs = {song_key(r["song"]) for r in dev}
    out = ["## Your ratings (dev songs)", "", f"{len(dev)} ratings for {len(songs)} songs.", ""]
    if not dev:
        return out + ["No ratings of dev songs yet. Rate some songs at /rate.", ""]

    high_misses = sorted((r for r in dev if r["rating"] == 0 and (r["features"]["shown"] or 99) <= 3),
                         key=lambda r: r["features"]["shown"])
    out += ["### Placed in the top 3, but doesn't fit", ""]
    out += [f"- {pair(r)}: place {r['features']['shown']}; {about(r)}" for r in high_misses[:SHOW]] or ["None."]
    if len(high_misses) > SHOW:
        out.append(f"- …and {len(high_misses) - SHOW} more.")

    left_out = [r for r in dev if r["rating"] == 2 and not r["features"]["shown"]]
    out += ["", "### Fits, but the page left it out (it was just below the top 10)", ""]
    out += [f"- {pair(r)}: {about(r)}" for r in left_out[:SHOW]] or ["None."]
    if len(left_out) > SHOW:
        out.append(f"- …and {len(left_out) - SHOW} more.")

    out += ["", "### By kind of suggestion", "",
            "Look for a group far below the rest that's large enough to matter.", ""]
    slices: dict[str, list[dict]] = defaultdict(list)
    for r in dev:
        slices[f"Found by {found_by(r)}"].append(r)
    out += table(dict(sorted(slices.items(), key=lambda kv: -len(kv[1])))) + [""]
    slices = {name: [] for name in ["under 1,000 listeners", "1,000-10,000", "10,000-100,000", "100,000 or more",
                                    "listeners unknown"]}
    for r in dev:
        slices[listeners_bucket(r["features"].get("listeners"))].append(r)
    out += table({k: v for k, v in slices.items() if v}) + [""]
    slices = defaultdict(list)
    for r in dev:
        slices[sound_bucket(r["features"].get("sound"))].append(r)
    out += table(slices) + [""]
    out += table({"By the song's own artist": [r for r in dev if r["features"]["same_artist"]],
                  "By other artists": [r for r in dev if not r["features"]["same_artist"]],
                  "The song has its own style": [r for r in dev if r["features"].get("query_style")],
                  "The song is in its artist's usual style": [r for r in dev if not r["features"].get("query_style")]})

    by_song: dict[str, list[dict]] = defaultdict(list)
    for r in dev:
        if r["features"]["shown"]:
            by_song[song_key(r["song"])].append(r)
    worst = sorted(by_song.values(), key=lambda rs: mean_rating(rs)["mean"])[:8]
    out += ["", "### Looked-up songs with the worst top 10", ""]
    out += [f"- “{rs[0]['song']['title']}” by {rs[0]['song']['artist']}: mean {mean_rating(rs)['mean']:.2f}, "
            f"{mean_rating(rs)['fits']:.0%} fit ({len(rs)} rated)" for rs in worst]

    if len(songs) >= 10:
        scores = out_of_fold(dev, Logistic)
        scored = [(s, r) for s, r in zip(scores, dev) if s is not None]
        misses = sorted((sr for sr in scored if sr[1]["rating"] == 0), key=lambda sr: -sr[0])[:SHOW]
        out += ["", "### What a model trained on your other songs gets most wrong", "",
                "Each was scored by a logistic regression that never saw its song rated; these are the ones it "
                "liked most that you said don't fit. Ask what it couldn't know: is there a feature missing?", ""]
        out += [f"- {pair(r)}: model {s:.0%} sure it fits; {about(r)}" for s, r in misses] or ["None."]
    return out + [""]


def feedback_section(live: list[dict]) -> list[str]:
    acted = [s for s in live if outcomes(s)]
    out = ["## Plays and clicks on the main page", "",
           f"{len(live)} logged searches; something was rated, played, opened or followed in {len(acted)}.", ""]
    if not acted:
        return out + ["Nothing to learn from yet. Use the main page as you normally would: play previews, open "
                      "songs on Spotify or YouTube, click \"Fits\" or \"Doesn't fit\".", ""]
    rated = search_ratings(live)
    if rated:
        out += [f"Rated in the search results: {len(rated)} songs, {mean_rating(rated)['fits']:.0%} \"fits\". People "
                "pick which songs to rate there and see the app's order, so this isn't the app's score: that's "
                "ratings_baseline.py.", ""]
    rows = implicit_rows(live)
    labels = defaultdict(int)
    for r in rows:
        labels[r["rating"]] += 1
    out += [f"Implicit labels: {labels[2]} probably fit, {labels[1]} maybe, {labels[0]} probably not "
            "(train_ranker.py --implicit uses them).", "",
            "### Position bias", "",
            "How often the song at each place was played, and got a \"fits\"-like signal (played 20 s or to the "
            "end, opened, or followed), in searches where anything was done. A steep fall means people act on "
            "the top songs because they're on top: implicit labels over-reward the current order.", "",
            "| Place | Searches | Played | Fits-like |", "|---|---|---|---|"]
    for p in by_place(live):
        if p["searches"]:
            out.append(f"| {p['place']} | {p['searches']} | {p['played'] / p['searches']:.0%} | "
                       f"{p['liked'] / p['searches']:.0%} |")
    e = explored(live)
    out += ["", "### Exploration", ""]
    if e["explored"]["searches"]:
        out.append(f"Last place held a song from further down in {e['explored']['searches']} searches: fits-like "
                   f"{e['explored']['liked']:.0%}, against {e['usual']['liked'] or 0:.0%} for the song normally "
                   f"there ({e['usual']['searches']} searches). About as high or higher: the order leaves good songs out.")
    else:
        out.append("No explored searches with activity yet (one in five logged searches gets one).")
    wins = interleaving(live)
    decided = wins["page"] + wins["model"]
    out += ["", "### Interleaving: the model against the page", ""]
    if decided:
        from scipy.stats import binomtest
        p = binomtest(wins["model"], decided).pvalue
        verdict = ("not enough searches to tell them apart yet" if p >= 0.05 else
                   "the model is better: consider MLT_RANKER=on" if wins["model"] > wins["page"] else
                   "the page is better: keep the hand-set order and look at what the model gets wrong")
        out.append(f"Model won {wins['model']}, page won {wins['page']}, ties {wins['ties']}. "
                   f"Chance of a split this uneven if they were equally good: {p:.2f}; {verdict}.")
    elif wins["ties"]:
        out.append(f"{wins['ties']} interleaved searches, all ties so far.")
    else:
        out.append("No interleaved searches with a thumb yet. Interleaving is judged on thumbs only: train a "
                   "ranker (train_ranker.py --save), start the app with MLT_RANKER=interleave, and click a thumb "
                   "on the suggestions you have an opinion about.")
    return out + [""]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=None, help="ratings database")
    parser.add_argument("--out", type=Path, help="also write the report to this markdown file")
    parser.add_argument("--note", help="a note for the run log (eval/runs.jsonl), e.g. what you changed")
    args = parser.parse_args()
    path = args.db or default_path()
    if not path.exists():
        raise SystemExit(f"Nothing yet: {path} doesn't exist. Rate some songs at /rate, or search on the main page.")
    store = RatingStore(path)
    rows = first_ratings(store.rated())
    live = store.live()
    store.close()

    dev = [r for r in rows if split_of(r["song"]) == "dev"]
    out = ["# Error analysis", ""] + ratings_section(dev) + feedback_section(live)
    text = "\n".join(out)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"\nWrote {args.out}")
    log_run("error_analysis", args=args_of(args), settings=settings(), notes=args.note,
            metrics=run_metrics(dev, live),
            data={"dev_ratings": len(dev), "dev_songs": len({song_key(r["song"]) for r in dev}),
                  "logged_searches": len(live)})


def run_metrics(dev: list[dict], live: list[dict]) -> dict:
    """The report's headline numbers for the run log: how often each kind of suggestion fits,
    and the live comparison of the model with the page."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in dev:
        groups[found_by(r)].append(r)
    fits = {name: {"ratings": m["n"], "fits": round(m["fits"], 4)}
            for name, m in ((name, mean_rating(rows)) for name, rows in groups.items()) if m["n"]}
    wins = interleaving(live)
    decided = wins["page"] + wins["model"]
    if decided:
        from scipy.stats import binomtest
        wins = wins | {"p": round(binomtest(wins["model"], decided).pvalue, 4)}
    return {"fits_by_list": fits, "interleaving": wins}


if __name__ == "__main__":
    main()
