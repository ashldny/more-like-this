"""The private dashboard (/admin): everything rated so far, in numbers.

Reads the ratings database (ratings.py) and turns it into the totals, daily counts, genre spread
and song tables that web/admin.html draws. Nothing here writes to the ratings: the dashboard
opens the file read-only, so it can never get in the way of someone rating.

Genres: every rated song's genres (MusicBrainz's genre tags, from ListenBrainz) are kept in
data/rated_genres.json, the file notebooks/08_ratings_balance.ipynb reads. Songs rated since it
was last filled show as "no genres yet" until the dashboard's "Fetch genres" button asks
ListenBrainz for them (GenreBook.fill). Each song's genre family is the song map's
(songmap.family), the same families the rating pool uses.

Times: ratings are saved as UTC timestamps; days and hours here are the viewer's, from the
offset their browser sends (minutes east of UTC).
"""

import json
import math
import sqlite3
import threading
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace

from . import pool as pool_module
from .listens import song_key
from .names import SOURCES
from .paths import DATA_DIR
from .ratings import ROUND_SHOWN, RatingStore, ndcg
from .songmap import FAMILIES
from .songmap import family as family_of_votes

GENRES_FILE = DATA_DIR / "rated_genres.json"
NO_GENRES = "No genres yet"  # not fetched yet; a song MusicBrainz has no genres for is "Other"
FAMILY_ORDER = list(dict.fromkeys([name for name, _ in FAMILIES] + ["Other", NO_GENRES]))  # songmap lists Pop twice
WHERE = {"rate": "Rating page", "again": "Rated again", "live": "Search thumbs"}
ANSWERS = {0: "doesnt", 1: "sort_of", 2: "fits"}
LIST_NAMES = {"songs": "Played together", "style": "Same style", "lastfm": "Last.fm", "listenbrainz": "Similar artists"}
TOP_GENRES = 30
FETCH_BATCH = 50  # songs per ListenBrainz request
QUALITY_WINDOW = 10  # rounds in the rolling average of the top 10's quality
QUALITY_MIN_RATED = 5  # a round counts for quality once this many of its top 10 are rated
TARGET_SONGS = 10  # songs looked up in a genre family before its numbers mean much (~140 ratings: about ±8 points)
RATE_NEXT_PICKS = 3  # pool songs offered for each family


# ---------------------------------------------------------------------------
# Genres


class GenreBook:
    """Rated songs' genres by MusicBrainz id, strongest first, kept in a JSON file."""

    def __init__(self, path: Path | str = GENRES_FILE):
        self.path = Path(path)
        self.lock = threading.Lock()
        try:
            self.genres: dict[str, list[str]] = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.genres = {}

    def missing(self, mbids) -> list[str]:
        return sorted({m for m in mbids if m and m not in self.genres})

    def fill(self, details, mbids, batch: int = FETCH_BATCH) -> int:
        """Look up the genres of these songs with details (MetaBrainz.details: a tuple of ids ->
        {id: Details}) and save them. A song nothing is known about is saved with no genres, so
        it isn't asked about again. Returns how many were looked up."""
        todo = self.missing(mbids)
        for start in range(0, len(todo), batch):
            chunk = todo[start:start + batch]
            found = details(tuple(chunk))
            with self.lock:
                for m in chunk:
                    self.genres[m] = list(found[m].genres) if m in found else []
                self._save()
        return len(todo)

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        part = self.path.with_suffix(".part")
        part.write_text(json.dumps(self.genres, indent=0, ensure_ascii=False, sort_keys=True), encoding="utf-8")
        part.replace(self.path)


def family(genres: list[str] | None) -> str:
    """A song's genre family from its genres (strongest first): the song map's families, so the
    dashboard and the rating pool agree. None: genres not fetched yet."""
    if genres is None:
        return NO_GENRES
    return family_of_votes([(g, len(genres) - i) for i, g in enumerate(genres)])


# ---------------------------------------------------------------------------
# Reading the database


@dataclass
class Data:
    ratings: list[dict] = field(default_factory=list)  # one per rating, oldest first
    rounds: list[dict] = field(default_factory=list)
    events: list[dict] = field(default_factory=list)  # what was done with live searches' songs


