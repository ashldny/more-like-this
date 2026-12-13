"""Train a model on people's ratings to order name-search suggestions, and check it beats the page.

Run with:  uv run python scripts/train_ranker.py
           uv run python scripts/train_ranker.py --implicit   (also learn from plays and clicks)
           uv run python scripts/train_ranker.py --save       (save the model for the app: MLT_RANKER)
           uv run python scripts/train_ranker.py --test   (the final check on locked test songs: rarely!)

Today the page orders suggestions with hand-set rules (names.py). Each rated suggestion was saved
with what the app knew about it (which lists found it and at what rank, its listeners, whether
it's by the song's own artist), so a model can learn from the ratings which of those facts make
a suggestion fit. Two models (more_like_this/ranking.py): logistic regression, whose weights say
what it learned, and gradient-boosted trees.

On dev songs, each model is judged by 5-fold cross-validation grouped by song: trained on the
other songs' ratings, it orders a song's suggestions it never saw rated. Each round's top 10 by
the model is compared with the page's top 10 on the same round: "model − page" with a 95%
interval from resampling songs. Only when that interval sits above 0 is the model really better.

--test trains on all dev songs and judges the test songs once. Use it for the final number only:
choosing models by test results turns the test set into another dev set.

Ratings made next to the suggestions on the main page ("Fits" / "Doesn't fit") are trained on too, at
0.8 of a rating's weight. They never judge a model: people saw the app's order when they made them.

--implicit adds labels from how the main page was used (feedback.py: played to the end, opened,
"More like this" = fits; stopped early or skipped over = doesn't), at half a rating's weight, for
training only: models are always judged on ratings. Compare the table with and without it.

--save trains the chosen model (--model) on every dev song and saves it to data/ranker.pkl, which
the app uses when started with MLT_RANKER=interleave (compare it with the page on real use) or
MLT_RANKER=on. The steps around it: docs/training-guide.md.
"""

import argparse
from pathlib import Path

from more_like_this.feedback import implicit_rows, search_ratings
from more_like_this.ranking import (
    RANKER_FILE,
    TRAIN_SONGS,
    Ranker,
    by_song,
    cluster_bootstrap,
    cross_validate,
    feature_names,
    first_ratings,
    matrix,
    model_order,
    models,
    page_order,
    random_measures,
    round_measures,
    rounds_of,
    song_key,
    split_of,
    weights_of,
)
from more_like_this.ratings import RatingStore, default_path, settings
from more_like_this.runlog import args_of, interval, log_run

FEATURE_WORDS = {
    "in_songs": "found by similar songs", "rr_songs": "high in similar songs",
    "in_style": "found by own style", "rr_style": "high in own style",
    "in_lastfm": "found by Last.fm", "rr_lastfm": "high in Last.fm",
    "in_listenbrainz": "found by similar artists", "rr_listenbrainz": "high in similar artists",
    "lists": "number of lists that found it", "log_listeners": "listeners (log)",
    "no_listeners": "listeners unknown", "score": "similar-songs score after lift", "no_score": "no score",
    "same_artist": "by the song's own artist", "query_has_style": "song has its own style",
    "sound": "sounds like the song (AcousticBrainz)", "no_sound": "sound unknown",
    "vibe_energy": "energetic", "vibe_valence": "happy-sounding", "vibe_acousticness": "acoustic",
    "vibe_instrumentalness": "instrumental", "no_vibes": "vibes unknown",
}


def fmt(b: dict, percent: bool = False, signed: bool = False) -> str:
    if b["mean"] is None:
        return "–"
    sign = "+" if signed else ""
    f = (lambda x: f"{x:{sign}.0%}") if percent else (lambda x: f"{x:{sign}.3f}")
    return f"{f(b['mean'])} [{f(b['low'])}, {f(b['high'])}]"


