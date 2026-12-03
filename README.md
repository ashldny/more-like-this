# More Like This

Name a song or upload one, and get songs like it, with an explanation of why each one matches.

Results mix two kinds of songs. **Well-known songs** come from what people listen to: [Last.fm](https://www.last.fm) knows which songs are played together, and [ListenBrainz](https://listenbrainz.org) which artists. **Lesser-known songs** come from the [Free Music Archive](https://github.com/mdeff/fma), found by a machine learning model that listens to the audio itself, so you also discover artists that listening data never surfaces.

## Status

- **Phase 1 done:** [`notebooks/01_first_similar_songs.ipynb`](notebooks/01_first_similar_songs.ipynb) finds similar songs among 1,000 FMA clips using CLAP embeddings (`laion/clap-htsat-unfused`). Nearest neighbours share the query's genre 50.6% of the time (random: 12.5%).
- **Phase 2 done:** [`notebooks/02_evaluate_and_compare.ipynb`](notebooks/02_evaluate_and_compare.ipynb) compares three ways to embed songs on all 8,000 FMA small clips. The honest metric skips neighbours by the query's own artist:

  | Model | Genre precision@10, other artists only | Genre accuracy of a linear probe on unseen artists |
  |---|---|---|
  | MFCC (hand-made features, baseline) | 34.4% | 37.4% |
  | AST (`MIT/ast-finetuned-audioset-10-10-0.4593`) | **52.8%** | **58.5%** |
  | CLAP (`laion/clap-htsat-unfused`) | 51.4% | 58.3% |

  AST's lead is small but real (bootstrap 95% interval +0.8 to +1.9 points). CLAP also understands text, so microphone robustness (Phase 4) decides which one the app uses.
- **Phase 3 done:** [`notebooks/03_scaling_up_with_faiss.ipynb`](notebooks/03_scaling_up_with_faiss.ipynb) moves to FMA medium (24,980 songs, 16 unbalanced genres) and a [FAISS](https://github.com/facebookresearch/faiss) search index. Findings:
  - The bigger catalog helped the big genres (Rock and Electronic: ~58% → ~75%) and hurt the small ones, whose neighbours get crowded out by Rock and Electronic: a lesson in **class imbalance**.
  - Exact search over 25,000 songs takes ~1 ms; HNSW (approximate) finds 99.5% of the true neighbours several times faster, which only starts to matter around a million songs. The app uses exact search.
- **Phase 4 done:** a FastAPI backend ([`api.py`](src/more_like_this/api.py)): upload a song, get similar songs, with at most 2 per artist; search takes ~0.5 s. [`notebooks/04_microphone_robustness.ipynb`](notebooks/04_microphone_robustness.ipynb) simulates phone recordings (small speaker, room echo, background noise) of 800 songs. AST copes far better than CLAP: in a quiet room it still finds the original song in its top 10 for 62% of songs, CLAP for 18%. **Audio search switches to AST.**
- **Phase 5 done:** the web page, served by the API at http://127.0.0.1:8000. Upload a song (it draws its spectrogram), then play the results and dig deeper with "More like this". An early version could also listen through the microphone; it was dropped as too much work for what it added (notebook 04 stays as the study that picked AST).
- **Phase 6 done:** explainable matches ([`tags.py`](src/more_like_this/tags.py)). AST was trained to tag 527 [AudioSet](https://research.google.com/audioset/) sounds, so its own classifier turns every song into tag probabilities ("acoustic guitar", "rapping", "sad music"…). The page says what it heard in your song, and under each result which sounds both share: a tag counts only when a song has it clearly more than a typical catalog song, so "music" never shows up as a reason.
  - **Search by name** ([`metabrainz.py`](src/more_like_this/metabrainz.py), [`names.py`](src/more_like_this/names.py)): type a song, pick it from [MusicBrainz](https://musicbrainz.org) results (ListenBrainz play counts put the original above covers), and get well-known songs that its listeners also play, mixed with archive songs that have its genres. MusicBrainz genres ("dream pop", "slowcore") are mapped to AST's genre tags by a plain keyword table ([`genres.py`](src/more_like_this/genres.py)). The two lists are merged with *reciprocal rank fusion*. Free; a free ListenBrainz token gives the full list of well-known songs. See [docs/query-input.md](docs/query-input.md) for the terms.
  - **Ideas borrowed from [ilovethattrack.app](https://ilovethattrack.app):** suggestions while you type, from the free iTunes Search API, asked by the browser directly (it also fixes searches MusicBrainz got wrong: "karma police" now finds Radiohead first). Pasted Spotify, YouTube and Apple Music links, read through each site's public link preview ([`links.py`](src/more_like_this/links.py)); only the song's name is read, and only those sites are asked. Song-level "people who play this also play" from Last.fm ([`lastfm.py`](src/more_like_this/lastfm.py), needs a free API key). Results stream in as each source answers (server-sent events on `/songs/like/stream`): archive songs show up after about 2 seconds, ListenBrainz's after 4 to 15. Well-known songs play a 30-second Apple Music preview in the page.
  - **Vibe sliders, the study:** [`notebooks/05_vibe_sliders.ipynb`](notebooks/05_vibe_sliders.ipynb). AST's mood tags are rare and move together ("happy" and "sad" rise together), so they make weak sliders. Instead a *linear probe* learns each vibe from the embeddings, using the Echo Nest scores that come with FMA (energy, valence, acousticness, instrumentalness) as teacher and judge, split by artist. Spearman correlation with Echo Nest on unseen artists, probe vs hand-picked tags: energy 0.85 vs 0.75, valence 0.64 vs 0.45, acousticness 0.80 vs 0.34, instrumentalness 0.54 vs 0.33. A probe is a direction in embedding space, so "similarity + strength × vibe" is the same as searching from the song moved along it: re-ranking and steering are one idea. Plan for the app: sliders from −2 to +2, a step worth 0.05 of similarity, re-ranking the 200 most similar songs. At ±2 that moves Echo Nest's scores by about 0.15 (on 0 to 1) while results stay in the song's genre about as often as before. The notebook saves the directions to `embeddings/fma_medium_ast_vibes.npz`.
  - **Vibe sliders, in the app** ([`vibes.py`](src/more_like_this/vibes.py)): energy and mood sliders above the results, with sound (acoustic or electronic) and voices (singing or instrumental) behind "More sliders", since energy and acousticness overlap. Every response carries a `pool` of the 200 archive songs closest to the query, each with its vibe scores, so the page re-sorts them itself and a slider moves instantly, without asking the server again (`GET /vibes` describes the sum). Well-known songs have no audio here, so they keep their places; for a song picked by name, its archive songs (matched by genre) are put on the same scale as similarities before the sliders add to them. `/tracks/{id}/similar` now answers `{results, pool}` instead of a plain list.
  - **Links instead of stored audio:** well-known songs link to Spotify, YouTube and Apple Music searches; archive songs link to their own page on freemusicarchive.org (`page_url`, checked by [`scripts/check_fma_links.py`](scripts/check_fma_links.py)), so an online version won't need to host the 24 GB of clips.

## Roadmap

| Phase | Goal |
|---|---|
| 0 | Setup: Python environment, GPU check, download FMA data |
| 1 | Notebook: turn songs into embeddings with a pretrained audio model, find nearest neighbours, listen to the results |
| 2 | Evaluate: measure result quality (e.g. genre agreement), compare audio models |
| 3 | Scale to FMA medium (25k songs) with a FAISS index |
| 4 | Backend API (FastAPI): upload a song → similar songs ([why not links?](docs/query-input.md)) |
| 5 | Web front end |
| 6 | Explainable matches, search by name, vibe sliders |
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

For the vibe sliders, run [`notebooks/05_vibe_sliders.ipynb`](notebooks/05_vibe_sliders.ipynb) once (a minute or two): it saves `embeddings/fma_medium_ast_vibes.npz`. Without that file the app works, without sliders.

Each archive song links to its page on freemusicarchive.org, where it plays in full and credits the artist. The dataset's links are from 2017 and about 1 in 8 has since gone (35 of 40 checked by hand still worked). Check them all once (under an hour: it reads FMA's sitemap and only opens the pages the sitemap doesn't list); songs whose page is gone then link to their artist's page, or to nothing:

```powershell
uv run python scripts/check_fma_links.py
```

Start the app, then open http://127.0.0.1:8000 (or http://127.0.0.1:8000/docs for the raw API):

```powershell
uv run uvicorn more_like_this.api:app
```

Searching by name asks MusicBrainz and ListenBrainz, which want every app to say who it is. Before running the app for other people, set `MLT_USER_AGENT` to your app's name and a contact, for example `$env:MLT_USER_AGENT = "MyApp/0.1 ( https://example.com/contact )"`.

ListenBrainz needs a free account token to list an artist's top songs (without it, fewer well-known songs are shown). Copy yours from https://listenbrainz.org/settings/ and set it in the terminal that runs the app, never in a file in this repo: `$env:MLT_LISTENBRAINZ_TOKEN = "..."`.

Last.fm's song-by-song suggestions need a free API key: create one at https://www.last.fm/api/account/create (only the application name is required) and set it the same way: `$env:MLT_LASTFM_KEY = "..."`. Without it the app works, with ListenBrainz and the archive only. Last.fm data may only be used non-commercially.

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
