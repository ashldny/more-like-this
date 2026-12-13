// Shared by the main page (app.js) and the rating page (rate.js): talking to the server and to
// iTunes, song rows, and the one audio player (an <audio id="player"> on each page).

const player = document.getElementById("player");

// Fetch JSON, turning failures into messages a person can act on.
export async function getJson(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error("Can't reach the server. Check that it's running and try again.");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const problem = new Error(typeof body.detail === "string" ? body.detail : "Something went wrong. Try again.");
    throw Object.assign(problem, { status: response.status });
  }
  return body;
}

// "Cássia Eller!" -> "cassia eller", to compare names however they're written.
export const plain = (s) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase()
  .replace(/[^\p{L}\p{N}]+/gu, " ").trim();

// The iTunes Search API: free, no key, and it allows pages on other sites to ask it
// directly, so these requests go from the browser to Apple, not through our server.
// It gives the suggestions while you type and the 30-second previews of well-known songs.

export async function itunes(term, limit) {
  const params = new URLSearchParams({ term, entity: "song", media: "music", limit });
  const response = await fetch(`https://itunes.apple.com/search?${params}`);
  if (!response.ok) throw new Error(`iTunes answered ${response.status}`);
  return (await response.json()).results ?? [];
}

// A random id for this browser, made up the first time it's needed and kept. It tells one
// person's ratings and searches apart (so only they can change their ratings), not who they are.
export function browserId() {
  let id = localStorage.getItem("mlt-rater");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("mlt-rater", id);
  }
  return id;
}

// Whether the main page may log what's done with its suggestions (feedback.py on the server):
// not when the browser asks sites not to track it (Global Privacy Control or Do Not Track).
export const logging = !(navigator.globalPrivacyControl || navigator.doNotTrack === "1");

// Send events about a logged search. Best effort: nothing is shown if it fails, and `keepalive`
// lets it finish when the page is being closed.
export function logEvents(search, events) {
  if (!logging || !search || !events.length) return;
  fetch("/events", {
    method: "POST",
    keepalive: true,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ visitor: browserId(), search, events }),
  }).catch(() => {});
}

// Buttons to say whether a song fits. A click shows straight away, then saves; clicking the chosen
// answer again takes it back (null). If saving fails, the row goes back to how it was and says why.
// A row's saves go to the server one after another, so quick clicks arrive in the order made.
// answers: [[2, "Fits"], ...], each with an icon to show instead of its words, if given. save(rating) returns a promise. changed(rating): the answer shown now.
export function ratingButtons(li, { label, answers, save, changed, rating = null }) {
  const box = document.createElement("div");
  box.className = "verdict";
  box.setAttribute("role", "group");
  box.setAttribute("aria-label", label);
  let saving = Promise.resolve();
  const show = (value) => {
    rating = value;
    li.dataset.rating = value ?? "";
    box.querySelectorAll("button").forEach((b) =>
      b.setAttribute("aria-pressed", String(Number(b.dataset.rating) === value)));
  };
  const answer = async (value) => {
    const before = rating;
    const now = before === value ? null : value;
    show(now);
    changed?.(now);
    li.querySelector(".row-problem")?.remove();
    const saved = saving.then(() => save(now));
    saving = saved.catch(() => {});
    try {
      await saved;
    } catch (e) {
      if (rating !== now) return; // since changed again
      show(before);
      changed?.(before);
      rowProblem(li, `Not saved: ${e.message}`);
    }
  };
  for (const [value, text, sign] of answers) {
    const b = document.createElement("button");
    b.type = "button";
    if (sign) {
      b.className = "thumb";
      b.innerHTML = sign;
      b.title = text;
      b.setAttribute("aria-label", text);
    } else {
      b.textContent = text;
    }
    b.dataset.rating = value;
    b.addEventListener("click", () => answer(value));
    box.append(b);
  }
  show(rating);
  return box;
}

