// The rating page: pick a song you know, then say whether each song in a round fits with it.
// The server makes the round (the main page's suggestions plus a few each list ranks just below
// them, shuffled) and saves every rating as soon as it's clicked. See ratings.py.

import {
  browserId, coverButton, getJson, leadSong, nameCell, previewOf, ratingButtons, sendRating, setCover, setHeading, showLead,
  songDetails, songLinks, stopPlaying,
} from "./shared.js";
import { setUpSearch } from "./search.js";

const $ = (id) => document.getElementById(id);
const input = $("q");
const goButton = $("go");
const surprise = $("surprise");
const redo = $("redo");
const againNote = $("again-note");
const earlierNote = $("earlier-note");
const fresh = $("fresh");
const choices = $("choices");
const choiceList = $("choice-list");
const statusLine = $("status");
const round = $("round");
const roundTitle = $("round-title");
const lead = $("lead");
const list = $("list");
const progress = $("progress");
const again = $("again");

const RATINGS = [[2, "Fits"], [1, "Sort of"], [0, "Doesn't fit"]];
const TRIES = 4; // picked songs without suggestions to pass over before giving up
const JSON_BODY = { "Content-Type": "application/json" };

const rater = browserId(); // so the same person can change their ratings; not who they are

let current = null; // { round, song, ratings: Map(index -> rating) }

function say(message, { error = false } = {}) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", error);
}

function setBusy(busy) {
  goButton.disabled = busy;
  surprise.disabled = busy;
  redo.disabled = busy;
  fresh.disabled = busy;
  $("mine").querySelectorAll("button").forEach((b) => (b.disabled = busy));
  choiceList.querySelectorAll("button").forEach((b) => (b.disabled = busy));
}

// ---------------------------------------------------------------------------
// Picking the song

// The search box (search.js, the same as the main page's): a chosen song starts a round.
setUpSearch({ onPick: (song) => startRound(song), say, setBusy });

// A well-known song from the pool (pool.py), from the kind of music this rater has rated least. A
// song can turn out to have no suggestions: then another one.
surprise.addEventListener("click", async () => {
  for (let i = 0; i < TRIES; i++) {
    let song;
    setBusy(true);
    try {
      song = await getJson("/ratings/pick", { method: "POST", headers: JSON_BODY, body: JSON.stringify({ rater }) });
    } catch (e) {
      return say(e.message, { error: true });
    } finally {
      setBusy(false);
    }
    input.value = `${song.title} ${song.artist}`;
    const problem = await startRound(song);
    if (problem?.status !== 404) return; // it worked, or something's wrong that another song won't fix
  }
  say("The last few songs had no suggestions to rate. Try again, or type one.", { error: true });
});

redo.addEventListener("click", async () => {
  setBusy(true);
  choices.hidden = true;
  stopPlaying();
  try {
    showRound(await getJson("/ratings/rounds/again", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rater }),
    }), { repeat: true });
  } catch (e) {
    say(e.message, { error: true });
  } finally {
    setBusy(false);
  }
});

again.addEventListener("click", () => {
  stopPlaying();
  round.hidden = true;
  input.value = "";
  say("");
  input.focus();
  window.scrollTo({ top: 0 });
});

fresh.addEventListener("click", () => startRound(current.song, { anew: true }));

// ---------------------------------------------------------------------------
// Your ratings: how many, and how many of each kind of music in the pool

const count = (n, one, many = `${one}s`) => `${n.toLocaleString("en")} ${n === 1 ? one : many}`;

// Answers can arrive out of order: only the latest question's counts.
let asked = 0;
async function refreshProgress() {
  const mark = ++asked;
  try {
    const got = await getJson(`/ratings/progress?${new URLSearchParams({ rater })}`);
    if (mark === asked) showProgress(got);
  } catch (e) {
    // The rest of the page works without it, and the next rating tries again. A server that doesn't
    // know the address at all was started before this page was updated.
    if (e.status === 404) say("Your totals aren’t showing because the app is still running an older version. Stop it and start it again.", { error: true });
  }
}

function showProgress({ totals, training, needed, families }) {
  $("total-songs").textContent = totals.songs.toLocaleString("en");
  $("total-ratings").textContent = count(totals.ratings, "rating");
  $("total-again").textContent = totals.again.toLocaleString("en");
  $("total-again-ratings").textContent = count(totals.again_ratings, "rating");
  $("mine-count").textContent = training < needed
    ? `${training} of ${needed} songs towards training the model`
    : `${training} songs to train the model on`;
  $("mine-count").title = "About 3 in 10 songs are kept for a fair final test, so they don't count towards training.";
  $("families").hidden = !families.length;
  $("family-list").replaceChildren(...families.map(({ family, rated, songs }) => {
    const li = document.createElement("li");
    const name = document.createElement("span");
    name.textContent = family;
    const bar = document.createElement("span");
    bar.className = "family-bar";
    bar.style.setProperty("--done", `${(100 * rated) / songs}%`);
    const figure = document.createElement("span");
    figure.className = "family-figure";
    figure.textContent = `${rated} of ${songs}`;
    li.append(name, bar, figure);
    return li;
  }));
  $("mine").hidden = false;
}

