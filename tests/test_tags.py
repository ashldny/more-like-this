import numpy as np
import pytest

from more_like_this.tags import ancestors, display_name, heard, shared

NAMES = ["Music", "Guitar", "Acoustic guitar", "Plucked string instrument", "Drum", "Singing", "Sad music",
         "Christmas music", "Violin, fiddle"]
TYPICAL = np.array([0.9, 0.05, 0.02, 0.03, 0.05, 0.05, 0.01, 0.01, 0.02])


def probs(**tags):
    p = TYPICAL.copy()
    for name, value in tags.items():
        p[NAMES.index(name.replace("_", " "))] = value
    return p


@pytest.mark.parametrize("tag, shown", [
    ("Violin, fiddle", "violin"), ("Keyboard (musical)", "keyboard"), ("Hip hop music", "hip hop music"),
    ("Christmas music", "Christmas music"), ("Music of Africa", "music of Africa"), ("Rock and roll", "rock and roll"),
])
def test_display_name(tag, shown):
    assert display_name(tag) == shown


def test_ancestors_follow_the_family_tree():
    assert ancestors("Acoustic guitar") == {"Guitar", "Plucked string instrument"}
    assert ancestors("Sad music") == set()


def test_heard_skips_music_and_tags_every_song_has():
    q = probs(Music=0.99, Singing=0.4, Drum=0.06)  # Drum is barely above typical
    assert heard(q, TYPICAL, NAMES) == ["singing"]


def test_heard_keeps_only_the_most_specific_tag_of_a_family():
    q = probs(Guitar=0.6, Acoustic_guitar=0.4, Plucked_string_instrument=0.5, Sad_music=0.2)
    assert heard(q, TYPICAL, NAMES) == ["acoustic guitar", "sad music"]


def test_shared_needs_both_songs_to_have_the_tag():
    q = probs(Singing=0.5, Drum=0.5, Sad_music=0.3)
    r = probs(Singing=0.4, Drum=0.06, Sad_music=0.2)
    assert shared(q, r, TYPICAL, NAMES) == ["singing", "sad music"]  # drum: only the query has it


def test_shared_is_strongest_first_and_limited_to_k():
    q = probs(Singing=0.9, Drum=0.5, Sad_music=0.3, Christmas_music=0.4)
    r = probs(Singing=0.8, Drum=0.6, Sad_music=0.5, Christmas_music=0.2)
    assert shared(q, r, TYPICAL, NAMES, k=2) == ["singing", "drum"]


def test_nothing_in_common_gives_no_reasons():
    assert shared(probs(Singing=0.9), probs(Drum=0.9), TYPICAL, NAMES) == []
