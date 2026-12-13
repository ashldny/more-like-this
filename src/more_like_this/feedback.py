"""Learning from how the main page is used: what was shown, played, opened and followed.

Ratings (ratings.py) are the best labels, but each takes a deliberate click. Every search on the
main page also says something, for free: a song played to the end of its preview, opened on
Spotify or followed with "More like this" probably fit; one stopped after two seconds probably
didn't. These *implicit* labels are noisier than ratings, and biased: people play what's at the
top because it's at the top. Three things here keep them useful:

- **Logging.** A search made with the browser's random id (the same id the rating page uses) is
  saved as a "live" round: every suggestion the page could show, with the same facts a rated round
  keeps (ratings.describe), plus the page's events (RatingStore.log). No names, no addresses.
- **Exploration.** On EXPLORE_SHARE of logged searches, one song from further down the list (places
  11-30) takes the last place on the page, marked "explored". Without it the app only ever learns
  about songs it already shows, and can never find out that a lower one was better.
- **Interleaving.** With a trained ranker (ranking.Ranker) and MLT_RANKER=interleave, the page
  shows the hand-set order and the model's order merged, alternating picks ("team draft"); each
  song remembers whose pick it was. The order whose songs get played and opened more wins the
  search. It's the cheapest fair comparison of two rankers on real use, and works with one user.

People can also say it outright, with "Fits" / "Doesn't fit" next to each suggestion. That's a
direct answer, so it counts more than a guess from plays (SEARCH_RATING_WEIGHT) and replaces it, but
less than the rating page's: there the songs are shuffled and all of them get rated, here people
see the app's order and rate the songs they feel strongly about.

search_ratings() and implicit_rows() turn logged searches into rows the ranking tools take, with a
lower weight than the rating page's. They only ever train models: the rating page judges them. scripts/error_analysis.py reports position bias and interleaving wins.
"""

import random
from dataclasses import dataclass, field, replace

from .names import POOL, NameSearch, Popular, Update, same_song
from .ranking import candidate_key
from .ratings import Candidate, describe, list_ranks

EXPLORE_SHARE = 0.2  # share of logged searches with one song from further down shown last
MODES = ("off", "on", "interleave")  # MLT_RANKER: hand-set order, the model's order, or both merged
PLAY_LIKED = 20.0  # seconds of a 30-second preview: played this long, it probably fit
PLAY_SKIPPED = 5.0  # stopped before this: probably didn't
IMPLICIT_WEIGHT = 0.5  # an implicit label counts half as much as a rating when training
SEARCH_RATING_WEIGHT = 0.8  # a rating made in the search results: a direct answer, but swayed by the order


# ---------------------------------------------------------------------------
# Arranging the page

def team_draft(a: list, b: list, key, rng: random.Random) -> list[tuple[object, str]]:
    """Team-draft interleaving (Radlinski et al., 2008): two orders take turns picking their best
    song not yet picked, the order with fewer picks going next and a coin toss deciding ties.
    Returns (song, "a" or "b": whose pick it was), in the merged order."""
    out, seen, count = [], set(), {"a": 0, "b": 0}
    lists = {"a": list(a), "b": list(b)}
    while True:
        left = {t: [x for x in lists[t] if key(x) not in seen] for t in lists}
        if not left["a"] and not left["b"]:
            return out
        if not left["a"] or not left["b"]:
            team = "a" if left["a"] else "b"
        elif count["a"] != count["b"]:
            team = "a" if count["a"] < count["b"] else "b"
        else:
            team = "a" if rng.random() < 0.5 else "b"
        pick = left[team][0]
        seen.add(key(pick))
        count[team] += 1
        out.append((pick, team))


@dataclass
class Arranged:
    update: Update  # the update with results (and pool) in the order to show
    order: list[Popular]  # every suggestion that could be shown, in that order (the first k are)
    flags: dict[str, dict] = field(default_factory=dict)  # same_song key -> {"explored": True, "team": ..., "model": ...}


