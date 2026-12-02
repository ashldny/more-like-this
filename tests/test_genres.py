import pytest

from more_like_this.genres import AUDIOSET_GENRES, tag_weights, to_audioset


@pytest.mark.parametrize("genre, tags", [
    ("dream pop", ["Independent music", "Pop music"]),
    ("grunge", ["Grunge", "Rock music"]),
    ("post-rock", ["Rock music"]),
    ("Shoegaze", ["Rock music"]),
    ("pop rap", ["Hip hop music", "Pop music"]),
    ("trap", ["Hip hop music"]),
    ("electropop", ["Electronic music", "Pop music"]),
    ("bebop", ["Jazz"]),
    ("k-pop", ["Pop music", "Music of Asia"]),
    ("psytrance", ["Trance music"]),
])
def test_genres_map_to_audioset_tags(genre, tags):
    assert to_audioset(genre) == tags


def test_keywords_match_whole_words_only():
    assert to_audioset("skate punk") == ["Punk rock"]  # "ska" isn't in "skate"
    assert to_audioset("drapery") == []  # nor "rap" in "drapery"


def test_unknown_genres_map_to_nothing():
    assert to_audioset("cowboy poetry") == []


def test_weights_add_up_to_one_and_are_shared_between_tags():
    w = tag_weights([("grunge", 3), ("cowboy poetry", 5), ("jazz", 1)])
    assert sum(w.values()) == pytest.approx(1)
    # grunge's 3 is split between two tags; jazz keeps its 1; the unknown genre counts for nothing
    assert w["Grunge"] == pytest.approx(1.5 / 4) and w["Jazz"] == pytest.approx(1 / 4)


def test_no_known_genres_gives_no_weights():
    assert tag_weights([]) == {} and tag_weights([("cowboy poetry", 2)]) == {}


def test_every_tag_is_one_ast_can_hear():
    transformers = pytest.importorskip("transformers")
    from more_like_this.embed import AST_MODEL
    try:
        labels = set(transformers.AutoConfig.from_pretrained(AST_MODEL).id2label.values())
    except OSError:
        pytest.skip("AST's config isn't downloaded")
    assert set(AUDIOSET_GENRES) <= labels
