"""Counting which songs are played together, from ListenBrainz's public listens (CC0).

ListenBrainz publishes every day's submitted listens: who played what, and when. This turns
them into one fact per pair of songs: how many people played both within a few songs of each
other. scripts/count_played_together.py reads the files; the functions here do the counting.

The app's other similar-song list comes from the same listens, counted by ListenBrainz per
MusicBrainz *recording*. Counting them here differs in three ways:
  - every version of a song is one song (song_key): the single, the album track and the
    remaster add up instead of splitting a song's listeners between them;
  - a person counts once per pair and day, however often they repeat it, so one keen fan
    can't make two songs look alike;
  - only songs within WINDOW places of each other count, not a whole evening's listening.

Only counts are ever written to disk: no user names, no ids, no listening histories.
"""

import hashlib
import re
from dataclasses import dataclass

import numpy as np

from .metabrainz import _key, _plain

SESSION_GAP = 15 * 60  # seconds without a new song that end a listening session
SKIPPED = 30  # a song followed by another within this many seconds was skipped, not listened to
WINDOW = 10  # songs at most this many places apart count as played together
POWER = 0.75  # popularity correction, as names.SONG_LIFT: 0 = none, 1 = full (scripts/evaluate_listens.py)
MIN_TOGETHER = 5  # pairs fewer people played together than this are easily a fluke
OTHER = -1  # a song outside the vocabulary: it keeps its place in the session but isn't counted

_JOINS = re.compile(r"\s*(?:,|&|\+|;|/|\bfeat\b\.?|\bft\b\.?|\bfeaturing\b|\bwith\b|\band\b|\bx\b)\s*", re.IGNORECASE)
_FEATURING = re.compile(r"\s+(?:feat\b\.?|ft\b\.?|featuring\b).*$", re.IGNORECASE)


def song_key(artist: str, title: str) -> str:
    """One key for every version of a song, however the player wrote it: "Get Lucky (Radio Edit) [feat.
    Pharrell Williams]" by "Daft Punk" and "Get Lucky" by "Daft Punk feat. Pharrell Williams & Nile
    Rodgers" -> "daft punk|get lucky". "" when there's no usable name."""
    lead = _plain(_JOINS.split(artist)[0]) or _plain(artist)
    lead = lead.removeprefix("the ") or lead
    short = _FEATURING.sub("", title.split(" - ")[0])
    name = _key(short) or _plain(short) or _plain(title)  # "(Nice Dream)" is all brackets
    return f"{lead}|{name}" if lead and name else ""


def key_hash(key: str) -> int:
    """A key as a number that's the same on every run (Python's own hash() isn't)."""
    return int.from_bytes(hashlib.blake2b(key.encode(), digest_size=8).digest(), "little", signed=True)


@dataclass
class Plays:
    """Listens in the order each person played them, one person after another."""
    user: np.ndarray
    song: np.ndarray  # vocabulary index, or OTHER
    session: np.ndarray  # numbered over everyone


def clean(user: np.ndarray, time: np.ndarray, song: np.ndarray) -> Plays:
    """Raw listens -> Plays: sorted, without skipped songs, split into sessions.

    Songs sent twice, or a whole import stamped with one time, look like skips (no time
    passed before the next one), so they go too."""
    order = np.argsort((user.astype(np.int64) << 32) | time.astype(np.int64), kind="stable")
    user, time, song = user[order], time[order], song[order]
    if len(user) == 0:
        return Plays(user, song, np.zeros(0, np.int32))
    same_user = user[1:] == user[:-1]
    gap = time[1:].astype(np.int64) - time[:-1]
    keep = np.ones(len(user), bool)
    keep[:-1] = ~(same_user & (gap < SKIPPED))
    user, time, song = user[keep], time[keep], song[keep]
    new = np.ones(len(user), bool)
    new[1:] = (user[1:] != user[:-1]) | (time[1:].astype(np.int64) - time[:-1] > SESSION_GAP)
    return Plays(user, song, np.cumsum(new, dtype=np.int32) - 1)


def song_users(plays: Plays, n_songs: int) -> np.ndarray:
    """How many people played each song."""
    known = plays.song >= 0
    pairs = np.unique(plays.user[known].astype(np.int64) * n_songs + plays.song[known])
    return np.bincount(pairs % n_songs, minlength=n_songs)


