"""Answers from outside services, saved on disk so they aren't asked for again.

The same popular artists and songs keep coming up, and who plays what changes slowly: an answer is
used for FRESH_DAYS without asking, and after that only when the service can't be reached. Without
this, every restart of the app would start from nothing.
"""

import hashlib
import json
import sqlite3
import threading
import time
import zlib
from pathlib import Path

from .paths import DATA_DIR

SAVED_FILE = DATA_DIR / "lookups.sqlite3"
FRESH_DAYS = 14
KEEP_DAYS = 90
DAY = 24 * 60 * 60


class SavedAnswers:
    """Safe to use from several threads. A file that can't be read or written only costs speed."""

    def __init__(self, path: Path | str = SAVED_FILE, clock=time.time):
        self.clock = clock
        self.lock = threading.Lock()
        self.db = None
        try:
            if path != ":memory:":
                Path(path).parent.mkdir(parents=True, exist_ok=True)
            self.db = sqlite3.connect(path, check_same_thread=False, timeout=2)
            with self.db:
                self.db.execute("CREATE TABLE IF NOT EXISTS answers (key TEXT PRIMARY KEY, saved REAL, answer BLOB)")
                self.db.execute("DELETE FROM answers WHERE saved < ?", (clock() - KEEP_DAYS * DAY,))
        except (OSError, sqlite3.Error):
            self.db = None

    @staticmethod
    def key(url: str, params: dict | None, body: object) -> str:
        return hashlib.sha256(json.dumps([url, params, body], sort_keys=True).encode()).hexdigest()

    def get(self, key: str, any_age: bool = False) -> tuple[object] | None:
        """(answer,), or None when there isn't one saved (or only one that's too old)."""
        if self.db is None:
            return None
        try:
            with self.lock:
                row = self.db.execute("SELECT saved, answer FROM answers WHERE key = ?", (key,)).fetchone()
            if row is None or (not any_age and row[0] < self.clock() - FRESH_DAYS * DAY):
                return None
            return (json.loads(zlib.decompress(row[1])),)
        except (sqlite3.Error, zlib.error, ValueError):
            return None

    def put(self, key: str, answer: object) -> None:
        if self.db is None:
            return
        packed = zlib.compress(json.dumps(answer, separators=(",", ":")).encode())
        try:
            with self.lock, self.db:
                self.db.execute("INSERT OR REPLACE INTO answers VALUES (?, ?, ?)", (key, self.clock(), packed))
        except sqlite3.Error:
            pass

    def close(self) -> None:
        if self.db is not None:
            with self.lock:
                self.db.close()
                self.db = None
