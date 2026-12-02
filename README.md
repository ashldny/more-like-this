# More Like This

Type a song, get songs that **sound** like it — with explanations of why they match, and sliders to steer the results ("same vibe, but faster").

Unlike most similar-song tools, which reuse Spotify's or Last.fm's listening data, More Like This uses a machine learning model that listens to the audio itself. Results come from the [Free Music Archive](https://github.com/mdeff/fma), so you discover lesser-known artists instead of the same hits.

## Status

- **Phase 1 done:** [`notebooks/01_first_similar_songs.ipynb`](notebooks/01_first_similar_songs.ipynb) finds similar songs among 1,000 FMA clips using CLAP embeddings (`laion/clap-htsat-unfused`). Nearest neighbours share the query's genre 50.6% of the time (random: 12.5%).
- **Phase 2 done:** [`notebooks/02_evaluate_and_compare.ipynb`](notebooks/02_evaluate_and_compare.ipynb) compares three ways to embed songs on all 8,000 FMA small clips. The honest metric skips neighbours by the query's own artist:

  | Model | Genre precision@10, other artists only | Genre accuracy of a linear probe on unseen artists |
  |---|---|---|
  | MFCC (hand-made features, baseline) | 34.4% | 37.4% |
  | AST (`MIT/ast-finetuned-audioset-10-10-0.4593`) | **52.8%** | **58.5%** |
  | CLAP (`laion/clap-htsat-unfused`) | 51.4% | 58.3% |

  AST's lead is small but real (bootstrap 95% interval +0.8 to +1.9 points). CLAP stays the default for now because it also understands text; microphone robustness (Phase 4) decides.

## Roadmap

| Phase | Goal |
|---|---|
| 0 | Setup: Python environment, GPU check, download FMA data |
| 1 | Notebook: turn songs into embeddings with a pretrained audio model, find nearest neighbours, listen to the results |
| 2 | Evaluate: measure result quality (e.g. genre agreement), compare audio models |
| 3 | Scale to FMA medium (25k songs) with a FAISS index |
| 4 | Backend API (FastAPI): upload a song or let it listen through the microphone → similar songs ([why not links?](docs/query-input.md)) |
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

For notebook 02, embed all 8,000 clips with each model (~10–30 min each):

```powershell
uv run python scripts/embed_fma.py --model mfcc --per-genre 0
uv run python scripts/embed_fma.py --model ast --per-genre 0
uv run python scripts/embed_fma.py --model clap --per-genre 0
```

Run the tests with `uv run pytest`.

In VS Code you can open the notebook directly; pick the `.venv` Python as the kernel.

## Data

FMA audio and metadata are downloaded into `data/` (not committed to git). The FMA dataset is released under its own terms; individual tracks carry Creative Commons licenses — see the [FMA repository](https://github.com/mdeff/fma).
