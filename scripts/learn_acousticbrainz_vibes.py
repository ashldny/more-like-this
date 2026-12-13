"""Learn to turn AcousticBrainz measurements into vibes (energy, mood...), taught by AST, on songs measured both ways.

Run with:  uv run python scripts/learn_acousticbrainz_vibes.py
           (after scripts/test_sound_rerank.py and scripts/rerank_by_acousticbrainz.py, whose caches it reads)

Notebook 05 scores songs' vibes with linear probes on AST embeddings, trained on
Echo Nest's scores (notebook 05). Well-known songs have no audio here, but
scripts/test_sound_rerank.py kept the AST embeddings of many of their 30-second iTunes
previews, and scripts/rerank_by_acousticbrainz.py kept their AcousticBrainz measurements. So for
those songs both are known, and a small model can learn to turn AcousticBrainz's 52 features
into each AST vibe: ridge regression, a linear model that keeps its weights small so 52
overlapping features can't fit noise (the penalty's strength is picked by cross-validation).
This is the "teacher and student" idea: the AST probes teach, AcousticBrainz features learn.

Measured on artists the model never saw (5 folds, grouped by artist) with Spearman rank
correlation (1 = the same order as AST's vibes, 0 = unrelated), against hand-picked features
as a baseline. Then fitted on every song and saved, with the features' averages and spreads,
to src/more_like_this/acousticbrainz_scale.json, which the app reads.
"""

import pickle
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GroupKFold

from more_like_this.acousticbrainz import FEATURES, VIBE_NAMES, Scale
from more_like_this.data import index_path, vibes_path
from more_like_this.index import SongIndex
from more_like_this.metabrainz import Song, _key, _plain

CACHE = Path(__file__).resolve().parents[1] / "eval" / "cache"
ALPHAS = np.logspace(-1, 4, 20)  # ridge penalty strengths to choose from
# The baseline: features picked by hand, +1 for the vibe and -1 against it.
HAND = {
    "energy": {"danceability.danceable": 1, "mood_party.party": 1, "mood_aggressive.aggressive": 1,
               "mood_relaxed.relaxed": -1, "loudness": 1},
    "valence": {"mood_happy.happy": 1, "mood_sad.sad": -1},
    "acousticness": {"mood_acoustic.acoustic": 1, "mood_electronic.electronic": -1},
    "instrumentalness": {"voice_instrumental.instrumental": 1},
}


def songs_in(value):
    """Every Song inside a cached lookup answer."""
    if isinstance(value, Song):
        yield value
    elif isinstance(value, list | tuple):
        for v in value:
            yield from songs_in(v)


def main() -> None:
    lookups = pickle.loads((CACHE / "lookups.pickle").read_bytes())
    sounds = {m: s for m, s in pickle.loads((CACHE / "acousticbrainz.pickle").read_bytes()).items() if s}
    previews = pickle.loads((CACHE / "preview_embeddings.pickle").read_bytes())
    mbid_of = {}
    for value in lookups.values():
        for s in songs_in(value):
            if s.mbid and s.mbid.lower() in sounds:
                mbid_of.setdefault((_plain(s.artist), _key(s.title)), s.mbid.lower())
    both = [(key, mbid_of[key]) for key, e in previews.items() if e is not None and key in mbid_of]
    print(f"{len(sounds)} songs measured by AcousticBrainz; {len(both)} also have an iTunes preview embedding")

    # The teacher: upload search's vibe probes on the previews' AST embeddings.
    index = SongIndex.load(index_path("ast", "medium"))
    saved = np.load(vibes_path("ast", "medium"))
    assert [str(v) for v in saved["vibes"]] == VIBE_NAMES
    teacher = index.standardize(np.stack([previews[k] for k, _ in both])) @ saved["directions"].T

    scale = Scale.fit(list(sounds.values()))  # features' averages and spreads over every measured song
    x = scale.z([sounds[m] for _, m in both])
    artists = [k[0] for k, _ in both]
    weights = {}
    print("Agreement with upload search's vibes (Spearman), on unseen artists:")
    for i, vibe in enumerate(VIBE_NAMES):
        y = teacher[:, i]
        hand = x @ np.array([HAND[vibe].get(f, 0) for f in FEATURES], dtype=float)
        learned = np.zeros(len(y))
        for train, test in GroupKFold(5).split(x, groups=artists):
            learned[test] = RidgeCV(alphas=ALPHAS).fit(x[train], y[train]).predict(x[test])
        model = RidgeCV(alphas=ALPHAS).fit(x, y)
        weights[vibe] = model.coef_
        top = sorted(zip(FEATURES, model.coef_), key=lambda fw: -abs(fw[1]))[:4]
        print(f"  {vibe:17} hand-picked {spearmanr(y, hand).statistic:+.2f}   learned {spearmanr(y, learned).statistic:+.2f}"
              f"   (leans on {', '.join(f'{f} {w:+.2f}' for f, w in top)})")

    scale = scale.with_vibes(weights, list(sounds.values()))
    scale.save(songs=len(sounds), taught_by=len(both))
    print("saved src/more_like_this/acousticbrainz_scale.json")


if __name__ == "__main__":
    main()
