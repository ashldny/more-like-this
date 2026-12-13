# Training the suggestions on your own taste

This guide is the routine for one person who rates their own suggestions, from the first rating to
switching on a trained model. It follows six habits that teams with accurate models share. This
project now has each of them built in:

| Habit | What's built | What you do |
|---|---|---|
| 1. Labels from ratings *and* from use | The rating page (`/rate`). Searches on the main page are logged with what you play, open and follow ([`feedback.py`](../src/more_like_this/feedback.py)). | Rate a few rounds a day, and use the app normally. |
| 2. Check how good the labels are | "Rate one again" brings a round back after 3 days. `ratings_baseline.py` reports how often you agree with yourself. | Rate about one round in five again. |
| 3. Honest testing | Every song is put in *dev* (70%) or a locked *test* set (30%), always the same way ([`ranking.py`](../src/more_like_this/ranking.py)). | Make every decision from dev numbers. Look at test numbers only at milestones. |
| 4. Error analysis | [`scripts/error_analysis.py`](../scripts/error_analysis.py) lists the worst mistakes and the weak kinds of suggestion. | Read it weekly and change one thing. |
| 5. A small model on top of big pretrained knowledge | The ranker learns from facts the big sources already give: ListenBrainz's listening data, and AcousticBrainz's measurements of how songs sound. It never learns music from scratch. | Nothing, beyond training it. |
| 6. A ranker, tried on real use, with exploration | [`scripts/train_ranker.py`](../scripts/train_ranker.py) `--save`; `MLT_RANKER=interleave` mixes its picks with the page's picks. One search in five shows a song from further down. | Train, compare it live, and switch it on when it wins. |
| 7. Every run logged | Each evaluation, sweep and training run adds its settings, data and results to `eval/runs.jsonl` ([`runlog.py`](../src/more_like_this/runlog.py)). [`scripts/compare_runs.py`](../scripts/compare_runs.py) puts two side by side. | Add `--note "what you changed"` to a run. Compare runs instead of remembering numbers. |

Each command below runs in PowerShell from the project folder.

---

## Start the app

```powershell
uv run uvicorn more_like_this.api:app
```

Open http://127.0.0.1:8000 for the app and http://127.0.0.1:8000/rate for the rating page. Ratings and logged
searches go to `data/ratings.sqlite3`. Git ignores that file, so back it up now and then: it holds your labels.

## Every day: rate (10 to 15 minutes)

Rate two or three rounds. A round is one song you know, with about 20 songs the app might suggest for it, in
shuffled order.

**Decide what "fits" means once, and stick to it.** Write it down. For example: *"Fits: I'd be happy if it came on
right after. Sort of: fine, but not what I'd pick. Doesn't fit: I'd skip it."* Labels stay useful only if the
same song gets the same answer next month. The usual reason models stop improving is a moving definition, not a
weak algorithm.

Tips that make the labels better:

- **Play the preview when you're unsure.** Don't rate a song from its name alone.
- **Leave a song unrated if you can't judge it.** A guess is worse than no label.
- **Use "Sort of" for real middle cases,** not as a polite "no".
- **Vary the songs you pick.** Mix genres and eras, and include songs where you expect the app to do badly. If you
  only rate easy songs, the numbers will flatter it.
- **Use "Pick one for me".** It offers a well-known song from the kind of music you've rated least, so your
  ratings cover every genre, not just the ones you listen to most. Skip a song you don't know: press it again.
  "By kind of music" under your totals shows how many of each you've rated. Opening a rated song brings your
  answers back; "Get new suggestions instead" starts a second round, which is only worth it after the app's
  suggestions have changed.

## Every few days: rate one again

On the rating page, click **rate one again**. It brings back a round you rated at least 3 days ago, reshuffled.
Rate it fresh, without trying to remember your old answers. Aim for about one round in five.

Why bother? With one rater there's no second person to agree or disagree with. Your agreement with yourself
is the best a model of your taste can ever do. If you give the same song a different answer 30% of the time,
no model will be right more than about 70% of the time. Past that point, more training only fits noise.

`ratings_baseline.py` reports it under **Do you agree with yourself?**:

- **Same rating:** how often both answers match exactly. 70% or more is good for a 3-point scale.
- **Weighted kappa:** the same idea, corrected for chance. Above 0.6 is good, and below 0.4 means your
  definition is drifting. Re-read it and tighten it.
- **Drift:** whether you got stricter (below 0) or kinder (above 0) the second time. Some drift is normal, but a
  big one means your taste or your scale moved.

When a friend wants to help, have them rate rounds too. `ratings_baseline.py` reports their agreement with you
under **Do people agree?**.

## Just use the app

When you search on the main page, your browser sends its random id, and the server saves:

- the search and all 30 suggestions, with what the app knew about each one;
- what you did with them: which songs you played and for how long, which links you opened (Apple Music, YouTube,
  Spotify), and which songs you followed with **More like this**;
