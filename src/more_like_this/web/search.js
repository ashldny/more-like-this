// The song search box, the same on the main page and the rating page: suggestions while you type
// (iTunes, then MusicBrainz when iTunes has nothing that fits), a pasted Spotify, YouTube or Apple
// Music link, or Search for a list of songs to choose from.
//
// Each page has the same elements (ids q, go, find, suggestions, choices, choice-list) and says
// what happens once a song is chosen: onPick({ artist, title, artwork?, mbid?, year? }).

import { getJson, itunes, plain } from "./shared.js";

const SUGGEST_DELAY_MS = 250; // wait for a pause in typing before asking
const SLOW_MS = 6000; // when a MusicBrainz word search takes this long, say so
const SITES = { spotify: "Spotify", youtube: "YouTube", apple: "Apple Music" };

const isLink = (text) => /^https?:\/\/\S+$/i.test(text);

// Does a suggestion fit what's typed? Every word must start a word of its title or artist,
// so a half-typed last word ("summer brockham") still counts.
function fits(text, song) {
  const words = plain(`${song.title} ${song.artist}`).split(" ");
  return plain(text).split(" ").every((typed) => words.some((w) => w.startsWith(typed)));
}

// MusicBrainz allows one request a second for the whole site, so these go one at a time,
// and one whose words have changed by its turn is never sent.
let musicBrainzTurn = Promise.resolve();

function musicBrainzSuggestions(text, stale) {
  const ask = async () => {
    if (stale()) return [];
    try {
      const found = await getJson(`/songs/suggest?q=${encodeURIComponent(text)}`);
      return found.map((s) => ({ artist: s.artist, title: s.title, year: s.year ? String(s.year) : undefined }));
    } catch {
      return []; // busy or unreachable: the iTunes songs, or Search, still work
    }
  };
  const answer = musicBrainzTurn.then(ask);
  musicBrainzTurn = answer;
  return answer;
}

// say(message, { error }) shows a line under the box; setBusy(busy) disables the page's buttons.
export function setUpSearch({ onPick, say, setBusy }) {
  const $ = (id) => document.getElementById(id);
  const form = $("find");
  const input = $("q");
  const choices = $("choices");
  const choiceList = $("choice-list");
  const suggestBox = $("suggestions");

  // -------------------------------------------------------------------------
  // Suggestions while you type (an ARIA combobox: arrow keys move, Enter picks, Escape closes)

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
    const n = suggestions.length;
    if (suggestBox.hidden || !n) return;
    if (event.key === "ArrowDown") setActive((active + 1) % n);
    else if (event.key === "ArrowUp") setActive(active <= 0 ? n - 1 : active - 1);
    else if (event.key === "Escape") closeSuggestions();
    else if (event.key === "Enter" && active >= 0) pick(suggestions[active]);
    else return;
    event.preventDefault();
  });

  // Close the list when focus leaves the search box (a click on a suggestion keeps focus: see mousedown below).
  input.addEventListener("blur", () => closeSuggestions());

  // iTunes answers fastest and has artwork, but its catalogue has gaps (most of BROCKHAMPTON, for
  // one), and then it offers whatever is closest. So when none of its songs fits the words, the
  // server also asks MusicBrainz, and the list is shown once both have answered.
  async function suggest(text) {
    const mine = ++asked;
    const stale = () => mine !== asked || input.value.trim() !== text || document.activeElement !== input;
    let fromItunes = [];
    try {
      fromItunes = (await itunes(text, 8)).map((r) => ({
        artist: r.artistName, title: r.trackName, artwork: r.artworkUrl60, year: r.releaseDate?.slice(0, 4),
      }));
    } catch {
      // no iTunes: MusicBrainz below, and Search still works
    }
    if (stale()) return;
    let found = fromItunes;
    if (!fromItunes.some((s) => s.artist && s.title && fits(text, s))) {
      showLooking();
      const fromMusicBrainz = await musicBrainzSuggestions(text, stale);
      if (stale()) return;
      const fitting = [...fromMusicBrainz, ...fromItunes].filter((s) => s.artist && s.title && fits(text, s));
      // Nothing fits either way: probably a typo, which iTunes is better at forgiving.
      found = fitting.length ? fitting : fromItunes.length ? fromItunes : fromMusicBrainz;
    }
    const seen = new Set();
    suggestions = found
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
    openSuggestions();
    setActive(0); // Enter picks the first one, as the highlight shows
  }

  // While MusicBrainz is asked, one line says so (it isn't a choice: arrow keys skip it).
  function showLooking() {
    const li = document.createElement("li");
    li.className = "suggestion-looking";
    li.textContent = "Looking further…";
    suggestions = [];
    setActive(-1);
    suggestBox.replaceChildren(li);
    openSuggestions();
  }

  function openSuggestions() {
    suggestBox.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function suggestionRow(song, i) {
    const li = document.createElement("li");
    li.id = `suggestion-${i}`;
    li.className = "suggestion";
    li.setAttribute("role", "option");
    let art;
    if (song.artwork) {
      art = document.createElement("img");
      art.src = song.artwork;
      art.alt = "";
      art.width = art.height = 40;
      art.loading = "lazy";
    } else {
      art = document.createElement("span"); // MusicBrainz has no artwork: an empty square keeps rows aligned
      art.className = "no-art";
    }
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
    // iTunes' small picture, asked for larger: the song's cover heads the page straight away.
    const artwork = song.artwork?.replace("/60x60bb", "/300x300bb");
    onPick({ artist: song.artist, title: song.title, artwork });
  }

  // -------------------------------------------------------------------------
  // Searching: a pasted link, or words (MusicBrainz, when there are no suggestions to pick from)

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
    const slow = setTimeout(() => say(`MusicBrainz is slow right now. Still looking up “${text}”…`), SLOW_MS);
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
      clearTimeout(slow);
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
    button.addEventListener("click", () => onPick(song));
    li.append(button);
    return li;
  }

  // A Spotify, YouTube or Apple Music link: the server reads the song's name from the site's
  // public link preview (never its audio). Spotify's preview has no artist, so its title goes
  // into the box and the suggestions offer the versions to pick from.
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
      onPick({ artist: song.artist, title: song.title });
    } else {
      input.value = song.title;
      input.focus();
      say(`That's “${song.title}”, but ${SITES[song.source]} doesn't say who it's by. Pick the right one below.`);
      suggest(song.title);
    }
  }

  return { closeSuggestions };
}
