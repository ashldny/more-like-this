"""The run log: each experiment run adds one line to a JSONL file, read back to compare runs."""

import json

from more_like_this.runlog import (
    args_of,
    code_version,
    flatten,
    interval,
    log_run,
    read_runs,
    rounded,
    runs_path,
)


def test_runs_are_appended_and_read_back(tmp_path, monkeypatch):
    path = tmp_path / "runs.jsonl"
    monkeypatch.setenv("MLT_RUN_LOG", str(path))
    first = log_run("train_ranker", args={"implicit": False}, settings={"RRF_K": 60}, data={"dev_songs": 27},
                    metrics={"ndcg@10": {"page": interval({"mean": 0.65612, "low": 0.5861, "high": 0.722})}},
                    notes="first try")
    log_run("ratings_baseline", metrics={"dev": {"fits": {"page": None}}})
    path.write_text(path.read_text(encoding="utf-8") + "{cut off half-writ\n", encoding="utf-8")
    runs = read_runs()
    assert [r["script"] for r in runs] == ["train_ranker", "ratings_baseline"]  # the broken line is skipped
    assert runs[0] == json.loads(json.dumps(first))
    assert runs[0]["id"].endswith("-train_ranker") and runs[0]["notes"] == "first try"
    assert runs[0]["metrics"]["ndcg@10"]["page"] == {"mean": 0.6561, "low": 0.5861, "high": 0.722}
    assert set(runs[0]["code"]) == {"commit", "uncommitted", "fingerprint"}
    assert [r["script"] for r in read_runs(script="ratings_baseline")] == ["ratings_baseline"]


def test_logging_can_be_switched_off(tmp_path, monkeypatch):
    monkeypatch.setenv("MLT_RUN_LOG", "off")
    assert runs_path() is None and log_run("train_ranker") is None


def test_the_code_fingerprint_is_stable():
    assert code_version()["fingerprint"] == code_version()["fingerprint"]


def test_flatten_names_every_value_and_keeps_intervals_whole():
    nested = {"ndcg@10": {"page": {"mean": 0.6, "low": 0.5, "high": 0.7}, "boosted-page": None},
              "rounds": 27, "weights": {"sound": 0.19}}
    assert flatten(nested) == {"ndcg@10.page": {"mean": 0.6, "low": 0.5, "high": 0.7}, "ndcg@10.boosted-page": None,
                               "rounds": 27, "weights.sound": 0.19}


def test_rounding_and_arguments():
    assert rounded({"a": [0.123456, 2], "b": {"c": 1 / 3}}) == {"a": [0.1235, 2], "b": {"c": 0.3333}}

    class Namespace:
        def __init__(self, **kw):
            self.__dict__.update(kw)

    from pathlib import Path
    assert args_of(Namespace(db=Path("x.sqlite3"), test=False, note="hi")) == {"db": "x.sqlite3", "test": False}
    assert interval({"mean": None}) is None
