"""A log of experiment runs: every evaluation, sweep and training run adds one line to eval/runs.jsonl.

Each script prints its report as before; this keeps what the report said, so two runs can be put
side by side later (scripts/compare_runs.py) instead of remembering numbers. A run is one JSON
object on one line:

    id        when it ran and which script: "20261213-151502-train_ranker"
    time      the same moment, ISO 8601 with the time zone
    script    the script's name, without ".py"
    code      the git commit, whether src/ or scripts/ had uncommitted changes, and a short
              fingerprint of the code itself (so two runs on the same uncommitted code match)
    args      the command-line options it ran with
    settings  the names.py settings that shape suggestions (ratings.settings())
    data      what it ran on: how many ratings, songs, rounds...
    metrics   what it found. A measured value with a 95% interval is {"mean", "low", "high"};
              anything else is a plain number. Nested dicts group them: {"ndcg@10": {"page": ...}}.
    notes     a free-text note, from --note

Only numbers and settings go in, never ratings or anyone's id. The file stays on this computer
(eval/ isn't sent anywhere); set MLT_RUN_LOG to write elsewhere, or to "off" to keep no log.
"""

import hashlib
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path

from .paths import PROJECT_ROOT

RUNS_FILE = PROJECT_ROOT / "eval" / "runs.jsonl"


def runs_path() -> Path | None:
    """Where runs are logged: MLT_RUN_LOG if set ("off": nowhere), else eval/runs.jsonl."""
    where = os.environ.get("MLT_RUN_LOG", "").strip()
    if where.lower() == "off":
        return None
    return Path(where) if where else RUNS_FILE


def _git(*args: str) -> str | None:
    try:
        done = subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def code_version() -> dict:
    """The git commit, whether the code had uncommitted changes, and a fingerprint of the code."""
    digest = hashlib.sha1()
    for folder in ("src/more_like_this", "scripts"):
        for f in sorted((PROJECT_ROOT / folder).rglob("*.py")):
            digest.update(f.relative_to(PROJECT_ROOT).as_posix().encode())
            digest.update(f.read_bytes())
    changed = _git("status", "--porcelain", "--", "src", "scripts")
    return {"commit": _git("rev-parse", "--short", "HEAD"),
            "uncommitted": bool(changed) if changed is not None else None,
            "fingerprint": digest.hexdigest()[:10]}


def interval(b: dict) -> dict | None:
    """A measured value from ranking.cluster_bootstrap, as the log keeps it."""
    if not b or b.get("mean") is None:
        return None
    return {"mean": round(b["mean"], 4), "low": round(b["low"], 4), "high": round(b["high"], 4)}


def log_run(script: str, *, args: dict | None = None, settings: dict | None = None, data: dict | None = None,
            metrics: dict | None = None, notes: str | None = None, path: Path | None = None) -> dict | None:
    """Add one run to the log and return it (None when logging is off). Never fails the script:
    a log that can't be written is reported and skipped."""
    path = path or runs_path()
    if path is None:
        return None
    now = datetime.now().astimezone()
    run = {"id": f"{now:%Y%m%d-%H%M%S}-{script}", "time": now.isoformat(timespec="seconds"), "script": script,
           "code": code_version(), "args": args or {}, "settings": settings or {}, "data": data or {},
           "metrics": metrics or {}, "notes": notes}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(run, ensure_ascii=False, default=str) + "\n")
    except OSError as e:
        print(f"\n(Couldn't add this run to the run log {path}: {e})")
        return None
    print(f"\nLogged as run {run['id']} in {path}. Compare runs with: uv run python scripts/compare_runs.py")
    return run


def read_runs(path: Path | None = None, script: str | None = None) -> list[dict]:
    """Every logged run, oldest first; only one script's when given. Lines that can't be read
    (a run cut off half-written) are skipped."""
    path = path or runs_path() or RUNS_FILE
    if not path.exists():
        return []
    runs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            run = json.loads(line)
        except ValueError:
            continue
        if isinstance(run, dict) and (script is None or run.get("script") == script):
            runs.append(run)
    return runs


def flatten(values: dict, prefix: str = "") -> dict[str, object]:
    """{"ndcg@10": {"page": {"mean": ...}}} -> {"ndcg@10.page": {"mean": ...}}: one name per value."""
    out: dict[str, object] = {}
    for key, value in (values or {}).items():
        name = f"{prefix}{key}"
        if isinstance(value, dict) and value and "mean" not in value:
            out |= flatten(value, f"{name}.")
        else:
            out[name] = value
    return out


def rounded(value, digits: int = 4):
    """Every float in a nest of dicts and lists rounded, so the log stays readable."""
    if isinstance(value, float):
        return round(value, digits)
    if isinstance(value, dict):
        return {k: rounded(v, digits) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v, digits) for v in value]
    return value


def args_of(namespace) -> dict:
    """An argparse namespace as plain values for the log (paths as text, the --note left out)."""
    return {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(namespace).items() if k != "note"}
