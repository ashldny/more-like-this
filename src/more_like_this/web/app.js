// More Like This: name a song (or upload one) and see songs like it.
//
// Ways in:
//  - by name: suggestions from iTunes while you type, or a pasted Spotify, YouTube or
//    Apple Music link. The server then asks Last.fm (songs played around this one),
//    ListenBrainz (artists played around this one) and the archive (songs in its
//    genres) at once, and streams the merged list as each answers;
//  - by file: the browser turns the upload into WAV (it can decode formats the server
//    can't, like iPhone .m4a files) and the server compares it by sound with every
//    song in the archive.
// Vibe sliders then re-order the archive songs right here in the page, without asking
// the server again (see GET /vibes).
const UPLOAD_SECONDS = 60; // the server only listens to the middle minute, so send no more
const SAMPLE_RATE = 48000;
const RESULTS = 10;

const $ = (id) => document.getElementById(id);
const form = $("find");
const input = $("q");
const goButton = $("go");
const choices = $("choices");
const choiceList = $("choice-list");
const suggestBox = $("suggestions");
const uploadButton = $("upload");
const fileInput = $("file");
const scope = $("scope");
const canvas = $("spectrogram");
const statusLine = $("status");
const results = $("results");
const resultsTitle = $("results-title");
const list = $("list");
const backButton = $("back");
const player = $("player");
const vibesBox = $("vibes");
const moreVibes = $("more-vibes");
const vibesReset = $("vibes-reset");

// ---------------------------------------------------------------------------
// Spectrogram of an upload, in the "magma" colours (dark purple -> orange -> pale yellow)

const MAGMA = ["#000004", "#1c1044", "#4f127b", "#812581", "#b5367a", "#e55964", "#fb8761", "#fec287", "#fcfdbf"];
const LUT = (() => {
  const stops = MAGMA.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
  const lut = new Uint8ClampedArray(256 * 3);
  for (let i = 0; i < 256; i++) {
    const pos = (i / 255) * (stops.length - 1);
    const a = Math.floor(pos), b = Math.min(a + 1, stops.length - 1), t = pos - a;
    for (let c = 0; c < 3; c++) lut[i * 3 + c] = stops[a][c] + (stops[b][c] - stops[a][c]) * t;
  }
  return lut;
})();

const LOW_HZ = 50, HIGH_HZ = 16000; // vertical axis, on a log scale like the notebooks
const RANGE_DB = 70; // loudness range shown, in dB below the loudest sound: louder is brighter

class Spectrogram {
  constructor(el) {
    this.el = el;
    this.ctx = el.getContext("2d");
  }

  reset() {
    const ratio = window.devicePixelRatio || 1;
    this.el.width = Math.round(this.el.clientWidth * ratio);
    this.el.height = Math.round(this.el.clientHeight * ratio);
    this.ctx.fillStyle = MAGMA[0];
    this.ctx.fillRect(0, 0, this.el.width, this.el.height);
  }

  // Which frequency bin each pixel row shows, for an FFT with `bins` bins up to `nyquist` Hz.
  rowsToBins(bins, nyquist) {
    const h = this.el.height;
    return Array.from({ length: h }, (_, y) => {
      const hz = LOW_HZ * (HIGH_HZ / LOW_HZ) ** ((h - 1 - y) / (h - 1));
      return Math.min(bins - 1, Math.round((hz / nyquist) * bins));
    });
  }

  // Draw one column (one dB value per pixel row) at x.
  column(values, x) {
    const h = this.el.height;
    const image = this.ctx.createImageData(1, h);
    for (let y = 0; y < h; y++) {
      const v = Math.round(Math.max(0, Math.min(1, 1 - (this.top - values[y]) / RANGE_DB)) * 255);
      image.data.set([LUT[v * 3], LUT[v * 3 + 1], LUT[v * 3 + 2], 255], y * 4);
    }
    this.ctx.putImageData(image, x, 0);
  }

