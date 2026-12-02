// More Like This: record or upload a song, send it to the API, show similar songs.
//
// Both recordings and uploads are turned into WAV in the browser before sending.
// The server then only ever reads WAV, and the browser can decode formats the
// server can't (iPhone .m4a files, the microphone's own format).

const LISTEN_SECONDS = 15;
const MIN_SECONDS = 3;
const UPLOAD_SECONDS = 60; // the server only listens to the middle minute, so send no more
const SAMPLE_RATE = 48000;

const $ = (id) => document.getElementById(id);
const listenButton = $("listen");
const uploadButton = $("upload");
const fileInput = $("file");
const canvas = $("spectrogram");
const statusLine = $("status");
const results = $("results");
const resultsTitle = $("results-title");
const list = $("list");
const backButton = $("back");
const player = $("player");

// ---------------------------------------------------------------------------
// Spectrogram drawing, in the "magma" colours (dark purple -> orange -> pale yellow)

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
// Loudness range shown, in dB below the loudest sound: louder is brighter. Recordings
// differ a lot in level (a file vs. a distant microphone), so the top adapts to each one.
const RANGE_DB = 70;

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
    this.x = 0;
    this.top = -60; // raised as louder sounds arrive
  }

  // Which frequency bin each pixel row shows, for an FFT with `bins` bins up to `nyquist` Hz.
  rowsToBins(bins, nyquist) {
    const h = this.el.height;
    return Array.from({ length: h }, (_, y) => {
      const hz = LOW_HZ * (HIGH_HZ / LOW_HZ) ** ((h - 1 - y) / (h - 1));
      return Math.min(bins - 1, Math.round((hz / nyquist) * bins));
    });
  }

  // The decibel value shown in each pixel row.
  pick(db, rows) {
    return Float32Array.from(rows, (bin) => db[bin]);
  }

  // Draw one column (one value per pixel row) from x0 up to, not including, x1.
  column(values, x0, x1) {
    const h = this.el.height;
    const image = this.ctx.createImageData(1, h);
    for (let y = 0; y < h; y++) {
      const v = Math.round(Math.max(0, Math.min(1, 1 - (this.top - values[y]) / RANGE_DB)) * 255);
      image.data.set([LUT[v * 3], LUT[v * 3 + 1], LUT[v * 3 + 2], 255], y * 4);
    }
    for (let x = Math.floor(x0); x < Math.floor(x1); x++) this.ctx.putImageData(image, x, 0);
  }

  // Live drawing: the brightest colour follows the loudest sound heard so far.
  liveColumn(db, rows, x0, x1) {
    const values = this.pick(db, rows);
    for (const v of values) if (Number.isFinite(v) && v > this.top) this.top = v;
    this.column(values, x0, x1);
  }

  // A whole recording at once (for uploads).
  drawSamples(samples, rate) {
    this.reset();
    const n = 2048, w = this.el.width;
    const rows = this.rowsToBins(n / 2, rate / 2);
    const window_ = hann(n);
    const columns = [];
    for (let x = 0; x < w; x++) {
      const start = Math.max(0, Math.min(samples.length - n, Math.floor((x / w) * samples.length)));
      columns.push(this.pick(spectrumDb(samples.subarray(start, start + n), window_), rows));
    }
    // Brightest colour at the 99.5th percentile, so a few spikes don't darken everything else.
    const all = Float32Array.from(columns.flatMap((c) => Array.from(c))).sort();
    this.top = all[Math.floor(all.length * 0.995)];
    columns.forEach((values, x) => this.column(values, x, x + 1));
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
spectrogram.reset();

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

function concat(chunks) {
  const out = new Float32Array(chunks.reduce((n, c) => n + c.length, 0));
  let offset = 0;
  for (const c of chunks) { out.set(c, offset); offset += c.length; }
  return out;
}

// ---------------------------------------------------------------------------
// Status line and busy state

function say(message, { error = false } = {}) {
  statusLine.textContent = message;
  statusLine.classList.toggle("error", error);
}

function setBusy(busy) {
  listenButton.disabled = busy;
  uploadButton.disabled = busy;
}

// ---------------------------------------------------------------------------
// Listening through the microphone

const TAP = `
class Tap extends AudioWorkletProcessor {
  process(inputs) {
    const channel = inputs[0][0];
    if (channel) this.port.postMessage(channel.slice(0));
    return true;
  }
}
registerProcessor("tap", Tap);`;

let recording = null; // set while listening

async function startListening() {
  let stream;
  try {
    // Echo cancellation, noise suppression and automatic gain are made for voices
    // on calls. They treat music as noise and damage it, so all three are off.
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
    });
  } catch (e) {
    say(e.name === "NotAllowedError"
      ? "Microphone access is blocked. Allow it from the icon in your browser's address bar, or upload a song instead."
      : "No microphone was found. Upload a song instead.", { error: true });
    return;
  }

  const audio = new AudioContext({ sampleRate: SAMPLE_RATE });
  const source = audio.createMediaStreamSource(stream);
  const analyser = audio.createAnalyser();
  analyser.fftSize = 2048;
  analyser.smoothingTimeConstant = 0.3;
  await audio.audioWorklet.addModule(URL.createObjectURL(new Blob([TAP], { type: "text/javascript" })));
  const tap = new AudioWorkletNode(audio, "tap");
  const silent = audio.createGain();
  silent.gain.value = 0; // the tap must be connected to run, but we don't want to hear ourselves
  source.connect(analyser);
  source.connect(tap).connect(silent).connect(audio.destination);

  const chunks = [];
  tap.port.onmessage = (event) => chunks.push(event.data);

  spectrogram.reset();
  const rows = spectrogram.rowsToBins(analyser.frequencyBinCount, audio.sampleRate / 2);
  const db = new Float32Array(analyser.frequencyBinCount);
  const started = performance.now();

  recording = { stream, audio, chunks, frame: 0 };
  listenButton.setAttribute("aria-pressed", "true");
  listenButton.querySelector(".record-label").textContent = "Stop";
  uploadButton.disabled = true;

  const draw = () => {
    if (!recording) return;
    const seconds = (performance.now() - started) / 1000;
    analyser.getFloatFrequencyData(db);
    // The drawing fills the strip from left to right over the 15 seconds: it is also the progress bar.
    const x = Math.min(1, seconds / LISTEN_SECONDS) * canvas.width;
    spectrogram.liveColumn(db, rows, spectrogram.x, Math.max(x, spectrogram.x + 1));
    spectrogram.x = Math.max(x, spectrogram.x + 1);
    say(`Listening… ${Math.ceil(LISTEN_SECONDS - seconds)} s left`);
    if (seconds >= LISTEN_SECONDS) stopListening();
    else recording.frame = requestAnimationFrame(draw);
  };
  recording.frame = requestAnimationFrame(draw);
}

