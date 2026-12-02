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
- **Phase 3 done:** [`notebooks/03_scaling_up_with_faiss.ipynb`](notebooks/03_scaling_up_with_faiss.ipynb) moves to FMA medium (24,980 songs, 16 unbalanced genres) and a [FAISS](https://github.com/facebookresearch/faiss) search index. Findings:
  - The bigger catalog helped the big genres (Rock and Electronic: ~58% → ~75%) and hurt the small ones, whose neighbours get crowded out by Rock and Electronic: a lesson in **class imbalance**.
  - Exact search over 25,000 songs takes ~1 ms; HNSW (approximate) finds 99.5% of the true neighbours several times faster, which only starts to matter around a million songs. The app uses exact search.
- **Phase 4 done:** a FastAPI backend ([`api.py`](src/more_like_this/api.py)): upload a song, get similar songs, with at most 2 per artist; search takes ~0.5 s. [`notebooks/04_microphone_robustness.ipynb`](notebooks/04_microphone_robustness.ipynb) simulates phone recordings (small speaker, room echo, background noise) of 800 songs. AST copes far better than CLAP: in a quiet room it still finds the original song in its top 10 for 62% of songs, CLAP for 18%. **Audio search switches to AST.**
- **Phase 5 in progress:** the web page, served by the API at http://127.0.0.1:8000. Let it listen through the microphone for 15 seconds (drawing a live spectrogram) or upload a song, then play the results and dig deeper with "More like this".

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

For notebook 03 and the app, download FMA medium (22 GB, kept zipped: songs are read straight from the zip), embed it (~70 min) and build the search index:

```powershell
uv run python scripts/download_fma.py medium
uv run python scripts/embed_fma.py --subset medium --model ast --per-genre 0
uv run python scripts/build_index.py --model ast
```

Start the app, then open http://127.0.0.1:8000 (or http://127.0.0.1:8000/docs for the raw API):

```powershell
uv run uvicorn more_like_this.api:app
```

For notebook 04, embed simulated microphone recordings with each model (~25 min in total):

```powershell
uv run python scripts/mic_robustness.py --model clap
uv run python scripts/mic_robustness.py --model ast
uv run python scripts/mic_robustness.py --model mfcc
```

Run the tests with `uv run pytest`.

In VS Code you can open the notebook directly; pick the `.venv` Python as the kernel.

## Data

FMA audio and metadata are downloaded into `data/` (not committed to git). The FMA dataset is released under its own terms; individual tracks carry Creative Commons licenses — see the [FMA repository](https://github.com/mdeff/fma).