  draw(samples, rate) {
    this.reset();
    const n = 2048, w = this.el.width;
    const rows = this.rowsToBins(n / 2, rate / 2);
    const window_ = hann(n);
    const columns = [];
    for (let x = 0; x < w; x++) {
      const start = Math.max(0, Math.min(samples.length - n, Math.floor((x / w) * samples.length)));
      const db = spectrumDb(samples.subarray(start, start + n), window_);
      columns.push(Float32Array.from(rows, (bin) => db[bin]));
    }
    // Brightest colour at the 99.5th percentile, so a few spikes don't darken everything else.
    const all = Float32Array.from(columns.flatMap((c) => Array.from(c))).sort();
    this.top = all[Math.floor(all.length * 0.995)];
    columns.forEach((values, x) => this.column(values, x));
  }
}

function hann(n) {
  return Float32Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (n - 1)));
}

// Loudness (dB) of each frequency in a frame, using a fast Fourier transform.
function spectrumDb(frame, window_) {
  const n = window_.length;
  const re = new Float32Array(n), im = new Float32Array(n);
  for (let i = 0; i < frame.length; i++) re[i] = frame[i] * window_[i];
  fft(re, im);
  const db = new Float32Array(n / 2);
  const scale = n / 4; // a full-scale sine wave gives |X| = n/4 with a Hann window: 0 dB
  for (let k = 0; k < n / 2; k++) db[k] = 20 * Math.log10(Math.hypot(re[k], im[k]) / scale + 1e-12);
  return db;
}

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (-2 * Math.PI) / len, wr = Math.cos(ang), wi = Math.sin(ang), half = len >> 1;
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let j = 0; j < half; j++) {
        const a = i + j, b = a + half;
        const vr = re[b] * cr - im[b] * ci, vi = re[b] * ci + im[b] * cr;
        re[b] = re[a] - vr; im[b] = im[a] - vi;
        re[a] += vr; im[a] += vi;
        [cr, ci] = [cr * wr - ci * wi, cr * wi + ci * wr];
      }
    }
  }
}

const spectrogram = new Spectrogram(canvas);

// ---------------------------------------------------------------------------
// WAV encoding: 16-bit mono PCM

function toWav(samples, rate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const v = new DataView(buffer);
  const text = (offset, s) => [...s].forEach((c, i) => v.setUint8(offset + i, c.charCodeAt(0)));
  text(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); text(8, "WAVE");
  text(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  text(36, "data"); v.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    v.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
  }
  return new Blob([buffer], { type: "audio/wav" });
}

// ---------------------------------------------------------------------------
// Status line, busy state, and talking to the server

function say(message, { error = false } = {}) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", error);
}

function setBusy(busy) {
  goButton.disabled = busy;
  uploadButton.disabled = busy;
  choiceList.querySelectorAll("button").forEach((b) => (b.disabled = busy));
}

// Fetch JSON, turning failures into messages a person can act on.
async function getJson(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error("Can't reach the server. Check that it's running and try again.");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Something went wrong. Try again.");
  return body;
}

// "Cássia Eller!" -> "cassia eller", to compare names however they're written.
const plain = (s) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase()
  .replace(/[^\p{L}\p{N}]+/gu, " ").trim();

// ---------------------------------------------------------------------------
// The iTunes Search API: free, no key, and it allows pages on other sites to ask it
// directly, so these requests go from the browser to Apple, not through our server.
// It gives the suggestions while you type and the 30-second previews of well-known songs.

async function itunes(term, limit) {
  const params = new URLSearchParams({ term, entity: "song", media: "music", limit });
  const response = await fetch(`https://itunes.apple.com/search?${params}`);
  if (!response.ok) throw new Error(`iTunes answered ${response.status}`);
  return (await response.json()).results ?? [];
}

// ---------------------------------------------------------------------------
// Suggestions while you type (an ARIA combobox: arrow keys move, Enter picks, Escape closes)

const SUGGEST_DELAY_MS = 250; // wait for a pause in typing before asking
let suggestions = []; // [{ artist, title, artwork, year }]
let active = -1; // the highlighted suggestion
let suggestTimer;
let asked = 0; // numbers each request, so a slow answer to old text is ignored

