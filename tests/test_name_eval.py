"""Measuring search by name (name_eval.py)."""

from test_names import MBID, SESSION_SONGS, FakeLastFm, FakeLookup, names

from more_like_this.name_eval import (
    DiskCache,
    cache_lookups,
    evaluate_query,
    genre_overlap,
    summarize,
)


def test_genre_overlap_is_the_shared_part_of_two_mixes():
    assert genre_overlap({"Country": 1.0}, {"Country": 1.0}) == 1
    assert genre_overlap({"Country": 0.5, "Pop music": 0.5}, {"Pop music": 1.0}) == 0.5
    assert genre_overlap({"Country": 1.0}, {"Jazz": 1.0}) == 0


def test_disk_cache_answers_a_second_run_without_asking(tmp_path):
    calls = []

    def lookup(x):
        calls.append(x)
        return [x]

    cache = DiskCache(tmp_path / "c.pickle")
    first = cache.wrap("f", lookup)
    assert first(1) == [1] and first(1) == [1] and calls == [1]
    first(1).append("changed")  # callers may change what they get: the cache keeps its own copy
    cache.save()
    again = DiskCache(tmp_path / "c.pickle").wrap("f", lookup)
    assert again(1) == [1] and calls == [1]


def test_a_query_is_measured_per_source_and_as_shown(tmp_path):
    search = names(FakeLookup(similar={MBID: SESSION_SONGS}), FakeLastFm(enabled=True))
    cache_lookups(search, DiskCache(tmp_path / "c.pickle"))
    result = evaluate_query(search, "Mazzy Star", "Fade Into You", "dream pop", k=5)
    assert result.found and result.genres == ["grunge"]
    assert set(result.sources) == {"songs", "style", "lastfm", "listenbrainz"}
    assert [s.title for s in result.sources["songs"]] == ["Slowdive hit 0", "Lovesong"]
    assert all(s.title != "Fade Into You" for q in result.sources.values() for s in q)  # never the song itself
    assert result.shown and len(result.shown) <= 5
    table = summarize([result])
    assert set(table) == {"lastfm", "listenbrainz", "songs", "style", "shown"}
    skipped = evaluate_query(search, "Mazzy Star", "Fade Into You", "dream pop", k=5, skip=("songs", "lastfm"))
    assert set(skipped.sources) == {"style", "listenbrainz"}
    assert table["shown"]["songs answered"] == 1


def test_hand_labelled_genres_replace_musicbrainz_ones(tmp_path):
    search = names(FakeLookup(similar={MBID: SESSION_SONGS}), FakeLastFm(enabled=False))
    cache_lookups(search, DiskCache(tmp_path / "c.pickle"))
    result = evaluate_query(search, "Mazzy Star", "Fade Into You", "folk", k=5, genres=["folk"])
    assert result.genres == ["folk"]  # not MusicBrainz's "grunge"
    assert all(s.overlap == 0 for s in result.shown if s.overlap is not None)  # the fakes are all grunge
