// The private ratings dashboard: asks /admin/api/stats for the numbers (dashboard.py) and draws them.
// Everything from the server goes into the page as text (textContent), never as HTML.

const $ = (id) => document.getElementById(id);
const SVG = "http://www.w3.org/2000/svg";
const COLORS = { fits: "#257de0", sort_of: "#b9b3c2", doesnt: "#ec4647", count: "#b5367a", surface: "#f9f8fb" };
// Stacked from the baseline up: "fits" sits on the axis, so its trend reads straight off it.
const ANSWERS = [
  { key: "fits", label: "Fits", color: COLORS.fits },
  { key: "sort_of", label: "Sort of", color: COLORS.sort_of },
  { key: "doesnt", label: "Doesn't fit", color: COLORS.doesnt },
];
const LEFT_TO_RIGHT = [ANSWERS[2], ANSWERS[1], ANSWERS[0]]; // in a 100% bar: doesn't fit .. fits
const LAST_FAMILIES = ["Other", "No genres yet"];
const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const KEY_STORE = "mlt-admin-key";
const me = localStorage.getItem("mlt-rater"); // this browser's rater id, set by the rating page
const tz = -new Date().getTimezoneOffset();

const state = {
  data: null,
  rater: "",
  familyCount: "songs",
  tagCount: "suggestions",
  table: "songs",
  sort: { songs: { key: "last", dir: -1 }, suggestions: { key: "n", dir: -1 } },
  filter: "",
  family: "",
};

// ---------------------------------------------------------------------------
// Formatting

const number = new Intl.NumberFormat();
const fmt = (v) => (v == null ? "–" : number.format(Math.round(v)));
const pct = (v) => (v == null ? "–" : `${Math.round(v * 100)}%`);
const pctMargin = (v, m) => (v == null ? "–" : m == null ? pct(v) : `${pct(v)} ±${Math.round(m * 100)}`);
const dayDate = (iso) => {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d);
};
const dayShort = (iso) => dayDate(iso).toLocaleDateString(undefined, { day: "numeric", month: "short" });
const dayLong = (iso) =>
  dayDate(iso).toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short", year: "numeric" });
const when = (ts) =>
  new Date(ts * 1000).toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
const dateOf = (ts) => new Date(ts * 1000).toLocaleDateString(undefined, { day: "numeric", month: "short" });
const plural = (n, one, many = `${one}s`) => `${fmt(n)} ${n === 1 ? one : many}`;

// ---------------------------------------------------------------------------
// Building the page

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") node.className = v;
    else if (k === "style") Object.assign(node.style, v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  node.append(...children.flat().filter((c) => c != null && c !== false));
  return node;
}

function svg(tag, attrs = {}, ...children) {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) node.setAttribute(k, v);
  node.append(...children.flat().filter((c) => c != null));
  return node;
}

function empty(box, text = "Nothing to show yet.") {
  box.replaceChildren(el("p", { class: "empty" }, text));
}

// A tooltip: lines are [heading, [color or null, text], ...].
const tip = $("tip");
function showTip(lines, x, y) {
  const [head, ...rows] = lines;
  tip.replaceChildren(
    el("strong", {}, head),
    ...rows.map(([color, text]) =>
      el("span", { class: "tip-row" }, color ? el("span", { class: "swatch", style: { background: color } }) : null, text),
    ),
  );
  tip.hidden = false;
  const r = tip.getBoundingClientRect();
  const left = Math.min(x + 14, window.innerWidth - r.width - 8);
  const top = y + 14 + r.height > window.innerHeight ? y - r.height - 10 : y + 14;
  tip.style.left = `${Math.max(8, left)}px`;
  tip.style.top = `${Math.max(8, top)}px`;
}
function hideTip() {
  tip.hidden = true;
}
function withTip(node, lines, onEnter, onLeave) {
  node.setAttribute("tabindex", "0");
  node.setAttribute("aria-label", lines.flat().filter((x) => typeof x === "string" && !x.startsWith("#")).join(", "));
  node.addEventListener("mousemove", (e) => showTip(lines, e.clientX, e.clientY));
  node.addEventListener("mouseenter", () => onEnter?.());
  node.addEventListener("focus", () => {
    const r = node.getBoundingClientRect();
    showTip(lines, r.left + r.width / 2, r.top);
    onEnter?.();
  });
  for (const ev of ["mouseleave", "blur"]) {
    node.addEventListener(ev, () => {
      hideTip();
      onLeave?.();
    });
  }
  return node;
}

function answerLines(head, a) {
  return [
    head,
    ...[...ANSWERS].reverse().map((s) => [s.color, `${s.label}: ${fmt(a[s.key])}${a.n ? ` (${pct(a[s.key] / a.n)})` : ""}`]),
    ...(a.margin != null ? [[null, `Fit share ${pctMargin(a.fit_share, a.margin)} (95% margin of error)`]] : []),
  ];
}

function legend(box, series) {
  box.replaceChildren(
    ...series.map((s) => el("li", {}, el("span", { class: "swatch", style: { background: s.color } }), s.label)),
  );
}

// ---------------------------------------------------------------------------
// Charts

function ticks(max, count = 4) {
  if (max <= 0) return [0, 1];
  const raw = max / count;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 5, 10].map((m) => m * mag).find((s) => s >= raw);
  const out = [];
  for (let v = 0; v < max + step; v += step) {
    out.push(Math.round(v * 1e6) / 1e6);
    if (v >= max) break;
  }
  return out;
}

// A column with a 4px rounded top and a square foot on the baseline.
function columnPath(x, y, w, h, r) {
  r = Math.min(r, w / 2, h);
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
}

const chartWidth = (box) => Math.max(box.clientWidth || box.parentElement.clientWidth, 260);