input.addEventListener("input", () => {
  clearTimeout(suggestTimer);
  const text = input.value.trim();
  if (text.length < 2 || isLink(text)) {
    closeSuggestions();
    return;
  }
  suggestTimer = setTimeout(() => suggest(text), SUGGEST_DELAY_MS);
});

input.addEventListener("paste", () => {
  setTimeout(() => {
    const text = input.value.trim();
    if (isLink(text)) readLink(text);
  });
});

input.addEventListener("keydown", (event) => {
  if (suggestBox.hidden) return;
  const n = suggestions.length;
  if (event.key === "ArrowDown") setActive((active + 1) % n);
  else if (event.key === "ArrowUp") setActive(active <= 0 ? n - 1 : active - 1);
  else if (event.key === "Escape") closeSuggestions();
  else if (event.key === "Enter" && active >= 0) pick(suggestions[active]);
  else return;
  event.preventDefault();
});

// Close the list when focus leaves the search box (a click on a suggestion keeps focus: see mousedown below).
input.addEventListener("blur", () => closeSuggestions());

async function suggest(text) {
  const mine = ++asked;
  let found;
  try {
    found = await itunes(text, 8);
  } catch {
    found = []; // no suggestions: Search still works, through MusicBrainz
  }
  if (mine !== asked || input.value.trim() !== text || document.activeElement !== input) return;
  const seen = new Set();
  suggestions = found
    .map((r) => ({ artist: r.artistName, title: r.trackName, artwork: r.artworkUrl60,
                   year: r.releaseDate?.slice(0, 4) }))
    .filter((s) => {
      const key = plain(`${s.artist}|${s.title}`);
      return s.artist && s.title && !seen.has(key) && seen.add(key);
    })
    .slice(0, 6);
  if (!suggestions.length) {
    closeSuggestions();
    return;
  }
  suggestBox.replaceChildren(...suggestions.map(suggestionRow));
  suggestBox.hidden = false;
  input.setAttribute("aria-expanded", "true");
  setActive(0); // Enter picks the first one, as the highlight shows
}

function suggestionRow(song, i) {
  const li = document.createElement("li");
  li.id = `suggestion-${i}`;
  li.className = "suggestion";
  li.setAttribute("role", "option");
  const art = document.createElement("img");
  art.src = song.artwork ?? "";
  art.alt = "";
  art.width = art.height = 40;
  art.loading = "lazy";
  const title = document.createElement("span");
  title.className = "suggestion-title";
  title.textContent = song.title;
  const by = document.createElement("span");
  by.className = "suggestion-by";
  by.textContent = song.year ? `${song.artist}, ${song.year}` : song.artist;
  li.append(art, title, by);
  li.addEventListener("mousedown", (event) => event.preventDefault()); // keep focus in the box
  li.addEventListener("click", () => pick(song));
  li.addEventListener("mousemove", () => i !== active && setActive(i));
  return li;
}

function setActive(i) {
  active = i;
  suggestBox.querySelectorAll("[role=option]").forEach((li, j) => li.setAttribute("aria-selected", String(j === i)));
  if (i >= 0) input.setAttribute("aria-activedescendant", `suggestion-${i}`);
  else input.removeAttribute("aria-activedescendant");
}

function closeSuggestions() {
  asked++; // ignore answers still on their way
  suggestBox.hidden = true;
  suggestions = [];
  setActive(-1);
  input.setAttribute("aria-expanded", "false");
}

function pick(song) {
  closeSuggestions();
  input.value = `${song.title}, ${song.artist}`;
  songsLike({ artist: song.artist, title: song.title }, { first: true });
}

// ---------------------------------------------------------------------------
// Searching: a pasted link, or words (MusicBrainz, when there are no suggestions to pick from)

const isLink = (text) => /^https?:\/\/\S+$/i.test(text);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (text.length < 2) return;
  if (isLink(text)) return readLink(text);
  clearTimeout(suggestTimer);
  closeSuggestions();
  setBusy(true);
  choices.hidden = true;
  say(`Looking up “${text}”…`);
  try {
    const found = await getJson(`/songs/search?q=${encodeURIComponent(text)}`);
    if (!found.length) {
      say(`No songs found for “${text}”. Check the spelling, or add the artist's name.`, { error: true });
      return;
    }
    choiceList.replaceChildren(...found.map(choice));
    choices.hidden = false;
    say(`${found.length === 1 ? "One song" : `${found.length} songs`} found. Pick yours, or add the artist's name if it isn't there.`);
    choiceList.querySelector("button").focus();
  } catch (e) {
    say(e.message, { error: true });
  } finally {
    setBusy(false);
  }
});

