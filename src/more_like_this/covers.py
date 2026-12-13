"""Album covers kept on this server, so only the first person to see one waits for it.

Covers come from the Cover Art Archive, which is free but slow: about 3 seconds each, and up to a
minute when it's busy. The page asks this server for a cover (GET /covers/...):
  - kept here already: it's sent at once, and browsers may keep it for a year;
  - not yet: the browser is sent on to the archive (CoverStore.address), and the server fetches
    its own copy meanwhile, for next time.
Making the browser wait here instead would block the page: browsers open about six connections to
one site, so a few slow covers would also hold up searches and ratings.

Covers are kept in data/covers (git-ignored), or MLT_COVERS_DIR: about 25 KB each, at most
MAX_COVERS of them. Past that, the ones not shown for longest go first.
"""

import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

from .metabrainz import DEFAULT_USER_AGENT
from .paths import DATA_DIR

COVER_ART = "https://coverartarchive.org/release"
MAX_COVERS = 20_000  # about 500 MB
MAX_BYTES = 1_000_000  # a 250-pixel cover is far smaller: anything bigger isn't one
RETRY_AFTER = 600  # seconds before asking again for a cover that couldn't be fetched
JPEG = b"\xff\xd8\xff"  # how every JPEG file starts


def default_dir() -> Path:
    return Path(os.environ.get("MLT_COVERS_DIR") or DATA_DIR / "covers")


class CoverStore:
    def __init__(self, folder: Path | None = None, client: httpx.Client | None = None, limit: int = MAX_COVERS):
        self.folder = Path(folder or default_dir())
        self.http = client or httpx.Client(
            headers={"User-Agent": os.environ.get("MLT_USER_AGENT", DEFAULT_USER_AGENT)},
            timeout=60, follow_redirects=True)
        self.limit = limit
        self.workers = ThreadPoolExecutor(4, thread_name_prefix="covers")  # a few at a time: it's a free service
        self.lock = threading.Lock()
        self.fetching: set[Path] = set()
        self.failed: dict[Path, float] = {}  # when fetching it last failed

    @staticmethod
    def address(release: str, cover: int) -> str:
        """Where the archive has this cover, 250 pixels wide."""
        return f"{COVER_ART}/{release}/{cover}-250.jpg"

    def get(self, release: str, cover: int) -> Path | None:
        """The cover's file, or None when it isn't here yet: then it's being fetched."""
        path = self.folder / f"{release}-{cover}.jpg"
        if path.exists():
            try:
                os.utime(path)  # shown just now: kept longest (see _prune)
            except OSError:
                pass
            return path
        with self.lock:
            tried = self.failed.get(path)
            if path not in self.fetching and (tried is None or time.monotonic() - tried > RETRY_AFTER):
                self.fetching.add(path)
                self.workers.submit(self._fetch, self.address(release, cover), path)
        return None

    def _fetch(self, address: str, path: Path) -> None:
        saved = False
        try:
            answer = self.http.get(address)
            answer.raise_for_status()
            if answer.content.startswith(JPEG) and len(answer.content) <= MAX_BYTES:
                self.folder.mkdir(parents=True, exist_ok=True)
                part = path.with_suffix(".part")
                part.write_bytes(answer.content)
                part.replace(path)  # in one step, so nobody is ever sent half a picture
                saved = True
                self._prune()
        except (httpx.HTTPError, OSError, RuntimeError):  # RuntimeError: the client closed as the app stopped
            pass  # browsers still get it from the archive
        finally:
            with self.lock:
                self.fetching.discard(path)
                if saved:
                    self.failed.pop(path, None)
                else:
                    self.failed[path] = time.monotonic()

    def _prune(self) -> None:
        """Over the limit: drop the tenth not shown for longest, so this doesn't run on every save."""
        with self.lock:
            kept = list(self.folder.glob("*.jpg"))
            if len(kept) <= self.limit:
                return
            kept.sort(key=lambda p: p.stat().st_mtime)
            for path in kept[:len(kept) - self.limit + self.limit // 10]:
                try:
                    path.unlink()
                except OSError:
                    pass  # being sent right now (Windows): next time

    def close(self) -> None:
        self.workers.shutdown(wait=False, cancel_futures=True)
        self.http.close()
