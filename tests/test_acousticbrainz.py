"""AcousticBrainz client: parsing, batching, remembering answers, and standardizing."""

import math

import httpx
import numpy as np
import pytest

from more_like_this.acousticbrainz import (
    BATCH,
    CLASSIFIERS,
    FEATURES,
    AcousticBrainz,
    parse,
    standardize,
)
from more_like_this.metabrainz import LookupUnavailable


def high_level(happy=0.2):
    out = {c: {"all": {k: 0.5 for k in classes}} for c, classes in CLASSIFIERS.items()}
    out["mood_happy"] = {"all": {"happy": happy, "not_happy": 1 - happy}}
    return {"highlevel": out}


LOW = {"rhythm": {"bpm": 120.0}, "lowlevel": {"average_loudness": 0.8, "dynamic_complexity": 3.0}}


def test_parse_keeps_one_probability_per_yes_no_classifier_and_the_low_level_values():
    sound = parse(high_level(happy=0.9), LOW)
    assert sound["mood_happy.happy"] == 0.9 and "mood_happy.not_happy" not in sound.features
    assert sound["bpm"] == 120 and sound["loudness"] == 0.8
    assert set(sound.features) == set(FEATURES)
    v = sound.vector()
    assert v.shape == (len(FEATURES),) and v[FEATURES.index("bpm")] == math.log2(120)


def test_parse_without_high_level_or_with_a_classifier_missing_is_unknown():
    assert parse(None, LOW) is None
    broken = high_level()
    del broken["highlevel"]["mood_sad"]
    assert parse(broken, LOW) is None
    sound = parse(high_level(), None)  # no low-level data: those features are missing, not zero
    assert "bpm" not in sound.features and math.isnan(sound.vector()[FEATURES.index("bpm")])


def client(requests, known):
    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        ids = request.url.params["recording_ids"].split(";")
        if request.url.path.endswith("high-level"):
            return httpx.Response(200, json={m: {"0": high_level()} for m in ids if m in known})
        assert request.url.params["features"] == "rhythm.bpm;lowlevel.average_loudness;lowlevel.dynamic_complexity"
        return httpx.Response(200, json={m: {"0": LOW} for m in ids})
    return AcousticBrainz(client=httpx.Client(transport=httpx.MockTransport(answer)))


def test_sounds_asks_in_batches_and_remembers_songs_it_doesnt_have():
    requests = []
    ids = [f"id-{i}" for i in range(BATCH + 5)]
    ab = client(requests, known=set(ids[::2]))
    found = ab.sounds(ids)
    assert set(found) == set(ids[::2])
    assert len(requests) == 4  # two batches, high and low level each (asked at the same time)
    assert ab.sounds(ids[:3] + ["ID-0"]).keys() == {"id-0", "id-2"}  # nothing new to ask; ids are lower-cased
    assert len(requests) == 4


def test_a_busy_service_is_lookup_unavailable(monkeypatch):
    monkeypatch.setattr("more_like_this.acousticbrainz.time.sleep", lambda s: None)
    ab = AcousticBrainz(client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(503))))
    with pytest.raises(LookupUnavailable):
        ab.sounds(["x"])
    assert "x" not in ab.cache  # not remembered as missing: try again next time


def test_standardize_puts_missing_values_at_the_average():
    v = np.array([[1.0, math.nan], [3.0, 4.0]])
    z = standardize(v, mean=np.array([2.0, 2.0]), std=np.array([1.0, 0.0]))
    assert z.tolist() == [[-1.0, 0.0], [1.0, 2.0]]


def test_scale_vibes_similarity_and_saving(tmp_path):
    from more_like_this.acousticbrainz import Scale

    songs = [parse(high_level(happy=h), LOW) for h in (0.1, 0.5, 0.9)]
    happy = np.array([float(f == "mood_happy.happy") for f in FEATURES])
    scale = Scale.fit(songs).with_vibes({"valence": happy}, songs)
    vibes = scale.vibes(songs)
    assert vibes[0]["valence"] < 0 < vibes[2]["valence"] and abs(vibes[1]["valence"]) < 1e-6
    alike = scale.similarity(songs[2], songs)
    assert alike[2] == pytest.approx(1) and alike[0] < alike[1] < alike[2]
    scale.save(tmp_path / "scale.json", songs=3)
    assert Scale.load(tmp_path / "scale.json").vibes(songs) == vibes


def test_the_saved_scale_has_every_vibe():
    from more_like_this.acousticbrainz import VIBE_NAMES, Scale

    scale = Scale.load()
    assert list(scale.vibe_weights) == VIBE_NAMES and all(scale.vibe_std[v] > 0 for v in VIBE_NAMES)


def test_one_failed_batch_leaves_out_only_its_songs():
    def answer(request):
        ids = request.url.params["recording_ids"].split(";")
        if "bad" in ids:
            return httpx.Response(503)
        if request.url.path.endswith("high-level"):
            return httpx.Response(200, json={m: {"0": high_level()} for m in ids})
        return httpx.Response(200, json={m: {"0": LOW} for m in ids})
    ab = AcousticBrainz(client=httpx.Client(transport=httpx.MockTransport(answer)), batch=2, retries=1)
    assert set(ab.sounds(["a", "b", "bad", "c"])) == {"a", "b"}
    assert "bad" not in ab.cache and "c" not in ab.cache  # asked again next time
