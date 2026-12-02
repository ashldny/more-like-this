"""Explaining matches with AudioSet sound tags.

AST gives every song a probability for each of 527 tags ("Acoustic guitar",
"Rapping", "Sad music"...). A tag explains a match when *both* songs have it
clearly more than a typical song does. That rules out tags nearly every song
has, like "Music", without needing a hand-made list.
"""

import numpy as np

# A tag counts when a song has it at least this much more than a typical song. The same bar is
# used for "what it heard" and "why it matches", so a reason is always something the query has.
MIN_STANDOUT = 0.04

# Words in tag names that keep their capital letter when the tag is shown in a sentence.
PROPER = {"Christmas", "Christian", "Africa", "Asia", "Latin", "America", "Bollywood", "Carnatic", "Middle", "Eastern",
          "Swing", "Mantra"}
# Tags that say nothing useful about a song, even when they stand out.
UNINFORMATIVE = {"Music", "Musical instrument", "Silence", "Inside, small room", "Inside, large room or hall"}

# AudioSet tags form a family tree ("Acoustic guitar" is a kind of "Guitar", which is a
# "Plucked string instrument"). Showing a tag together with its parent says the same thing
# twice, so only the most specific one is kept. Common music families: child -> parent.
_FAMILIES = {
    "Guitar": ["Acoustic guitar", "Electric guitar", "Bass guitar", "Steel guitar, slide guitar",
               "Tapping (guitar technique)", "Strum"],
    "Plucked string instrument": ["Guitar", "Banjo", "Sitar", "Mandolin", "Zither", "Ukulele", "Harp"],
    "Bowed string instrument": ["Violin, fiddle", "Cello", "Double bass", "String section"],
    "Keyboard (musical)": ["Piano", "Electric piano", "Organ", "Electronic organ", "Hammond organ", "Synthesizer",
                           "Harpsichord"],
    "Percussion": ["Drum", "Cymbal", "Tambourine", "Mallet percussion", "Gong", "Rattle (instrument)"],
    "Drum": ["Drum kit", "Snare drum", "Bass drum", "Timpani", "Tabla", "Drum roll", "Rimshot"],
    "Drum kit": ["Drum machine"],
    "Mallet percussion": ["Marimba, xylophone", "Glockenspiel", "Vibraphone", "Steelpan"],
    "Brass instrument": ["Trumpet", "Trombone", "French horn"],
    "Wind instrument, woodwind instrument": ["Flute", "Saxophone", "Clarinet", "Harmonica", "Bagpipes"],
    "Singing": ["Choir", "Male singing", "Female singing", "Child singing", "Synthetic singing", "Yodeling",
                "Chant", "A capella"],
    "Rock music": ["Heavy metal", "Punk rock", "Grunge", "Progressive rock", "Rock and roll", "Psychedelic rock"],
    "Electronic music": ["House music", "Techno", "Dubstep", "Drum and bass", "Electronica",
                         "Electronic dance music", "Ambient music", "Trance music"],
    "Pop music": ["Independent music", "Dance music"],
}
PARENT = {child: parent for parent, children in _FAMILIES.items() for child in children}


def ancestors(tag: str) -> set[str]:
    out = set()
    while tag in PARENT:
        tag = PARENT[tag]
        out.add(tag)
    return out


def _pick(order, score, names, k, minimum) -> list[str]:
    """The best k tags by score, skipping uninformative ones and keeping only the most specific of a family."""
    picked: list[str] = []
    for i in order:
        if score[i] < minimum:
            break
        tag = names[i]
        if tag in UNINFORMATIVE or any(tag in ancestors(p) for p in picked):
            continue  # a more specific tag is already there
        general = [p for p in picked if p in ancestors(tag)]
        if general:
            picked[picked.index(general[0])] = tag  # replace "guitar" by "acoustic guitar"
            picked = [p for p in picked if p not in general[1:]]
        elif len(picked) < k:
            picked.append(tag)
    return [display_name(t) for t in picked]


def display_name(tag: str) -> str:
    """AudioSet name -> words for a sentence: "Violin, fiddle" -> "violin", "Keyboard (musical)" -> "keyboard"."""
    name = tag.split(",")[0].split(" (")[0].strip()
    first, _, rest = name.partition(" ")
    if first not in PROPER:
        first = first.lower()
    return f"{first} {rest}".strip()


def standout(probs: np.ndarray, typical: np.ndarray) -> np.ndarray:
    """How much more a song has each tag than a typical catalog song (negative: less)."""
    return probs - typical


def heard(query: np.ndarray, typical: np.ndarray, names: list[str], k: int = 4,
          min_standout: float = MIN_STANDOUT) -> list[str]:
    """The tags that stand out most in one song: "what the app heard"."""
    score = standout(query, typical)
    return _pick(np.argsort(-score), score, names, k, min_standout)


def shared(query: np.ndarray, result: np.ndarray, typical: np.ndarray, names: list[str],
           k: int = 3, min_standout: float = MIN_STANDOUT) -> list[str]:
    """Tags that stand out in both songs, strongest first: why the result matches the query."""
    both = np.minimum(standout(query, typical), standout(result, typical))
    return _pick(np.argsort(-both), both, names, k, min_standout)
