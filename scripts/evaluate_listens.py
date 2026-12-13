"""Does counting ListenBrainz's listens ourselves suggest better songs than its ready-made list?

Run with:  uv run python scripts/evaluate_listens.py      (after scripts/count_played_together.py)

Compares, on the test songs in eval/:
  now      what the page shows today (ListenBrainz's similar songs, the style list, similar artists);
  counted  our own list alone;
  swapped  the page with our list in place of ListenBrainz's similar songs;
  filled   the page with ListenBrainz's similar songs after ours, or before ours when we have fewer
           than ten (too few listens: names.NameSearch.songs does this);
  both     the page with the two lists together, on equal terms.

Two measures:
  - the genre overlap of name_eval.py. Every song's genres come from ListenBrainz in bulk here (it
    passes on MusicBrainz's), for all four alike, so the numbers can differ a little from the reports;
  - people's own ratings (data/ratings.sqlite3): of two suggestions for one song, one that fits and
    one that doesn't, how often does a list put the one that fits first? 50% is guessing.

The artist's own songs are left out of our list: they nearly always share the song's genres, so they
would flatter it, and people know them already.

The settings are chosen on the typical test songs; the off-style songs and the ratings check them.
Writes eval/report_listens.md.
"""

import csv
import json
import pickle
import random
import sqlite3
import statistics
from collections import defaultdict
from dataclasses import replace

from more_like_this import envfile, listens
from more_like_this.genres import tag_weights
from more_like_this.lastfm import LastFm
from more_like_this.listens import PlayedTogether, song_key
from more_like_this.metabrainz import LISTENBRAINZ, MetaBrainz, Song
from more_like_this.name_eval import DiskCache, cache_lookups, genre_overlap, mean
from more_like_this.names import NameSearch, same_song
from more_like_this.paths import DATA_DIR, PROJECT_ROOT

EVAL_DIR = PROJECT_ROOT / "eval"
POWERS = [0.0, 0.25, 0.5, 0.75, 1.0]
MINIMUMS = [3, 5, 10]
K = 10
SHIPPED = (listens.POWER, listens.MIN_TOGETHER)  # what the app uses: "filled" is shown with it, not its best setting
DEPTH = 30  # songs a list offers before the page picks its ten, as names.songs() does


class Facts:
    """Names -> MusicBrainz ids, and ids -> genres and artist listeners, asked in bulk and remembered."""

    def __init__(self, lookup: MetaBrainz):
        self.lookup = lookup
        self.path = EVAL_DIR / "cache" / "listens_facts.pickle"
        self.got = pickle.loads(self.path.read_bytes()) if self.path.exists() else {"song": {}, "genres": {}, "listeners": {}}

    def save(self) -> None:
        self.path.write_bytes(pickle.dumps(self.got))

    def songs(self, names: set[str]) -> None:
        new = sorted(names - self.got["song"].keys())
        for i in range(0, len(new), 50):
            batch = new[i:i + 50]
            asked = [dict(zip(("artist_name", "recording_name"), n.split("\t", 1))) for n in batch]
            for row in self.lookup._get(f"{LISTENBRAINZ}/metadata/lookup/", json={"recordings": asked}):
                name = batch[row["index"]]
                self.got["song"][name] = Song(
                    mbid=row["recording_mbid"], title=row["recording_name"], artist=row["artist_credit_name"],
                    artist_mbid=(row.get("artist_mbids") or [None])[0]) if row.get("recording_mbid") else None
        self.save()

    def about(self, songs: list[Song]) -> None:
        new = sorted({s.mbid for s in songs if s.mbid} - self.got["genres"].keys())
        for i in range(0, len(new), 50):
            batch = new[i:i + 50]
            found = self.lookup._get(f"{LISTENBRAINZ}/metadata/recording/", json={"recording_mbids": batch, "inc": "tag artist"})
            for mbid in batch:
                tags = (found.get(mbid) or {}).get("tag") or {}
                votes: dict[str, float] = defaultdict(float)
                for weight, level in ((2, "recording"), (1, "artist")):  # as MetaBrainz._top_genres
                    for t in tags.get(level) or []:
                        if t.get("genre_mbid"):
                            votes[t["tag"]] += weight * t.get("count", 1)
                artists = ((found.get(mbid) or {}).get("artist") or {}).get("artists") or [{}]
                self.got["genres"][mbid] = (tag_weights(sorted(votes.items(), key=lambda kv: -kv[1])[:6]), artists[0].get("artist_mbid"))
        artists = {a for s in songs if s.mbid for a in [self.got["genres"][s.mbid][1]] if a} - self.got["listeners"].keys()
        for i in range(0, len(artists), 100):
            batch = sorted(artists)[i:i + 100]
            self.got["listeners"].update({a: 0 for a in batch} | self.lookup.artist_listeners(tuple(batch)))
        self.save()

    def genres(self, song: Song) -> dict[str, float]:
        return self.got["genres"].get(song.mbid, ({}, None))[0]

    def listeners(self, song: Song) -> int:
        return self.got["listeners"].get(self.got["genres"].get(song.mbid, ({}, None))[1], 0)


