"""Settings from a .env file, for secrets like MLT_LISTENBRAINZ_TOKEN.

The project's .env (ignored by git, so secrets never get committed) holds lines like
    MLT_LISTENBRAINZ_TOKEN=abc123
load() copies them into the environment. A setting that's already in the environment
wins, and a missing file is fine: the app then runs without those settings.
"""

import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def load(path: Path = ENV_FILE) -> list[str]:
    """Read KEY=value lines (blank lines and # comments skipped); returns the names set."""
    if not path.is_file():
        return []
    loaded = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]  # KEY="value" works too
        if key and key not in os.environ:
            os.environ[key] = value
            loaded.append(key)
    return loaded