class Arranger:
    """Orders one search's suggestions for the page: the hand-set order (names.py), the ranker's,
    or both interleaved, with an explored song now and then. One per search, so its random choices
    (whether to explore, the coin tosses) stay the same while the results stream in."""

    def __init__(self, names: NameSearch, ranker=None, mode: str = "off", explore: float = 0.0,
                 rng: random.Random | None = None):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        self.names, self.ranker = names, ranker
        self.mode = mode if ranker is not None else "off"
        rng = rng or random.Random()
        self.explore_at = rng.random() if rng.random() < explore else None  # how far down to reach
        self.seed = rng.random()

    def arrange(self, update: Update, k: int) -> Arranged:
        base = list(update.pool) if update.pool else self.names.merge(update.song, update.answers, max(k, POOL))
        if not base:
            return Arranged(update, [])
        flags: dict[str, dict] = {}
        order = base
        if self.mode != "off":
            ranks, _ = list_ranks(update)
            keys = [same_song(p.song) for p in base]
            scores = self.ranker.scores([describe(update, p.song, ranks.get(key, {}), None, p if update.pool else None)
                                         for p, key in zip(base, keys)])
            for key, score in zip(keys, scores):
                flags[key] = {"model": round(score, 4)}
            by_model = [p for _, _, p in sorted(zip(scores, range(len(base)), base), key=lambda t: (-t[0], t[1]))]
            if self.mode == "on":
                order = by_model
            else:
                merged = team_draft(base, by_model, lambda p: same_song(p.song), random.Random(self.seed))
                order = [p for p, _ in merged]
                for p, team in merged:
                    flags[same_song(p.song)]["team"] = "page" if team == "a" else "model"
        if self.explore_at is not None and len(order) > k:
            order = list(order)
            explored = order.pop(k + int(self.explore_at * (len(order) - k)))
            order.insert(k - 1, explored)
            flags.setdefault(same_song(explored.song), {})["explored"] = True
        results = order[:k]
        return Arranged(replace(update, results=results, pool=order if update.pool else []), order, flags)


def live_candidates(arranged: Arranged, k: int) -> list[Candidate]:
    """Every suggestion of a search, in the order it was shown, with what the app knew about it:
    saved as a live round."""
    update = arranged.update
    ranks, _ = list_ranks(update)
    out = []
    for place, p in enumerate(arranged.order, 1):
        key = same_song(p.song)
        about = describe(update, p.song, ranks.get(key, {}), place if place <= k else None,
                         p if update.pool else None)
        flags = arranged.flags.get(key, {})
        out.append(Candidate(p.song, about | {"explored": bool(flags.get("explored")),
                                              "team": flags.get("team"), "model": flags.get("model")}))
    return out


# ---------------------------------------------------------------------------
# What the logged searches say

def signals(search: dict) -> dict[int, dict]:
    """What was done with each song of one logged search: candidate index ->
    {"seconds": longest play, "finished": bool, "compared": stopped to play the looked-up song,
    "link": bool, "more": bool}."""
    out: dict[int, dict] = {}
    for e in search["events"]:
        if e["index"] is None or e["event"] == "shown":
            continue
        s = out.setdefault(e["index"], {"seconds": None, "finished": False, "compared": False,
                                         "link": False, "more": False})
        if e["event"] == "play":
            seconds = float(e["detail"].get("seconds") or 0.0)
            s["seconds"] = max(s["seconds"] or 0.0, seconds)
            s["finished"] |= bool(e["detail"].get("finished"))
            s["compared"] |= bool(e["detail"].get("compared"))
        elif e["event"] in ("link", "more"):
            s[e["event"]] = True
    return out


def shown_order(search: dict) -> list[int]:
    """The candidate indexes in the order the page last showed them."""
    for e in reversed(search["events"]):
        if e["event"] == "shown" and isinstance(e["detail"].get("order"), list):
            return [i for i in e["detail"]["order"] if isinstance(i, int)]
    placed = [c for c in search["candidates"] if c["features"].get("shown")]
    return [c["index"] for c in sorted(placed, key=lambda c: c["features"]["shown"])]


def label(s: dict) -> int | None:
    """2: opened, followed or played to PLAY_LIKED seconds; 1: played a while; 0: stopped early.
    None when it was stopped early to play the looked-up song: comparing isn't disliking."""
    if s["link"] or s["more"] or s["finished"] or (s["seconds"] or 0) >= PLAY_LIKED:
        return 2
    if s["seconds"] is not None and s["seconds"] >= PLAY_SKIPPED:
        return 1
    return None if s["compared"] else 0


def outcomes(search: dict) -> dict[int, int | None]:
    """How each song of a logged search did: its rating if the person gave one, else label()."""
    out = {i: label(s) for i, s in signals(search).items()}
    return out | {c["index"]: c["rating"] for c in search["candidates"] if c.get("rating") is not None}


def _row(search: dict, c: dict, rating: int, kind: str, weight: float) -> dict:
    """One song of a logged search in the shape RatingStore.rated() gives."""
    return {"round": search["round"], "rater": search["rater"], "song": search["song"], "index": c["index"],
            "mbid": c["mbid"], "title": c["title"], "artist": c["artist"], "features": c["features"],
            "rating": rating, "rated": search["created"], "kind": kind, "weight": weight}


