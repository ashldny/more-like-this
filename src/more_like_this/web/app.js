// More Like This: name a song and see well-known songs like it.
//
// Suggestions come from iTunes while you type, or paste a Spotify, YouTube or Apple Music link.
// The server then asks ListenBrainz (songs played around this one, and artists played around its
// artist) and streams the merged list as each answers.

import {
  HEADPHONES, REDDIT, THUMB_DOWN, THUMB_UP, browserId, coverButton, getJson, leadSong, link, logEvents, logging, nameCell, nowPlaying, plain,
  previewOf, ratingButtons, sendRating, setCover, setHeading, showLead, songDetails, songLinks, span, stopPlaying,
} from "./shared.js";
import { setUpSearch } from "./search.js";

const RESULTS = 10;

const $ = (id) => document.getElementById(id);
const goButton = $("go");
const choices = $("choices");
const choiceList = $("choice-list");
const statusLine = $("status");
const results = $("results");
const resultsTitle = $("results-title");
const lead = $("lead");
const resultsAbout = $("results-about");
const resultsNote = $("results-note");
const resultsElsewhere = $("results-elsewhere");
const list = $("list");
const backButton = $("back");
const showMoreButton = $("show-more");

// ---------------------------------------------------------------------------
// Status line and busy state

function say(message, { error = false } = {}) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", error);
}

function setBusy(busy) {
  goButton.disabled = busy;
  choiceList.querySelectorAll("button").forEach((b) => (b.disabled = busy));
}

// The search box (search.js, shared with the rating page): a chosen song shows songs like it.
setUpSearch({ onPick: (song) => songsLike(song, { first: true }), say, setBusy });

// ---------------------------------------------------------------------------
// Songs like a named song. The server streams each ListenBrainz list as it answers, but the
// page shows the list once, when every list is in, so rows don't jump around while you read.
// If that takes longer than SETTLE_MS, what has arrived is shown, and later songs are only
// ever added below it.

const SETTLE_MS = 8000;
let stream = null; // the one search running; a new one stops it
let settleTimer;

function songsLike(song, { first = false } = {}) {
  stream?.close();
  clearTimeout(settleTimer);
  choices.hidden = true;
  say(""); // the results area says what's happening from here on

  const params = new URLSearchParams({ k: RESULTS });
  if (song.artist && song.title) {
    params.set("artist", song.artist);
    params.set("title", song.title);
  } else {
    params.set("mbid", song.mbid);
  }
  // The stream gets the browser's random id so the server saves this search, to learn from what's
  // played and opened (see logShown and songRow). The one-piece fallback below isn't saved.
  const streamParams = new URLSearchParams(params);
  if (logging) streamParams.set("visitor", browserId());
  const view = {
    heading: headingFor(song), tracks: [], query: song, artwork: song.artwork, loading: true,
    note: `Asking ListenBrainz what people play with “${song.title}”…`,
  };
  if (first) firstResults = view;
  show(view, { nested: !first });

  const source = new EventSource(`/songs/like/stream?${streamParams}`);
  stream = source;
  let latest = null; // the newest update
  let waitedLong = false; // SETTLE_MS has passed: show songs as soon as there are any
  let revealed = false; // shown before every list was in

  const redraw = () => current === view && render(view);
  // The details line waits for the song's genres (they arrive a moment after the song is found),
  // so it's written once instead of growing while it's being read.
  const header = (body, final = false) => {
    view.query = body.song;
    view.heading = headingFor(body.song);
    if (final || body.song.genres?.length) view.about = released(body.song);
  };
  const finish = (body, note = "") => {
    clearTimeout(settleTimer);
    header(body, true);
    // Songs added with "Show more" stay: a last update (with how songs sound) only adds to them.
    view.tracks = revealed || view.extra ? appendNew(view.tracks, body.results) : body.results;
    view.more = body.more ?? [];
    view.loading = false;
    view.error = !view.tracks.length || Boolean(note);
    view.note = note || (view.tracks.length ? "" :
      `Not enough people have logged plays of “${body.song.title}” on ListenBrainz to suggest songs like it. ` +
      "Try another version of it.");
    redraw();
    addDetails(view);
  };
  const fail = (message) => {
    clearTimeout(settleTimer);
    view.loading = false;
    view.error = true;
    view.note = message;
    redraw();
  };

  const reveal = () => {
    revealed = true;
    view.tracks = latest.results;
    view.note = "Still asking ListenBrainz: a few more songs may appear below.";
    addDetails(view);
  };
  settleTimer = setTimeout(() => {
    waitedLong = true;
    if (stream !== source || !latest?.results.length) return;
    reveal();
    redraw();
  }, SETTLE_MS);

  source.addEventListener("update", (e) => {
    if (stream !== source) return;
    latest = JSON.parse(e.data);
    if (!latest.waiting_for.length) return finish(latest);
    header(latest);
    if (revealed) view.tracks = appendNew(view.tracks, latest.results);
    else if (waitedLong && latest.results.length) reveal();
    redraw();
  });
  // The saved search: its id and each song's index, for logging what's done with them.
  source.addEventListener("search", (e) => {
    if (stream !== source) return;
    const body = JSON.parse(e.data);
    view.search = { id: body.search, index: new Map(body.songs.map((s) => [songKey(s), s.index])) };
    if (current === view) render(view); // its songs can be rated now
    logShown(view);
  });
  source.addEventListener("done", () => source.close());
  source.addEventListener("failed", (e) => {
    source.close();
    if (stream === source) fail(JSON.parse(e.data).detail);
  });
  source.addEventListener("error", async () => {
    // A dropped connection, or the server refused the request before streaming (a bad id, say).
    source.close();
    if (stream !== source || !view.loading) return;
    if (latest) {
      finish(latest, "Lost the connection to the server. These are the songs that arrived.");
      return;
    }
    try {
      finish(await getJson(`/songs/like?${params}`)); // the same search in one piece, which says what went wrong
    } catch (err) {
      fail(err.message);
    }
  });
}