def measure(queries: list[dict], lists: list[list[Song]], facts: Facts) -> dict:
    overlaps, shares, per_song = [], [], []
    for q, songs in zip(queries, lists):
        mine = tag_weights([(g, 1.0) for g in q["genres"].split(";")]) if q.get("genres") else facts.genres(q["song"])
        each = [genre_overlap(mine, g) for s in songs if mine and (g := facts.genres(s))]
        overlaps.append(mean(each))
        shares.append(mean(float(x > 0) for x in each))
        per_song.append(mean(each) or 0.0)
    every = [s for songs in lists for s in songs]
    heard = [n for s in every if (n := facts.listeners(s))]
    return {"answered": sum(map(bool, lists)) / len(lists), "each": len(every) / len(lists), "overlap": mean(overlaps), "share": mean(shares),
            "variety": len({same_song(s) for s in every}) / max(len(every), 1),
            "listeners": statistics.median(heard) if heard else 0, "per_song": per_song}


def difference(a: list[float], b: list[float], rounds: int = 4000) -> tuple[float, float, float]:
    """Mean of b - a over the test songs, with a 95% interval from resampling songs."""
    gaps, rng = [y - x for x, y in zip(a, b)], random.Random(0)
    means = sorted(statistics.fmean(rng.choices(gaps, k=len(gaps))) for _ in range(rounds))
    return statistics.fmean(gaps), means[int(0.025 * rounds)], means[int(0.975 * rounds)]


def rated() -> dict[tuple[str, str], list[dict]]:
    """Every rated suggestion, by the song it was suggested for (the latest rating of each)."""
    db = sqlite3.connect(f"{(DATA_DIR / 'ratings.sqlite3').as_uri()}?mode=ro", uri=True)
    out: dict = defaultdict(dict)
    for song, artist, title, features, rating in db.execute(
            "SELECT r.song, c.artist, c.title, c.features, t.rating FROM ratings t JOIN rounds r ON r.id = t.round_id "
            "JOIN candidates c ON c.round_id = t.round_id AND c.idx = t.idx ORDER BY t.rated"):
        s = json.loads(song)
        out[s["artist"], s["title"]][song_key(artist, title)] = {
            "artist": artist, "title": title, "rating": rating, "now": json.loads(features).get("score") or 0.0}
    db.close()
    return {q: list(c.values()) for q, c in out.items()}


def right_order(groups: list[list[dict]], by: str) -> tuple[float, int]:
    """Of pairs of suggestions for one song that were rated differently, the share put in the rated order."""
    points = pairs = 0
    for group in groups:
        for a in group:
            for b in group:
                if a["rating"] > b["rating"]:
                    pairs += 1
                    points += 1.0 if a[by] > b[by] else 0.5 if a[by] == b[by] else 0.0
    return (points / pairs if pairs else float("nan")), pairs


