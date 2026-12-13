"""Do songs people put in the same playlist make better suggestions than songs played together?

An experiment, not used by the app. First download spotify_playlists.zip (189 MB, CC BY 4.0) from
https://zenodo.org/records/2594557 into data/playlists/, then run:

    uv run python scripts/evaluate_playlists.py

The data: Pichl, Zangerle & Specht, "Towards a Context-Aware Music Recommendation Approach: What is
Hidden in the Playlist Name?" (ICDM Workshops 2015). 12.9 million rows of person (a hash), artist,
song, playlist, collected before 2015 was over: newer songs aren't in it. The playlists came from
Spotify, so check its terms before using this in anything public.

How two songs are compared: how many *people* put both in one playlist (one keen fan counts once),
divided by how many people have the other song at all, to a power (the popularity correction of
PlayedTogether.similar). Playlists by one or two artists are left out: an album saved as a playlist
says nothing about which songs go together. So are very long ones ("Starred", with thousands).

Compared in the same way, and with the same measures, as scripts/evaluate_listens.py:
  now      what the page shows today;
  playlist the playlist list alone;
  swapped  the page with the playlist list in place of ListenBrainz's similar songs;
  both     the page with the two lists together.
The settings are chosen on the typical test songs; the off-style songs check them.
Writes eval/report_playlists.md.
"""

import csv
import io
import pickle
import shutil
import zipfile
from array import array
from dataclasses import replace

import numpy as np
from evaluate_listens import EVAL_DIR, Facts, K, difference, measure, rated, right_order

from more_like_this import envfile
from more_like_this.lastfm import LastFm
from more_like_this.listens import song_key
from more_like_this.metabrainz import MetaBrainz, Song
from more_like_this.name_eval import DiskCache, cache_lookups
from more_like_this.names import OWN_ARTIST, PER_ARTIST, NameSearch
from more_like_this.paths import DATA_DIR

FOLDER = DATA_DIR / "playlists"
POWERS = [0.25, 0.5, 0.75, 1.0]
MINIMUMS = [2, 3, 5]  # people who put both songs in one playlist
LONGEST = [100, 500]  # songs in a playlist
MIN_ARTISTS = 3
DEPTH = 30  # songs the list offers before the page picks its ten, as names.songs() does


def split_row(line: str) -> tuple[str, str, str, str] | None:
    """(person, artist, title, playlist). The file doesn't escape quotes inside names the same way
    everywhere, so this cuts at the "," between fields instead of reading it as a CSV file."""
    parts = line.strip().removeprefix('"').removesuffix('"').split('","')
    if len(parts) < 4:
        return None
    return parts[0], parts[1], '","'.join(parts[2:-1]).replace('""', '"'), parts[-1]