const headingFor = (song) => ({ kind: "Songs like", title: song.title, artist: song.artist });

// "Released in 1973. Country, bluegrass and country pop."
function released(song) {
  const genres = song.genres?.length ? `${sentence(joinWords(song.genres.slice(0, 3)))}.` : "";
  return [song.year ? `Released in ${song.year}.` : "", genres].filter(Boolean).join(" ");
}

// Covers and genres arrive after the songs, which never wait for them, and are added to the rows
// already there.
async function addDetails(view) {
  view.details ??= new Map();
  const missing = [view.query, ...view.tracks]
    .filter((s) => s.mbid && !view.details.has(s.mbid.toLowerCase()));
  for (const s of missing) view.details.set(s.mbid.toLowerCase(), {}); // asked for
  for (const [id, found] of await songDetails(missing)) view.details.set(id, found);
  if (missing.length && current === view) render(view);
}

const detailsOf = (view, song) => view.details?.get(song.mbid?.toLowerCase()) ?? {};

// The songs already on screen keep their places; new ones go below them.
function appendNew(shown, fresh) {
  const keys = new Set(shown.map(trackKey));
  return [...shown, ...fresh.filter((t) => !keys.has(trackKey(t)))].slice(0, Math.max(shown.length, RESULTS));
}

// ---------------------------------------------------------------------------
// Logging a saved search (feedback.py): the order its songs were shown in, and which were played
// (for how long), opened on another site, or followed with "More like this". With these the
// server can learn which suggestions work without anyone rating them.

const songKey = (s) => (s.mbid ? s.mbid.toLowerCase() : `${plain(s.artist)}|${plain(s.title)}`);

function logSong(view, song, event) {
  const index = view.search?.index.get(songKey(song));
  if (index !== undefined) logEvents(view.search.id, [{ index, ...event }]);
}

// The order on screen, so a song played from place 3 is known to have been at place 3.
function logShown(view) {
  if (!view.search) return;
  const order = view.tracks.map((t) => view.search.index.get(songKey(t))).filter((i) => i !== undefined);
  logEvents(view.search.id, [{ event: "shown", order }]);
}

const trackKey = (t) => `${plain(t.artist)}|${plain(t.title)}`;

// ---------------------------------------------------------------------------
// Showing results

let firstResults = null; // so "more like this" can come back to the first results
let current = null; // the results on screen

backButton.addEventListener("click", () => show(firstResults));