function choice(song) {
  const li = document.createElement("li");
  const button = document.createElement("button");
  button.type = "button";
  button.className = "choice";
  const title = document.createElement("span");
  title.className = "choice-title";
  title.textContent = song.title;
  const by = document.createElement("span");
  by.className = "choice-by";
  by.textContent = song.year ? `${song.artist}, ${song.year}` : song.artist;
  button.append(title, by);
  button.addEventListener("click", () => songsLike(song, { first: true }));
  li.append(button);
  return li;
}

// A Spotify, YouTube or Apple Music link: the server reads the song's name from the site's
// public link preview (never its audio). Spotify's preview has no artist, so its title goes
// into the box and the suggestions offer the versions to pick from.
const SITES = { spotify: "Spotify", youtube: "YouTube", apple: "Apple Music" };

async function readLink(url) {
  clearTimeout(suggestTimer);
  closeSuggestions();
  choices.hidden = true;
  setBusy(true);
  say("Reading the link…");
  let song;
  try {
    song = await getJson(`/links?url=${encodeURIComponent(url)}`);
  } catch (e) {
    say(e.message, { error: true });
    return;
  } finally {
    setBusy(false);
  }
  if (song.artist) {
    input.value = `${song.title}, ${song.artist}`;
    songsLike({ artist: song.artist, title: song.title }, { first: true });
  } else {
    input.value = song.title;
    input.focus();
    say(`That's “${song.title}”, but ${SITES[song.source]} doesn't say who it's by. Pick the right one below.`);
    suggest(song.title);
  }
}

// ---------------------------------------------------------------------------
// Songs like a named song, streamed: Last.fm, ListenBrainz and the archive each answer
// at their own pace, and the list grows as they do.

const SOURCE_NAMES = { lastfm: "Last.fm", listenbrainz: "ListenBrainz", archive: "the archive" };
let stream = null; // the one search running; a new one stops it

function songsLike(song, { first = false } = {}) {
  stream?.close();
  stopPlaying();
  scope.hidden = true;
  choices.hidden = true;
  say(`Finding songs like “${song.title}”…`);

  const params = new URLSearchParams({ k: RESULTS });
  if (song.artist && song.title) {
    params.set("artist", song.artist);
    params.set("title", song.title);
  } else {
    params.set("mbid", song.mbid);
  }
  const view = { title: `Songs like “${song.title}” by ${song.artist}`, tracks: [], query: song };
  if (first) firstResults = view;
  let updated = false;
  let shown = false; // shown once, when the first results arrive; later updates only redraw it

  const apply = (body) => {
    updated = true;
    view.query = body.song;
    view.title = `Songs like “${body.song.title}” by ${body.song.artist}`;
    view.tracks = body.results;
    view.pool = body.pool;
    if (current === view) render(view);
    else if (!shown && body.results.length && stream === source) {
      shown = true;
      show(view, { nested: !first });
    }
    describe(body);
  };

  const source = new EventSource(`/songs/like/stream?${params}`);
  stream = source;
  source.addEventListener("update", (e) => apply(JSON.parse(e.data)));
  source.addEventListener("done", () => source.close());
  source.addEventListener("failed", (e) => {
    source.close();
    say(JSON.parse(e.data).detail, { error: true });
  });
  source.addEventListener("error", async () => {
    // A dropped connection, or the server refused the request before streaming (a bad id, say).
    source.close();
    if (stream !== source) return;
    if (updated) {
      say("Lost the connection to the server. These are the results that arrived.", { error: true });
      return;
    }
    try {
      apply(await getJson(`/songs/like?${params}`)); // the same search in one piece, which says what went wrong
    } catch (err) {
      say(err.message, { error: true });
    }
  });
}