def collect(db: sqlite3.Connection) -> Data:
    """Every rating, round and event in the ratings database."""
    ratings = [
        {"round": r[0], "rater": r[1], "kind": r[2], "song": json.loads(r[3]), "of": r[4], "index": r[5],
         "mbid": r[6], "title": r[7], "artist": r[8], "features": json.loads(r[9]), "rating": r[10], "at": r[11]}
        for r in db.execute("""
            SELECT r.id, r.rater, r.kind, r.song, r.of, c.idx, c.mbid, c.title, c.artist, c.features, x.rating, x.rated
            FROM ratings x JOIN candidates c USING (round_id, idx) JOIN rounds r ON r.id = x.round_id
            ORDER BY x.rated""")]
    rounds = [
        {"round": r[0], "rater": r[1], "kind": r[2], "song": json.loads(r[3]), "created": r[4],
         "candidates": r[5], "rated": r[6], "settings": r[7]}
        for r in db.execute("""
            SELECT r.id, r.rater, r.kind, r.song, r.created,
                   (SELECT COUNT(*) FROM candidates c WHERE c.round_id = r.id),
                   (SELECT COUNT(*) FROM ratings x WHERE x.round_id = r.id), r.settings
            FROM rounds r ORDER BY r.created""")]
    events = [{"round": r[0], "rater": r[1], "event": r[2], "at": r[3]}
              for r in db.execute("SELECT e.round_id, r.rater, e.event, e.at FROM events e "
                                  "JOIN rounds r ON r.id = e.round_id ORDER BY e.at")]
    return Data(ratings, rounds, events)


def training_songs(db: sqlite3.Connection) -> int:
    """pool.training_songs on this connection (it only reads, through RatingStore.rated)."""
    return pool_module.training_songs(SimpleNamespace(rated=lambda: RatingStore.rated(SimpleNamespace(db=db))))


# ---------------------------------------------------------------------------
# The numbers


def _local(ts: float, tz_minutes: int) -> datetime:
    return datetime.fromtimestamp(ts, timezone(timedelta(minutes=tz_minutes)))


def margin(share: float | None, n: int) -> float | None:
    """The usual 95% margin of error of a share measured on n answers (1.96 standard errors): with
    30 answers and a share near a half it's about ±18 points, with 300 about ±6."""
    if share is None or not n:
        return None
    return 1.96 * math.sqrt(max(share * (1 - share), 0.25 / n) / n)  # never 0, even at 0% or 100%


def _answers(rows) -> dict:
    """Counts of each answer, their total, the share that fit and its margin of error."""
    c = Counter(ANSWERS[r["rating"]] for r in rows)
    n = sum(c.values())
    share = c["fits"] / n if n else None
    return {"fits": c["fits"], "sort_of": c["sort_of"], "doesnt": c["doesnt"], "n": n,
            "fit_share": share, "margin": margin(share, n)}


def _key(song: dict) -> str:
    return song_key(song["artist"], song["title"])


def raters(data: Data) -> list[dict]:
    """Everyone who rated, in the order they started: a label, their id, how much they did."""
    by: dict[str, list[dict]] = defaultdict(list)
    for r in data.ratings:
        by[r["rater"]].append(r)
    ordered = sorted(by, key=lambda rater: by[rater][0]["at"])
    return [{"id": rater, "label": f"Rater {i}", "ratings": len(by[rater]),
             "first": by[rater][0]["at"], "last": by[rater][-1]["at"]} for i, rater in enumerate(ordered, 1)]


def streaks(days: list[str], today: str) -> tuple[int, int]:
    """(current, longest) runs of days in a row with ratings. The current run counts if it
    reaches today or yesterday, so it doesn't drop to 0 before today's rating."""
    if not days:
        return 0, 0
    dates = sorted({datetime.fromisoformat(d).date() for d in days})
    longest = run = 1
    for a, b in pairwise(dates):
        run = run + 1 if (b - a).days == 1 else 1
        longest = max(longest, run)
    end = datetime.fromisoformat(today).date()
    current = 0
    if (end - dates[-1]).days <= 1:
        current = 1
        for a, b in reversed(list(pairwise(dates))):
            if (b - a).days != 1:
                break
            current += 1
    return current, longest