// Have the next pick looked up while this song is being rated, so that picking it is quick. Only a
// head start: nothing depends on it.
function prepareNext() {
  fetch("/ratings/prepare", { method: "POST", headers: JSON_BODY, body: JSON.stringify({ rater }) }).catch(() => {});
}

// ---------------------------------------------------------------------------
// A round

// A song rated before comes back with its ratings, unless `anew`. Returns what went wrong, if
// anything did: { status, message }.
async function startRound(song, { anew = false } = {}) {
  setBusy(true);
  choices.hidden = true;
  stopPlaying();
  say(`Finding songs to rate for “${song.title}”. This takes a few seconds…`);
  try {
    const body = { rater, fresh: anew, ...(song.mbid ? { mbid: song.mbid } : { artist: song.artist, title: song.title }) };
    const made = await getJson("/ratings/rounds", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    showRound(made);
    prepareNext();
  } catch (e) {
    say(e.message, { error: true });
    return e;
  } finally {
    setBusy(false);
    refreshProgress();
  }
}

function showRound(made, { repeat = false } = {}) {
  const given = new Map(Object.entries(made.ratings ?? {}).map(([index, rating]) => [Number(index), rating]));
  current = { round: made.round, song: made.song, ratings: given };
  $("families").open = false;
  setHeading(roundTitle, { kind: repeat ? "Again: songs for" : "Songs for", title: made.song.title, artist: made.song.artist });
  againNote.hidden = !repeat;
  earlierNote.hidden = !given.size;
  $("earlier-text").textContent = given.size < made.candidates.length
    ? "You started on this song before. Your answers are still here, so you can carry on."
    : "You’ve already rated this song. These are your answers, and you can still change them.";
  lead.querySelector(".row-problem")?.remove();
  const top = leadSong(lead, made.song);
  showLead(lead, top);
  const rows = made.candidates.map(row);
  list.replaceChildren(...rows);
  addCovers([made.song, ...made.candidates], [top.play, ...rows.map((li) => li.querySelector(".play"))]);
  updateProgress();
  round.hidden = false;
  say("");
  roundTitle.focus();
}

// Covers only, to recognise the songs by: genres would hint at an answer.
async function addCovers(songs, buttons) {
  const details = await songDetails(songs);
  songs.forEach((s, i) => setCover(buttons[i], details.get(s.mbid?.toLowerCase())?.artwork));
}

function row(song) {
  const li = document.createElement("li");
  li.className = "rate-row";
  const play = coverButton(li, `Play a preview of “${song.title}” by ${song.artist}`,
    async () => (await previewOf(song)).url);

  const { youtube } = songLinks(song);

  const mine = current;
  const verdict = ratingButtons(li, {
    label: `Does “${song.title}” fit?`,
    answers: RATINGS,
    rating: mine.ratings.get(song.index) ?? null,
    save: (rating) => sendRating(mine.round, song.index, rating).then(refreshProgress),
    changed: (rating) => setRating(mine, song.index, rating),
  });
  li.append(play, nameCell(song.title, song.artist), youtube, verdict);
  return li;
}

function setRating(round_, index, rating) {
  if (rating === null) round_.ratings.delete(index);
  else round_.ratings.set(index, rating);
  if (round_ === current) updateProgress();
}

function updateProgress() {
  const total = list.children.length;
  const done = current.ratings.size;
  progress.textContent = done === total
    ? `All ${total} rated. Thank you!`
    : `${done} of ${total} rated. Each one is saved as you go.`;
  again.classList.toggle("quiet", done < total);
}

// ---------------------------------------------------------------------------

// Opened as /rate?mbid=…&title=…&artist=… (the dashboard's "Rate next" links): rate that song straight away.
function songFromAddress() {
  const params = new URLSearchParams(location.search);
  const mbid = params.get("mbid");
  if (!mbid || !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(mbid)) return null;
  return { mbid: mbid.toLowerCase(), title: params.get("title") || "this song", artist: params.get("artist") || "" };
}

const linked = songFromAddress();
if (linked) {
  history.replaceState(null, "", location.pathname); // a reload shouldn't start it again
  input.value = `${linked.title} ${linked.artist}`.trim();
  startRound(linked);
} else {
  refreshProgress();
  prepareNext();
}
