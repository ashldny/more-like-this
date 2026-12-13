"""Where things are kept. Apart from data.py so the website can use it without loading the audio libraries."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