function show(view, { nested = false } = {}) {
  stopPlaying();
  current = view;
  results.hidden = false;
  backButton.hidden = !nested;
  render(view);
  resultsTitle.focus({ preventScroll: true });
  results.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

// The song these results are for heads them, so it can be played next to them. Its button is built
// once, so it can keep playing.
function showChosen(view) {
  const { query } = view;
  const key = query?.artist && query?.title && `${query.artist}|${query.title}`;
  if (key && view.lead?.key !== key && !(view.lead && nowPlaying()?.li === lead)) {
    view.lead = { ...leadSong(lead, query), key };
  }
  if (view.lead) setCover(view.lead.play, view.artwork ?? detailsOf(view, query).artwork);
  if (shownLead !== view.lead) {
    lead.querySelector(".row-problem")?.remove();
    showLead(lead, view.lead);
    shownLead = view.lead;
  }
}
let shownLead;

// Draw the list. Rows already on screen are kept and only moved, so a song that's playing keeps
// playing while new results stream in around it.
function render(view) {
  setHeading(resultsTitle, view.heading);
  showChosen(view);
  setText(resultsAbout, view.about ?? "");
  resultsAbout.hidden = !view.about;
  showReddit(view.query);
  setText(resultsNote, view.note ?? "");
  resultsNote.hidden = !view.note;
  resultsNote.classList.toggle("error", Boolean(view.error));
  resultsNote.classList.toggle("waiting", Boolean(view.loading));
  // "Fits" / "Doesn't fit" need the saved search to belong to. They keep their space until it's
  // there (a moment after the songs), so nothing moves when they appear.
  list.classList.toggle("rateable", Boolean(view.search));
  list.setAttribute("aria-busy", String(Boolean(view.loading)));
  if (view.loading && !view.tracks.length) {
    // Keep placeholders that are already there, so their fading doesn't restart on every update.
    if (!list.firstElementChild?.classList.contains("placeholder")) list.replaceChildren(...placeholderRows());
    return;
  }
  view.rows ??= new Map(); // key -> { data, li }
  const rows = view.tracks.map((t) => {
    const key = trackKey(t);
    const data = JSON.stringify(t);
    let row = view.rows.get(key);
    if (!row || (row.data !== data && nowPlaying()?.li !== row.li)) {
      row = { data, li: songRow(t, view) };
      view.rows.set(key, row);
    }
    row.li.dress();
    return row.li;
  });
  // Moving the rows drops the keyboard focus from a button in them: give it back.
  const focused = list.contains(document.activeElement) ? document.activeElement : null;
  list.replaceChildren(...rows);
  if (focused?.isConnected && document.activeElement !== focused) focused.focus({ preventScroll: true });
  if (nowPlaying() && !results.contains(nowPlaying().li)) stopPlaying();
  const left = notShown(view).length;
  showMoreButton.hidden = view.loading || !left;
  setText(showMoreButton, `Show ${Math.min(MORE_STEP, left)} more`);
}

// ---------------------------------------------------------------------------
// "Show more": the suggestions after the first ten, already sent with the results (about 30 in
// all), MORE_STEP at a time and in the same order, below the songs already shown.

const MORE_STEP = 10;

function notShown(view) {
  const keys = new Set(view.tracks.map(trackKey));
  return (view.more ?? []).filter((t) => !keys.has(trackKey(t)));
}

showMoreButton.addEventListener("click", () => {
  const view = current;
  const added = notShown(view).slice(0, MORE_STEP);
  if (!added.length) return;
  view.extra = (view.extra ?? 0) + added.length;
  view.tracks = [...view.tracks, ...added];
  render(view);
  addDetails(view);
  logShown(view); // the page now shows these too: plays and skips below the tenth place count
  // Keyboard and screen-reader users carry on from the first new song.
  view.rows.get(trackKey(added[0]))?.li.querySelector(".play")?.focus();
});

// For a song picked by name: a link to what people on r/ifyoulikeblank suggest for it. Reddit's
// API is closed to apps like this one, so the page only links to Reddit's own search.
function showReddit(query) {
  resultsElsewhere.hidden = !(query?.artist && query?.title);
  if (resultsElsewhere.hidden) return;
  // Reddit's search wants every word, so featured artists ("feat. Pharrell Williams") would hide
  // most posts about the song.
  const artist = query.artist.split(/\s+(?:feat\.?|ft\.?|featuring)\s+/i)[0];
  const words = `${artist} ${query.title}`;
  const href = `https://www.reddit.com/r/ifyoulikeblank/search/?q=${encodeURIComponent(words)}&restrict_sr=1`;
  if (resultsElsewhere.querySelector("a")?.href === href) return;
  // Reddit's sign next to the other sites' signs; pointing at it says what it's for.
  const a = link("", href, `What people on r/ifyoulikeblank suggest for “${query.title}” (opens a new tab)`);
  a.className = "site";
  a.title = "See what Reddit suggests";
  a.innerHTML = REDDIT;
  resultsElsewhere.replaceChildren(a);
}

// Change an element's text only when it differs (no needless redraws or screen-reader repeats).
function setText(el, text) {
  if (el.textContent !== text) el.textContent = text;
}

// Grey stand-ins for the rows that are on their way, so the page doesn't jump when they arrive.
function placeholderRows() {
  return Array.from({ length: 5 }, () => {
    const li = document.createElement("li");
    li.className = "track placeholder";
    li.setAttribute("aria-hidden", "true");
    li.append(span("", "ghost ghost-play"), block("song", span("", "ghost ghost-name"), span("", "ghost ghost-about")));
    return li;
  });
}

function block(className, ...children) {
  const div = document.createElement("div");
  div.className = className;
  div.append(...children);
  return div;
}

function moreButton(title, onClick) {
  const more = document.createElement("button");
  more.className = "more";
  more.type = "button";
  more.textContent = "More like this";
  more.setAttribute("aria-label", `More songs like “${title}”`);
  more.addEventListener("click", onClick);
  return more;
}

// A well-known song found through listening data: its cover plays a 30-second Apple Music preview,
// with a link to the song on Apple Music in the same row (Apple's terms ask for both together).
function songRow(song, view) {
  const li = document.createElement("li");
  li.className = "track popular";
  const { apple, youtube, spotify } = songLinks(song);
  const play = coverButton(li, `Play a preview of “${song.title}” by ${song.artist}`, async () => {
    const preview = await previewOf(song);
    apple.href = preview.page;
    return preview.url;
  }, (seconds, finished, next) => {
    // Switching to your own song to compare isn't a sign of dislike, so it's logged as that.
    const compared = (next && next === lead) || undefined;
    logSong(view, song, { event: "play", seconds, finished, compared });
  });

  for (const [site, a] of Object.entries({ apple, youtube, spotify })) {
    // auxclick: a middle click, which opens a tab too
    for (const type of ["click", "auxclick"]) a.addEventListener(type, () => logSong(view, song, { event: "link", site }));
  }

  const why = document.createElement("p");
  why.className = "why";
  const listeners = listenersOf(song, view.query);
  if (listeners) {
    why.innerHTML = HEADPHONES;
    why.append(span(`Listeners of ${listeners} also listen to this`));
  }
  const genres = span("", "genres");

  const side = block("side", block("actions", apple, youtube, spotify, moreButton(song.title, () => {
    logSong(view, song, { event: "more" });
    songsLike({ ...song, artwork: detailsOf(view, song).artwork });
  })));
  if (logging) {
    view.ratings ??= new Map(); // so a row drawn again keeps its answer
    side.append(ratingButtons(li, {
      label: `Does “${song.title}” fit with “${view.query.title}”?`,
      answers: [[2, "Fits", THUMB_UP], [0, "Doesn't fit", THUMB_DOWN]],
      rating: view.ratings.get(trackKey(song)) ?? null,
      changed: (rating) => view.ratings.set(trackKey(song), rating),
      save: async (rating) => {
        const index = view.search?.index.get(songKey(song));
        if (index === undefined) throw new Error("this song came in too late to be rated.");
        await sendRating(view.search.id, index, rating);
      },
    }));
  }
  // What arrives after the row (addDetails): the cover, and the genres, shared ones first.
  li.dress = () => {
    const found = detailsOf(view, song);
    setCover(play, found.artwork);
    const both = sharedGenres(view.query.genres ?? [], found.genres ?? []);
    if (!both.length && !listeners && view.query.style) both.push(view.query.style); // it's here for its style
    const own = (found.genres ?? []).slice(0, 2);
    setText(genres, both.length ? `Both ${joinWords(both)}` : own.length ? sentence(joinWords(own)) : "");
  };

  li.append(play, block("song", nameCell(song.title, song.artist), why, genres), side);
  return li;
}

// Whose listeners led to a song: the looked-up song's ("songs" and Last.fm pair songs), or else its
// artist's ("listenbrainz" pairs artists). "" for a song that's here only for its style.
function listenersOf(song, query) {
  if (song.found_by.some((s) => s === "songs" || s === "lastfm")) return `“${query.title}”`;
  return song.found_by.includes("listenbrainz") ? query.artist : "";
}

// The genres both songs have, the looked-up song's strongest first. A broad one says nothing next
// to a narrower one ("rock" next to "nu metal" does, next to "alternative rock" doesn't).
function sharedGenres(mine, theirs) {
  const both = mine.filter((g) => theirs.includes(g));
  return both.filter((g) => !both.some((other) => other !== g && ` ${other} `.includes(` ${g} `))).slice(0, 2);
}

const sentence = (text) => text.charAt(0).toUpperCase() + text.slice(1);

// ["a", "b", "c"] -> "a, b and c"
function joinWords(words) {
  return words.length < 2 ? words.join("") : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}