// Stacked (or single) columns. rows: objects; series: [{key, label, color}].
function columns(box, rows, { series, xLabel, tipLines, height = 220, labelGap = 46 }) {
  if (!rows.length) return empty(box, "Nothing rated yet.");
  const W = chartWidth(box);
  const m = { t: 10, r: 6, b: 24, l: 40 };
  const pw = W - m.l - m.r;
  const ph = height - m.t - m.b;
  const total = (r) => series.reduce((sum, s) => sum + r[s.key], 0);
  const ys = ticks(Math.max(...rows.map(total), 1));
  const top = ys.at(-1);
  const y = (v) => m.t + ph - (v / top) * ph;
  const band = pw / rows.length;
  const bw = Math.min(24, Math.max(2, band * 0.72));
  const every = Math.max(1, Math.ceil(labelGap / band));

  const root = svg("svg", { viewBox: `0 0 ${W} ${height}`, height });
  root.append(
    svg("g", { class: "grid" }, ys.map((v) => svg("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v) }))),
    ...ys.map((v) => svg("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, fmt(v))),
  );
  rows.forEach((r, i) => {
    const x = m.l + i * band + (band - bw) / 2;
    const parts = series.filter((s) => r[s.key] > 0);
    let acc = 0;
    parts.forEach((s, j) => {
      const h = (r[s.key] / top) * ph;
      const y1 = y(acc + r[s.key]);
      const gap = j > 0 && h > 3 ? 2 : 0; // the surface gap between stacked parts
      const shape =
        j === parts.length - 1
          ? svg("path", { d: columnPath(x, y1, bw, h - gap, 4), fill: s.color })
          : svg("rect", { x, y: y1, width: bw, height: Math.max(0, h - gap), fill: s.color });
      root.append(shape);
      acc += r[s.key];
    });
    if (i % every === 0) {
      root.append(svg("text", { x: x + bw / 2, y: height - 6, "text-anchor": "middle" }, xLabel(r, i)));
    }
    root.append(withTip(svg("rect", { class: "hit", x: m.l + i * band, y: m.t, width: band, height: ph }), tipLines(r)));
  });
  root.append(svg("line", { class: "baseline", x1: m.l, x2: W - m.r, y1: y(0), y2: y(0) }));
  box.replaceChildren(root);
}

// One line with a light wash under it, a dot and its value at the end, and a crosshair on hover.
function line(box, rows, { value, xLabel, tipLines, height = 220, labelGap = 60 }) {
  if (!rows.length) return empty(box, "Nothing rated yet.");
  const W = chartWidth(box);
  const m = { t: 14, r: 44, b: 24, l: 44 };
  const pw = W - m.l - m.r;
  const ph = height - m.t - m.b;
  const ys = ticks(Math.max(...rows.map(value), 1));
  const top = ys.at(-1);
  const step = rows.length > 1 ? pw / (rows.length - 1) : 0;
  const x = (i) => m.l + (rows.length > 1 ? i * step : pw / 2);
  const y = (v) => m.t + ph - (v / top) * ph;
  const pts = rows.map((r, i) => [x(i), y(value(r))]);
  const d = pts.map(([px, py], i) => `${i ? "L" : "M"}${px},${py}`).join("");
  const root = svg("svg", { viewBox: `0 0 ${W} ${height}`, height });
  root.append(
    svg("g", { class: "grid" }, ys.map((v) => svg("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v) }))),
    ...ys.map((v) => svg("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, fmt(v))),
    svg("path", { d: `${d}L${pts.at(-1)[0]},${y(0)}L${pts[0][0]},${y(0)}Z`, fill: COLORS.count, opacity: 0.1 }),
    svg("path", { d, fill: "none", stroke: COLORS.count, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }),
    svg("line", { class: "baseline", x1: m.l, x2: W - m.r, y1: y(0), y2: y(0) }),
  );
  const [ex, ey] = pts.at(-1);
  root.append(
    svg("circle", { cx: ex, cy: ey, r: 5, fill: COLORS.count, stroke: COLORS.surface, "stroke-width": 2 }),
    svg("text", { class: "value", x: ex + 9, y: ey + 4 }, fmt(value(rows.at(-1)))),
  );
  const every = Math.max(1, Math.ceil(labelGap / Math.max(step, 1)));
  rows.forEach((r, i) => {
    if (i % every === 0 || (rows.length === 1)) {
      root.append(svg("text", { x: x(i), y: height - 6, "text-anchor": "middle" }, xLabel(r)));
    }
  });
  const cross = svg("line", { y1: m.t, y2: y(0), stroke: "#5d5068", "stroke-width": 1, visibility: "hidden" });
  const dot = svg("circle", { r: 5, fill: COLORS.count, stroke: COLORS.surface, "stroke-width": 2, visibility: "hidden" });
  root.append(cross, dot);
  const half = rows.length > 1 ? step / 2 : pw / 2;
  rows.forEach((r, i) => {
    const hit = svg("rect", { class: "hit", x: x(i) - half, y: m.t, width: half * 2, height: ph });
    root.append(
      withTip(
        hit,
        tipLines(r),
        () => {
          cross.setAttribute("x1", x(i));
          cross.setAttribute("x2", x(i));
          dot.setAttribute("cx", x(i));
          dot.setAttribute("cy", y(value(r)));
          cross.setAttribute("visibility", "visible");
          dot.setAttribute("visibility", "visible");
        },
        () => {
          cross.setAttribute("visibility", "hidden");
          dot.setAttribute("visibility", "hidden");
        },
      ),
    );
  });
  box.replaceChildren(root);
}

// Horizontal bars of one count each, labelled at the tip.
// A row that does something when clicked or when Enter/Space is pressed on it.
function clickable(node, onPick) {
  if (!onPick) return node;
  node.classList.add("clickable");
  node.setAttribute("role", "button");
  node.addEventListener("click", onPick);
  node.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      onPick();
    }
  });
  return node;
}

function bars(box, rows, { label, value, tipLines, onPick }) {
  if (!rows.length) return empty(box);
  const max = Math.max(...rows.map(value), 1);
  box.replaceChildren(
    el(
      "div",
      { class: "hbars" },
      rows.map((r) =>
        clickable(
          withTip(
            el(
              "div",
              { class: "hrow" },
              el("span", { class: "hlabel", title: label(r) }, label(r)),
              el(
                "span",
                { class: "htrack" },
                el("span", { class: "hbar", style: { width: `${(value(r) / max) * 100}%`, background: COLORS.count } }),
                el("span", { class: "hval" }, fmt(value(r))),
              ),
            ),
            tipLines(r),
          ),
          onPick && (() => onPick(r)),
        ),
      ),
    ),
  );
}

// 100% bars split by answer (doesn't fit .. fits), each share printed inside when it fits.
function splits(box, rows, { label, tipLines }) {
  if (!rows.length) return empty(box, "Not enough ratings yet.");
  box.replaceChildren(
    el(
      "div",
      { class: "hbars" },
      rows.map((r) =>
        withTip(
          el(
            "div",
            { class: "hrow" },
            el("span", { class: "hlabel", title: label(r) }, label(r)),
            el("span", { class: "hsplit" }, LEFT_TO_RIGHT.filter((s) => r[s.key] > 0).map((s) => {
              const share = r[s.key] / r.n;
              return el("span", { class: "hpart", style: { flexGrow: share, background: s.color } }, share >= 0.15 ? pct(share) : "");
            })),
            el("span", { class: "hval" }, fmt(r.n)),
          ),
          tipLines(r),
        ),
      ),
    ),
  );
}

// The same numbers as a plain table, for reading exact values.
function plainTable(box, cols, rows) {
  box.replaceChildren(
    el(
      "div",
      { class: "table-wrap" },
      el(
        "table",
        {},
        el("thead", {}, el("tr", {}, cols.map((c) => el("th", { class: c.num ? "num" : null }, c.label)))),
        el("tbody", {}, rows.map((r) => el("tr", {}, cols.map((c) => el("td", { class: c.num ? "num" : null }, c.value(r)))))),
      ),
    ),
  );
}

// ---------------------------------------------------------------------------
// Sections

function renderHero(d) {
  const t = d.totals;
  $("t-ratings").textContent = fmt(t.n);
  const split = $("answer-split");
  split.replaceChildren(
    ...LEFT_TO_RIGHT.filter((s) => t[s.key] > 0).map((s) => {
      const share = t[s.key] / t.n;
      return withTip(
        el("span", { class: "split-part", style: { flexGrow: share, background: s.color, color: "#24162f" } }, share >= 0.1 ? pct(share) : ""),
        [s.label, [s.color, `${fmt(t[s.key])} ratings (${pct(share)})`]],
      );
    }),
  );
  split.setAttribute("aria-label", LEFT_TO_RIGHT.map((s) => `${s.label} ${fmt(t[s.key])}`).join(", "));
  legend($("answer-legend"), LEFT_TO_RIGHT);

  const tile = (label, value, note, title) =>
    el("div", { class: "tile", title }, el("dt", {}, label), el("dd", {}, value), note ? el("dd", { class: "tile-note" }, note) : null);
  const where = Object.entries(t.where).filter(([, n]) => n).map(([w, n]) => `${fmt(n)} ${w.toLowerCase()}`).join(" · ");
  $("tiles").replaceChildren(
    tile("Songs looked up", fmt(t.songs), `${plural(t.rounds, "rating round")}, ${fmt(t.rounds_finished)} finished`),
    tile("Different suggestions rated", fmt(t.suggestions), t.suggestions ? `${(t.n / t.suggestions).toFixed(1)} ratings each on average` : null),
    tile("Answered “fits”", pct(t.fit_share), `${fmt(t.fits)} of ${fmt(t.n)} answers`),
    tile("Rated today", fmt(t.today), `${fmt(t.last_7_days)} in the last 7 days`),
    tile("Days with ratings", fmt(t.days_active), t.first_day ? `since ${dayShort(t.first_day)}` : null),
    tile("Streak", plural(t.streak, "day"), `best: ${plural(t.longest_streak, "day")}`, "Days in a row with at least one rating, up to today or yesterday."),
    tile("Busiest day", t.best_day ? fmt(t.best_day.n) : "–", t.best_day ? dayLong(t.best_day.date) : null),
    tile("Per rating day", t.per_active_day ? fmt(t.per_active_day) : "–", where || null),
  );
}

function renderTime(d) {
  const tipDay = (r) => [...answerLines(dayLong(r.date), r), [null, `New songs looked up: ${fmt(r.songs)}`]];
  $("daily-title").textContent = d.totals.best_day
    ? `Ratings per day: the busiest was ${dayShort(d.totals.best_day.date)}, with ${fmt(d.totals.best_day.n)}`
    : "Ratings per day";
  columns($("daily"), d.by_day, { series: ANSWERS, xLabel: (r) => dayShort(r.date), tipLines: tipDay, height: 240 });
  plainTable($("daily-table"), [
    { label: "Day", value: (r) => dayLong(r.date) },
    { label: "Fits", num: true, value: (r) => fmt(r.fits) },
    { label: "Sort of", num: true, value: (r) => fmt(r.sort_of) },
    { label: "Doesn't fit", num: true, value: (r) => fmt(r.doesnt) },
    { label: "Ratings", num: true, value: (r) => fmt(r.n) },
    { label: "Running total", num: true, value: (r) => fmt(r.cumulative) },
    { label: "New songs", num: true, value: (r) => fmt(r.songs) },
  ], [...d.by_day].reverse());

  $("cumulative-sub").textContent = d.by_day.length
    ? `${fmt(d.totals.n)} ratings over ${plural(d.by_day.length, "day")}, ${fmt(d.totals.days_active)} of them with ratings.`
    : "";
  line($("cumulative"), d.by_day, {
    value: (r) => r.cumulative,
    xLabel: (r) => dayShort(r.date),
    tipLines: (r) => [dayLong(r.date), [COLORS.count, `${fmt(r.cumulative)} ratings in all`], [null, `${fmt(r.n)} that day`]],
  });

  const hours = d.by_hour.map((v, h) => ({ v, h }));
  columns($("hours"), hours, {
    series: [{ key: "v", label: "Ratings", color: COLORS.count }],
    xLabel: (r) => `${String(r.h).padStart(2, "0")}:00`,
    tipLines: (r) => [`${String(r.h).padStart(2, "0")}:00–${String(r.h).padStart(2, "0")}:59`, [COLORS.count, `${fmt(r.v)} ratings`]],
    height: 150,
    labelGap: 60,
  });
  const days = d.by_weekday.map((v, i) => ({ v, day: WEEKDAYS[i] }));
  columns($("weekdays"), days, {
    series: [{ key: "v", label: "Ratings", color: COLORS.count }],
    xLabel: (r) => r.day,
    tipLines: (r) => [r.day, [COLORS.count, `${fmt(r.v)} ratings`]],
    height: 150,
    labelGap: 20,
  });
}

function familyRank(a, b, key) {
  const last = (f) => LAST_FAMILIES.indexOf(f.family);
  return (last(a) - last(b)) || (b[key] - a[key]) || a.family.localeCompare(b.family);
}

function renderGenres(d) {
  const key = state.familyCount;
  const rows = d.families.filter((f) => f[key] > 0).sort((a, b) => familyRank(a, b, key));
  const top = rows.find((f) => !LAST_FAMILIES.includes(f.family));
  const total = rows.reduce((s, f) => s + f[key], 0);
  $("families-title").textContent = top
    ? `Genre spread: ${top.family} leads with ${pct(top[key] / total)}`
    : "Genre spread";
  $("families-sub").textContent =
    key === "songs"
      ? "The genre family of each song you looked up to rate suggestions for."
      : "The genre family of each different suggestion you rated.";
  bars($("families"), rows, {
    label: (f) => f.family,
    value: (f) => f[key],
    tipLines: (f) => [
      f.family,
      [null, `${fmt(f.songs)} songs looked up · ${fmt(f.suggestions)} suggestions`],
      ...answerLines("", f).slice(1),
      [null, "Click to see these songs in the table"],
    ],
    onPick: (f) => showFamilyInTable(f.family, key),
  });
  plainTable($("families-table"), [
    { label: "Family", value: (f) => f.family },
    { label: "Songs looked up", num: true, value: (f) => fmt(f.songs) },
    { label: "Suggestions", num: true, value: (f) => fmt(f.suggestions) },
    { label: "Ratings", num: true, value: (f) => fmt(f.n) },
    { label: "Fits", num: true, value: (f) => pct(f.fit_share) },
  ], [...d.families].filter((f) => f.songs || f.suggestions).sort((a, b) => familyRank(a, b, "suggestions")));

  const tags = d.top_genres[state.tagCount].slice(0, 20);
  bars($("tags"), tags, {
    label: (g) => g.genre,
    value: (g) => g.songs,
    tipLines: (g) => answerLines(`${g.genre}: ${plural(g.songs, "song")}`, g),
  });

  const fitRows = d.families
    .filter((f) => f.n >= 10 && f.family !== "No genres yet")
    .sort((a, b) => (b.fits - b.doesnt) / b.n - (a.fits - a.doesnt) / a.n);
  splits($("family-fit"), fitRows, { label: (f) => f.family, tipLines: (f) => answerLines(f.family, f) });
}

function renderLists(d) {
  for (const box of document.querySelectorAll(".answers-legend")) legend(box, LEFT_TO_RIGHT);
  splits($("lists"), d.by_list, { label: (l) => l.list, tipLines: (l) => answerLines(l.list, l) });
  const places = d.by_place.filter((p) => p.n);
  splits($("places"), places, {
    label: (p) => (p.place === "Below 10" ? "Below the top 10" : `Place ${p.place}`),
    tipLines: (p) => answerLines(p.place === "Below 10" ? "Extra songs from below the top 10" : `Shown at place ${p.place}`, p),
  });
}

function meter(label, done, of, title) {
  return el(
    "div",
    { class: "meter-row", title },
    el("span", {}, label),
    el("span", { class: "meter", role: "meter", "aria-valuemin": 0, "aria-valuemax": of, "aria-valuenow": done, "aria-label": label },
      el("span", { style: { width: `${of ? Math.min(100, (done / of) * 100) : 0}%` } })),
    el("span", { class: "num" }, `${fmt(done)} / ${fmt(of)}`),
  );
}

function renderPool(d) {
  const t = d.training;
  $("training").replaceChildren(
    t ? meter("Songs ready for training", t.songs, t.needed, "Rated songs the first ranker training can use (songs held back for the final test don't count).") : "",
  );
  const p = d.pool;
  if (!p) {
    $("pool-sub").textContent = "No rating pool yet: run scripts/build_rating_pool.py.";
    $("pool").replaceChildren();
    return;
  }
  $("pool-sub").textContent =
    `${fmt(p.rated)} of ${fmt(p.songs)} pool songs rated. “Pick one for me” offers songs from the family with the smallest share rated.`;
  $("pool").replaceChildren(...p.families.map((f) => meter(f.family, f.rated, f.songs)));
}

function fact(label, value, { warn = false, title } = {}) {
  return el("div", { class: warn ? "warn" : null, title }, el("dt", {}, label), el("dd", {}, value));
}

function renderHealth(d) {
  const s = d.searches;
  const h = d.health;
  const t = d.totals;
  const c = d.consistency;
  $("searches").replaceChildren(
    fact("Searches logged", fmt(s.searches), { title: "Searches on the main page made with this browser's id." }),
    fact("…with a song played", fmt(s.with_play)),
    fact("Previews played", fmt(s.plays)),
    fact("Links opened", fmt(s.links)),
    fact("“More like this”", fmt(s.more)),
    fact("Thumbs in search results", fmt(s.thumbs)),
  );
  $("health").replaceChildren(
    fact("Songs still needing genres", fmt(h.genres_missing), { warn: h.genres_missing > 0 }),
    fact("Songs MusicBrainz has no genres for", fmt(h.no_genres), { title: "They count as “Other”." }),
    fact("Rounds opened, nothing rated", fmt(t.rounds_unrated)),
    fact("Rounds partly rated", fmt(t.rounds - t.rounds_finished)),
    fact("Songs rated again", c.pairs ? `${fmt(c.pairs)} · ${pct(c.agreement)} same` : "none yet",
      { title: "Suggestions rated a second time with “rate one again”, and how often the answer matched the first time." }),
  );
  const button = $("fetch-genres");
  button.hidden = h.genres_missing === 0;
  button.textContent = `Fetch genres for ${plural(h.genres_missing, "song")}`;
}

// ---------------------------------------------------------------------------
// The big tables

function miniBar(r) {
  return el(
    "span",
    { class: "mini", title: LEFT_TO_RIGHT.map((s) => `${s.label} ${r[s.key]}`).join(", ") },
    LEFT_TO_RIGHT.filter((s) => r[s.key] > 0).map((s) => el("span", { style: { flexGrow: r[s.key], background: s.color } })),
  );
}

const songCell = (kind) => (r) => {
  const button = el("button", { type: "button", class: "link-button" }, r.title);
  button.addEventListener("click", () => openDetail(kind, r.key));
  return [button, el("span", { class: "muted" }, r.artist)];
};
const familyCell = (r) => [r.family, r.genres.length ? el("span", { class: "muted" }, r.genres.join(", ")) : null];
const answerCols = [
  { key: "fits", label: "Fits", num: true },
  { key: "sort_of", label: "Sort of", num: true },
  { key: "doesnt", label: "Doesn't fit", num: true },
];

const TABLES = {
  songs: {
    rows: (d) => d.songs,
    cols: [
      { key: "title", label: "Song", cell: songCell("song"), cls: "song" },
      { key: "family", label: "Family", cell: familyCell },
      { key: "n", label: "Rated", num: true, cell: (r) => `${fmt(r.n)} of ${fmt(r.of)}` },
      ...answerCols,
      { key: "fit_share", label: "Fit share", num: true, cell: (r) => [pct(r.fit_share), miniBar(r)] },
      { key: "raters", label: "By", cell: (r) => [r.raters.join(", "), el("span", { class: "muted" }, r.where.join(", "))] },
      { key: "last", label: "Last rated", cell: (r) => when(r.last) },
    ],
    text: (r) => [r.title, r.artist, r.family, ...r.genres].join(" "),
    noun: "song",
  },
  suggestions: {
    rows: (d) => d.suggestions,
    cols: [
      { key: "title", label: "Suggestion", cell: songCell("suggestion"), cls: "song" },
      { key: "family", label: "Family", cell: familyCell },
      { key: "n", label: "Times rated", num: true },
      ...answerCols,
      { key: "mean", label: "Average (0–2)", num: true, cell: (r) => [r.mean.toFixed(2), miniBar(r)] },
      { key: "for", label: "Suggested for", cell: (r) => (r.for.length > 3 ? `${r.for.slice(0, 3).join(", ")} +${r.for.length - 3} more` : r.for.join(", ")) },
      { key: "last", label: "Last rated", cell: (r) => when(r.last) },
    ],
    text: (r) => [r.title, r.artist, r.family, ...r.genres, ...r.for].join(" "),
    noun: "suggestion",
  },
};

function sortValue(r, key) {
  const v = r[key];
  if (Array.isArray(v)) return v.join(", ").toLowerCase();
  return typeof v === "string" ? v.toLowerCase() : (v ?? -Infinity);
}

function renderTable() {
  const d = state.data;
  const spec = TABLES[state.table];
  const sort = state.sort[state.table];
  const words = state.filter.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const rows = spec
    .rows(d)
    .filter((r) => !state.family || r.family === state.family)
    .filter((r) => {
      const text = spec.text(r).toLowerCase();
      return words.every((w) => text.includes(w));
    })
    .sort((a, b) => {
      const x = sortValue(a, sort.key);
      const y = sortValue(b, sort.key);
      return (x < y ? -1 : x > y ? 1 : 0) * sort.dir;
    });
  const all = spec.rows(d).length;
  $("table-count").textContent = rows.length === all ? plural(all, spec.noun) : `${fmt(rows.length)} of ${plural(all, spec.noun)}`;

  const head = spec.cols.map((c) => {
    const sorted = sort.key === c.key;
    const button = el("button", { type: "button" }, c.label);
    button.addEventListener("click", () => {
      state.sort[state.table] = { key: c.key, dir: sorted ? -sort.dir : c.num || c.key === "last" ? -1 : 1 };
      renderTable();
    });
    return el("th", { class: c.num ? "num" : null, "aria-sort": sorted ? (sort.dir > 0 ? "ascending" : "descending") : null }, button);
  });
  const body = rows.map((r) =>
    el("tr", {}, spec.cols.map((c) => el("td", { class: [c.num ? "num" : "", c.cls || ""].join(" ").trim() || null }, c.cell ? c.cell(r) : fmt(r[c.key])))),
  );
  $("table").replaceChildren(el("table", {}, el("thead", {}, el("tr", {}, head)), el("tbody", {}, body)));
}

function renderFamilyFilter(d) {
  const select = $("family-filter");
  const present = new Set([...d.songs, ...d.suggestions].map((r) => r.family));
  const names = d.families.map((f) => f.family).filter((f) => present.has(f));
  if (state.family && !present.has(state.family)) state.family = "";
  select.replaceChildren(el("option", { value: "" }, "All families"), ...names.map((f) => el("option", { value: f }, f)));
  select.value = state.family;
}

function renderRaters(d) {
  const select = $("rater");
  select.replaceChildren(
    el("option", { value: "" }, `Everyone (${plural(d.raters.length, "rater")})`),
    ...d.raters.map((r) => el("option", { value: r.id }, `${r.label}${r.id === me ? " (this browser)" : ""} · ${fmt(r.ratings)} ratings`)),
  );
  select.value = state.rater;
}

function render() {
  const d = state.data;
  if (!d) return;
  hideTip();
  const shown = d.rater ? d.raters.find((r) => r.id === d.rater) : null;
  $("updated").textContent = [
    `Updated ${new Date(d.generated * 1000).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}`,
    shown ? `${shown.label}${shown.id === me ? " (this browser)" : ""} only` : "everyone's ratings",
    d.totals.first_day ? `${dayShort(d.totals.first_day)} – ${dayShort(d.totals.last_day)}` : null,
  ].filter(Boolean).join(" · ");
  renderRaters(d);
  renderHero(d);
  renderTime(d);
  renderGenres(d);
  renderLists(d);
  renderPool(d);
  renderHealth(d);
  renderQuality(d);
  renderNext(d);
  renderFamilyFilter(d);
  renderTable();
}

// ---------------------------------------------------------------------------
// Talking to the server

class NeedsKey extends Error {}

async function call(path, options = {}) {
  const key = localStorage.getItem(KEY_STORE);
  const response = await fetch(path, { ...options, headers: { ...(key ? { Authorization: `Bearer ${key}` } : {}) } });
  if (response.status === 401) {
    if (key) $("key-error").textContent = "That key didn't work.";
    localStorage.removeItem(KEY_STORE);
    $("dash").hidden = true;
    $("nav").hidden = true;
    $("key-form").hidden = false;
    $("key").focus();
    throw new NeedsKey();
  }
  if (!response.ok) {
    let detail = "";
    try {
      detail = (await response.json()).detail;
    } catch {}
    throw new Error(detail || `The server answered ${response.status}.`);
  }
  return response;
}

async function load() {
  const button = $("refresh");
  button.disabled = true;
  try {
    const params = new URLSearchParams({ tz });
    if (state.rater) params.set("rater", state.rater);
    state.data = await (await call(`/admin/api/stats?${params}`)).json();
    $("problem").hidden = true;
    $("key-form").hidden = true;
    $("dash").hidden = false;
    $("nav").hidden = false;
    const first = !$("dash").dataset.shown;
    $("dash").dataset.shown = "yes";
    render();
    // An address like /admin#rate-next: the sections only exist once the numbers are in.
    if (first && location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
    markSection();
  } catch (e) {
    if (!(e instanceof NeedsKey)) {
      $("problem").textContent = e.message || "Couldn't load the dashboard.";
      $("problem").hidden = false;
    }
  } finally {
    button.disabled = false;
  }
}

$("key-form").addEventListener("submit", (e) => {
  e.preventDefault();
  localStorage.setItem(KEY_STORE, $("key").value.trim());
  $("key").value = "";
  $("key-error").textContent = "";
  load();
});

$("refresh").addEventListener("click", load);

$("rater").addEventListener("change", (e) => {
  state.rater = e.target.value;
  load();
});

$("download").addEventListener("click", async () => {
  const button = $("download");
  button.disabled = true;
  try {
    const blob = await (await call(`/admin/api/ratings.csv?tz=${tz}`)).blob();
    const url = URL.createObjectURL(blob);
    const a = el("a", { href: url, download: `ratings-${new Date().toISOString().slice(0, 10)}.csv` });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (e) {
    if (!(e instanceof NeedsKey)) alert(e.message);
  } finally {
    button.disabled = false;
  }
});

$("fetch-genres").addEventListener("click", async () => {
  const button = $("fetch-genres");
  const status = $("fetch-status");
  button.disabled = true;
  status.textContent = "Asking ListenBrainz…";
  try {
    const result = await (await call("/admin/api/genres", { method: "POST" })).json();
    status.textContent = `Got genres for ${plural(result.fetched, "song")}.`;
    await load();
  } catch (e) {
    if (!(e instanceof NeedsKey)) status.textContent = e.message;
  } finally {
    button.disabled = false;
  }
});

function toggle(groupId, onPick, attr = "aria-pressed") {
  const group = $(groupId);
  group.addEventListener("click", (e) => {
    const button = e.target.closest("button");
    if (!button) return;
    for (const b of group.querySelectorAll("button")) b.setAttribute(attr, String(b === button));
    onPick(button.dataset.value);
  });
}
toggle("families-toggle", (v) => {
  state.familyCount = v;
  renderGenres(state.data);
});
toggle("tags-toggle", (v) => {
  state.tagCount = v;
  renderGenres(state.data);
});
toggle("table-toggle", (v) => {
  state.table = v;
  renderTable();
}, "aria-selected");

$("filter").addEventListener("input", (e) => {
  state.filter = e.target.value;
  renderTable();
});
$("family-filter").addEventListener("change", (e) => {
  state.family = e.target.value;
  renderTable();
});

// ---------------------------------------------------------------------------
// Is the app getting better? (dashboard.quality)

function renderQuality(d) {
  const q = d.quality;
  const tile = (label, value, note, title) =>
    el("div", { class: "tile", title }, el("dt", {}, label), el("dd", {}, value), note ? el("dd", { class: "tile-note" }, note) : null);
  const rounds = q.rounds.length;
  if (!rounds) {
    $("quality-title").textContent = "Is the app getting better?";
    $("quality-tiles").replaceChildren();
    empty($("quality-chart"), "No rating-page round has 5 of its top 10 rated yet.");
    $("quality-legend").replaceChildren();
    $("versions").replaceChildren();
    return;
  }
  const r = q.recent;
  const b = q.before;
  const change = b.rounds && r.fit_share != null && b.fit_share != null ? r.fit_share - b.fit_share : null;
  // Only call it a change when it's bigger than both margins of error would allow by chance.
  const real = change != null && Math.abs(change) > Math.hypot(r.margin ?? 1, b.margin ?? 1);
  $("quality-title").textContent = change == null
    ? `Is the app getting better? The top 10 fits ${pct(q.top.fit_share)} of the time so far`
    : real
      ? `The top 10 fits ${change > 0 ? "more" : "less"} often lately: ${pct(r.fit_share)} in the last ${r.rounds} rounds, ${pct(b.fit_share)} before`
      : `No clear change yet: the top 10 fits ${pct(r.fit_share)} in the last ${r.rounds} rounds, ${pct(b.fit_share)} before`;
  $("quality-tiles").replaceChildren(
    tile("Top-10 fit", pctMargin(q.top.fit_share, q.top.margin), `${fmt(q.top.n)} answers in ${plural(rounds, "round")}`,
      "The share of the page's top 10 you answered “fits”, with its 95% margin of error."),
    tile(`Last ${r.rounds} rounds`, pctMargin(r.fit_share, r.margin),
      b.rounds ? `${pctMargin(b.fit_share, b.margin)} in the ${b.rounds} before` : "not enough rounds to compare yet"),
    tile("Below the top 10", pctMargin(q.below.fit_share, q.below.margin),
      q.below.fit_share != null && q.top.fit_share != null
        ? (q.top.fit_share - q.below.fit_share > Math.hypot(q.top.margin, q.below.margin)
          ? "fit less often: the order helps"
          : "fit about as often: the order barely helps")
        : null,
      "The extra songs each round adds from just below the top 10. If they fit as often as the top 10, the page's order isn't picking the best ones."),
    tile("Order score", q.ndcg == null ? "–" : q.ndcg.toFixed(2), "NDCG@10, average per round (best is 1)",
      "1 means the songs you rated best were always at the top of the page."),
  );

  $("quality-legend").replaceChildren(
    el("li", {}, el("span", { class: "dot", style: { background: COLORS.sort_of } }), "One round"),
    el("li", {}, el("span", { class: "line-key", style: { background: COLORS.count } }), `Average of the last ${q.window} rounds`),
    el("li", {}, el("span", { class: "line-key", style: { background: "#5d5068", height: "0", borderTop: "2px dashed #5d5068" } }), "All rounds"),
  );
  qualityChart($("quality-chart"), q);

  const v = q.versions;
  plainTable($("versions"), [
    { label: "Version", value: (x) => x.version },
    { label: "Used", value: (x) => el("span", { class: "nowrap" }, `${dateOf(x.first)} – ${dateOf(x.last)}`) },
    { label: "Rounds", num: true, value: (x) => fmt(x.rounds) },
    { label: "Top-10 fit", num: true, value: (x) => pctMargin(x.top.fit_share, x.top.margin) },
    { label: "Below top 10", num: true, value: (x) => pctMargin(x.below.fit_share, x.below.margin) },
    { label: "Order score", num: true, value: (x) => (x.ndcg == null ? "–" : x.ndcg.toFixed(2)) },
    {
      label: "Settings",
      value: (x) => {
        const changed = Object.entries(x.changed);
        if (changed.length) return changed.map(([k, [a, bb]]) => el("span", { class: "changed" }, `${k}: ${a} → ${bb}`));
        return el("span", { class: "changed", title: JSON.stringify(x.settings) },
          Object.entries(x.settings).map(([k, val]) => `${k} ${val}`).join(" · "));
      },
    },
  ], v);
}

// Each round's top-10 fit as a dot, the rolling average as a line, and the overall share as a dashed reference.
function qualityChart(box, q) {
  const rows = q.rounds;
  const W = chartWidth(box);
  const height = 240;
  const m = { t: 14, r: 96, b: 24, l: 44 };
  const pw = W - m.l - m.r;
  const ph = height - m.t - m.b;
  const step = rows.length > 1 ? pw / (rows.length - 1) : 0;
  const x = (i) => m.l + (rows.length > 1 ? i * step : pw / 2);
  const y = (v) => m.t + ph - v * ph;
  const root = svg("svg", { viewBox: `0 0 ${W} ${height}`, height });
  const ys = [0, 0.25, 0.5, 0.75, 1];
  root.append(
    svg("g", { class: "grid" }, ys.map((v) => svg("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v) }))),
    ...ys.map((v) => svg("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, pct(v))),
    svg("line", { class: "baseline", x1: m.l, x2: W - m.r, y1: y(0), y2: y(0) }),
  );
  // The end value and the reference line's label share the right margin: keep them apart.
  const endY = y(rows.at(-1).rolling);
  const refY = q.top.fit_share != null ? y(q.top.fit_share) : null;
  const close = refY != null && Math.abs(endY - refY) < 18;
  if (refY != null) {
    root.append(
      svg("line", { class: "ref", x1: m.l, x2: W - m.r, y1: refY, y2: refY }),
      svg("text", { class: "ref-label", x: W - m.r + 8, y: close ? Math.max(endY, refY) + 16 : refY + 4 }, `All ${pct(q.top.fit_share)}`),
    );
  }
  rows.forEach((r, i) => {
    root.append(svg("circle", { cx: x(i), cy: y(r.top.fit_share), r: 4, fill: COLORS.sort_of, stroke: COLORS.surface, "stroke-width": 2 }));
  });
  const d = rows.map((r, i) => `${i ? "L" : "M"}${x(i)},${y(r.rolling)}`).join("");
  root.append(svg("path", { d, fill: "none", stroke: COLORS.count, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
  const last = rows.at(-1);
  root.append(
    svg("circle", { cx: x(rows.length - 1), cy: y(last.rolling), r: 5, fill: COLORS.count, stroke: COLORS.surface, "stroke-width": 2 }),
    svg("text", { class: "value", x: x(rows.length - 1) + 9, y: close ? Math.min(endY, refY) - 8 : endY + 4 },
      `Last ${q.window}: ${pct(last.rolling)}`),
  );
  const every = Math.max(1, Math.ceil(70 / Math.max(step, 1)));
  rows.forEach((r, i) => {
    if (i % every === 0) root.append(svg("text", { x: x(i), y: height - 6, "text-anchor": "middle" }, `#${r.n}`));
  });
  const cross = svg("line", { y1: m.t, y2: y(0), stroke: "#5d5068", "stroke-width": 1, visibility: "hidden" });
  root.append(cross);
  const half = rows.length > 1 ? step / 2 : pw / 2;
  rows.forEach((r, i) => {
    const hit = svg("rect", { class: "hit", x: x(i) - half, y: m.t, width: half * 2, height: ph });
    hit.addEventListener("click", () => openDetail("song", r.key));
    root.append(withTip(hit, [
      `Round ${r.n}: ${r.title} by ${r.artist}`,
      [COLORS.sort_of, `Top-10 fit: ${pct(r.top.fit_share)} (${fmt(r.top.fits)} of ${fmt(r.top.n)} rated)`],
      [COLORS.count, `Average of last ${q.window}: ${pct(r.rolling)}`],
      [null, `Order score ${r.ndcg == null ? "–" : r.ndcg.toFixed(2)} · ${r.version} · ${when(r.at)}`],
      [null, "Click to open this song"],
    ], () => {
      cross.setAttribute("x1", x(i));
      cross.setAttribute("x2", x(i));
      cross.setAttribute("visibility", "visible");
    }, () => cross.setAttribute("visibility", "hidden")));
  });
  box.replaceChildren(root);
}

// ---------------------------------------------------------------------------
// What to rate next (dashboard.rate_next)

function progressBar(label, done, of) {
  return el(
    "span",
    { class: "meter-row" },
    el("span", { class: "meter", role: "meter", "aria-valuemin": 0, "aria-valuemax": of, "aria-valuenow": done, "aria-label": label },
      el("span", { style: { width: `${of ? Math.min(100, (done / of) * 100) : 0}%` } })),
    el("span", { class: "num" }, `${fmt(done)} / ${fmt(of)}`),
  );
}

function renderNext(d) {
  const rows = d.rate_next;
  const thin = rows.filter((f) => f.need > 0);
  $("next-title").textContent = thin.length
    ? `What to rate next: ${thin.length} of ${rows.length} families need more songs`
    : "What to rate next: every family has enough songs";
  $("next").replaceChildren(
    ...rows.map((f) => {
      const link = (s) => {
        const params = new URLSearchParams({ mbid: s.mbid, title: s.title, artist: s.artist });
        return el("li", {}, el("a", { href: `/rate?${params}`, target: "_blank", rel: "noopener", title: "Opens the rating page on this song" },
          `${s.title} – ${s.artist}`));
      };
      return el(
        "div",
        { class: `next-row${f.need ? "" : " enough"}` },
        el("span", { class: "next-name" }, f.family,
          el("span", { class: "next-need" }, f.need ? `needs ${plural(f.need, "more song")}` : "enough songs")),
        progressBar(`${f.family}: songs looked up`, f.songs, f.target),
        el("span", { title: "Share of answers that were “fits”, for suggestions made for songs in this family" },
          f.ratings ? `${pctMargin(f.fit_share, f.margin)} fit` : "no ratings yet",
          el("span", { class: "next-need" }, plural(f.ratings, "rating"))),
        f.need
          ? (f.picks.length ? el("ul", { class: "picks" }, f.picks.map(link))
            : el("span", { class: "picks muted" }, "No pool songs left in this family: type one on the rating page."))
          : el("span"),
      );
    }),
  );
}

// ---------------------------------------------------------------------------
// One song in full (dashboard.song_detail / suggestion_detail)

const detailBox = $("detail");
const trail = []; // what was opened before, for "Back"

function answerCell(rating) {
  if (rating == null) return el("span", { class: "answer none" }, "not rated");
  const a = ANSWERS.find((x) => x.key === ["doesnt", "sort_of", "fits"][rating]);
  return el("span", { class: "answer" }, el("span", { class: "swatch", style: { background: a.color } }), a.label);
}

function nameButton(kind, key, title, artist) {
  const button = el("button", { type: "button", class: "link-button" }, title);
  button.addEventListener("click", () => openDetail(kind, key, { from: true }));
  return [button, el("span", { class: "muted" }, artist)];
}

async function openDetail(kind, key, { from = false, back = false } = {}) {
  if (!key) return;
  if (!from && !back) trail.length = 0;
  if (from && detailBox.dataset.kind) trail.push([detailBox.dataset.kind, detailBox.dataset.key]);
  hideTip();
  $("detail-title").textContent = "Loading…";
  $("detail-sub").textContent = "";
  $("detail-body").replaceChildren();
  $("detail-back").hidden = !trail.length;
  if (!detailBox.open) detailBox.showModal();
  try {
    const d = await (await call(`/admin/api/detail?${new URLSearchParams({ kind, key })}`)).json();
    detailBox.dataset.kind = kind;
    detailBox.dataset.key = key;
    (kind === "song" ? showSong : showSuggestion)(d);
  } catch (e) {
    if (!(e instanceof NeedsKey)) $("detail-title").textContent = e.message;
  }
}

function showSong(d) {
  $("detail-title").textContent = `${d.title} – ${d.artist}`;
  $("detail-sub").textContent = [d.year, d.family, d.genres.slice(0, 5).join(", "), plural(d.rounds.length, "round")]
    .filter(Boolean).join(" · ");
  $("detail-body").replaceChildren(
    ...d.rounds.map((r) => {
      const box = el("div");
      plainTable(box, [
        { label: "Place", num: true, value: (c) => (c.shown ? String(c.shown) : "below 10") },
        { label: "Suggestion", value: (c) => nameButton("suggestion", c.key, c.title, c.artist) },
        { label: "Family", value: (c) => c.family },
        { label: "Found by", value: (c) => c.found_by.join(", ") || "–" },
        { label: "Listeners", num: true, value: (c) => (c.listeners ? fmt(c.listeners) : "–") },
        { label: "Answer", value: (c) => answerCell(c.rating) },
      ], r.suggestions);
      const facts = [
        r.where, r.rater, when(r.created), `${fmt(r.rated)} of ${fmt(r.candidates)} rated`,
        r.top && r.top.n ? `top 10: ${fmt(r.top.fits)} of ${fmt(r.top.n)} fit` : null,
        r.ndcg != null ? `order score ${r.ndcg.toFixed(2)}` : null,
      ].filter(Boolean).join(" · ");
      return el("section", {}, el("h3", {}, facts), box);
    }),
  );
}

function showSuggestion(d) {
  $("detail-title").textContent = `${d.title} – ${d.artist}`;
  $("detail-sub").textContent = [d.family, d.genres.slice(0, 5).join(", "),
    `rated ${plural(d.n, "time")}`, `fits ${pctMargin(d.fit_share, d.margin)}`].filter(Boolean).join(" · ");
  const box = el("div");
  plainTable(box, [
    { label: "Suggested for", value: (r) => nameButton("song", r.for_key, r.for_title, r.for_artist) },
    { label: "Answer", value: (r) => answerCell(r.rating) },
    { label: "Place", num: true, value: (r) => (r.shown ? String(r.shown) : "below 10") },
    { label: "Found by", value: (r) => r.found_by.join(", ") || "–" },
    { label: "Where", value: (r) => r.where },
    { label: "Who", value: (r) => r.rater },
    { label: "When", value: (r) => when(r.at) },
  ], d.ratings);
  $("detail-body").replaceChildren(box);
}

$("detail-close").addEventListener("click", () => detailBox.close());
$("detail-back").addEventListener("click", () => {
  const [kind, key] = trail.pop() ?? [];
  if (kind) openDetail(kind, key, { back: true });
});
detailBox.addEventListener("click", (e) => {
  if (e.target === detailBox) detailBox.close(); // a click on the dimmed backdrop
});
detailBox.addEventListener("close", () => {
  delete detailBox.dataset.kind;
  trail.length = 0;
});

// A genre bar clicked: the song table, filtered to that family.
function showFamilyInTable(familyName, kind) {
  state.family = familyName;
  state.table = kind;
  for (const b of $("table-toggle").querySelectorAll("button")) b.setAttribute("aria-selected", String(b.dataset.value === kind));
  $("family-filter").value = familyName;
  renderTable();
  $("songs").scrollIntoView({ behavior: "smooth" });
}

// ---------------------------------------------------------------------------
// The section navbar: marks the section in view.

const navLinks = [...document.querySelectorAll("#nav a")];
const sections = navLinks.map((a) => document.querySelector(a.getAttribute("href")));
function markSection() {
  const line = 120; // px from the top: the section crossing this line is "in view"
  let current = 0;
  sections.forEach((s, i) => {
    if (s && s.getBoundingClientRect().top <= line) current = i;
  });
  if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) current = sections.length - 1;
  navLinks.forEach((a, i) => (i === current ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")));
}
window.addEventListener("scroll", markSection, { passive: true });

let resizing;
window.addEventListener("resize", () => {
  clearTimeout(resizing);
  resizing = setTimeout(() => {
    if (state.data) {
      renderTime(state.data);
      renderQuality(state.data);
    }
  }, 150);
});
window.addEventListener("scroll", hideTip, { passive: true });

load();