def consistency(rows: list[dict]) -> dict:
    """How often a song rated a second time ("again" rounds) got the same answer as the first time."""
    first = {(r["round"], r["title"], r["artist"]): r["rating"] for r in rows if r["kind"] == "rate"}
    pairs = [(first[(r["of"], r["title"], r["artist"])], r["rating"]) for r in rows
             if r["kind"] == "again" and (r["of"], r["title"], r["artist"]) in first]
    diff = Counter(abs(a - b) for a, b in pairs)
    return {"pairs": len(pairs), "same": diff[0], "one_apart": diff[1], "opposite": diff[2],
            "agreement": diff[0] / len(pairs) if pairs else None}


def _pooled(group: list[dict], part: str) -> dict:
    """The answers of several rounds' "top" or "below" songs added together."""
    fits, n = sum(q[part]["fits"] for q in group), sum(q[part]["n"] for q in group)
    share = fits / n if n else None
    return {"fits": fits, "n": n, "fit_share": share, "margin": margin(share, n)}


def _mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def quality(rows: list[dict], rounds: list[dict]) -> dict:
    """How good the page's top 10 is, round by round, from the rating page's rounds only: in search
    results people choose what to rate, and "again" rounds repeat old ones.

    For each round: the share of its top 10 that fit ("top"), the same for the extra songs from
    below the top 10 ("below": if they fit as often, the order isn't helping), and NDCG@10 (1 = the
    best-rated songs were at the top). Then a rolling average over QUALITY_WINDOW rounds, and the
    same numbers for each settings version (names.py's settings, saved with every round)."""
    settings_of = {r["round"]: r.get("settings") or "{}" for r in rounds}
    by_round: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["kind"] == "rate":
            by_round[r["round"]].append(r)
    per = []
    for round_id, rs in by_round.items():
        shown = sorted((r for r in rs if r["features"].get("shown")), key=lambda r: r["features"]["shown"])
        if len(shown) < QUALITY_MIN_RATED:
            continue
        per.append({"round": round_id, "key": _key(rs[0]["song"]), "title": rs[0]["song"]["title"], "artist": rs[0]["song"]["artist"],
                    "at": min(r["at"] for r in rs), "settings": settings_of.get(round_id, "{}"),
                    "top": _answers(shown), "below": _answers([r for r in rs if not r["features"].get("shown")]),
                    "ndcg": ndcg([r["rating"] for r in shown], [r["rating"] for r in rs])})
    per.sort(key=lambda q: q["at"])

    versions: dict[str, list[dict]] = {}
    for q in per:
        versions.setdefault(q["settings"], []).append(q)
    labels = {s: f"Settings {i}" for i, s in enumerate(versions, 1)}
    version_rows, previous = [], {}
    for s, group in versions.items():
        settings = json.loads(s)
        version_rows.append({"version": labels[s], "settings": settings, "rounds": len(group),
                             "first": group[0]["at"], "last": group[-1]["at"],
                             "top": _pooled(group, "top"), "below": _pooled(group, "below"),
                             "ndcg": _mean(q["ndcg"] for q in group),
                             "changed": {k: [previous.get(k), v] for k, v in settings.items()
                                         if previous and previous.get(k) != v}})
        previous = settings

    out_rounds = []
    for i, q in enumerate(per):
        window = per[max(0, i - QUALITY_WINDOW + 1):i + 1]
        out_rounds.append({"n": i + 1, "round": q["round"], "key": q["key"], "title": q["title"], "artist": q["artist"], "at": q["at"],
                           "version": labels[q["settings"]], "top": q["top"], "ndcg": q["ndcg"],
                           "rolling": _pooled(window, "top")["fit_share"],
                           "rolling_ndcg": _mean(w["ndcg"] for w in window)})
    recent, before = per[-QUALITY_WINDOW:], per[:-QUALITY_WINDOW]
    return {
        "window": QUALITY_WINDOW,
        "rounds": out_rounds,
        "versions": version_rows,
        "top": _pooled(per, "top"),
        "below": _pooled(per, "below"),
        "ndcg": _mean(q["ndcg"] for q in per),
        "recent": {**_pooled(recent, "top"), "rounds": len(recent), "ndcg": _mean(q["ndcg"] for q in recent)},
        "before": {**_pooled(before, "top"), "rounds": len(before), "ndcg": _mean(q["ndcg"] for q in before)},
    }


