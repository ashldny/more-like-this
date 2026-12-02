"""Download and unzip the Free Music Archive (FMA) dataset.

Downloads into data/raw/ and extracts into data/. Safe to re-run: finished
downloads are skipped and interrupted ones resume where they stopped.

Run with:  uv run python scripts/download_fma.py            (metadata + small, ~8 GB)
           uv run python scripts/download_fma.py medium     (metadata + medium, ~22 GB)

fma_medium.zip is not extracted: the code reads songs straight out of the zip,
so the 22 GB of audio is stored only once.

Source and checksums: https://github.com/mdeff/fma
"""

import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

import requests
from tqdm import tqdm

BASE_URL = "https://os.unil.cloud.switch.ch/fma/"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"
KEEP_ZIPPED = {"fma_medium.zip"}
SPARE = 2 * 1024**3  # leave at least 2 GB free on the disk

# SHA-1 checksums published in the FMA README (some files have two published versions).
CHECKSUMS = {
    "fma_metadata.zip": {"f0df49ffe5f2a6008d7dc83c6915b31835dfe733"},
    "fma_small.zip": {"ade154f733639d52e35e32f5593efe5be76c6d70", "e731a5d56a5625f7b7f770923ee32922374e2cbf"},
    "fma_medium.zip": {"c67b69ea232021025fca9231fc1c7c1a063ab50b", "fe23d6f2a400821ed1271ded6bcd530b7a8ea551"},
}


def download(name: str) -> Path:
    """Download one zip into data/raw/, resuming a partial download if there is one."""
    target = RAW_DIR / name
    partial = target.with_suffix(".zip.part")
    if target.exists():
        print(f"{name}: already downloaded")
        return target

    done = partial.stat().st_size if partial.exists() else 0
    headers = {"Range": f"bytes={done}-"} if done else {}
    with requests.get(BASE_URL + name, headers=headers, stream=True, timeout=60) as r:
        if r.status_code == 200:  # server ignored the Range header: start over
            done = 0
        elif r.status_code != 206:
            r.raise_for_status()
        remaining = int(r.headers.get("Content-Length", 0))
        free = shutil.disk_usage(RAW_DIR).free
        if remaining + SPARE > free:
            raise SystemExit(
                f"{name}: needs {(remaining + SPARE) / 1024**3:.1f} GB free (download + 2 GB spare), "
                f"but the disk only has {free / 1024**3:.1f} GB. Free some space and run again."
            )
        total = done + remaining
        with open(partial, "ab" if done else "wb") as f, tqdm(
            total=total, initial=done, unit="B", unit_scale=True, desc=name, mininterval=20
        ) as bar:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
                bar.update(len(chunk))

    partial.rename(target)
    return target


def verify(path: Path) -> None:
    """Check the file against the published SHA-1, so a corrupt download is caught now."""
    sha1 = hashlib.sha1()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            sha1.update(block)
    if sha1.hexdigest() not in CHECKSUMS[path.name]:
        raise SystemExit(f"{path.name}: checksum mismatch - delete it and run again")
    print(f"{path.name}: checksum OK")


def extract(path: Path) -> None:
    if path.name in KEEP_ZIPPED:
        print(f"{path.name}: kept zipped (songs are read straight from the zip)")
        return
    folder = DATA_DIR / path.stem
    if folder.exists():
        print(f"{path.name}: already extracted to data/{path.stem}/")
        return
    print(f"{path.name}: extracting...")
    with zipfile.ZipFile(path) as z:
        z.extractall(DATA_DIR)
    print(f"{path.name}: extracted to data/{path.stem}/")


def main() -> None:
    size = sys.argv[1] if len(sys.argv) > 1 else "small"
    if size not in ("small", "medium"):
        raise SystemExit("usage: download_fma.py [small|medium]")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("fma_metadata.zip", f"fma_{size}.zip"):
        if name not in KEEP_ZIPPED and (DATA_DIR / Path(name).stem).exists():
            print(f"{name}: already extracted to data/{Path(name).stem}/")
            continue
        path = download(name)
        verify(path)
        extract(path)
    print("All done.")


if __name__ == "__main__":
    main()
