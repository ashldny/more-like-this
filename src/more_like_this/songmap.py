"""The song map: famous songs as points in 3D, each near the songs its listeners also play (/map).

It shows what name search works from. ListenBrainz says which songs people play in the same
listening sessions, and each song's matches here are picked by name search's own code: the same
correction for popularity, the same limit per artist (scripts/build_map.py). UMAP then finds
every song a place where songs with the same matches sit together: no one tells it about genres.

Closeness means "the same people play these", not "these sound alike". Distances across the map
are only a rough guide, as with any flattened map; the links are exact.

This file turns the layout into the two files the page loads, and needs nothing but numpy:
  - <map>.bin, packed one after another so the browser can use them as they are: the links (uint32
    pairs of row numbers), each song's matches (MATCHES uint32 row numbers, closest first, NONE
    where there are fewer), positions (int16 x, y, z), and each song's genre (uint8);
  - <map>.json: how many of each, the songs' MusicBrainz ids and names, and the genres.
Rows go from the most played song down, so the page's search offers the best-known first.
"""

import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

from .paths import DATA_DIR

MAP_FILE = DATA_DIR / "song_map"  # .bin and .json
MATCHES = 10
NONE = 0xFFFFFFFF
LINKS_PER_SONG = 3
REACH = 1.25  # how far out a stray song may sit, where 1 holds 99.5% of them

# MusicBrainz has about 2,000 genres: these are the groups the map names. A genre belongs to the
# first one whose words it contains, so "pop punk" is Punk and "country rock" is Folk and Country.
# WEIGHT: the bare words are given to songs of every kind, so they count for less, and "k-pop"
# comes with several pop genres, so it counts for more.
FAMILIES = [
    ("K-Pop", r"k-pop|korean"),
    ("Pop", r"dance-pop|electropop|teen pop|europop|art pop|pop rock"),
    ("Hip-Hop", r"hip hop|hip-hop|\brap\b|trap|drill|grime|boom bap|crunk|phonk"),
    ("Metal", r"metal|grindcore|deathcore|djent"),
    ("Indie and Alternative", r"indie|alternative (?:rock|pop|dance)|^alternative$|grunge|shoegaze|britpop|new wave|"
                              r"post-punk|post-rock|dream pop|slowcore|jangle|lo-fi|chamber pop|bedroom pop"),
    ("Punk", r"punk|hardcore|\bemo\b|screamo"),
    ("Folk and Country", r"folk|singer-songwriter|country|americana|bluegrass|honky tonk"),
    ("Jazz", r"jazz|\bbop\b|bebop|swing|big band|bossa nova"),
    ("R&B and Soul", r"r&b|rhythm and blues|soul|motown|funk|new jack swing|disco|gospel"),
    ("Reggae", r"reggae|dancehall|rocksteady|\bska\b"),
    ("Latin", r"latin|reggaeton|salsa|bachata|samba|mpb|sertanejo|cumbia|flamenco"),
    ("Classical", r"classical|opera|baroque|romantic|orchestral|soundtrack|film score|musical"),
    ("Electronic", r"electro|house|techno|trance|edm|dubstep|drum and bass|ambient|downtempo|trip hop|big beat|"
                   r"breakbeat|synthwave|\bidm\b|chillwave|dance|synth-pop|garage house|uk garage|future bass"),
    ("Blues", r"blues"),
    ("Rock", r"rock|psychedeli"),
    ("Pop", r"pop|ballad|\bsinger\b"),
]

# How many ListenBrainz users must have played a song for it to count as famous. Its users' histories
# go back years, so recent hits have far fewer than old ones ("Gangnam Style": 3,770; "Rolling in the
# Deep": 235,783) and need less.
FAMOUS = 20_000
RECENT, FAMOUS_RECENT = 2012, 3_000
WEIGHT = {"rock": 0.4, "pop": 0.4, "electronic": 0.6, "k-pop": 2}
_FAMILIES = [(name, re.compile(words)) for name, words in FAMILIES]