def compare(rounds: dict, judged: dict[str, dict[str, dict]]) -> tuple[list[str], dict]:
    """A table of each order's top 10 on the same rounds, and each model minus the page; and the
    same numbers for the run log."""
    page = {i: round_measures(page_order(rounds[i]), rounds[i]) for i in rounds}
    rand = {i: random_measures(rounds[i]) for i in rounds}
    ids = [i for i in rounds if page[i] and all(judged[name].get(i) for name in judged)]
    if not ids:
        return ["No round could be judged: each needs at least one song rated above \"doesn't fit\"."], {}
    sub = {i: rounds[i] for i in ids}

    def boot(values: dict, m: str) -> dict:
        return cluster_bootstrap(by_song({i: values[i][m] for i in ids}, sub))

    logged = {"rounds": len(ids), "ndcg@10": {}, "fits@10": {}}
    out = [f"{len(ids)} rounds for {len({song_key(rounds[i][0]['song']) for i in ids})} songs.", "",
           '| Order | NDCG@10 | Rated "fits" in top 10 |', "|---|---|---|"]
    for name, key, values in [("The page today", "page", page), *((n, n, v) for n, v in judged.items()),
                              ("Random", "random", rand)]:
        ndcg, fits = boot(values, "ndcg"), boot(values, "fits")
        logged["ndcg@10"][key], logged["fits@10"][key] = interval(ndcg), interval(fits)
        out.append(f"| {name} | {fmt(ndcg)} | {fmt(fits, percent=True)} |")
    out += ["", '| Model - page, same rounds | NDCG@10 | Rated "fits" |', "|---|---|---|"]
    for name, values in judged.items():
        diff = {i: {m: values[i][m] - page[i][m] for m in ("ndcg", "fits")} for i in ids}
        ndcg, fits = boot(diff, "ndcg"), boot(diff, "fits")
        logged["ndcg@10"][f"{name}-page"], logged["fits@10"][f"{name}-page"] = interval(ndcg), interval(fits)
        out.append(f"| {name} | {fmt(ndcg, signed=True)} | {fmt(fits, percent=True, signed=True)} |")
    return out, logged


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=None, help="ratings database")
    parser.add_argument("--test", action="store_true", help="train on all dev songs, judge the locked test songs")
    parser.add_argument("--min-songs", type=int, default=TRAIN_SONGS,
                        help="dev songs needed before training (default %(default)s)")
    parser.add_argument("--implicit", action="store_true",
                        help="also train on plays and clicks from the main page (judged on ratings only)")
    parser.add_argument("--save", nargs="?", const=RANKER_FILE, type=Path, metavar="PATH",
                        help="train on every dev song and save the model for the app (default: %(const)s)")
    parser.add_argument("--model", choices=list(models()), default="logistic", help="the model --save saves")
    parser.add_argument("--out", type=Path, help="also write the report to this markdown file")
    parser.add_argument("--note", help="a note for the run log (eval/runs.jsonl), e.g. what you changed")
    args = parser.parse_args()
    path = args.db or default_path()
    if not path.exists():
        raise SystemExit(f"No ratings yet: {path} doesn't exist. Rate some songs at /rate first.")
    store = RatingStore(path)
    rows = first_ratings(store.rated())  # second goes ("again" rounds) only measure self-agreement
    live = store.live()
    store.close()

    dev = [r for r in rows if split_of(r["song"]) == "dev"]
    # What was done on the main page with test songs stays out too: they're locked, whatever the label.
    searched = [r for r in search_ratings(live) if split_of(r["song"]) == "dev"]
    implicit = [r for r in implicit_rows(live) if split_of(r["song"]) == "dev"] if args.implicit else []
    test = [r for r in rows if split_of(r["song"]) == "test"]
    dev_songs = {song_key(r["song"]) for r in dev}
    if len(dev_songs) < args.min_songs:
        raise SystemExit(
            f"Not enough ratings to train on yet: {len(dev)} ratings for {len(dev_songs)} dev songs, "
            f"and {args.min_songs} songs are needed (about 30 rated rounds overall, since ~30% of songs "
            "are held out for testing). A model trained on fewer mostly learns noise. Keep rating at /rate.")

    kinds = models()
    out = ["# Ranker trained on ratings", ""]
    if searched:
        out += [f"Also training on {len(searched)} ratings made in search results (dev songs), at 0.8 of a "
                "rating's weight.", ""]
    if args.implicit:
        out += [f"Also training on {len(implicit)} implicit labels from {len({r['round'] for r in implicit})} "
                "searches on the main page (dev songs), at half a rating's weight.", ""]
    extra = searched + implicit
    train = dev + extra
    metrics: dict = {}
    if not args.test:
        out += ["## Dev songs, 5-fold cross-validation by song", ""]
        lines, metrics = compare(rounds_of(dev), {name: cross_validate(dev, make, extra=extra)
                                                  for name, make in kinds.items()})
        out += lines
    else:
        if not test:
            raise SystemExit("No ratings for test songs yet.")
        X, y = matrix(train)
        trained = {name: make().fit(X, y, weights_of(train)) for name, make in kinds.items()}
        rounds = rounds_of(test)
        out += ["## Locked test songs (trained on every dev song)", ""]
        lines, metrics = compare(rounds, {name: {i: round_measures(model_order(m, rated), rated)
                                                 for i, rated in rounds.items()} for name, m in trained.items()})
        out += lines

    # What the simple model learned, from all dev ratings: each weight is how much one standard
    # deviation of that feature moves the odds of "fits" (on the log scale). Features that move
    # together share their weight unpredictably, so read the big ones, not small differences.
    X, y = matrix(train)
    if len(set((y == 2).tolist())) > 1:
        weights = kinds["logistic"]().fit(X, y, weights_of(train)).weights()
        out += ["", "## What logistic regression learned (all dev ratings)", "",
                "| Feature | Weight |", "|---|---|"]
        for name in sorted(feature_names(), key=lambda n: -abs(weights[n])):
            out.append(f"| {FEATURE_WORDS.get(name, name)} | {weights[name]:+.2f} |")
        metrics["logistic_weights"] = {name: round(float(weights[name]), 3) for name in feature_names()}

    if args.save:
        if len(set((y == 2).tolist())) < 2:
            raise SystemExit("Can't save a model yet: every rating is the same, so there's nothing to learn.")
        model = kinds[args.model]().fit(X, y, weights_of(train))
        Ranker(model, args.model, {"ratings": len(dev), "songs": len(dev_songs), "searched": len(searched),
                                   "implicit": len(implicit)}).save(args.save)
        out += ["", f"Saved the {args.model} model, trained on {len(dev)} ratings of {len(dev_songs)} songs"
                + (f", {len(searched)} ratings made in search results" if searched else "")
                + (f" and {len(implicit)} implicit labels" if implicit else "") + f", to {args.save}.",
                "Start the app with MLT_RANKER=interleave to compare it with the page as you use it "
                "(scripts/error_analysis.py counts the wins), or MLT_RANKER=on to use it outright."]

    text = "\n".join(out)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"\nWrote {args.out}")
    log_run("train_ranker", args=args_of(args), settings=settings(), notes=args.note, metrics=metrics,
            data={"judged_on": "test" if args.test else "dev", "dev_ratings": len(dev), "dev_songs": len(dev_songs),
                  "test_ratings": len(test), "search_ratings": len(searched), "implicit_labels": len(implicit),
                  "saved": f"{args.model} to {args.save}" if args.save else None})


if __name__ == "__main__":
    main()