def search_ratings(live: list[dict], weight: float = SEARCH_RATING_WEIGHT) -> list[dict]:
    """The ratings made in search results, as rows for the ranking tools, kind "search". When
    someone rated the same suggestion for the same song in several searches, the latest counts."""
    latest = {}
    for search in sorted(live, key=lambda s: s["created"]):
        for c in search["candidates"]:
            if c.get("rating") is not None:
                row = _row(search, c, c["rating"], "search", weight)
                latest[row["rater"], candidate_key(row)] = row
    return list(latest.values())


def implicit_rows(live: list[dict], weight: float = IMPLICIT_WEIGHT) -> list[dict]:
    """Logged searches as rows for the ranking tools (like RatingStore.rated()), kind "implicit".
    A search where nothing was played, opened or followed says nothing and gives no rows. Otherwise
    each song acted on gets label() (if it has one); each song shown *above* the lowest one acted
    on, but passed over, gets 0 ("skipped": seen, probably, and not wanted). Songs below that
    weren't seen for sure, so they get no label. Songs the person rated are left to search_ratings()."""
    rows = []
    for search in live:
        acted = signals(search)
        if not acted:
            continue
        order = shown_order(search)
        lowest = max((order.index(i) for i in acted if i in order), default=-1)
        labels = {i: label(s) for i, s in acted.items()}
        for i in order[:lowest]:
            labels.setdefault(i, 0)
        by_index = {c["index"]: c for c in search["candidates"]}
        for i, rating in labels.items():
            c = by_index.get(i)
            if c is None or rating is None or c.get("rating") is not None:
                continue
            rows.append(_row(search, c, rating, "implicit", weight))
    return rows


def by_place(live: list[dict], k: int = 10) -> list[dict]:
    """For each place on the page: how often the song there was played, and how often it got a
    "fits"-like signal (label 2, or rated "fits"). Falling fast with the place is position bias: people act on what's
    on top whether or not it's best, which is why implicit labels need exploration."""
    out = [{"place": p, "searches": 0, "played": 0, "liked": 0} for p in range(1, k + 1)]
    for search in live:
        acted, did = signals(search), outcomes(search)
        if not did:
            continue  # nobody looked: says nothing about places
        for place, i in enumerate(shown_order(search)[:k]):
            out[place]["searches"] += 1
            s = acted.get(i)
            out[place]["played"] += bool(s and s["seconds"] is not None)
            out[place]["liked"] += did.get(i) == 2
    return out


def explored(live: list[dict]) -> dict:
    """How explored songs (from places 11-30, shown last) did next to the songs normally shown
    last: if they get acted on as often, the order is leaving good songs out."""
    out = {"explored": [0, 0], "usual": [0, 0]}  # [searches, liked]
    for search in live:
        did = outcomes(search)
        order = shown_order(search)
        if not did or not order:
            continue
        last = next((c for c in search["candidates"] if c["index"] == order[-1]), None)
        if last is None:
            continue
        kind = "explored" if last["features"].get("explored") else "usual"
        out[kind][0] += 1
        out[kind][1] += did.get(last["index"]) == 2
    return {k: {"searches": n, "liked": liked / n if n else None} for k, (n, liked) in out.items()}


def interleaving(live: list[dict]) -> dict:
    """Which order won the interleaved searches, judged on thumbs only: each thumbs up ("fits") on
    a side's pick counts +1 for it, each thumbs down -1. Plays, opened links and "More like this"
    don't count: someone who tries every suggestion plays the good and the bad alike.
    Searches without a thumb on either side's picks say nothing and aren't counted; equal scores are ties."""
    wins = {"page": 0, "model": 0, "ties": 0}
    for search in live:
        # An explored song was moved there on purpose, by neither order: it earns no credit.
        teams = {c["index"]: None if c["features"].get("explored") else c["features"].get("team")
                 for c in search["candidates"]}
        score = {"page": 0, "model": 0}
        judged = False
        for c in search["candidates"]:
            team, rating = teams.get(c["index"]), c.get("rating")
            if team in score and rating in (0, 2):
                score[team] += 1 if rating == 2 else -1
                judged = True
        if not judged:
            continue
        if score["page"] == score["model"]:
            wins["ties"] += 1
        else:
            wins["page" if score["page"] > score["model"] else "model"] += 1
    return wins