class Playlists:
    """Which songs are in which playlist: entry i says song[i] is in playlist[i]. Sorted by playlist,
    each song once per playlist."""

    def __init__(self, song: np.ndarray, playlist: np.ndarray, owner: np.ndarray, names: list[str]):
        """owner: the person each playlist belongs to. names: "artist<tab>title" of each song."""
        n = len(names)
        once = np.unique(playlist.astype(np.int64) * n + song)
        self.playlist, self.song = once // n, once % n
        self.owner, self.names, self.n = owner, names, n
        self.index: dict[str, int] = {}
        lead: dict[str, int] = {}
        self.artist = np.zeros(n, np.int64)  # lead artist of each song
        for i, name in enumerate(names):
            key = song_key(*name.split("\t", 1))
            self.index.setdefault(key, i)
            self.artist[i] = lead.setdefault(key.split("|")[0], len(lead))
        self.starts = np.searchsorted(self.playlist, np.arange(len(owner) + 1))
        self.length = np.diff(self.starts)
        pairs = np.unique(self.playlist * len(lead) + self.artist[self.song]) // len(lead)
        self.artists = np.bincount(pairs, minlength=len(owner))  # different artists in each playlist
        people = int(owner.max()) + 1
        self.people = np.bincount(np.unique(self.owner[self.playlist] * n + self.song) % n, minlength=n)
        assert people * n < 2**62
        order = np.argsort(self.song, kind="stable")
        self._in, self._from = self.playlist[order], np.searchsorted(self.song[order], np.arange(n + 1))

    @classmethod
    def read(cls, path) -> "Playlists":
        people: dict[str, int] = {}
        lists: dict[tuple[int, str], int] = {}
        songs: dict[str, int] = {}
        known: dict[tuple[str, str], int] = {}
        names: list[str] = []
        song, playlist, owner, bad = array("i"), array("i"), array("i"), 0
        with zipfile.ZipFile(path) as z, z.open("spotify_dataset.csv") as raw:
            lines = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="\n")
            next(lines)
            for line in lines:
                row = split_row(line)
                if not row:
                    bad += 1
                    continue
                person, artist, title, name = row
                s = known.get((artist, title))
                if s is None:
                    key = song_key(artist, title)
                    s = songs.setdefault(key, len(songs)) if key else -1
                    if s == len(names):
                        names.append(f"{artist}\t{title}".replace("\n", " "))
                    known[artist, title] = s
                if s < 0:
                    bad += 1
                    continue
                p = people.setdefault(person, len(people))
                where = lists.setdefault((p, name), len(lists))
                if where == len(owner):
                    owner.append(p)
                song.append(s)
                playlist.append(where)
        print(f"{len(song):,} rows read, {bad:,} unreadable", flush=True)
        return cls(np.frombuffer(song, np.int32), np.frombuffer(playlist, np.int32), np.frombuffer(owner, np.int32).astype(np.int64), names)

    def find(self, artist: str, title: str) -> int | None:
        return self.index.get(song_key(artist, title))

    def together(self, song: int, longest: int) -> np.ndarray:
        """For every song, how many people have it in a playlist with this one."""
        where = self._in[self._from[song]:self._from[song + 1]]
        where = where[(self.length[where] <= longest) & (self.artists[where] >= MIN_ARTISTS)]
        if len(where) == 0:
            return np.zeros(self.n, np.int64)
        others = np.concatenate([self.song[self.starts[p]:self.starts[p + 1]] for p in where])
        owners = np.repeat(self.owner[where], self.length[where])
        counts = np.bincount(np.unique(owners * self.n + others) % self.n, minlength=self.n)
        counts[song] = 0
        return counts

    def similar(self, song: int, power: float, minimum: int, longest: int, k: int) -> list[tuple[int, float]]:
        """The songs that share the most people's playlists with this one, [(song, score)], best first;
        as on the page, at most PER_ARTIST by one artist and OWN_ARTIST by the song's own."""
        counts = self.together(song, longest)
        others = np.flatnonzero(counts >= minimum)
        score = counts[others] / self.people[others] ** power
        out, taken = [], {}
        for i in np.lexsort((-counts[others], -score)):
            artist = int(self.artist[others[i]])
            if taken.get(artist, 0) < (OWN_ARTIST if artist == self.artist[song] else PER_ARTIST):
                taken[artist] = taken.get(artist, 0) + 1
                out.append((int(others[i]), float(score[i])))
                if len(out) == k:
                    break
        return out


