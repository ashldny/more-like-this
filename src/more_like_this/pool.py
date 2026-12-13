"""The rating pool: the well-known songs the rating page's "Pick one for me" offers, a few dozen from
each genre family, so ratings cover every kind of music rather than what one rater happens to know.

Built by scripts/build_rating_pool.py from the song map's facts (data/song_map_source.pickle:
ListenBrainz listener counts and MusicBrainz genres, both CC0) into rating_pool.json beside this
file, so the app needs nothing else to pick from it. Each family is the song map's (songmap.FAMILIES).

Picking: from the family this rater has rated fewest songs in, one of its best-known songs they
haven't rated. Best-known first, so the songs most people know get rated first, and by everyone.
"""

import json
import random
from pathlib import Path

from .listens import song_key
from .ranking import TRAIN_SONGS, first_ratings, split_of
from .ranking import song_key as split_key
from .songmap import FAMOUS, FAMOUS_RECENT, RECENT, genre_of

POOL_FILE = Path(__file__).with_name("rating_pool.json")
PER_FAMILY = 40  # songs from each family
RECENT_PLACES = 12  # of each family's, kept for songs since songmap.RECENT
PER_ARTIST = 2  # from any one artist, so a band with keen fans can't fill a family
LEFT_OUT = {"Other"}  # songs with no genres to tell: they'd never be anyone's least-rated family
CHOICES = 3  # a pick is one of this many best-known songs left, so raters don't all go in one order
NEEDED = TRAIN_SONGS  # rated songs the first training needs


def build(about: dict[str, dict], listeners: dict[str, int], per_family: int = PER_FAMILY,
          per_artist: int = PER_ARTIST, recent: int = RECENT_PLACES) -> list[dict]:
    """The pool, in the order to offer it within each family: [{mbid, artist, title, year, family}].
    about: mbid -> {title, artist, artist_mbid, year, genres}, as gather_songs.py saves it.

    Each family gets its most played songs, and `recent` of its places go to the most played since
    songmap.RECENT: ListenBrainz's listeners go back years, so a recent hit has far fewer than an old
    one. They're ranked by plain listeners, not boosted, since MusicBrainz dates some reissues as
    new songs; and offered one recent song after every two older ones."""
    def is_recent(m):
        return (about[m].get("year") or 0) >= RECENT

    def famous(m):
        return listeners.get(m, 0) >= (FAMOUS_RECENT if is_recent(m) else FAMOUS)

    ranked = sorted((m for m in about if famous(m)), key=lambda m: -listeners.get(m, 0))
    families = {m: genre_of(about[m]) for m in ranked}
    chosen: dict[str, list[str]] = {}
    by_artist: dict[str, int] = {}
    seen: set[str] = set()

    def take(m, room):
        a = about[m]
        family, key, artist = families[m], song_key(a["artist"], a["title"]), a.get("artist_mbid") or a["artist"]
        got = chosen.setdefault(family, [])
        if family in LEFT_OUT or key in seen or len(got) >= room or by_artist.get(artist, 0) >= per_artist:
            return
        seen.add(key)
        by_artist[artist] = by_artist.get(artist, 0) + 1
        got.append(m)

    for m in ranked:  # the recent places first, so older songs can't use up those artists
        if is_recent(m):
            take(m, recent)
    for m in ranked:
        if not is_recent(m):
            take(m, per_family)
    for m in ranked:  # a family with too few older songs (K-pop) fills up with recent ones
        take(m, per_family)
    pool = []
    for family, songs in chosen.items():
        new, old = [m for m in songs if is_recent(m)], [m for m in songs if not is_recent(m)]
        order = []
        while new or old:
            order += old[:2] + new[:1]
            old, new = old[2:], new[1:]
        for m in order:
            a = about[m]
            pool.append({"mbid": m, "artist": a["artist"], "title": a["title"], "year": a.get("year"), "family": family})
    return pool


def load(path: Path | str = POOL_FILE) -> list[dict]:
    """The pool, each song with its "key" (listens.song_key). Empty when there's no file."""
    try:
        songs = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    return [{**s, "key": song_key(s["artist"], s["title"])} for s in songs]


def taken(song: dict, rated: set[str]) -> bool:
    """Whether a pool song is among `rated`: song keys and MusicBrainz ids together, since
    MusicBrainz may name a song a little differently from the pool."""
    return song["key"] in rated or song["mbid"] in rated


def coverage(pool: list[dict], rated: set[str]) -> list[dict]:
    """How many songs of each family this rater has rated, fewest first (by share of the family):
    [{family, rated, songs}]. rated: keys and ids of their songs, as in taken()."""
    counts: dict[str, list[int]] = {}
    for s in pool:
        c = counts.setdefault(s["family"], [0, 0])
        c[0] += taken(s, rated)
        c[1] += 1
    return sorted(({"family": f, "rated": r, "songs": n} for f, (r, n) in counts.items()),
                  key=lambda c: (c["rated"] / c["songs"], c["family"]))


def pick(pool: list[dict], rated: set[str], skip: set[str] = frozenset(),
         rng: random.Random | None = None) -> dict | None:
    """A song to rate next, or None when every one is rated or skipped: from the family with the
    smallest share of its songs rated (ties: any of them), one of its CHOICES best-known songs left.
    rated: keys and ids of the songs this rater has rated; skip: keys and ids not to offer (both as in taken())."""
    rng = rng or random.Random()
    left: dict[str, list[dict]] = {}
    for s in pool:  # best-known first within each family
        if not taken(s, rated) and not taken(s, skip):
            left.setdefault(s["family"], []).append(s)
    if not left:
        return None
    share = {c["family"]: c["rated"] / c["songs"] for c in coverage(pool, rated)}
    least = min(share[f] for f in left)
    family = rng.choice(sorted(f for f in left if share[f] == least))
    return rng.choice(left[family][:CHOICES])


def training_songs(store) -> int:
    """How many rated songs a model can train on, counted as scripts/train_ranker.py does: songs
    held back for the final test don't count."""
    return len({split_key(r["song"]) for r in first_ratings(store.rated()) if split_of(r["song"]) == "dev"})