async function stopListening() {
  if (!recording) return;
  const { stream, audio, chunks, frame } = recording;
  recording = null;
  cancelAnimationFrame(frame);
  stream.getTracks().forEach((t) => t.stop());
  const rate = audio.sampleRate;
  await audio.close();
  listenButton.setAttribute("aria-pressed", "false");
  listenButton.querySelector(".record-label").textContent = "Listen";
  uploadButton.disabled = false;

  const samples = concat(chunks);
  if (samples.length < MIN_SECONDS * rate) {
    say(`That was under ${MIN_SECONDS} seconds. Let it listen a little longer.`, { error: true });
    return;
  }
  await search(toWav(samples, rate), "your recording");
}

listenButton.addEventListener("click", () => (recording ? stopListening() : startListening()));

// ---------------------------------------------------------------------------
// Uploading a file

uploadButton.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", async () => {
  const file = fileInput.files[0];
  fileInput.value = "";
  if (!file) return;
  setBusy(true);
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
  spectrogram.drawSamples(samples, decoded.sampleRate);
  await search(toWav(samples, decoded.sampleRate), file.name.replace(/\.[^.]+$/, ""));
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

// ---------------------------------------------------------------------------
// Searching and showing results

let firstResults = null; // so "more like this" can come back to the original search

async function search(wav, label) {
  setBusy(true);
  say("Finding songs that sound like this…");
  const form = new FormData();
  form.append("file", wav, "recording.wav");
  try {
    const response = await fetch("/search?k=10", { method: "POST", body: form });
    const body = await response.json();
    if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "The search failed. Try again.");
    say(`Listened to ${Math.round(body.seconds_used)} seconds.`);
    firstResults = { title: `Songs that sound like ${label}`, tracks: body.results };
    show(firstResults);
  } catch (e) {
    say(e instanceof TypeError ? "Can't reach the server. Check that it's running and try again." : e.message,
      { error: true });
  } finally {
    setBusy(false);
  }
}