// Save one rating, of a song in a round from the rating page or in a saved search.
export async function sendRating(round, index, rating) {
  let response;
  try {
    response = await fetch(`/ratings/rounds/${round}/${index}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rater: browserId(), rating }),
    });
  } catch {
    throw new Error("can't reach the server. Try again.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "something went wrong. Try again.");
  }
}

export const PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11l9-5.5z"/></svg>';
export const PAUSE = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 2.5h3v11h-3zM9.5 2.5h3v11h-3z"/></svg>';

// Line icons: one per site, headphones for "its listeners play this too", and the two thumbs.
const icon = (paths) => `<svg viewBox="0 0 24 24" aria-hidden="true">${paths}</svg>`;
const APPLE = icon('<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M10.1 15.6V8.2l5.6-1.3v7.2"/>' +
  '<circle class="solid" cx="8.7" cy="15.6" r="1.4"/><circle class="solid" cx="14.3" cy="14.1" r="1.4"/>');
const YOUTUBE = icon('<rect x="2.5" y="5" width="19" height="14" rx="4"/><path class="solid" d="M10.2 9.2v5.6l4.8-2.8z"/>');
const SPOTIFY = icon('<circle cx="12" cy="12" r="9.2"/>' +
  '<path d="M7.2 9.5c3.3-.9 6.8-.6 9.7.9M7.8 12.6c2.7-.7 5.5-.5 7.9.8M8.4 15.5c2.1-.5 4.2-.3 6.1.6"/>');
// Reddit's alien: a wide head with ears, an antenna, two eyes and a smile.
export const REDDIT = icon('<ellipse cx="12" cy="14.2" rx="8" ry="5.6"/><circle cx="18.6" cy="9.4" r="1.6"/>' +
  '<circle cx="5.4" cy="9.4" r="1.6"/><path d="M12 8.6l1.3-4.8 4.2 1"/><circle cx="18.9" cy="4.4" r="1.3"/>' +
  '<circle class="solid" cx="9" cy="13.4" r="1.15"/><circle class="solid" cx="15" cy="13.4" r="1.15"/>' +
  '<path d="M9.3 16.6c1.6 1 3.8 1 5.4 0"/>');
export const HEADPHONES = icon('<path d="M4 15v-2.5a8 8 0 0 1 16 0V15"/>' +
  '<rect x="3" y="14" width="4.5" height="6.5" rx="1.8"/><rect x="16.5" y="14" width="4.5" height="6.5" rx="1.8"/>');
const THUMB = '<path d="M7.5 10.5 11.4 3a2.4 2.4 0 0 1 2.4 2.7L13.2 9h5a2 2 0 0 1 2 2.4l-1.4 6.9a2.2 2.2 0 0 1-2.2 1.7H7.5z"/>' +
  '<path d="M7.5 10.5H4.6a.8.8 0 0 0-.8.8v7.9c0 .5.3.8.8.8h2.9z"/>';
export const THUMB_UP = icon(THUMB);
export const THUMB_DOWN = icon(`<g transform="rotate(180 12 12)">${THUMB}</g>`);

export function nameCell(title, artist) {
  const name = document.createElement("div");
  name.className = "name";
  name.append(span(title, "title"), span(artist, "artist"));
  return name;
}

// onStop(seconds, finished, next), when given, is told how far a song got once it stops for good
// (another song, the end, new results, leaving the page), if it started playing at all.
// next: the row played instead, when that's why it stopped.
export function playButton(li, label, source, onStop) {
  const play = document.createElement("button");
  play.className = "play";
  play.type = "button";
  const badge = span("", "badge");
  badge.innerHTML = PLAY;
  play.append(badge);
  play.setAttribute("aria-label", label);
  play.addEventListener("click", () => toggle(li, play, source, onStop));
  return play;
}

// A play button that is the song's album cover, with the play sign on its corner. The picture
// comes later (setCover); until then, and for songs without one, a plain tile keeps its place.
export function coverButton(...args) {
  const button = playButton(...args);
  button.classList.add("cover");
  return button;
}

export function setCover(button, address) {
  if (!address || button.querySelector("img")) return;
  const img = document.createElement("img");
  img.alt = ""; // the button's label already names the song
  img.addEventListener("load", () => img.classList.add("loaded"));
  img.addEventListener("error", () => img.remove());
  img.src = address;
  button.prepend(img);
}

// Album covers and genres of songs by MusicBrainz id: a Map of id -> { artwork, genres }. Extras
// only: when they can't be had, the page works without them.
export async function songDetails(songs) {
  const ids = [...new Set(songs.map((s) => s.mbid?.toLowerCase()).filter(Boolean))].slice(0, 60);
  if (!ids.length) return new Map();
  try {
    return new Map(Object.entries(await getJson(`/songs/details?${new URLSearchParams(ids.map((id) => ["mbid", id]))}`)));
  } catch {
    return new Map();
  }
}

export function link(text, href, label) {
  const a = document.createElement("a");
  a.href = href;
  a.textContent = text;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  if (label) a.setAttribute("aria-label", label);
  return a;
}

export function span(text, className) {
  const s = document.createElement("span");
  s.textContent = text;
  if (className) s.className = className;
  return s;
}

// Where a well-known song plays in full. Apple's is a search until its preview has been found,
// then the song's own page (Apple's terms ask for that link next to a preview).
export function songLinks(song) {
  const words = encodeURIComponent(`${song.artist} ${song.title}`);
  const at = (site, sign, href) => {
    const a = link("", href, `“${song.title}” on ${site} (opens a new tab)`);
    a.className = "site";
    a.title = site;
    a.innerHTML = sign;
    return a;
  };
  return {
    apple: at("Apple Music", APPLE, `https://music.apple.com/search?term=${words}`),
    youtube: at("YouTube", YOUTUBE, `https://www.youtube.com/results?search_query=${words}`),
    spotify: at("Spotify", SPOTIFY, `https://open.spotify.com/search/${words}`),
  };
}

// The song the others are judged against heads the page: its cover plays it, next to the heading
// and links to the full song. box: the page's .lead. Returns its { play, links } for showLead().
export function leadSong(box, song) {
  const { apple, youtube, spotify } = songLinks(song);
  const play = coverButton(box, `Play a preview of “${song.title}” by ${song.artist}`, async () => {
    const preview = await previewOf(song);
    apple.href = preview.page;
    return preview.url;
  });
  return { play, links: [apple, youtube, spotify] };
}

// The heading beside that cover, on three lines: what the list is ("Songs like"), the song's title,
// and its artist. Size and weight tell them apart; a screen reader hears "by" before the artist.
export function setHeading(h2, { kind, title, artist }) {
  const key = JSON.stringify([kind, title, artist]);
  if (h2.dataset.shown === key) return; // unchanged: no needless redraw or screen-reader repeat
  h2.dataset.shown = key;
  h2.replaceChildren(span(kind, "lead-kind"), " ", span(title, "lead-title"));
  if (!artist) return;
  const by = span("", "lead-artist");
  by.append(span("by ", "visually-hidden"), artist);
  h2.append(" ", by);
}

export function showLead(box, lead) {
  box.querySelector(".lead-play").replaceChildren(...(lead ? [lead.play] : []));
  box.querySelector(".lead-sites").replaceChildren(...(lead?.links ?? []));
}

// The song's 30-second preview on iTunes: the result by the same artist with the same title.
const previews = new Map(); // so a second click doesn't ask Apple again

export function previewOf(song) {
  const key = plain(`${song.artist}|${song.title}`);
  if (!previews.has(key)) {
    previews.set(key, findPreview(song).catch((e) => {
      previews.delete(key); // try again next time: Apple may only have been busy
      throw e;
    }));
  }
  return previews.get(key);
}

async function findPreview(song) {
  let found;
  try {
    found = await itunes(`${song.artist} ${song.title}`, 10);
  } catch {
    throw new Error("Apple Music didn't answer. Try again in a moment, or use the YouTube or Spotify link.");
  }
  const artist = plain(song.artist);
  const title = plain(song.title.replace(/\s*[([].*?[)\]]/g, "").split(" - ")[0]);
  const byArtist = found.filter((r) => r.previewUrl && r.artistName &&
    (plain(r.artistName).includes(artist) || artist.includes(plain(r.artistName))));
  const best = byArtist.find((r) => plain(r.trackName ?? "") === title) ??
               byArtist.find((r) => plain(r.trackName ?? "").startsWith(title));
  if (!best) throw new Error(`Apple Music has no preview of “${song.title}”. Try the YouTube or Spotify link.`);
  return { url: best.previewUrl, page: best.trackViewUrl };
}

// ---------------------------------------------------------------------------
// Playing: one shared player, one song at a time. `source` gives the audio's address
// (it may have to look it up first, like an Apple preview) or throws a message to show.

let playing = null;
export const nowPlaying = () => playing; // { li, button } of the song playing, or null

async function toggle(li, button, source, onStop) {
  if (playing?.li === li) {
    if (player.paused) { player.play(); setPlaying(li, button, true); }
    else { player.pause(); setPlaying(li, button, false); }
    li.classList.toggle("paused", player.paused); // its progress ring stays
    return;
  }
  stopPlaying({ next: li });
  li.querySelector(".row-problem")?.remove(); // trying again: the old message no longer applies
  const mine = { li, button, onStop, started: false };
  playing = mine;
  setPlaying(li, button, true);
  let src;
  try {
    src = await source();
  } catch (e) {
    if (playing !== mine) return; // another song was picked meanwhile
    stopPlaying();
    rowProblem(li, e.message);
    return;
  }
  if (playing !== mine) return; // another song was picked meanwhile
  player.src = src;
  mine.src = player.src; // as the player writes it, to tell its own position updates apart
  player.play().then(() => { mine.started = true; }).catch(() => {
    if (playing !== mine) return; // stopped on purpose (another song, new results), not a failure
    stopPlaying();
    rowProblem(li, "That song couldn't be played.");
  });
}

// Say what went wrong in the row itself, where the person is looking.
export function rowProblem(li, message) {
  let note = li.querySelector(".row-problem");
  if (!note) {
    note = document.createElement("p");
    note.className = "row-problem";
    note.setAttribute("role", "status");
    li.append(note);
  }
  note.textContent = message;
}

function setPlaying(li, button, on) {
  li.classList.toggle("playing", on);
  button.querySelector(".badge").innerHTML = on ? PAUSE : PLAY;
  button.setAttribute("aria-label", button.getAttribute("aria-label").replace(/^(Play|Pause)/, on ? "Pause" : "Play"));
}

export function stopPlaying({ finished = false, next = null } = {}) {
  if (!playing) return;
  const stopped = playing;
  player.pause();
  setPlaying(stopped.li, stopped.button, false);
  stopped.li.classList.remove("paused");
  stopped.button.style.removeProperty("--p");
  playing = null;
  if (stopped.started) stopped.onStop?.(Math.round(player.currentTime * 10) / 10, finished, next);
}

// How far the song has got, drawn as a ring round its play sign. Only once this song's own audio
// has started: stopping the last song sends one more update after the new song is already
// `playing`, which would fill the new ring to where the old song stopped and then drop it back.
player.addEventListener("timeupdate", () => {
  if (playing?.started && player.src === playing.src && player.duration) {
    playing.button.style.setProperty("--p", player.currentTime / player.duration);
  }
});
player.addEventListener("ended", () => stopPlaying({ finished: true }));
addEventListener("pagehide", () => stopPlaying());