def rate_next(rows: list[dict], genres: dict[str, list[str]], rating_pool: list[dict] | None,
              done: set[str]) -> list[dict]:
    """The genre families with the fewest songs looked up, thinnest first, each with a few of the
    rating pool's best-known songs in it that haven't been rated yet (done: their keys and ids, as
    in pool.taken). A family has enough when TARGET_SONGS songs in it have been looked up."""
    songs: dict[str, set[str]] = defaultdict(set)
    ratings: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        mbid = r["song"].get("mbid")
        f = family(genres.get(mbid) if mbid else [])
        songs[f].add(_key(r["song"]))
        ratings[f].append(r)
    left: dict[str, list[dict]] = defaultdict(list)
    for s in rating_pool or []:
        if not pool_module.taken(s, done):
            left[s["family"]].append(s)
    out = []
    for f in FAMILY_ORDER:
        if f in ("Other", NO_GENRES):
            continue
        a = _answers(ratings[f])
        out.append({"family": f, "songs": len(songs[f]), "target": TARGET_SONGS,
                    "need": max(0, TARGET_SONGS - len(songs[f])), "ratings": a["n"],
                    "fit_share": a["fit_share"], "margin": a["margin"], "pool_left": len(left[f]),
                    "picks": [{"mbid": s["mbid"], "title": s["title"], "artist": s["artist"], "year": s.get("year")}
                              for s in left[f][:RATE_NEXT_PICKS]]})
    out.sort(key=lambda x: (x["songs"] >= TARGET_SONGS, x["songs"], not x["pool_left"], FAMILY_ORDER.index(x["family"])))
    return out


def _pool_done(rounds: list[dict]) -> set[str]:
    """Keys and ids of the songs rated on the rating page, for pool.taken (as the API counts them)."""
    done = set()
    for r in rounds:
        if r["kind"] == "rate" and r["rated"]:
            done.add(_key(r["song"]))
            if r["song"].get("mbid"):
                done.add(r["song"]["mbid"])
    return done


# ---------------------------------------------------------------------------
# One song in detail (the dashboard's tables, clicked)


def song_detail(db: sqlite3.Connection, data: Data, genres: dict[str, list[str]], key: str) -> dict | None:
    """Every round made for one looked-up song (listens.song_key), with all its suggestions,
    rated or not, in the order the page showed them. None: no such song."""
    rounds = [r for r in data.rounds if _key(r["song"]) == key]
    if not rounds:
        return None
    labels = {r["id"]: r["label"] for r in raters(data)}
    song = rounds[-1]["song"]
    out = []
    for r in rounds:
        cands = []
        for idx, mbid, title, artist, features, rating in db.execute(
                "SELECT idx, mbid, title, artist, features, rating FROM candidates LEFT JOIN ratings "
                "USING (round_id, idx) WHERE round_id = ?", (r["round"],)):
            f = json.loads(features)
            cands.append({"index": idx, "title": title, "artist": artist, "key": song_key(artist, title),
                          "family": family(genres.get(mbid) if mbid else []), "rating": rating,
                          "shown": f.get("shown"), "found_by": [LIST_NAMES.get(s, s) for s in f.get("found_by", [])],
                          "listeners": f.get("listeners")})
        cands.sort(key=lambda c: (c["shown"] is None, c["shown"] or 0, c["rating"] is None, c["index"]))
        rated = [{"rating": c["rating"], "features": {"shown": c["shown"]}} for c in cands if c["rating"] is not None]
        shown = [x for x in rated if x["features"]["shown"]]
        out.append({"round": r["round"], "where": WHERE[r["kind"]], "rater": labels.get(r["rater"], "Nobody yet"),
                    "created": r["created"], "candidates": len(cands), "rated": len(rated),
                    "top": _answers(shown) if r["kind"] == "rate" else None,
                    "ndcg": (ndcg([x["rating"] for x in shown], [x["rating"] for x in rated])
                             if r["kind"] == "rate" and shown else None),
                    "suggestions": cands})
    out.sort(key=lambda r: -r["created"])
    mbid = song.get("mbid")
    return {"kind": "song", "key": key, "title": song["title"], "artist": song["artist"], "year": song.get("year"),
            "family": family(genres.get(mbid) if mbid else []), "genres": genres.get(mbid) or [] if mbid else [],
            "rounds": out}