def pair_users(plays: Plays, n_songs: int, window: int = WINDOW,
               chunk: int = 1_000_000):
    """Yield (codes, counts), a chunk of people at a time: code = a * n_songs + b with a < b, and
    how many of those people played a and b within `window` places in one session. The same pair
    can come back in another chunk: add them up."""
    start, n = 0, len(plays.song)
    while start < n:
        end = min(start + chunk, n)
        if end < n:  # finish the last person, so nobody is counted in two chunks
            end = int(np.searchsorted(plays.user, plays.user[end - 1], side="right"))
        user, song, session = plays.user[start:end], plays.song[start:end], plays.session[start:end]
        person = np.cumsum(np.r_[0, user[1:] != user[:-1]]).astype(np.int64)  # 0, 1, 2... keeps the codes small
        found = []
        for step in range(1, window + 1):
            a, b = song[:-step], song[step:]
            ok = (session[:-step] == session[step:]) & (a >= 0) & (b >= 0) & (a != b)
            low, high = np.minimum(a, b)[ok].astype(np.int64), np.maximum(a, b)[ok]
            found.append(person[:-step][ok] * n_songs**2 + low * n_songs + high)
        if found:
            once = np.unique(np.concatenate(found)) % n_songs**2  # once per person
            yield np.unique(once, return_counts=True)
        start = end


def add_up(codes: list[np.ndarray], counts: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Several (codes, counts) -> one, each pair once."""
    if not codes:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    unique, where = np.unique(np.concatenate(codes), return_inverse=True)
    return unique, np.bincount(where, weights=np.concatenate(counts), minlength=len(unique)).astype(np.int64)


class PlayedTogether:
    """The counts made by scripts/count_played_together.py, ready to ask about a song."""

    def __init__(self, names: np.ndarray, users: np.ndarray, codes: np.ndarray, counts: np.ndarray):
        self.names, self.users, self.codes, self.counts = names, users, codes, counts
        self.n = len(users)
        self.index: dict[str, int] = {}
        for i, name in enumerate(names):
            self.index.setdefault(song_key(*str(name).split("\t", 1)), i)

    @classmethod
    def load(cls, path) -> "PlayedTogether":
        with np.load(path) as f:
            return cls(f["names"], f["users"], f["codes"], f["counts"])

    def find(self, artist: str, title: str) -> int | None:
        return self.index.get(song_key(artist, title))

    def partners(self, song: int) -> tuple[np.ndarray, np.ndarray]:
        """(songs, people who played each together with this one), in no special order."""
        i, j = np.searchsorted(self.codes, (song * self.n, (song + 1) * self.n))
        before = np.flatnonzero(self.codes[:i] % self.n == song)  # pairs where the other song comes first
        return (np.r_[self.codes[i:j] % self.n, self.codes[before] // self.n].astype(np.int64),
                np.r_[self.counts[i:j], self.counts[before]].astype(np.int64))

    def similar(self, song: int, power: float, min_together: int, k: int = 50,
                per_artist: int = 2, own_artist: int = 1) -> list[tuple[int, float]]:
        """The songs most played together with this one, [(song, score)], best first.

        score = people who played both / (people who played the other song) ^ power: the same
        popularity correction as names.lift(), but on the song itself. That works here because
        all of a song's versions are counted as one.

        People play albums through, so a song's closest partners are mostly its own album. Each
        artist gets at most per_artist places (the song's own: own_artist), counted before the
        list is cut to k: otherwise little else would be left."""
        others, together = self.partners(song)
        enough = together >= min_together
        others, together = others[enough], together[enough]
        score = together / np.maximum(self.users[others], 1) ** power
        own, places, out = self.artist(song), {}, []
        for b in np.lexsort((-together, -score)):
            artist = self.artist(int(others[b]))
            if places.get(artist, 0) < (own_artist if artist == own else per_artist):
                places[artist] = places.get(artist, 0) + 1
                out.append((int(others[b]), float(score[b])))
                if len(out) == k:
                    break
        return out

    def artist(self, song: int) -> str:
        return song_key(*str(self.names[song]).split("\t", 1)).split("|")[0]
