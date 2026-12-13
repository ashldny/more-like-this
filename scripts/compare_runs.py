"""List the logged experiment runs (eval/runs.jsonl), or put two side by side.

Run with:  uv run python scripts/compare_runs.py                        (the latest runs)
           uv run python scripts/compare_runs.py --script train_ranker  (only that script's runs)
           uv run python scripts/compare_runs.py -1                     (the latest run against the one before it
                                                                         from the same script)
           uv run python scripts/compare_runs.py -3 -1 --script train_ranker
           uv run python scripts/compare_runs.py 20261213-151502 20261214-090000 --only ndcg

A run is named by its id (or any part of it that only one run has: its date and time is enough),
or by its place counted from the end: -1 is the latest, -2 the one before. With --script, places
count that script's runs only.

Side by side shows what changed between the two runs (code, options, settings, data) and then
every number both logged, with the change. A measured value is "mean [low, high]", its 95% range:
when two runs' ranges overlap a lot, the difference may not be real yet. Every script that logs
runs is listed in more_like_this/runlog.py; each adds --note "what you changed" to its run.
"""

import argparse

from more_like_this.runlog import flatten, read_runs

LIST_RECENT = 15


def value_text(v) -> str:
    if isinstance(v, dict) and "mean" in v:
        return f"{v['mean']:.3f} [{v['low']:.3f}, {v['high']:.3f}]"
    if isinstance(v, float):
        return f"{v:.3f}"
    if v is None:
        return "–"
    return str(v)


def number(v) -> float | None:
    if isinstance(v, dict) and "mean" in v:
        return v["mean"]
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


def headline(run: dict) -> str:
    """A few words on what a run ran on, for the list."""
    data = run.get("data") or {}
    bits = [f"{k.replace('_', ' ')} {v}" for k, v in data.items() if isinstance(v, int) and not isinstance(v, bool)][:3]
    if run.get("notes"):
        bits.append(f"“{run['notes']}”")
    return "; ".join(bits)


def find(runs: list[dict], name: str) -> dict:
    if name.lstrip("-").isdigit() and name.startswith("-"):
        place = int(name)
        if not runs or -place > len(runs):
            raise SystemExit(f"There's no run {name}: {len(runs)} logged.")
        return runs[place]
    matches = [r for r in runs if name in r["id"]]
    if len(matches) != 1:
        raise SystemExit(f"{'No' if not matches else len(matches)} logged runs match “{name}”: give more of its id.")
    return matches[0]


def changes(a: dict, b: dict) -> list[str]:
    """What differs between two runs, apart from their results."""
    out = []
    if a["script"] != b["script"]:
        out.append(f"- different scripts: {a['script']} and {b['script']}")
    ca, cb = a.get("code") or {}, b.get("code") or {}
    if ca.get("fingerprint") != cb.get("fingerprint"):
        out.append(f"- the code changed (commit {ca.get('commit')} → {cb.get('commit')}, "
                   f"fingerprint {ca.get('fingerprint')} → {cb.get('fingerprint')})")
    for part in ("args", "settings", "data"):
        fa, fb = flatten(a.get(part) or {}), flatten(b.get(part) or {})
        for key in sorted(fa.keys() | fb.keys()):
            if fa.get(key) != fb.get(key):
                out.append(f"- {part} {key}: {value_text(fa.get(key))} → {value_text(fb.get(key))}")
    return out or ["- nothing but the time: the same code, options, settings and data"]


def side_by_side(a: dict, b: dict, only: str | None) -> list[str]:
    out = [f"# {a['id']} → {b['id']}", ""]
    for run, mark in ((a, "A"), (b, "B")):
        if run.get("notes"):
            out.append(f"{mark}: “{run['notes']}”")
    out += ["", "## What changed", ""] + changes(a, b)
    ma, mb = flatten(a.get("metrics") or {}), flatten(b.get("metrics") or {})
    names = [k for k in dict.fromkeys([*ma, *mb]) if not only or only.lower() in k.lower()]
    out += ["", "## Results", "", "| | A | B | B − A |", "|---|---|---|---|"]
    for key in names:
        x, y = number(ma.get(key)), number(mb.get(key))
        change = f"{y - x:+.3f}" if x is not None and y is not None else ""
        out.append(f"| {key} | {value_text(ma.get(key))} | {value_text(mb.get(key))} | {change} |")
    if not names:
        out.append(f"| (no results{' matching ' + only if only else ''}) | | | |")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="*", help="one or two runs: an id (or part of one), or -1, -2... from the end")
    parser.add_argument("--script", help="only this script's runs, e.g. train_ranker")
    parser.add_argument("--only", help="only results whose name contains this, e.g. ndcg")
    args = parser.parse_args()

    runs = read_runs(script=args.script)
    if not runs:
        raise SystemExit("No runs logged yet" + (f" by {args.script}" if args.script else "") +
                         ". Experiment scripts add one each time they run.")
    if not args.runs:
        shown = runs[-LIST_RECENT:]
        print(f"{len(runs)} runs logged" + (f" by {args.script}" if args.script else "") +
              (f"; the latest {len(shown)}:" if len(shown) < len(runs) else ":"))
        for place, run in zip(range(-len(shown), 0), shown):
            print(f"{place:>4}  {run['id']}  {headline(run)}")
        return
    if len(args.runs) > 2:
        raise SystemExit("Give one or two runs.")
    b = find(runs, args.runs[-1])
    if len(args.runs) == 2:
        a = find(runs, args.runs[0])
    else:
        earlier = [r for r in read_runs(script=b["script"]) if r["time"] < b["time"]]
        if not earlier:
            raise SystemExit(f"{b['id']} is the first {b['script']} run: nothing to compare it with.")
        a = earlier[-1]
    print("\n".join(side_by_side(a, b, args.only)))


if __name__ == "__main__":
    main()