async function moreLike(track) {
  const response = await fetch(`/tracks/${track.track_id}/similar?k=10`);
  if (!response.ok) {
    say("Couldn't load songs like that one. Try again.", { error: true });
    return;
  }
  show({ title: `Songs like “${track.title ?? "Untitled"}” by ${track.artist ?? "an unknown artist"}`,
         tracks: await response.json() }, { nested: true });
}

backButton.addEventListener("click", () => show(firstResults));

function show({ title, tracks }, { nested = false } = {}) {
  stopPlaying();
  results.hidden = false;
  backButton.hidden = !nested;
  resultsTitle.textContent = title;
  list.replaceChildren(...tracks.map(row));
  resultsTitle.focus({ preventScroll: true });
  results.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

const PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11l9-5.5z"/></svg>';
const PAUSE = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 2.5h3v11h-3zM9.5 2.5h3v11h-3z"/></svg>';

function row(track) {
  const li = document.createElement("li");
  li.className = "track";
  li.dataset.id = track.track_id;
  const title = track.title ?? "Untitled";
  const artist = track.artist ?? "Unknown artist";

  const play = document.createElement("button");
  play.className = "play";
  play.type = "button";
  play.innerHTML = PLAY;
  play.setAttribute("aria-label", `Play “${title}” by ${artist}`);
  play.addEventListener("click", () => toggle(li, track, play));

  const name = document.createElement("div");
  name.className = "name";
  name.append(title, document.createElement("br"));
  const by = document.createElement("span");
  by.className = "artist";
  by.textContent = artist;
  name.append(by);

  const about = document.createElement("div");
  about.className = "about";
  const genre = document.createElement("span");
  genre.className = "genre";
  genre.textContent = track.genre ?? "";
  const match = document.createElement("span");
  match.className = "match";
  match.style.setProperty("--m", Math.max(0, Math.min(1, track.similarity)).toFixed(3));
  match.setAttribute("role", "img");
  match.setAttribute("aria-label", `Similarity ${Math.round(track.similarity * 100)} out of 100`);
  match.title = `Similarity ${Math.round(track.similarity * 100)} out of 100`;
  match.append(document.createElement("i"));
  const licence = document.createElement("span");
  licence.className = "licence";
  licence.textContent = shortLicence(track.license);
  if (track.license) licence.title = track.license;
  about.append(genre, match, licence);

  const more = document.createElement("button");
  more.className = "text-button more";
  more.type = "button";
  more.textContent = "More like this";
  more.setAttribute("aria-label", `More songs like “${title}”`);
  more.addEventListener("click", () => moreLike(track));

  li.append(play, name, about, more);
  return li;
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
// Playing results: one shared player, one song at a time

let playing = null;

function toggle(li, track, button) {
  if (playing?.li === li) {
    if (player.paused) { player.play(); setPlaying(li, button, true); }
    else { player.pause(); setPlaying(li, button, false); }
    return;
  }
  stopPlaying();
  player.src = `/tracks/${track.track_id}/audio`;
  player.play().catch(() => say("That song couldn't be played.", { error: true }));
  playing = { li, button };
  setPlaying(li, button, true);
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