def suggestion_detail(data: Data, genres: dict[str, list[str]], key: str) -> dict | None:
    """Every rating one suggestion got: for which song, the answer, its place on the page, which
    lists found it. None: never rated."""
    rows = [r for r in data.ratings if song_key(r["artist"], r["title"]) == key]
    if not rows:
        return None
    labels = {r["id"]: r["label"] for r in raters(data)}
    first = rows[-1]
    return {"kind": "suggestion", "key": key, "title": first["title"], "artist": first["artist"],
            "family": family(genres.get(first["mbid"]) if first["mbid"] else []),
            "genres": genres.get(first["mbid"]) or [] if first["mbid"] else [], **_answers(rows),
            "ratings": [{"for_title": r["song"]["title"], "for_artist": r["song"]["artist"], "for_key": _key(r["song"]),
                         "rating": r["rating"], "shown": r["features"].get("shown"),
                         "found_by": [LIST_NAMES.get(s, s) for s in r["features"].get("found_by", [])],
                         "listeners": r["features"].get("listeners"),
                         "where": WHERE[r["kind"]], "rater": labels[r["rater"]], "at": r["at"]}
                        for r in reversed(rows)]}


def summarize(data: Data, genres: dict[str, list[str]], rating_pool: list[dict] | None = None,
              rater: str | None = None, tz_minutes: int = 0, now: float | None = None,
              training: int | None = None) -> dict:
    """Everything the dashboard shows. rater: only this rater's ratings (None: everyone's)."""
    now = now if now is not None else datetime.now(UTC).timestamp()
    who = raters(data)
    labels = {r["id"]: r["label"] for r in who}
    rows = [r for r in data.ratings if rater is None or r["rater"] == rater]
    rounds = [r for r in data.rounds if rater is None or r["rater"] == rater]
    events = [e for e in data.events if rater is None or e["rater"] == rater]

    def fam(mbid):
        return family(genres.get(mbid) if mbid else [])

    def day(ts):
        return _local(ts, tz_minutes).date().isoformat()

    # Totals -----------------------------------------------------------------
    looked_up = {_key(r["song"]) for r in rows}
    suggestions = {song_key(r["artist"], r["title"]) for r in rows}
    days = sorted({day(r["at"]) for r in rows})
    per_day = Counter(day(r["at"]) for r in rows)
    today = day(now)
    current, longest = streaks(days, today)
    best = max(per_day.items(), key=lambda kv: (kv[1], kv[0])) if per_day else None
    page_rounds = [r for r in rounds if r["kind"] == "rate"]
    totals = {
        **_answers(rows),
        "songs": len(looked_up),
        "suggestions": len(suggestions),
        "rounds": sum(1 for r in page_rounds if r["rated"]),
        "rounds_finished": sum(1 for r in page_rounds if r["rated"] and r["rated"] >= r["candidates"]),
        "rounds_unrated": sum(1 for r in page_rounds if not r["rated"]),
        "days_active": len(days),
        "first_day": days[0] if days else None,
        "last_day": days[-1] if days else None,
        "streak": current,
        "longest_streak": longest,
        "best_day": {"date": best[0], "n": best[1]} if best else None,
        "per_active_day": len(rows) / len(days) if days else None,
        "today": per_day.get(today, 0),
        "last_7_days": sum(n for d, n in per_day.items() if d > day(now - 7 * 86400)),
        "where": {WHERE[k]: sum(1 for r in rows if r["kind"] == k) for k in WHERE},
        "raters": len({r["rater"] for r in rows}),
    }

    # Over time ----------------------------------------------------------------
    by_day = []
    if days:
        first_seen: dict[str, str] = {}
        for r in rows:
            first_seen.setdefault(_key(r["song"]), day(r["at"]))
        new_songs = Counter(first_seen.values())
        grouped: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            grouped[day(r["at"])].append(r)
        d = datetime.fromisoformat(days[0]).date()
        end = max(datetime.fromisoformat(days[-1]).date(), datetime.fromisoformat(today).date())
        total = 0
        while d <= end:
            iso = d.isoformat()
            a = _answers(grouped.get(iso, []))
            total += a["n"]
            by_day.append({"date": iso, "fits": a["fits"], "sort_of": a["sort_of"], "doesnt": a["doesnt"],
                           "n": a["n"], "cumulative": total, "songs": new_songs.get(iso, 0)})
            d += timedelta(days=1)
    hours = Counter(_local(r["at"], tz_minutes).hour for r in rows)
    weekdays = Counter(_local(r["at"], tz_minutes).weekday() for r in rows)

    # Genres -------------------------------------------------------------------
    asked_family: dict[str, str] = {}
    for r in rows:
        asked_family.setdefault(_key(r["song"]), fam(r["song"].get("mbid")))
    families = []
    for name in FAMILY_ORDER:
        in_family = [r for r in rows if fam(r["mbid"]) == name]
        families.append({"family": name, "songs": sum(1 for f in asked_family.values() if f == name),
                         "suggestions": len({song_key(r["artist"], r["title"]) for r in in_family}),
                         **_answers(in_family)})

    def tag_counts(items: dict[str, str | None], ratings_of) -> list[dict]:
        """Genre tags over unique songs (key -> mbid), with the ratings that went with them."""
        songs_with: dict[str, set[str]] = defaultdict(set)
        for key, mbid in items.items():
            for g in genres.get(mbid) or []:
                songs_with[g].add(key)
        out = []
        for g, keys in sorted(songs_with.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:TOP_GENRES]:
            out.append({"genre": g, "songs": len(keys), **_answers([r for r in rows if ratings_of(r) in keys])})
        return out

    asked_mbids = {_key(r["song"]): r["song"].get("mbid") for r in rows}
    suggested_mbids = {song_key(r["artist"], r["title"]): r["mbid"] for r in rows}
    top_genres = {"songs": tag_counts(asked_mbids, lambda r: _key(r["song"])),
                  "suggestions": tag_counts(suggested_mbids, lambda r: song_key(r["artist"], r["title"]))}

    # How the suggestions did -----------------------------------------------------
    by_list = [{"list": LIST_NAMES.get(src, src), **_answers([r for r in rows if src in r["features"].get("found_by", [])])}
               for src in SOURCES]
    by_list = [b for b in by_list if b["n"]]
    page = [r for r in rows if r["kind"] != "live"]
    by_place = [{"place": str(p), **_answers([r for r in page if r["features"].get("shown") == p])}
                for p in range(1, ROUND_SHOWN + 1)]
    by_place.append({"place": "Below 10", **_answers([r for r in page if not r["features"].get("shown")])})
    same_artist = {"Same artist": _answers([r for r in rows if r["features"].get("same_artist")]),
                   "Other artists": _answers([r for r in rows if not r["features"].get("same_artist")])}

    # The tables ---------------------------------------------------------------
    songs: dict[str, dict] = {}
    for r in rows:
        k = _key(r["song"])
        s = songs.setdefault(k, {"title": r["song"]["title"], "artist": r["song"]["artist"],
                                 "year": r["song"].get("year"), "mbid": r["song"].get("mbid"),
                                 "family": fam(r["song"].get("mbid")),
                                 "genres": (genres.get(r["song"].get("mbid")) or [])[:3],
                                 "rounds": set(), "raters": set(), "where": set(), "ratings": [],
                                 "first": r["at"], "last": r["at"]})
        s["rounds"].add(r["round"])
        s["raters"].add(labels[r["rater"]])
        s["where"].add(WHERE[r["kind"]])
        s["ratings"].append(r)
        s["last"] = r["at"]
    candidates = Counter()
    for r in rounds:
        candidates[r["round"]] = r["candidates"]
    song_table = []
    for key, s in songs.items():
        a = _answers(s.pop("ratings"))
        song_table.append({**s, **a, "key": key, "of": sum(candidates[x] for x in s["rounds"]), "rounds": len(s["rounds"]),
                           "raters": sorted(s["raters"]), "where": sorted(s["where"])})
    song_table.sort(key=lambda s: -s["last"])

    rated: dict[str, dict] = {}
    for r in rows:
        k = song_key(r["artist"], r["title"])
        s = rated.setdefault(k, {"title": r["title"], "artist": r["artist"], "mbid": r["mbid"],
                                 "family": fam(r["mbid"]), "genres": (genres.get(r["mbid"]) or [])[:3],
                                 "for": [], "ratings": [], "last": r["at"]})
        if r["song"]["title"] not in s["for"]:
            s["for"].append(r["song"]["title"])
        s["ratings"].append(r["rating"])
        s["last"] = r["at"]
    suggestion_table = [{**{k: v for k, v in s.items() if k != "ratings"}, "key": key,
                         **_answers([{"rating": x} for x in s["ratings"]]),
                         "mean": sum(s["ratings"]) / len(s["ratings"])} for key, s in rated.items()]
    suggestion_table.sort(key=lambda s: (-s["n"], -s["last"]))

    # The rating pool and training ---------------------------------------------------
    pool_progress = None
    done = _pool_done(rounds)
    if rating_pool:
        cover = pool_module.coverage(rating_pool, done)
        pool_progress = {"families": sorted(cover, key=lambda c: FAMILY_ORDER.index(c["family"])
                                            if c["family"] in FAMILY_ORDER else len(FAMILY_ORDER)),
                         "rated": sum(c["rated"] for c in cover), "songs": sum(c["songs"] for c in cover)}

    # Searches on the main page --------------------------------------------------------
    live_rounds = [r for r in rounds if r["kind"] == "live"]
    e = Counter(x["event"] for x in events)
    played = {x["round"] for x in events if x["event"] == "play"}
    searches = {"searches": len(live_rounds), "plays": e["play"], "links": e["link"], "more": e["more"],
                "thumbs": sum(1 for r in rows if r["kind"] == "live"),
                "with_play": len(played & {r["round"] for r in live_rounds})}

    # Data health -----------------------------------------------------------------
    rated_mbids = {r["mbid"] for r in rows if r["mbid"]} | {r["song"].get("mbid") for r in rows if r["song"].get("mbid")}
    health = {
        "genres_missing": sum(1 for m in rated_mbids if m not in genres),
        "no_genres": sum(1 for m in rated_mbids if m in genres and not genres[m]),
        "songs_with_ids": len(rated_mbids),
        "without_id": sum(1 for r in rows if not r["mbid"]),
    }

    return {
        "generated": now,
        "raters": who,
        "rater": rater,
        "totals": totals,
        "by_day": by_day,
        "by_hour": [hours.get(h, 0) for h in range(24)],
        "by_weekday": [weekdays.get(d, 0) for d in range(7)],
        "families": families,
        "top_genres": top_genres,
        "by_list": by_list,
        "by_place": by_place,
        "same_artist": same_artist,
        "consistency": consistency(rows),
        "quality": quality(rows, rounds),
        "rate_next": rate_next(rows, genres, rating_pool, done),
        "songs": song_table,
        "suggestions": suggestion_table,
        "pool": pool_progress,
        "training": {"songs": training, "needed": pool_module.NEEDED} if training is not None else None,
        "searches": searches,
        "health": health,
    }


