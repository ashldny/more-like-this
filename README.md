<p align="center">
  <img src="docs/images/header.png" alt="More Like This: name a song you love, or paste its link, and get well-known songs its listeners also play." width="640">
</p>

Name a song you love, or paste its Spotify, YouTube or Apple Music link, and get well-known songs its listeners also play, with the reason each one is there. Every suggestion plays a 30-second preview and links to Spotify, YouTube and Apple Music.

Suggestions come from what people listen to, not from what the songs sound like. [ListenBrainz](https://listenbrainz.org) knows which songs, and which artists, people play in the same listening sessions. Your answers ("fits", "doesn't fit") train the model that puts the suggestions in order.

![Songs like "Jolene": Take Me Home, Country Roads; The Gambler; Wild World; You're So Vain; Ain't No Sunshine, each with the reason it was suggested](docs/images/search.png)

## What's in it

| Page | What it does |
|---|---|
| **Search** (`/`) | Type a song (suggestions appear as you type) or paste a link. You get 10 suggestions, then "Show 10 more". Each one has its album cover, its genres in common with your song, and why it's there. "More like this" starts again from any suggestion. |
| **Song map** (`/map`) | 25,438 famous songs as points of light in 3D, joined to their 3 closest matches. Close means "the same people play these", not "these sound alike". Pick a song to hear it and see its ten matches. |
| **Rating page** (`/rate`) | Pick a song you know, or let the page pick from a pool of 569 well-known songs in 15 genre families. Rate about 20 suggestions: fits, sort of, or doesn't fit. These answers are how the app is measured and trained. |
| **Ratings dashboard** (`/admin`) | Private. Every rating, the genres rated, progress per day, whether the app is getting better, and which kinds of music need more ratings. See [The private dashboard](#the-private-dashboard). |

![The song map: famous songs coloured by genre family, with Metal, Rock, Folk and Country, Indie and Alternative, Electronic, Pop and Hip-Hop in regions of their own](docs/images/map.jpg)

## How the suggestions are made

1. **Find the song.** [MusicBrainz](https://musicbrainz.org) identifies it, and ListenBrainz play counts put the original above covers ([`metabrainz.py`](src/more_like_this/metabrainz.py)). Pasted links are read through each site's public link preview ([`links.py`](src/more_like_this/links.py)).
2. **Gather candidates from listening data** ([`names.py`](src/more_like_this/names.py)):
   - ListenBrainz's *similar recordings*: people who play this song also play these. This is the best list measured.
   - Its *similar artists'* most played songs. They fill only the places the song's own list can't.
   - *Own style*: a song outside its artist's usual style ("Get Lucky" is disco, not Daft Punk's house) also gets well-known songs of that style.
3. **Correct for popularity.** Hits are played next to everything, so each candidate's count is divided by its artist's listeners to the power 0.75 ("lift"). This raised the genre overlap of shown suggestions from 56% to 62%, and their variety from 65% to 85%.
4. **Merge and cap.** The lists are merged with *reciprocal rank fusion*. Each artist gets at most 2 places, and the song's own artist gets at most 1.
5. **Order with ratings.** A ranker ([`ranking.py`](src/more_like_this/ranking.py)) learns from the rating page's answers, using what the app knew about each suggestion: its rank in each list, its listeners, and how it sounds according to [AcousticBrainz](https://acousticbrainz.org) ([`acousticbrainz.py`](src/more_like_this/acousticbrainz.py)). `MLT_RANKER=interleave` mixes its picks with the hand-set order to compare them on real use. `MLT_RANKER=on` switches it on.

Results stream in as each source answers (server-sent events), usually within 2 to 4 seconds. Covers come from the [Cover Art Archive](https://coverartarchive.org), and the server keeps a copy of each ([`covers.py`](src/more_like_this/covers.py)).

## How good it is

The rating page shows the page's top 10 plus 10 songs ranked just below it. They're shuffled, and it doesn't say which list found each one. So the answers measure both what people see and what the current order leaves out. So far (848 ratings, 66 songs, 2 raters):

- **The top 10 fits 36% of the time** (±4 points). Across every answer, 36% are "fits" and 28% "sort of".
- **Songs just below the top 10 fit 31% of the time** (±6). So the current order only helps a little, which is what the ranker is meant to fix.
- **Order score (NDCG@10): 0.66**, where 1 would mean the best-rated songs always came first.

Measurements without ratings use *genre overlap*: how much of the song's genre mix a suggestion shares, on two test sets of 30 typical and 21 off-style songs ([`eval/`](eval)). Each change above was kept only if it helped there. The reports in `eval/` list every suggestion. Every evaluation, sweep and training run is logged to `eval/runs.jsonl`.

Ideas that were tested and *not* kept, with their reports:

- re-ranking by how songs sound, using AcousticBrainz ([report](eval/report_acousticbrainz.md));
- counting ListenBrainz's raw listens ourselves ([report](eval/report_listens.md));
- songs that share playlists ([report](eval/report_playlists.md)).

## The private dashboard

![The ratings dashboard: 848 ratings so far, split into doesn't fit, sort of and fits, with tiles for songs looked up, ratings per day and streaks](docs/images/admin.png)

`/admin` summarises every rating:

- **Overview:** totals and the split of answers.
- **Quality:** is the app getting better? The top-10 fit share and order score round by round, with a 10-round average, for each version of the suggestion settings.
- **Activity:** ratings per day, the running total, and ratings by hour and weekday.
- **Genres:** the spread of genres rated, and how often each genre family fits. Click a family to filter the song table.
- **Lists:** how often each list's suggestions fit, and fit by place on the page.
- **Rate next:** the genre families with the fewest songs, with links that open the rating page on a well-known song from them.
- **Every song:** each song and suggestion rated. Click one to see every round it was in.

You can also download every rating as a CSV.

![The quality section: top-10 fit round by round with a rolling average, and a table by settings version](docs/images/admin-quality.png)

**Who can open it.** The page itself is public (and hidden from search engines), but its numbers are not:

- **On your own computer**, with no `MLT_ADMIN_TOKEN` set, the numbers are shown only to the computer the server runs on: open http://127.0.0.1:8000/admin.
- **On a server**, set `MLT_ADMIN_TOKEN` to a long random key. Then every request must carry it, including your own. Open `https://<your-site>/admin` and paste the key once; the browser keeps it.

To make a key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

The dashboard code is [`dashboard.py`](src/more_like_this/dashboard.py) (the numbers) and [`admin.py`](src/more_like_this/admin.py) (the pages and the key check).

## Running it

Requires [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
uv run uvicorn more_like_this.api:app
```

Then open http://127.0.0.1:8000. A server only needs `uv sync --no-default-groups`, about 30 small packages. The default also installs the scripts' and notebooks' tools.

The song map needs its data first. Gathering it takes about three quarters of an hour of polite requests, and it carries on where it stopped. Then lay it out:

```powershell
uv run python scripts/gather_songs.py
uv run --with umap-learn python scripts/build_map.py
```

### Settings

Put settings in a git-ignored `.env` file in the project folder, one `NAME=value` per line, or set them in the terminal.

| Setting | What it's for |
|---|---|
| `MLT_USER_AGENT` | Your app's name and a contact. MusicBrainz and ListenBrainz want this before you run the app for other people. Example: `MyApp/0.1 ( https://example.com/contact )`. |
| `MLT_LISTENBRAINZ_TOKEN` | A free token from https://listenbrainz.org/settings/. Without it, fewer well-known songs are shown. |
| `MLT_ADMIN_TOKEN` | The key for `/admin` on a server (see above). |
| `MLT_RATINGS_DB` | Where ratings and logged searches are saved. Default: `data/ratings.sqlite3`. |
| `MLT_RANKER`, `MLT_RANKER_FILE` | `off`, `on` or `interleave`, and the trained ranker (default `data/ranker.pkl`). |
| `MLT_LASTFM_KEY` | Optional. Adds Last.fm's similar tracks as a source (non-commercial use only). |

Searches on the main page are logged under a random id the browser makes up, with what was played or opened, to train the ranker. Nothing is logged when the browser sends Global Privacy Control or Do Not Track.

### Training on your ratings

[docs/training-guide.md](docs/training-guide.md) is the routine, from the first rating to switching on a trained model. In short:

```powershell
uv run python scripts/ratings_baseline.py     # how good the page's own order is, with 95% intervals
uv run python scripts/train_ranker.py --save  # train and save a ranker (needs 15 rated songs)
uv run python scripts/error_analysis.py       # the worst mistakes, to decide what to change next
```

Run the tests with `uv run pytest`.

## Project layout

```
src/more_like_this/
  api.py            the web server (FastAPI): pages, search, ratings
  names.py          name search: candidate lists, lift, merging
  metabrainz.py     MusicBrainz and ListenBrainz requests
  ranking.py        the ranker trained on ratings
  ratings.py        the ratings database
  pool.py           the rating page's pool of well-known songs
  songmap.py        the song map's data
  dashboard.py      the private dashboard's numbers
  admin.py          the private dashboard's pages and key check
  web/              the public pages (plain HTML, CSS and JavaScript)
  admin_page/       the dashboard page
scripts/            evaluations, sweeps, training and the map's data
eval/               test songs, reports and the run log
notebooks/          06 popularity bias, 08 what the ratings hold
tests/
```

## Where it started

The project began with a model that listened to the audio itself. AST and CLAP embeddings searched 24,980 lesser-known songs from the [Free Music Archive](https://github.com/mdeff/fma), and you could upload a song and get songs that sound like it. That search left the website on 2026-12-13 to keep the site about one thing. Its code, notebooks 01 to 05 and 07, and the scripts that downloaded and embedded the archive were removed from the repository then. They're all in git history at commit `e55e3bd`.

## Data and licences

- ListenBrainz and MusicBrainz data: CC0 (public domain).
- AcousticBrainz: CC0.
- Cover Art Archive images: their owners' copyright, shown as album art.
- Previews: from the iTunes Search API, played in the page.

The app keeps its data, covers and ratings in `data/`, which git ignores.