def order_difference(groups: list[list[dict]], a: str, b: str, rounds: int = 2000) -> tuple[float, float, float]:
    """right_order() of b minus a, with a 95% interval from resampling the songs rated."""
    rng = random.Random(0)
    gaps = []
    for _ in range(rounds):
        some = rng.choices(groups, k=len(groups))
        gaps.append(right_order(some, b)[0] - right_order(some, a)[0])
    gaps = sorted(g for g in gaps if g == g)  # without rounds where nothing was rated differently
    return right_order(groups, b)[0] - right_order(groups, a)[0], gaps[int(0.025 * len(gaps))], gaps[int(0.975 * len(gaps))]


def main() -> None:
    envfile.load()
    counts = PlayedTogether.load(DATA_DIR / "listens" / "played_together.npz")
    names = NameSearch(MetaBrainz(), LastFm())
    cache = DiskCache(EVAL_DIR / "cache" / "lookups.pickle")
    cache_lookups(names, cache)
    facts = Facts(names.lookup)

    sets: dict[str, list[dict]] = {}
    for label, file in (("typical", "name_queries.csv"), ("off-style", "off_style_queries.csv")):
        with (EVAL_DIR / file).open(encoding="utf-8") as f:
            sets[label] = list(csv.DictReader(f))
        for q in sets[label]:
            q["song"] = names.resolve(q["artist"], q["title"], None)
            q["answers"] = {"songs": names.songs(q["song"], K), "style": names.style(q["song"], K), "listenbrainz": names.popular(q["song"], K)}
            q["index"] = counts.find(q["artist"], q["title"])
    groups = rated()
    asked = [{"artist": a, "title": t, "song": names.resolve(a, t, None), "index": counts.find(a, t)} for a, t in groups]
    for q in asked:
        q["answers"] = {"songs": names.songs(q["song"], K), "style": names.style(q["song"], K), "listenbrainz": names.popular(q["song"], K)}
    cache.save()

    def wanted(q: dict, power: float, minimum: int) -> list[tuple[int, float]]:
        return counts.similar(q["index"], power, minimum, DEPTH * 2, own_artist=0) if q["index"] is not None else []

    everyone = [q for queries in sets.values() for q in queries] + asked
    settings = [(p, m) for p in POWERS for m in MINIMUMS]
    facts.songs({str(counts.names[i]) for q in everyone for p, m in settings for i, _ in wanted(q, p, m)})

    def counted(q: dict, power: float, minimum: int) -> list[Song]:
        found = [(facts.got["song"][str(counts.names[i])], score) for i, score in wanted(q, power, minimum)]
        return [replace(s, score=score) for s, score in found if s][:DEPTH]

    def page(q: dict, way: str, setting: tuple | None) -> list[Song]:
        answers = dict(q["answers"])
        if way != "now":
            ours = counted(q, *setting)
            if way == "counted":
                answers = {"songs": ours}
            elif way == "swapped":
                answers["songs"] = ours
            elif way == "filled":
                answers["songs"] = ours + answers["songs"] if len(ours) >= K else answers["songs"] + ours
            else:
                answers["lastfm"] = ours  # the free place next to "songs": fused on equal terms
        merged = names.merge(q["song"], answers, K)
        if way != "now":
            slot = "lastfm" if way == "both" else "songs"
            mine = {same_song(s) for s in ours}
            used[way, setting].append(sum(slot in p.found_by and same_song(p.song) in mine for p in merged) / K)
        return [p.song for p in merged]

    used: dict = defaultdict(list)  # the share of the page's places filled by our list
    runs = [("now", None)] + [(way, s) for way in ("counted", "swapped", "filled", "both") for s in settings]
    shown, ours = {}, {}
    for label, queries in sets.items():
        used.clear()
        for run in runs:
            shown[label, *run] = [page(q, *run) for q in queries]
        ours.update({(label, *run): statistics.fmean(u) for run, u in used.items()})
    facts.about([s for lists in shown.values() for songs in lists for s in songs] + [q["song"] for q in everyone])
    cache.save()
    table = {key: measure(sets[key[0]], lists, facts) for key, lists in shown.items()}

    for (artist, title), candidates in groups.items():
        song = counts.find(artist, title)
        together = dict(zip(*(x.tolist() for x in counts.partners(song)))) if song is not None else {}
        for c in candidates:
            other = counts.find(c["artist"], c["title"])
            for p in POWERS:
                c[p] = together.get(other, 0) / max(int(counts.users[other]), 1) ** p if other is not None else 0.0

    best = {way: max(settings, key=lambda s: table["typical", way, s]["overlap"] or 0) for way in ("counted", "swapped", "filled", "both")} | {"filled": SHIPPED}
    lines = ["# Counting ListenBrainz's listens ourselves", "", "Made by `scripts/evaluate_listens.py`.", ""]
    for label in sets:
        now = table[label, "now", None]
        lines += [f"## {len(sets[label])} {label} songs", "",
                  "| List | Setting | Songs answered | Suggestions each | From our list | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for way, setting in [("now", None)] + list(best.items()):
            row = table[label, way, setting]
            gap = "" if way == "now" else "{:+.1%} ({:+.1%} to {:+.1%})".format(*difference(now["per_song"], row["per_song"]))
            lines.append(f"| {way} | {'' if setting is None else f'power {setting[0]}, {setting[1]}+ people'} | {row['answered']:.0%} | {row['each']:.1f} | {'' if way == 'now' else f'{ours[label, way, setting]:.0%}'} | "
                         f"{row['overlap'] or 0:.0%} | {row['share'] or 0:.0%} | {row['variety']:.0%} | {row['listeners']:,.0f} | {gap} |")
        lines.append("")
    lines += ["## Every setting: genre overlap", "", "| List | Setting | Typical | Off-style |", "|---|---|---|---|"]
    lines += [f"| {way} | power {s[0]}, {s[1]}+ people | {table['typical', way, s]['overlap'] or 0:.1%} | {table['off-style', way, s]['overlap'] or 0:.1%} |"
              for way in best for s in settings]
    score, pairs = right_order(list(groups.values()), "now")
    lines += ["", "## People's own ratings", "", f"{sum(map(len, groups.values()))} rated suggestions for {len(groups)} songs, {pairs} pairs rated differently.", "",
              "| Order | Right way round | Against now (95% interval) |", "|---|---|---|", f"| now | {score:.0%} | |"]
    lines += [f"| counted, power {p} | {right_order(list(groups.values()), p)[0]:.0%} | "
              + "{:+.0%} ({:+.0%} to {:+.0%}) |".format(*order_difference(list(groups.values()), "now", p)) for p in POWERS]
    lines += ["", "Per song (now / counted with power 0.5), people who played it:", ""]
    for (artist, title), c in groups.items():
        song = counts.find(artist, title)
        lines.append(f"- {title} by {artist}: {right_order([c], 'now')[0]:.0%} / {right_order([c], 0.5)[0]:.0%}, "
                     f"{int(counts.users[song]) if song is not None else 0} people, {sum(x[0.0] > 0 for x in c)} of {len(c)} rated songs played with it")
    lines += ["", "## What each suggests", ""]
    for label in sets:
        for i, q in enumerate(sets[label]):
            lines += [f"### {q['title']} by {q['artist']}", ""]
            for way, setting in [("now", None)] + list(best.items()):
                lines.append(f"- **{way}**: " + "; ".join(f"{s.title} by {s.artist}" for s in shown[label, way, setting][i]))
            lines.append("")
    lines += ["## What each suggests for the songs people rated", ""]
    for q in asked:
        lines += [f"### {q['title']} by {q['artist']}", "", f"{len(counted(q, *best['filled']))} songs on our list.", ""]
        for way, setting in [("now", None)] + list(best.items()):
            lines.append(f"- **{way}**: " + "; ".join(f"{s.title} by {s.artist}" for s in page(q, way, setting)))
        lines.append("")
    (EVAL_DIR / "report_listens.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[: lines.index("## What each suggests")]))


if __name__ == "__main__":
    main()