// The status line under the search box: the song as MusicBrainz knows it, and what's still coming.
function describe(body) {
  const s = body.song;
  const name = `“${s.title}” by ${s.artist}${s.year ? ` (${s.year})` : ""}.`;
  const tags = s.genres.length ? ` MusicBrainz tags it ${joinWords(s.genres.slice(0, 4))}.` : "";
  if (body.waiting_for.length) {
    say(`${name}${tags} Still asking ${joinWords(body.waiting_for.map((n) => SOURCE_NAMES[n]))}…`);
  } else if (!body.results.length) {
    say(`Couldn't find songs like ${name} Nobody has logged plays of it or tagged its genres yet. ` +
        "Try another version of it, or another song.", { error: true });
  } else {
    say(`${name}${tags}`);
  }
}

// ---------------------------------------------------------------------------
// Uploading a file

uploadButton.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", async () => {
  const file = fileInput.files[0];
  fileInput.value = "";
  if (!file) return;
  stream?.close();
  setBusy(true);
  choices.hidden = true;
  say(`Opening ${file.name}…`);
  let decoded;
  try {
    // Decoding at 48 kHz in an offline context also resamples, whatever the file's rate.
    decoded = await new OfflineAudioContext(1, 1, SAMPLE_RATE).decodeAudioData(await file.arrayBuffer());
  } catch {
    setBusy(false);
    say(`Your browser can't play ${file.name}. Try an MP3, M4A, WAV or FLAC file.`, { error: true });
    return;
  }
  const samples = middleMinute(mono(decoded), decoded.sampleRate);
  scope.hidden = false;
  spectrogram.draw(samples, decoded.sampleRate);
  await searchAudio(toWav(samples, decoded.sampleRate), file.name.replace(/\.[^.]+$/, ""));
});

function mono(buffer) {
  const out = new Float32Array(buffer.length);
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const data = buffer.getChannelData(c);
    for (let i = 0; i < data.length; i++) out[i] += data[i] / buffer.numberOfChannels;
  }
  return out;
}

function middleMinute(samples, rate) {
  const size = UPLOAD_SECONDS * rate;
  if (samples.length <= size) return samples;
  const start = Math.floor((samples.length - size) / 2);
  return samples.subarray(start, start + size);
}

async function searchAudio(wav, label) {
  say("Finding songs that sound like this…");
  const form = new FormData();
  form.append("file", wav, "upload.wav");
  try {
    const body = await getJson(`/search?k=${RESULTS}`, { method: "POST", body: form });
    const heard = body.heard?.length ? ` and heard ${joinWords(body.heard)}` : "";
    say(`Listened to ${Math.round(body.seconds_used)} seconds${heard}.`);
    firstResults = { title: `Songs that sound like ${label}`, tracks: body.results, pool: body.pool };
    show(firstResults);
  } catch (e) {
    say(e.message, { error: true });
  } finally {
    setBusy(false);
  }
}

// ---------------------------------------------------------------------------
// Vibe sliders. The server sends, with each list, a pool of the archive songs closest to
// your song, each with its vibe scores (how far above an average song it is, in standard
// deviations). A slider adds strength × step × score to each song's match and re-sorts the
// pool, so moving it is instant. Well-known songs have no audio here, so they keep their places.

const VIBE_WORDS = {
  energy: { name: "Energy", low: "Calmer", high: "More energetic" },
  valence: { name: "Mood", low: "Sadder", high: "Happier" },
  acousticness: { name: "Sound", low: "More electronic", high: "More acoustic" },
  instrumentalness: { name: "Voices", low: "More singing", high: "More instrumental" },
};
// Shown first. Energy and acousticness partly overlap (acoustic songs tend to be calmer),
// so the others wait behind "More sliders".
const FIRST_VIBES = ["energy", "valence"];

let vibeInfo = { vibes: [], step: 0, per_artist: 2 };
const strengths = {}; // vibe -> -2..2

