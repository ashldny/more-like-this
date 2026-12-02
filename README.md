# More Like This

Type a song, get songs that **sound** like it — with explanations of why they match, and sliders to steer the results ("same vibe, but faster").

Unlike most similar-song tools, which reuse Spotify's or Last.fm's listening data, More Like This uses a machine learning model that listens to the audio itself. Results come from the [Free Music Archive](https://github.com/mdeff/fma), so you discover lesser-known artists instead of the same hits.

## Status

Phase 1 done: [`notebooks/01_first_similar_songs.ipynb`](notebooks/01_first_similar_songs.ipynb) finds similar songs among 1,000 FMA clips using CLAP embeddings (`laion/clap-htsat-unfused`). Nearest neighbours share the query's genre 50.6% of the time (random: 12.5%).

## Roadmap

| Phase | Goal |
|---|---|
| 0 | Setup: Python environment, GPU check, download FMA data |
| 1 | Notebook: turn songs into embeddings with a pretrained audio model, find nearest neighbours, listen to the results |
| 2 | Evaluate: measure result quality (e.g. genre agreement), compare audio models |
| 3 | Scale to FMA medium (25k songs) with a FAISS index |
| 4 | Backend API (FastAPI): upload a song, or give a Spotify/YouTube link or song name → 30 s preview → similar songs |
| 5 | Web front end |
| 6 | Explainable matches and vibe sliders |
| 7 | Deploy |

## Setup

Requires [uv](https://docs.astral.sh/uv/) and an NVIDIA GPU (CPU works, just slower).

```powershell
uv sync
uv run python scripts/check_gpu.py
uv run python scripts/download_fma.py
uv run python scripts/embed_fma.py      # 1,000 clips, ~3 min on a GPU
uv run jupyter lab                      # then open notebooks/01_first_similar_songs.ipynb
```

In VS Code you can open the notebook directly; pick the `.venv` Python as the kernel.

## Data

FMA audio and metadata are downloaded into `data/` (not committed to git). The FMA dataset is released under its own terms; individual tracks carry Creative Commons licenses — see the [FMA repository](https://github.com/mdeff/fma).