- the order you saw;
- **thumbs up** (it fits) or **thumbs down** (it doesn't), when you click one next to a suggestion.

**Click a thumb** whenever you have an opinion. It means "this fits with the song I searched for", not "I like this
song". It takes one click, and clicking again takes it back.
These ratings train the ranker at 0.8 of a rating page rating, but they never judge it. You saw the app's order when
you made them, and you only rated the songs you felt strongly about. The rating page shuffles the songs and asks
about all of them, so it stays the fair test. An answer also replaces any guess from plays for that song.

The rest become **implicit labels** ([`feedback.py`](../src/more_like_this/feedback.py)):

| What you did | Label |
|---|---|
| Opened a link, clicked "More like this", or played 20 seconds or to the end | probably fits (2) |
| Played 5 to 20 seconds | maybe (1) |
| Stopped before 5 seconds, or skipped over it to play a song further down | probably not (0) |
| Stopped before 5 seconds to play your own song again and compare | no label (comparing isn't disliking) |
| Nothing, and it was below everything you touched | no label (you may never have seen it) |

They cost you nothing, but they're weaker than ratings in two ways:

- **They're noisy.** You might stop a song because the phone rang.
- **They're biased by position.** People play what's on top *because* it's on top. Training only on clicks
  teaches a model to copy the current order. So implicit labels count half as much as a rating in training, and
  models are always *judged* on ratings only.

**Exploration** fights the position bias. In one logged search in five, the 10th place holds a song from places
11 to 30. If you sometimes see an odd one at the bottom, that's deliberate. Without it, the app never learns
whether a song it ranks low is actually better.

Nothing is logged when your browser has Global Privacy Control or Do Not Track switched on. Check your browser
settings if you want your own use counted.

## Every week: check where you stand

### 1. The baseline: how good is the app today?

```powershell
uv run python scripts/ratings_baseline.py
```

On dev songs, this reports the page's top 10:

- **Rated "fits":** the share of the top 10 you rated "fits". This is the number to watch.
- **NDCG@10:** 1 means your best-rated songs came first. A round includes 10 songs from just below the top 10 (4 before 2026-12-13), so
  a low NDCG can also mean good songs were left out.

Each is shown next to a **random order**, the floor. The numbers in brackets are a 95% interval. When two
intervals overlap a lot, the difference isn't real yet. Expect wide intervals until you have a few hundred
ratings.

### 2. Error analysis: where does it go wrong?

```powershell
uv run python scripts/error_analysis.py --out eval/error_analysis.md
```

Read the mistakes themselves, not just the averages:

- **Placed in the top 3, but doesn't fit:** the most visible failures. What do they have in common?
- **Fits, but the page left it out:** good songs the order missed.
- **By kind of suggestion:** which list found the songs, how well known they are, and how alike they sound. Look
  for a large group far below the rest.
- **What a model trained on your other songs gets most wrong:** suggestions a model rated highly that you didn't
  like. Ask what it *couldn't know*. That's a missing feature.

Then pick **one** pattern and act on it. For example, your first 56 ratings already show that songs found
only through "similar artists" fit 5% of the time, against 46% for "similar songs". That points at
`ARTIST_OFFSET` in [`names.py`](../src/more_like_this/names.py), or at letting the ranker learn it. Change one
thing at a time and note the date: each new round saves the settings it was made with.

The second half of the report reads your logged searches:

- **Position bias:** how fast plays fall with the place on the page.
- **Exploration:** whether explored songs (from places 11 to 30) do as well as the song normally in 10th place.
  If they do, the order is leaving good songs out.
- **Interleaving:** see below.

## When you have about 15 dev songs: train a ranker

That's about 25 to 30 rated rounds, since 30% of songs are held out. Until then, `train_ranker.py` says how many
more you need.

```powershell
uv run python scripts/train_ranker.py
```

This trains two models on dev songs, each judged on songs it never saw (5-fold cross-validation by song):

- **Logistic regression:** simple, and its weights show what it learned.
- **Gradient-boosted trees:** can find combinations, but need more data.

The report shows each model next to the page on the same rounds. Look at **Model − page**: only when the whole
interval is above 0 is the model really better. The weights table shows what drives "fits" for you. With your
own ratings, the vibe weights describe your taste: for example, *energetic +0.8* means you like livelier
songs than the lists suggest.

Then try adding the plays and clicks:

```powershell
uv run python scripts/train_ranker.py --implicit
```

Keep `--implicit` only if it improves **Model − page**. Implicit labels sometimes hurt, by teaching the page's
own position bias.

When a model beats the page on dev, save it:

```powershell
uv run python scripts/train_ranker.py --save
```

Add `--implicit` if it helped, and `--model boosted` if the trees did better. The model goes to
`data/ranker.pkl`. It's trained on every dev song and never on test songs.

## Try it on real use: interleaving

A model that wins offline can still lose on real use. Before trusting it, compare the two live:

```powershell
$env:MLT_RANKER = "interleave"
```

```powershell
uv run uvicorn more_like_this.api:app
```

http://127.0.0.1:8000/health now shows `"ranker": "interleave"`. Each logged search shows the page's picks and the
model's picks mixed together: they take turns, and a coin decides who goes first. You won't see which is which.
Use the app normally, and **click a thumb** on the suggestions you have an opinion about. A search counts as a win
for whichever side's songs got more thumbs up, after taking away its thumbs down. Plays, opened links and "More like
this" don't count here: if you try every suggestion, you play the good ones and the bad ones alike. A search with no
thumb on it isn't counted at all.

After a week or two, look at the **Interleaving** section of `error_analysis.py`. It gives the wins and the chance
of a split this uneven if both orders were equally good (a sign test). Wait for about 30 searches where you
clicked a thumb. Then:

- **The model wins clearly** (chance below 0.05): switch it on for every search:

  ```powershell
  $env:MLT_RANKER = "on"
  ```

- **The page wins:** keep the hand-set order (`$env:MLT_RANKER = "off"`). Read the error analysis's "most wrong"
  list to see what the model is missing.
- **No clear winner:** keep interleaving, or keep the simpler hand-set order.

Retrain about every 100 new ratings, and always after a change to the model's features. If the saved model no
longer fits the code, the app warns and uses the hand-set order until you run `--save` again.

## Every run is logged: compare instead of remembering

`ratings_baseline.py`, `error_analysis.py`, `train_ranker.py`, `evaluate_names.py` and the three `sweep_*.py`
scripts each add one line to `eval/runs.jsonl` when they finish: when it ran, the code it ran (git commit, and a
fingerprint that changes when the code does), its options, the `names.py` settings, what data it used (how many
ratings and songs), and every number in its report, with the 95% range where there is one. Only numbers and
settings go in, never ratings or ids, and the file stays on your computer.

Say what a run is for, so you can find it later:

```powershell
uv run python scripts/train_ranker.py --note "after lowering ARTIST_OFFSET"
```

Then list the runs, or put two side by side:

```powershell
uv run python scripts/compare_runs.py
```

```powershell
uv run python scripts/compare_runs.py -1 --script train_ranker
```

The second compares the latest `train_ranker` run with the one before it. Name runs by part of their id (the
date and time) or by place from the end (`-1`, `-2`), and add `--only ndcg` to show only some results. It first
lists **what changed** (code, options, settings, data), then each result for both runs with the change. When two
runs' ranges overlap a lot, the difference may not be real yet.

`MLT_RUN_LOG` moves the log to another file, or switches it off with `MLT_RUN_LOG=off`.

## Rarely: the locked test set

Every decision above uses dev songs only. The test songs are for an honest final number at milestones, for
example before showing the app to other people:

```powershell
uv run python scripts/ratings_baseline.py --test
```

```powershell
uv run python scripts/train_ranker.py --test
```

Write the date and the numbers in a log, such as `eval/test_log.md`. Don't tune against these numbers. Each time
you look at them and then change something, the test set stops being a fair test. Once per milestone is fine;
once per change is not.

## How many labels is enough?

| You have | What it's good for |
|---|---|
| About 100 ratings | Broad patterns in the error analysis (like the "similar artists" one) |
| About 300 ratings (30 rounds) | Baseline intervals narrow enough to tell settings apart |
| 15 dev songs | Training a ranker for the first time |
| 50 songs rated twice | A steady self-agreement number |
| About 30 interleaved searches with a thumb | A first verdict on the model against the page |

## What's kept, and privacy

- A random id your browser makes up (in its local storage), never a name, account or IP address.
- Your ratings, and your searches with what you played, opened and followed.
- Nothing is logged when the browser sends Global Privacy Control or Do Not Track. The main page's footer says
  so.

It all lives in `data/ratings.sqlite3` on your computer. Before other people use the app, put a short privacy
note on the page and decide how long to keep their searches. Their plays will also mix into the implicit labels.
To train on your taste alone, filter rows to your own id.

## Glossary

- **Label:** the answer a model learns from, such as "fits".
- **Implicit label:** a label guessed from behaviour (plays, clicks) instead of asked for.
- **Dev / test split:** dev songs are for choosing and tuning; test songs are for a final, untouched check.
- **Cross-validation by song:** train on some songs, judge on others, and rotate, so the model is always judged
  on songs it hasn't seen.
- **95% interval:** the range the true number is likely in, given how few songs were rated. It comes from
  resampling whole songs ("cluster bootstrap").
- **NDCG@10:** how close the top 10 comes to the best possible order, from 0 to 1.
- **Kappa:** agreement corrected for chance: 0 is chance, 1 is perfect.
- **Position bias:** acting on a song because of where it is, not what it is.
- **Exploration:** sometimes showing a song the order wouldn't, so the app can learn about it.
- **Interleaving:** mixing two orders on one page, and crediting each side with what gets picked.