function arranged(view) {
  const active = vibeInfo.vibes.filter((v) => strengths[v]);
  if (!active.length || !view.pool?.length) return view.tracks;
  const nudge = (m) => vibeInfo.step * active.reduce((sum, v) => sum + strengths[v] * (m.vibes[v] ?? 0), 0);
  const ranked = view.pool
    .map((m) => ({ m, score: (m.score ?? m.similarity) + nudge(m) }))
    .sort((a, b) => b.score - a.score);
  const slots = view.tracks.filter((t) => t.kind !== "popular").length;
  const perArtist = new Map();
  const picked = [];
  for (const { m } of ranked) {
    const n = perArtist.get(m.artist) ?? 0;
    if (n >= vibeInfo.per_artist) continue;
    perArtist.set(m.artist, n + 1);
    picked.push(m);
    if (picked.length === slots) break;
  }
  // The archive songs take the places archive songs had, so the mix with well-known songs stays.
  let next = 0;
  return view.tracks.map((t) => (t.kind === "popular" ? t : picked[next++])).filter(Boolean);
}

function vibeText(words, value) {
  if (value === 0) return "No change";
  const side = value < 0 ? words.low : words.high;
  return Math.abs(value) === 2 ? `Much ${side.toLowerCase()}` : side;
}

function vibeSlider(vibe) {
  const words = VIBE_WORDS[vibe] ?? { name: vibe, low: "Less", high: "More" };
  const row = document.createElement("div");
  row.className = "vibe";
  const label = document.createElement("label");
  label.className = "vibe-name";
  label.htmlFor = `vibe-${vibe}`;
  label.textContent = words.name;
  const low = span(words.low, "vibe-end low");
  const high = span(words.high, "vibe-end high");
  low.setAttribute("aria-hidden", "true");
  high.setAttribute("aria-hidden", "true");
  const range = document.createElement("input");
  range.type = "range";
  range.id = `vibe-${vibe}`;
  range.min = "-2";
  range.max = "2";
  range.step = "1";
  range.value = "0";
  range.dataset.vibe = vibe;
  const update = () => {
    const value = Number(range.value);
    strengths[vibe] = value;
    range.setAttribute("aria-valuetext", vibeText(words, value));
    low.classList.toggle("on", value < 0);
    high.classList.toggle("on", value > 0);
    range.classList.toggle("moved", value !== 0);
    vibesReset.hidden = !Object.values(strengths).some(Boolean);
  };
  range.addEventListener("input", () => {
    update();
    if (current) render(current);
  });
  update();
  row.append(label, low, range, high);
  return row;
}

async function loadVibes() {
  try {
    vibeInfo = await getJson("/vibes");
  } catch {
    return; // no sliders: the lists work as before
  }
  const first = vibeInfo.vibes.filter((v) => FIRST_VIBES.includes(v));
  const rest = vibeInfo.vibes.filter((v) => !FIRST_VIBES.includes(v));
  $("vibe-sliders").replaceChildren(...first.map(vibeSlider));
  $("more-vibe-sliders").replaceChildren(...rest.map(vibeSlider));
  moreVibes.hidden = !rest.length;
  if (current) render(current);
}

vibesReset.addEventListener("click", () => {
  for (const range of vibesBox.querySelectorAll("input[type=range]")) {
    range.value = "0";
    range.dispatchEvent(new Event("input"));
  }
  vibesBox.querySelector("input[type=range]")?.focus();
});

loadVibes();

// ---------------------------------------------------------------------------
// Showing results

let firstResults = null; // so "more like this" can come back to the first results
let current = null; // the results on screen

async function moreLikeCatalogSong(track) {
  setBusy(true);
  try {
    const body = await getJson(`/tracks/${track.track_id}/similar?k=${RESULTS}`);
    show({ title: `Songs that sound like “${track.title ?? "Untitled"}” by ${track.artist ?? "an unknown artist"}`,
           tracks: body.results, pool: body.pool }, { nested: true });
  } catch (e) {
    say(e.message, { error: true });
  } finally {
    setBusy(false);
  }
}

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

