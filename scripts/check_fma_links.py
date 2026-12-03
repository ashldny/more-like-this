"""Check which archive songs still have a page on freemusicarchive.org, and save each song's best link.

Run with:  uv run python scripts/check_fma_links.py            (FMA medium, a few hours, can be resumed)
           uv run python scripts/check_fma_links.py --subset small

The FMA dataset (2017) gives every song a page address. Most still work and play the
full song, but some songs have since been taken down. For each song this script keeps:
  - "song":   its own page, if it still exists;
  - "artist": otherwise the artist's page, if that still exists;
  - "none":   otherwise no link.

To ask the site as little as possible, it first reads FMA's sitemap (the list of pages
the site publishes for search engines, about 200 files) and only opens the pages of
songs the sitemap doesn't list. Some sitemap files come back empty, so a song missing
from it isn't assumed to be gone. Pages are opened one at a time, about one a second.

Output: data/fma_<subset>_links.csv (track_id, url, kind), loaded by data.load_links.
Progress is saved as it goes, so an interrupted run picks up where it stopped.
"""

import argparse
import csv
import re
import time
from urllib.parse import unquote

import httpx
import pandas as pd

from more_like_this.data import DATA_DIR, METADATA_DIR, SUBSETS, links_path, load_tracks

SITEMAP = "https://files.freemusicarchive.org/storage-freemusicarchive-org/sitemaps/sitemap.xml"
USER_AGENT = "song-search-dev/0.1 ( development )"
PAUSE = 1.0  # seconds between requests to the site


def key(url: str) -> str:
    """One spelling per page: "http://freemusicarchive.org/music/A/B/C/" -> "/music/a/b/c"."""
    path = re.sub(r"^https?://[^/]+", "", unquote(url.strip()))
    return path.rstrip("/").lower()


def https(url: str) -> str:
    return re.sub(r"^http://", "https://", url.strip())


def sitemap_pages(client: httpx.Client) -> set[str]:
    """Every song page FMA's sitemap lists (as keys)."""
    index = client.get(SITEMAP).text
    parts = [u for u in re.findall(r"<loc>([^<]+)</loc>", index) if ".tracks." in u]
    pages: set[str] = set()
    empty = 0
    for i, url in enumerate(parts, 1):
        text = client.get(url).text.replace("\0", "")
        found = re.findall(r"<loc>([^<]+)</loc>", text)
        empty += not found
        pages.update(key(u) for u in found)
        print(f"\rsitemap {i}/{len(parts)}: {len(pages):,} song pages ({empty} files empty)", end="", flush=True)
        time.sleep(PAUSE / 2)
    print()
    return pages


def page_exists(client: httpx.Client, url: str) -> bool:
    for attempt in range(3):
        try:
            r = client.get(url)
        except httpx.HTTPError:
            time.sleep(5 * (attempt + 1))
            continue
        finally:
            time.sleep(PAUSE)
        if r.status_code in (429, 500, 502, 503, 504):  # busy: wait and try again
            time.sleep(10 * (attempt + 1))
            continue
        return r.status_code == 200 and "Page not found" not in r.text[:3000]
    return False  # unreachable after three tries: treat as gone


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subset", choices=SUBSETS, default="medium")
    args = parser.parse_args()

    ids = load_tracks(args.subset).index
    raw = pd.read_csv(METADATA_DIR / "raw_tracks.csv", usecols=["track_id", "track_url", "artist_url"],
                      index_col=0).reindex(ids)

    progress = DATA_DIR / f"fma_{args.subset}_links.progress.csv"
    done: dict[int, tuple[str, str]] = {}
    if progress.exists():
        for row in csv.DictReader(progress.open(encoding="utf-8")):
            done[int(row["track_id"])] = (row["url"], row["kind"])
        print(f"resuming: {len(done):,} songs already checked")

    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30, follow_redirects=True) as client:
        listed = sitemap_pages(client)
        artists: dict[str, bool] = {}
        new_file = not progress.exists()
        with progress.open("a", newline="", encoding="utf-8") as f:
            out = csv.writer(f)
            if new_file:
                out.writerow(["track_id", "url", "kind"])
            todo = [t for t in ids if t not in done]
            opened = 0
            for i, tid in enumerate(todo, 1):
                song_url, artist_url = raw.at[tid, "track_url"], raw.at[tid, "artist_url"]
                url, kind = "", "none"
                if isinstance(song_url, str) and song_url:
                    song_url = https(song_url)
                    if key(song_url) in listed:
                        url, kind = song_url, "song"
                    else:
                        opened += 1
                        if page_exists(client, song_url):
                            url, kind = song_url, "song"
                if kind == "none" and isinstance(artist_url, str) and artist_url:
                    artist_url = https(artist_url)
                    if artist_url not in artists:
                        opened += 1
                        artists[artist_url] = key(artist_url) in listed or page_exists(client, artist_url)
                    if artists[artist_url]:
                        url, kind = artist_url, "artist"
                done[tid] = (url, kind)
                out.writerow([tid, url, kind])
                if i % 50 == 0 or i == len(todo):
                    f.flush()
                    print(f"\r{i:,}/{len(todo):,} checked, {opened:,} pages opened", end="", flush=True)
        print()

    links = pd.DataFrame([(t, *done[t]) for t in ids], columns=["track_id", "url", "kind"])
    links.to_csv(links_path(args.subset), index=False)
    print(links.kind.value_counts().to_string())
    print(f"saved {links_path(args.subset)}")


if __name__ == "__main__":
    main()