def family(votes: list[tuple[str, float]]) -> str:
    """The genre group with the most votes among a song's genres, or "Other"."""
    total: dict[str, float] = {}
    for genre, count in votes:
        name = next((name for name, words in _FAMILIES if words.search(genre.lower())), None)
        if name:
            total[name] = total.get(name, 0) + count * WEIGHT.get(genre.lower(), 1)
    return max(total, key=total.get) if total else "Other"


def genre_of(about: dict) -> str:
    """A song's genre group: from its own and its album's genres and its artist's together, since many
    songs have a vote or two at most. Each level counts for its share of votes, not their number."""
    votes = defaultdict(float)
    for level, weight in (("recording", 1.0), ("release_group", 1.0), ("artist", 1.5)):
        tags = about["genres"][level]
        total = sum(v for _, v in tags) or 1
        for genre, count in tags:
            votes[genre] += weight * count / total
    return family(list(votes.items()))


def famous(listeners: int, year: int | None) -> bool:
    return listeners >= (FAMOUS_RECENT if year and year >= RECENT else FAMOUS)


def links(matches: np.ndarray, per_song: int = LINKS_PER_SONG) -> np.ndarray:
    """Pairs of rows (a < b, no repeats) joining each song to its closest `per_song` matches.

    matches: for each song, the rows of its matches, best first; negative means "none"."""
    pairs = set()
    for a, row in enumerate(matches):
        others = [int(b) for b in row if b >= 0 and b != a][:per_song]
        pairs.update((min(a, b), max(a, b)) for b in others)
    return np.array(sorted(pairs), dtype=np.uint32).reshape(-1, 2)


def fit(positions: np.ndarray) -> np.ndarray:
    """Centre the layout and scale it so 99.5% of songs are within distance 1. The few strays
    UMAP leaves far away are pulled in to REACH, or they'd make everything else tiny."""
    Y = np.asarray(positions, dtype=np.float64)
    Y = Y - (np.percentile(Y, 1, axis=0) + np.percentile(Y, 99, axis=0)) / 2
    r = np.linalg.norm(Y, axis=1, keepdims=True)
    scale = np.percentile(r, 99.5) or 1.0
    return Y / scale * np.minimum(1, REACH * scale / np.maximum(r, 1e-9))


def heart(points: np.ndarray, sample: int = 600) -> np.ndarray:
    """The most crowded spot among some points: where a genre's name goes. (Their average could
    be an empty place between two groups.)"""
    P = points if len(points) <= sample else points[np.random.default_rng(0).choice(len(points), sample, replace=False)]
    d = np.sort(np.linalg.norm(P[:, None] - P[None], axis=2), axis=1)
    return P[np.argmin(d[:, min(len(P) - 1, max(1, len(P) // 10))])]


def save(path: Path | str, positions: np.ndarray, matches: np.ndarray, mbids, titles, artists, genres) -> None:
    """Write <path>.bin and <path>.json. matches: (songs, MATCHES) rows, negative for "none".
    Genres are numbered from the most common down."""
    P, pairs, matches = fit(positions), links(matches), np.asarray(matches, dtype=np.int64)
    genres = np.asarray(genres).astype(str)
    names, counts = np.unique(genres, return_counts=True)
    order = np.lexsort((names, -counts))
    names, counts = names[order], counts[order]
    number = {g: i for i, g in enumerate(names)}
    with open(f"{path}.bin", "wb") as f:
        # Widest numbers first, so each part starts where the browser can read it directly.
        f.write(pairs.astype("<u4").tobytes())
        f.write(np.where(matches < 0, NONE, matches).astype("<u4").tobytes())
        f.write(np.round(P / REACH * 32767).astype("<i2").tobytes())
        f.write(np.array([number[g] for g in genres], dtype=np.uint8).tobytes())
    about = {
        "songs": len(P), "links": len(pairs), "matches": matches.shape[1], "reach": REACH,
        "genres": [{"name": str(g), "songs": int(c), "at": [round(float(v), 3) for v in heart(P[genres == g])]}
                   for g, c in zip(names, counts)],
        "ids": list(mbids), "titles": list(titles), "artists": list(artists),
    }
    Path(f"{path}.json").write_text(json.dumps(about, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