// Draw the list. Rows already on screen are kept and only moved, so a song that's playing keeps
// playing while new results stream in around it.
function render(view) {
  resultsTitle.textContent = view.title;
  vibesBox.hidden = !(vibeInfo.vibes.length && view.pool?.length);
  view.rows ??= new Map(); // key -> { data, li }
  const rows = arranged(view).map((t) => {
    const key = t.kind === "popular" ? `popular:${plain(t.artist)}|${plain(t.title)}` : `catalog:${t.track_id}`;
    const data = JSON.stringify(t);
    let row = view.rows.get(key);
    if (!row || (row.data !== data && playing?.li !== row.li)) {
      row = { data, li: t.kind === "popular" ? popularRow(t, view.query) : catalogRow(t, view.query) };
      view.rows.set(key, row);
    }
    return row.li;
  });
  list.replaceChildren(...rows);
  if (playing && !list.contains(playing.li)) stopPlaying();
}

const PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11l9-5.5z"/></svg>';
const PAUSE = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 2.5h3v11h-3zM9.5 2.5h3v11h-3z"/></svg>';

function nameCell(title, artist) {
  const name = document.createElement("div");
  name.className = "name";
  name.append(title, document.createElement("br"));
  const by = document.createElement("span");
  by.className = "artist";
  by.textContent = artist;
  name.append(by);
  return name;
}

function playButton(li, label, source) {
  const play = document.createElement("button");
  play.className = "play";
  play.type = "button";
  play.innerHTML = PLAY;
  play.setAttribute("aria-label", label);
  play.addEventListener("click", () => toggle(li, play, source));
  return play;
}

function moreButton(title, onClick) {
  const more = document.createElement("button");
  more.className = "text-button more";
  more.type = "button";
  more.textContent = "More like this";
  more.setAttribute("aria-label", `More songs like “${title}”`);
  more.addEventListener("click", onClick);
  return more;
}

function link(text, href, label) {
  const a = document.createElement("a");
  a.href = href;
  a.textContent = text;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  if (label) a.setAttribute("aria-label", label);
  return a;
}

function span(text, className) {
  const s = document.createElement("span");
  s.textContent = text;
  if (className) s.className = className;
  return s;
}

// A Free Music Archive song: the whole song plays right here.
function catalogRow(track, query) {
  const li = document.createElement("li");
  li.className = "track";
  const title = track.title ?? "Untitled";
  const artist = track.artist ?? "Unknown artist";

  const play = playButton(li, `Play “${title}” by ${artist}`, async () => `/tracks/${track.track_id}/audio`);

  const about = document.createElement("div");
  about.className = "about";
  const match = document.createElement("span");
  match.className = "match";
  const score = Math.round(Math.max(0, Math.min(1, track.similarity)) * 100);
  match.style.setProperty("--m", (score / 100).toFixed(2));
  match.setAttribute("role", "img");
  match.setAttribute("aria-label", `Match ${score} out of 100`);
  match.title = `Match ${score} out of 100`;
  match.append(document.createElement("i"));
  const licence = span(shortLicence(track.license));
  if (track.license) licence.title = track.license;
  about.append(fmaLink(track), span(track.genre ?? "", "genre"), match, licence);

  const why = document.createElement("p");
  why.className = "why";
  if (track.reasons?.length) {
    why.textContent = track.basis === "genre"
      ? `Sounds like ${joinWords(track.reasons)}, from the genres of “${query?.title ?? "your song"}”`
      : `Both have ${joinWords(track.reasons)}`;
  }

  li.append(play, nameCell(title, artist), about, why, moreButton(title, () => moreLikeCatalogSong(track)));
  return li;
}

// Where an archive song lives: its page on freemusicarchive.org, which plays the whole song and
// credits the artist. If the song's own page is gone, the artist's page; if that's gone too, just the name.
function fmaLink(track) {
  if (!track.page_url) return span("Free Music Archive", "source");
  const artistPage = /\/music\/[^/]+\/?$/.test(track.page_url);
  const a = link("Free Music Archive", track.page_url, artistPage
    ? `${track.artist ?? "The artist"} on the Free Music Archive (opens a new tab)`
    : `“${track.title ?? "Untitled"}” on the Free Music Archive (opens a new tab)`);
  a.className = "source";
  return a;
}