CSV_COLUMNS = ["rated_at", "rater", "where", "song_title", "song_artist", "song_family", "suggestion_title",
               "suggestion_artist", "suggestion_family", "suggestion_genres", "answer", "rating", "place_on_page",
               "found_by", "round"]


def csv_rows(data: Data, genres: dict[str, list[str]], tz_minutes: int = 0) -> list[list]:
    """Every rating as a spreadsheet row (CSV_COLUMNS), oldest first."""
    labels = {r["id"]: r["label"] for r in raters(data)}
    answer = {0: "doesn't fit", 1: "sort of", 2: "fits"}
    out = []
    for r in data.ratings:
        out.append([_local(r["at"], tz_minutes).isoformat(timespec="seconds"), labels[r["rater"]], WHERE[r["kind"]],
                    r["song"]["title"], r["song"]["artist"], family(genres.get(r["song"].get("mbid")) if r["song"].get("mbid") else []),
                    r["title"], r["artist"], family(genres.get(r["mbid"]) if r["mbid"] else []),
                    "; ".join(genres.get(r["mbid"]) or []), answer[r["rating"]], r["rating"],
                    r["features"].get("shown") or "", "+".join(LIST_NAMES.get(s, s) for s in r["features"].get("found_by", [])),
                    r["round"]])
    return out