def main() -> None:
    envfile.load()
    lists = Playlists.read(FOLDER / "spotify_playlists.zip")
    used = (lists.length <= max(LONGEST)) & (lists.artists >= MIN_ARTISTS)
    facts_line = (f"{len(lists.song):,} songs in playlists: {lists.n:,} different songs, {len(lists.owner):,} playlists "
                  f"({used.sum():,} used) by {len(np.unique(lists.owner)):,} people.")
    print(facts_line, flush=True)

    # Own copies of the caches: scripts/evaluate_listens.py may be running at the same time.
    cache_file = EVAL_DIR / "cache" / "playlists_lookups.pickle"
    if not cache_file.exists():
        shutil.copyfile(EVAL_DIR / "cache" / "lookups.pickle", cache_file)
    names = NameSearch(MetaBrainz(), LastFm())
    cache = DiskCache(cache_file)
    cache_lookups(names, cache)
    facts = Facts(names.lookup)
    facts.path = EVAL_DIR / "cache" / "playlists_facts.pickle"
    if facts.path.exists():
        facts.got = pickle.loads(facts.path.read_bytes())

    sets: dict[str, list[dict]] = {}
    for label, file in (("typical", "name_queries.csv"), ("off-style", "off_style_queries.csv")):
        with (EVAL_DIR / file).open(encoding="utf-8") as f:
            sets[label] = list(csv.DictReader(f))
        for q in sets[label]:
            q["song"] = names.resolve(q["artist"], q["title"], None)
            q["answers"] = {"songs": names.songs(q["song"], K), "style": names.style(q["song"], K), "listenbrainz": names.popular(q["song"], K)}
            q["index"] = lists.find(q["artist"], q["title"])
    cache.save()
    everyone = [q for queries in sets.values() for q in queries]

    settings = [(p, m, n) for p in POWERS for m in MINIMUMS for n in LONGEST]
    wanted = {(id(q), s): lists.similar(q["index"], *s, DEPTH + 10) if q["index"] is not None else [] for q in everyone for s in settings}
    print("looking up the songs' genres", flush=True)
    facts.songs({lists.names[i] for found in wanted.values() for i, _ in found})

    def from_playlists(q: dict, setting: tuple) -> list[Song]:
        found = [(facts.got["song"][lists.names[i]], score) for i, score in wanted[id(q), setting]]
        return [replace(s, score=score) for s, score in found if s][:DEPTH]

    def page(q: dict, way: str, setting: tuple | None) -> list[Song]:
        answers = dict(q["answers"])
        if way == "playlist":
            answers = {"songs": from_playlists(q, setting)}
        elif way == "swapped":
            answers["songs"] = from_playlists(q, setting)
        elif way == "both":
            answers["lastfm"] = from_playlists(q, setting)  # the free place next to "songs": fused on equal terms
        return [p.song for p in names.merge(q["song"], answers, K)]

    ways = ("playlist", "swapped", "both")
    runs = [("now", None)] + [(way, s) for way in ways for s in settings]
    shown = {(label, *run): [page(q, *run) for q in queries] for label, queries in sets.items() for run in runs}
    facts.about([s for per_song in shown.values() for songs in per_song for s in songs] + [q["song"] for q in everyone])
    cache.save()
    table = {key: measure(sets[key[0]], per_song, facts) for key, per_song in shown.items()}
    best = {way: max(settings, key=lambda s: table["typical", way, s]["overlap"] or 0) for way in ways}

    lines = ["# Songs that share playlists", "", "Made by `scripts/evaluate_playlists.py`. " + facts_line, ""]

    def row_of(label: str, way: str, setting: tuple | None, only: list[int] | None = None) -> str:
        queries, per_song, now = sets[label], shown[label, way, setting], table[label, "now", None]
        if only is not None:
            queries, per_song = [queries[i] for i in only], [per_song[i] for i in only]
            now = measure(queries, [shown[label, "now", None][i] for i in only], facts)
        row = measure(queries, per_song, facts)
        gap = "" if way == "now" else "{:+.1%} ({:+.1%} to {:+.1%})".format(*difference(now["per_song"], row["per_song"]))
        name = "" if setting is None else f"power {setting[0]}, {setting[1]}+ people, up to {setting[2]} songs"
        return (f"| {way} | {name} | {row['answered']:.0%} | {row['each']:.1f} | {row['overlap'] or 0:.0%} | {row['share'] or 0:.0%} | "
                f"{row['variety']:.0%} | {row['listeners']:,.0f} | {gap} |")

    head = ["| List | Setting | Songs answered | Suggestions each | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for label, queries in sets.items():
        lines += [f"## {len(queries)} {label} songs", "", *head]
        lines += [row_of(label, way, s) for way, s in [("now", None), *best.items()]]
        known = [i for i in range(len(queries)) if len(shown[label, "playlist", best["playlist"]][i]) >= 5]
        lines += ["", f"Only the {len(known)} songs the playlists have 5 or more suggestions for:", "", *head]
        lines += [row_of(label, way, s, known) for way, s in [("now", None), *best.items()]] + [""]

    lines += ["## Every setting: genre overlap", "", "| List | Setting | Typical | Off-style |", "|---|---|---|---|"]
    lines += [f"| {way} | power {s[0]}, {s[1]}+ people, up to {s[2]} songs | {table['typical', way, s]['overlap'] or 0:.1%} | "
              f"{table['off-style', way, s]['overlap'] or 0:.1%} |" for way in ways for s in settings]

    groups = rated()
    lines += ["", "## Songs rated on the rating page", "", "People who have the song in any playlist, and how many of its rated suggestions share one with it:", ""]
    for (artist, title), candidates in groups.items():
        song = lists.find(artist, title)
        counts = lists.together(song, best["playlist"][2]) if song is not None else None
        for c in candidates:
            other = lists.find(c["artist"], c["title"])
            c["playlist"] = counts[other] / lists.people[other] ** best["playlist"][0] if counts is not None and other is not None else 0.0
        lines.append(f"- {title} by {artist}: {lists.people[song] if song is not None else 0} people; "
                     f"{sum(c['playlist'] > 0 for c in candidates)} of {len(candidates)}")
    covered = [g for g in groups.values() if any(c["playlist"] > 0 for c in g)]
    for text, some in (("all of them", list(groups.values())), ("the ones with playlist data", covered)):
        (a, pairs), (b, _) = right_order(some, "now"), right_order(some, "playlist")
        lines += ["", f"Better-rated suggestion first, {text} ({len(some)} songs, {pairs} pairs): now {a:.0%}, playlists {b:.0%} (50% is guessing)."]

    lines += ["", "## What each suggests", ""]
    for label, queries in sets.items():
        for i, q in enumerate(queries):
            people = int(lists.people[q["index"]]) if q["index"] is not None else 0
            lines += [f"### {q['title']} by {q['artist']} ({q['style']}; {people} people's playlists)", ""]
            for way, setting in [("now", None), *best.items()]:
                score = table[label, way, setting]["per_song"][i]
                lines.append(f"- **{way}** ({score:.0%}): " + "; ".join(f"{s.title} by {s.artist}" for s in shown[label, way, setting][i]))
            lines.append("")
    (EVAL_DIR / "report_playlists.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[: lines.index("## What each suggests")]))


if __name__ == "__main__":
    main()