// A well-known song found through listening data: a 30-second Apple Music preview plays here,
// next to a link to the song on Apple Music (Apple's terms ask for both together).
function popularRow(song, query) {
  const li = document.createElement("li");
  li.className = "track popular";
  const words = `${song.artist} ${song.title}`;

  const apple = link("Apple Music", `https://music.apple.com/search?term=${encodeURIComponent(words)}`,
    `“${song.title}” on Apple Music (opens a new tab)`);
  const play = playButton(li, `Play a preview of “${song.title}” by ${song.artist}`, async () => {
    const preview = await previewOf(song);
    apple.href = preview.page;
    return preview.url;
  });

  const about = document.createElement("div");
  about.className = "about";
  about.append(span("Well known", "source"));
  if (song.listeners) about.append(span(`${song.listeners.toLocaleString()} listeners on ListenBrainz`));
  about.append(apple,
    link("YouTube", `https://www.youtube.com/results?search_query=${encodeURIComponent(words)}`),
    link("Spotify", `https://open.spotify.com/search/${encodeURIComponent(words)}`));

  const why = document.createElement("p");
  why.className = "why";
  why.textContent = becauseOf(song, query);

  li.append(play, nameCell(song.title, song.artist), about, why,
    moreButton(song.title, () => songsLike(song)));
  return li;
}

// Last.fm pairs songs; ListenBrainz pairs artists.
function becauseOf(song, query) {
  const songs = `People who play “${query.title}” also play this`;
  if (!song.found_by.includes("listenbrainz")) return songs;
  if (!song.found_by.includes("lastfm")) return `People who listen to ${query.artist} also play ${song.artist}`;
  return `${songs}, and ${query.artist}'s listeners play ${song.artist} too`;
}

// The song's 30-second preview on iTunes: the result by the same artist with the same title.
const previews = new Map(); // so a second click doesn't ask Apple again

function previewOf(song) {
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

// ["a", "b", "c"] -> "a, b and c"
function joinWords(words) {
  return words.length < 2 ? words.join("") : `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}

// "Attribution-NonCommercial-ShareAlike 3.0 International" -> "CC BY-NC-SA 3.0"
function shortLicence(text) {
  if (!text) return "Licence unknown";
  if (!/attribution/i.test(text)) return text;
  const parts = ["BY"];
  if (/noncommercial/i.test(text)) parts.push("NC");
  if (/noderiv/i.test(text)) parts.push("ND");
  if (/sharealike/i.test(text)) parts.push("SA");
  const version = text.match(/\d\.\d/);
  return `CC ${parts.join("-")}${version ? " " + version[0] : ""}`;
}

// ---------------------------------------------------------------------------
// Playing: one shared player, one song at a time. `source` gives the audio's address
// (it may have to look it up first, like an Apple preview) or throws a message to show.

let playing = null;

async function toggle(li, button, source) {
  if (playing?.li === li) {
    if (player.paused) { player.play(); setPlaying(li, button, true); }
    else { player.pause(); setPlaying(li, button, false); }
    return;
  }
  stopPlaying();
  const mine = { li, button };
  playing = mine;
  setPlaying(li, button, true);
  let src;
  try {
    src = await source();
  } catch (e) {
    if (playing !== mine) return; // another song was picked meanwhile
    stopPlaying();
    say(e.message, { error: true });
    return;
  }
  if (playing !== mine) return; // another song was picked meanwhile
  player.src = src;
  player.play().catch(() => {
    if (playing !== mine) return; // stopped on purpose (another song, new results), not a failure
    stopPlaying();
    say("That song couldn't be played.", { error: true });
  });
}

function setPlaying(li, button, on) {
  li.classList.toggle("playing", on);
  button.innerHTML = on ? PAUSE : PLAY;
  button.setAttribute("aria-label", button.getAttribute("aria-label").replace(/^(Play|Pause)/, on ? "Pause" : "Play"));
}

function stopPlaying() {
  if (!playing) return;
  player.pause();
  setPlaying(playing.li, playing.button, false);
  playing = null;
}

player.addEventListener("ended", stopPlaying);
