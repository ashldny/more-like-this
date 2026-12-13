// The song map: famous songs as points of light in 3D (laid out by scripts/build_map.py), linked to
// the songs their listeners also play. Drag to turn it, scroll to fly in, and click a song to hear
// it and see the signal run to the ten matches name search's own ranking picks for it.
//
// Drawn with three.js. Everything about a point that changes (how lit it is, when it last flashed)
// is a number per song handed to the graphics card, so thousands of songs stay smooth.

import { coverButton, getJson, nameCell, plain, previewOf, setCover, songDetails, songLinks, span, stopPlaying } from "./shared.js";

const NIGHT = "#07050d";
// Six colours that stay apart for colour-blind eyes too (checked all against all), given to the
// groups of genres most people look for. The others share a grey, and are named in the sky instead.
const COLOURS = {
  "Indie and Alternative": "#186bec", "Rock": "#fd5b0b", "Electronic": "#48a1db",
  "Metal": "#a5229f", "Pop": "#66a159", "Hip-Hop": "#e662a8",
};
const GREY = "#8d8699";
const LABELLED = 150; // genres with fewer songs get no name in the sky
const SIGNALS = 900; // sparks in flight at most
const TRAIL = 6; // dots per spark: the first is its head
const NONE = 0xffffffff; // in a song's list of matches: no more

const $ = (id) => document.getElementById(id);
const canvas = $("sky"), intro = $("intro"), panel = $("panel"), legend = $("legend"), tip = $("tip");
const labels = $("labels"), seek = $("seek"), who = $("who"), hits = $("hits");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const small = matchMedia("(max-width: 54rem)");

start().catch((e) => {
  console.error(e);
  intro.textContent = e.message;
  seek.hidden = true;
});

async function start() {
  const [about, bytes, [THREE, { OrbitControls }]] = await Promise.all([
    getJson("/map/songs.json"),
    fetch("/map/songs.bin").then((r) => r.arrayBuffer()),
    Promise.all([import("three"), import("three/addons/controls/OrbitControls.js")]).catch(() => {
      throw new Error("The map's drawing library (three.js) didn't load. Check your connection and reload.");
    }),
  ]);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
  } catch {
    throw new Error("This browser can't draw the map: it needs WebGL, which is off or not supported here.");
  }

  // -------------------------------------------------------------------------
  // The songs, as songmap.py packed them

  const n = about.songs, m = about.links, most = about.matches;
  const ends = new Uint32Array(bytes, 0, m * 2);
  const closest = new Uint32Array(bytes, m * 8, n * most);
  const packed = new Int16Array(bytes, m * 8 + n * most * 4, n * 3);
  const genre = new Uint8Array(bytes, m * 8 + n * most * 4 + n * 6, n);
  const at = Float32Array.from(packed, (v) => (v / 32767) * about.reach);
  const rowOf = new Map(about.ids.map((id, i) => [id, i]));
  const colour = about.genres.map((g) => COLOURS[g.name] ?? GREY);
  const spot = (i) => new THREE.Vector3(at[i * 3], at[i * 3 + 1], at[i * 3 + 2]);

  const linked = Array.from({ length: n }, () => []);
  for (let e = 0; e < m; e++) {
    linked[ends[e * 2]].push(ends[e * 2 + 1]);
    linked[ends[e * 2 + 1]].push(ends[e * 2]);
  }

  // -------------------------------------------------------------------------
  // The scene

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(NIGHT);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.01, 30);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, {
    enableDamping: true, dampingFactor: 0.06, minDistance: 0.12, maxDistance: 7, autoRotateSpeed: 0.45, zoomSpeed: 0.8,
  });

  // Shared by everything drawn. now: seconds since the start. mix_: how far the change from
  // "before" to "after" has got. born: how far the opening has got. dots: the size of a point.
  // crisp: screen dots per pixel. away: how far off the whole map is seen from. chosen: the picked song's row.
  const shared = { now: { value: 0 }, mix_: { value: 1 }, born: { value: still ? 1 : 0 }, dots: { value: 1 },
                   crisp: { value: 1 }, away: { value: 1 }, chosen: { value: -1 } };
  const now = shared.now;

  const tint = new Float32Array(n * 3), size = new Float32Array(n), calm = new Float32Array(n);
  const c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    c.set(colour[genre[i]]).toArray(tint, i * 3);
    size[i] = 0.85 + 1.5 * (1 - i / n) ** 4; // rows go from the most played song down: those are larger
  }
  // Light adds up where songs crowd together, until every colour is white. So the more songs share
  // a small box of space, the softer each one shines.
  const BOX = 0.07, crowd = new Map();
  const box = (i) => [0, 1, 2].map((k) => Math.floor(at[i * 3 + k] / BOX)).join();
  for (let i = 0; i < n; i++) crowd.set(box(i), (crowd.get(box(i)) ?? 0) + 1);
  for (let i = 0; i < n; i++) calm[i] = Math.max(0.16, Math.min(1, 1.8 / Math.sqrt(crowd.get(box(i)))));

  const before = new THREE.BufferAttribute(new Float32Array(n).fill(1), 1);
  const after = new THREE.BufferAttribute(new Float32Array(n).fill(1), 1);
  const fired = new THREE.BufferAttribute(new Float32Array(n).fill(-99), 1);

  const songs = new THREE.BufferGeometry();
  songs.setAttribute("position", new THREE.BufferAttribute(at, 3));
  songs.setAttribute("tint", new THREE.BufferAttribute(tint, 3));
  songs.setAttribute("size", new THREE.BufferAttribute(size, 1));
  songs.setAttribute("calm", new THREE.BufferAttribute(calm, 1));
  songs.setAttribute("before", before);
  songs.setAttribute("after", after);
  songs.setAttribute("fired", fired);

  const glow = { transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending };
  const PLACE = /* glsl */`
    uniform float born, away;
    vec3 grown(vec3 p) { return p * mix(0.25, 1.0, 1.0 - pow(1.0 - born, 3.0)); }
    float far(float z) { return clamp(1.55 - z / away * 0.78, 0.25, 1.0); }`; // what's further away is dimmer

  const points = new THREE.Points(songs, new THREE.ShaderMaterial({
    ...glow, uniforms: shared,
    vertexShader: /* glsl */`
      attribute vec3 tint;
      attribute float size, calm, before, after, fired;
      uniform float now, mix_, dots;
      uniform int chosen;
      varying vec3 hue;
      varying float lit, flash;
      ${PLACE}
      void main() {
        vec4 p = modelViewMatrix * vec4(grown(position), 1.0);
        gl_Position = projectionMatrix * p;
        lit = mix(before, after, mix_) * far(-p.z) * born * mix(calm, 1.0, smoothstep(1.4, 0.4, -p.z));
        float since = now - fired;
        flash = since < 0.0 ? 0.0 : exp(-since * 2.2);
        hue = tint;
        float grow = gl_VertexID == chosen ? 2.4 : 1.0; // the picked song stands out
        gl_PointSize = clamp(dots * size * grow * (1.0 + flash * 0.9) / -p.z, 2.0, 90.0);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 hue;
      varying float lit, flash;
      void main() {
        float d = length(gl_PointCoord - 0.5) * 2.0;
        if (d > 1.0) discard;
        float core = 1.0 - smoothstep(0.12, 0.42, d), halo = pow(1.0 - d, 2.5);
        vec3 light = mix(hue, vec3(1.0), core * (0.2 + flash * 0.45));
        gl_FragColor = vec4(light, (core * 0.62 + halo * 0.2) * (lit + flash * 0.55));
        #include <colorspace_fragment>
      }`,
  }));

  // Most links are short and straight. The long ones, between far parts of the map, bend through its
  // middle, so they gather into bundles instead of crossing it like stretched wires.
  const LONG = 0.28, STEPS = 18;
  const HUB = new THREE.Vector3(0.05, -0.25, 0);
  const bendOf = (p, q) => p.clone().lerp(q, 0.5).lerp(HUB, Math.min(0.75, p.distanceTo(q) * 0.75));
  const short = [], long = [];
  for (let e = 0; e < m; e++) {
    const a = ends[e * 2], b = ends[e * 2 + 1];
    if (spot(a).distanceTo(spot(b)) > LONG) long.push([a, b]);
    else short.push(a, b);
  }

  const web = new THREE.BufferGeometry();
  for (const name of ["position", "tint", "before", "after"]) web.setAttribute(name, songs.getAttribute(name));
  web.setIndex(new THREE.BufferAttribute(new Uint32Array(short), 1));

  const bundle = new THREE.BufferGeometry();
  const dots = long.length * (STEPS + 1);
  for (const [name, width] of [["position", 3], ["tint", 3], ["before", 1], ["after", 1]]) {
    bundle.setAttribute(name, new THREE.BufferAttribute(new Float32Array(dots * width).fill(1), width));
  }
  const pieces = new Uint32Array(long.length * STEPS * 2);
  long.forEach(([a, b], k) => {
    const p = spot(a), q = spot(b), first = k * (STEPS + 1);
    new THREE.QuadraticBezierCurve3(p, bendOf(p, q), q).getPoints(STEPS).forEach((v, s) => {
      v.toArray(bundle.attributes.position.array, (first + s) * 3);
      for (let x = 0; x < 3; x++) {
        bundle.attributes.tint.array[(first + s) * 3 + x] = tint[a * 3 + x] + (tint[b * 3 + x] - tint[a * 3 + x]) * (s / STEPS);
      }
      if (s < STEPS) pieces.set([first + s, first + s + 1], (k * STEPS + s) * 2);
    });
  });
  bundle.setIndex(new THREE.BufferAttribute(pieces, 1));

  const thread = (geometry, strength) => new THREE.LineSegments(geometry, new THREE.ShaderMaterial({
    ...glow, uniforms: { ...shared, strength: { value: strength } },
    vertexShader: /* glsl */`
      attribute vec3 tint;
      attribute float before, after;
      uniform float mix_;
      varying vec3 hue;
      varying float lit;
      ${PLACE}
      void main() {
        vec4 p = modelViewMatrix * vec4(grown(position), 1.0);
        gl_Position = projectionMatrix * p;
        lit = mix(before, after, mix_) * far(-p.z) * born;
        hue = tint;
      }`,
    fragmentShader: /* glsl */`
      uniform float strength;
      varying vec3 hue;
      varying float lit;
      void main() {
        gl_FragColor = vec4(hue, strength * min(1.0, lit * lit));
        #include <colorspace_fragment>
      }`,
  }));
  const threads = thread(web, 0.1), bundles = thread(bundle, 0.055);

  // Sparks: each runs along one line, then lights the song it reaches.
  const sparks = new THREE.BufferGeometry();
  const part = (name) => {
    const a = new THREE.BufferAttribute(new Float32Array(SIGNALS * TRAIL * 3), 3);
    a.setUsage(THREE.DynamicDrawUsage);
    sparks.setAttribute(name, a);
    return a;
  };
  const from = part("position"), over = part("over"), to = part("to"), paint = part("tint");
  const when = part("when"); // its start, the seconds it takes, and how far behind the head (0 to 1)
  for (let i = 0; i < SIGNALS * TRAIL; i++) when.setXYZ(i, -99, 1, (i % TRAIL) / TRAIL);
  const flying = new THREE.Points(sparks, new THREE.ShaderMaterial({
    ...glow, uniforms: shared,
    vertexShader: /* glsl */`
      attribute vec3 over, to, tint, when;
      uniform float now, dots, crisp;
      varying vec3 hue;
      varying float lit;
      void main() {
        float t = (now - when.x) / when.y - when.z * 0.16;
        lit = t > 0.0 && t < 1.0 ? (1.0 - when.z) * (1.0 - when.z) : 0.0;
        t = clamp(t, 0.0, 1.0);
        vec4 p = modelViewMatrix * vec4(mix(mix(position, over, t), mix(over, to, t), t), 1.0);
        gl_Position = projectionMatrix * p;
        hue = tint;
        gl_PointSize = lit > 0.0 ? clamp(dots * (1.5 - when.z) / -p.z, 2.0, 9.0 * crisp) : 0.0;
      }`,
    fragmentShader: /* glsl */`
      varying vec3 hue;
      varying float lit;
      void main() {
        float d = length(gl_PointCoord - 0.5) * 2.0;
        if (d > 1.0 || lit <= 0.0) discard;
        gl_FragColor = vec4(mix(hue, vec3(1.0), 0.5), lit * pow(1.0 - d, 1.5));
        #include <colorspace_fragment>
      }`,
  }));

  // The picked song's lines to its matches, arching over the dimmed map.
  const BENDS = 40; // straight pieces per arch
  const arches = new THREE.BufferGeometry();
  for (const name of ["position", "color"]) {
    arches.setAttribute(name, new THREE.BufferAttribute(new Float32Array(most * BENDS * 2 * 3), 3));
  }
  const bridge = new THREE.LineSegments(arches, new THREE.LineBasicMaterial({ ...glow, vertexColors: true, opacity: 0.6 }));
  bridge.visible = false;

  for (const thing of [threads, bundles, bridge, points, flying]) {
    thing.frustumCulled = false;
    scene.add(thing);
  }

  let nextSpark = 0;
  const arriving = []; // { at: seconds, song, then }: what to do when each spark lands

  function spark(a, b, { bend, seconds, delay = 0, then } = {}) {
    const p = spot(a), q = spot(b);
    const middle = bend ?? (p.distanceTo(q) > LONG ? bendOf(p, q) : p.clone().lerp(q, 0.5)); // along its link
    const takes = seconds ?? Math.min(1.1, Math.max(0.3, p.distanceTo(q) * 3.5));
    c.set(colour[genre[b]]);
    for (let k = 0; k < TRAIL; k++) {
      const i = nextSpark * TRAIL + k;
      from.setXYZ(i, p.x, p.y, p.z);
      over.setXYZ(i, middle.x, middle.y, middle.z);
      to.setXYZ(i, q.x, q.y, q.z);
      paint.setXYZ(i, c.r, c.g, c.b);
      when.setXYZ(i, now.value + delay, takes, k / TRAIL);
    }
    nextSpark = (nextSpark + 1) % SIGNALS;
    for (const changed of [from, over, to, paint, when]) changed.needsUpdate = true;
    arriving.push({ at: now.value + delay + takes, song: b, then });
  }

  const dimmed = (i) => after.array[i] < 0.5;

  function flash(i) {
    if (dimmed(i)) return;
    fired.setX(i, now.value);
    fired.needsUpdate = true;
  }

  // A thought: one song lights up and passes it on along its lines, a few songs deep.
  function think(i, depth = 7, seen = new Set([i])) {
    flash(i);
    if (!depth) return;
    const next = linked[i].filter((j) => !seen.has(j) && !dimmed(j)).sort(() => Math.random() - 0.5).slice(0, depth > 5 ? 3 : 1 + (Math.random() < 0.35));
    for (const j of next) {
      seen.add(j);
      spark(i, j, { then: () => picked === null && think(j, depth - 1, seen) });
    }
  }

  // -------------------------------------------------------------------------
  // What's lit: everything, one genre, or a picked song with its matches

  let picked = null; // the picked song's row
  let matches = []; // its matches' rows, closest first
  let onlyGenres = null; // a Set of genre numbers, or null for all

  function light() {
    const near = new Set([picked, ...matches]);
    for (let i = 0; i < n; i++) {
      before.array[i] += (after.array[i] - before.array[i]) * shared.mix_.value; // from how it looks now
      if (picked !== null) after.array[i] = near.has(i) ? 1.5 : 0.16;
      else after.array[i] = !onlyGenres || onlyGenres.has(genre[i]) ? 1 : 0.07;
    }
    long.forEach(([a, b], k) => { // a long link is as lit as its dimmer end
      const first = k * (STEPS + 1), last = first + STEPS + 1;
      bundle.attributes.before.array.fill(Math.min(before.array[a], before.array[b]), first, last);
      bundle.attributes.after.array.fill(Math.min(after.array[a], after.array[b]), first, last);
    });
    for (const changed of [before, after, bundle.attributes.before, bundle.attributes.after]) changed.needsUpdate = true;
    shared.mix_.value = still ? 1 : 0;
    shared.chosen.value = picked ?? -1;
    labels.classList.toggle("hushed", picked !== null);
  }

  // -------------------------------------------------------------------------
  // The camera

  const FRONT = new THREE.Vector3(-0.5, 0.1, 1).normalize();
  const home = () => Math.max(2.95, 2.6 / Math.min(1, camera.aspect));
  let flight = null;

  function fly(target, distance) {
    const direction = camera.position.clone().sub(controls.target).normalize();
    const end = target.clone().addScaledVector(direction, distance);
    if (still) {
      controls.target.copy(target);
      camera.position.copy(end);
      return;
    }
    flight = { t: 0, target0: controls.target.clone(), target1: target.clone(), eye0: camera.position.clone(), eye1: end };
  }

  function resize() {
    const w = innerWidth, h = innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // With a song picked, the map moves over to the part of the screen the panel leaves free.
    // Otherwise it sits a little right of centre and low, clear of the title.
    const open = picked !== null;
    const [right, up] = small.matches ? [0, open ? h * 0.2 : -h * 0.02] : open ? [170, 0] : [-Math.min(90, w * 0.05), -h * 0.02];
    camera.setViewOffset(w, h, right, up, w, h);
    camera.updateProjectionMatrix();
    shared.away.value = home();
    shared.crisp.value = renderer.getPixelRatio();
    shared.dots.value = Math.min(h, w * 1.3) * renderer.getPixelRatio() * 0.0155;
  }

  // -------------------------------------------------------------------------
  // Pointing at songs

  const lens = new THREE.Matrix4();
  let pointer = null; // { x, y } while the mouse is over the sky
  let pointed = -1; // the song under it

  function nearest(x, y, within) {
    lens.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    const e = lens.elements, w = innerWidth / 2, h = innerHeight / 2;
    let best = -1, least = within * within;
    for (let i = 0, k = 0; i < n; i++, k += 3) {
      if (dimmed(i)) continue;
      const X = at[k], Y = at[k + 1], Z = at[k + 2];
      const depth = e[3] * X + e[7] * Y + e[11] * Z + e[15];
      if (depth < 0.02) continue; // behind the camera
      const dx = ((e[0] * X + e[4] * Y + e[8] * Z + e[12]) / depth + 1) * w - x;
      const dy = (1 - (e[1] * X + e[5] * Y + e[9] * Z + e[13]) / depth) * h - y;
      const d = dx * dx + dy * dy + depth * 6; // of two songs in one spot, the closer one
      if (d < least) {
        least = d;
        best = i;
      }
    }
    return best;
  }

  function point() {
    const i = pointer ? nearest(pointer.x, pointer.y, 16) : -1;
    canvas.classList.toggle("over", i >= 0);
    tip.hidden = i < 0;
    if (i !== pointed && i >= 0) {
      tip.replaceChildren(span(about.titles[i], "title"), span(about.artists[i], "artist"),
                          span(about.genres[genre[i]].name, "artist"));
      if (!still) flash(i);
    }
    pointed = i;
    if (i < 0) return;
    const left = Math.min(pointer.x + 16, innerWidth - tip.offsetWidth - 12);
    const top = Math.min(pointer.y + 16, innerHeight - tip.offsetHeight - 12);
    tip.style.transform = `translate(${left}px, ${top}px)`;
  }

  let down = null, lastTouched = -99;
  canvas.addEventListener("pointerdown", (e) => {
    down = { x: e.clientX, y: e.clientY };
    flight = null;
    lastTouched = now.value;
  });
  canvas.addEventListener("pointermove", (e) => {
    pointer = e.pointerType === "mouse" && !e.buttons ? { x: e.clientX, y: e.clientY } : null;
  });
  canvas.addEventListener("pointerleave", () => { pointer = null; });
  canvas.addEventListener("wheel", () => {
    flight = null;
    lastTouched = now.value;
  }, { passive: true });
  canvas.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6) return; // a drag
    const i = nearest(e.clientX, e.clientY, e.pointerType === "mouse" ? 16 : 28);
    if (i >= 0) pick(i);
    else stepBack();
  });
  addEventListener("keydown", (e) => {
    if (e.key === "Escape" && e.target !== who) stepBack();
  });

  function stepBack() {
    if (picked !== null) unpick();
    else if (onlyGenres) showGenres(null);
  }

  // -------------------------------------------------------------------------
  // Picking a song

  function pick(i, { focus = false } = {}) {
    stopPlaying();
    picked = i;
    matches = [...closest.subarray(i * most, (i + 1) * most)].filter((j) => j !== NONE);
    history.replaceState(null, "", `#${about.ids[i]}`);
    light();
    resize();
    showPanel(i, focus);
    // Far enough back to see them all, with the picked song near the middle.
    const reach = Math.max(0.12, ...matches.map((j) => spot(i).distanceTo(spot(j))));
    const middle = matches.reduce((sum, j) => sum.add(spot(j)), spot(i).multiplyScalar(3)).divideScalar(matches.length + 3);
    fly(middle, Math.min(2.6, 0.35 + reach * 2.1) / Math.min(1, camera.aspect * 1.25));
    drawArches(i);
  }

  let bends = []; // the middle of each arch
  let nextSignal = 0;

  function drawArches(i) {
    const line = arches.getAttribute("position"), shade = arches.getAttribute("color");
    const a = spot(i), own = new THREE.Color(colour[genre[i]]), theirs = new THREE.Color();
    let v = 0;
    bends = matches.map((j, k) => {
      const b = spot(j);
      const side = b.clone().sub(a).cross(new THREE.Vector3(Math.sin(k * 2.4), Math.cos(k * 2.4), 0.6)).normalize();
      const bend = a.clone().lerp(b, 0.5).addScaledVector(side, a.distanceTo(b) * 0.35);
      const curve = new THREE.QuadraticBezierCurve3(a, bend, b).getPoints(BENDS);
      theirs.set(colour[genre[j]]);
      for (let s = 0; s < BENDS; s++) {
        for (const q of [s, s + 1]) {
          line.setXYZ(v, curve[q].x, curve[q].y, curve[q].z);
          c.copy(own).lerp(theirs, q / BENDS);
          shade.setXYZ(v++, c.r, c.g, c.b);
        }
      }
      return bend;
    });
    arches.setDrawRange(0, v);
    line.needsUpdate = shade.needsUpdate = true;
    bridge.visible = true;
    sendSignals();
  }

  // From the picked song to its matches, the closest first.
  function sendSignals() {
    if (still || picked === null) return;
    flash(picked);
    matches.forEach((j, k) => spark(picked, j, { bend: bends[k], seconds: 1, delay: k * 0.09 }));
    nextSignal = now.value + 3.4;
  }

  function showPanel(i, focus) {
    const song = { mbid: about.ids[i], title: about.titles[i], artist: about.artists[i] };
    const make = (tag, className, text) => {
      const el = document.createElement(tag);
      if (className) el.className = className;
      if (text) el.textContent = text;
      return el;
    };
    const row = make("div", "picked"), name = make("div"), h2 = make("h2", "", song.title);
    h2.tabIndex = -1;
    name.append(h2, make("p", "", song.artist));
    const { apple, youtube, spotify } = songLinks(song);
    const play = coverButton(row, `Play a preview of “${song.title}” by ${song.artist}`, async () => {
      const preview = await previewOf(song);
      apple.href = preview.page;
      return preview.url;
    });
    row.append(play, name);
    songDetails([song]).then((found) => setCover(play, found.get(song.mbid)?.artwork));

    const facts = make("div", "picked-about"), sites = make("div", "sites");
    sites.append(apple, youtube, spotify);
    facts.append(span(about.genres[genre[i]].name), sites);

    const near = make("ol", "near");
    near.append(...matches.map((j) => {
      const li = make("li"), button = make("button"), dot = make("i");
      button.type = "button";
      dot.style.setProperty("--c", colour[genre[j]]);
      dot.title = about.genres[genre[j]].name;
      button.append(dot, nameCell(about.titles[j], about.artists[j]));
      button.addEventListener("click", () => pick(j, { focus: true }));
      button.addEventListener("pointerenter", () => flash(j));
      li.append(button);
      return li;
    }));

    const close = make("button", "close", "Back to the whole map");
    close.type = "button";
    close.addEventListener("click", unpick);
    panel.replaceChildren(row, facts, make("h3", "", "Its listeners also play"), near, close);
    panel.hidden = false;
    panel.scrollTop = 0;
    if (focus) h2.focus({ preventScroll: true });
  }

  function unpick() {
    stopPlaying();
    picked = null;
    matches = [];
    bridge.visible = false;
    panel.hidden = true;
    history.replaceState(null, "", location.pathname);
    light();
    resize();
    fly(new THREE.Vector3(), home());
  }

  // -------------------------------------------------------------------------
  // Genres: the key below, and their names in the sky

  const INTRO = `Each light is one of ${n.toLocaleString()} famous songs, and lines join songs the same people play. Pick one to hear it.`;
  intro.textContent = INTRO;

  const rest = about.genres.flatMap((g, i) => (COLOURS[g.name] ? [] : [i]));
  const key = about.genres.flatMap((g, i) => (COLOURS[g.name] ? [{ name: g.name, colour: colour[i], set: [i] }] : []));
  if (rest.length) key.push({ name: "Other genres", colour: GREY, set: rest });

  const keyButtons = key.map((k) => {
    const b = document.createElement("button"), dot = document.createElement("i");
    b.type = "button";
    b.setAttribute("aria-pressed", "false");
    dot.style.setProperty("--c", k.colour);
    b.append(dot, k.name);
    b.addEventListener("click", () => showGenres(b.getAttribute("aria-pressed") === "true" ? null : k.set));
    return b;
  });
  legend.append(...keyButtons);

  function showGenres(set) {
    onlyGenres = set && new Set(set);
    if (picked !== null) unpick();
    else light();
    keyButtons.forEach((b, k) => b.setAttribute("aria-pressed", String(key[k].set.join() === set?.join())));
    const count = set?.reduce((sum, g) => sum + about.genres[g].songs, 0).toLocaleString();
    if (!set) intro.textContent = INTRO;
    else if (set.length > 1) intro.textContent = `${count} songs in the ${set.length} smaller genres.`;
    else intro.textContent = `${count} ${about.genres[set[0]].name} songs.`;
  }

  const names = about.genres.flatMap((g, i) => {
    if (g.songs < LABELLED) return [];
    const b = document.createElement("button");
    b.type = "button";
    b.tabIndex = -1; // the key does the same from the keyboard
    b.textContent = g.name.split(" / ")[0];
    b.addEventListener("click", () => showGenres(onlyGenres?.size === 1 && onlyGenres.has(i) ? null : [i]));
    labels.append(b);
    return [{ b, genre: i, at: new THREE.Vector3(...g.at), w: 0, h: 0 }];
  });
  const measure = () => names.forEach((l) => {
    l.w = l.b.offsetWidth;
    l.h = l.b.offsetHeight;
  });
  measure();
  document.fonts?.ready.then(measure);

  const v = new THREE.Vector3();
  function placeNames() {
    const taken = [];
    for (const l of names) { // biggest genre first: where two names meet, the smaller gives way
      v.copy(l.at).project(camera);
      const x = ((v.x + 1) / 2) * innerWidth - l.w / 2, y = ((1 - v.y) / 2) * innerHeight - l.h / 2;
      const free = v.z < 1 && shared.born.value > 0.9 && (!onlyGenres || onlyGenres.has(l.genre)) &&
        x > 4 && x + l.w < innerWidth - 4 && y > 4 && y + l.h < innerHeight - 4 &&
        !taken.some((t) => x < t.x + t.w + 6 && t.x < x + l.w + 6 && y < t.y + t.h + 2 && t.y < y + l.h + 2);
      l.b.classList.toggle("on", free);
      if (!free) continue;
      taken.push({ x, y, w: l.w, h: l.h });
      l.b.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    }
  }

  // -------------------------------------------------------------------------
  // Finding a song by name

  const words = about.titles.map((t, i) => ` ${plain(t)} ${plain(about.artists[i])}`);
  let offered = [], active = -1;

  function offer() {
    const asked = plain(who.value).split(" ").filter(Boolean);
    const enough = asked.join("").length >= 2;
    offered = [];
    for (let i = 0; enough && i < n && offered.length < 7; i++) {
      if (asked.every((w) => words[i].includes(` ${w}`))) offered.push(i);
    }
    hits.hidden = !enough;
    who.setAttribute("aria-expanded", String(enough));
    if (enough && !offered.length) {
      const li = document.createElement("li");
      li.className = "none";
      li.textContent = "Not on the map. The main page can look up any song.";
      hits.replaceChildren(li);
    } else {
      hits.replaceChildren(...offered.map((i, k) => {
        const li = document.createElement("li");
        li.id = `hit-${k}`;
        li.setAttribute("role", "option");
        li.append(span(about.titles[i]), span(about.artists[i]));
        li.addEventListener("pointerdown", (e) => e.preventDefault()); // keep focus in the box
        li.addEventListener("click", () => choose(k));
        li.addEventListener("pointermove", () => k !== active && setActive(k));
        return li;
      }));
    }
    setActive(offered.length ? 0 : -1);
  }

  function setActive(k) {
    active = k;
    hits.querySelectorAll("[role=option]").forEach((li, j) => li.setAttribute("aria-selected", String(j === k)));
    if (k >= 0) who.setAttribute("aria-activedescendant", `hit-${k}`);
    else who.removeAttribute("aria-activedescendant");
  }

  function closeHits() {
    hits.hidden = true;
    offered = [];
    who.setAttribute("aria-expanded", "false");
    setActive(-1);
  }

  function choose(k) {
    const i = offered[k];
    if (i === undefined) return;
    who.value = "";
    closeHits();
    pick(i, { focus: true });
  }

  who.addEventListener("input", offer);
  who.addEventListener("blur", closeHits);
  who.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown" && offered.length) setActive((active + 1) % offered.length);
    else if (e.key === "ArrowUp" && offered.length) setActive((active - 1 + offered.length) % offered.length);
    else if (e.key === "Escape") closeHits();
    else return;
    e.preventDefault();
  });
  seek.addEventListener("submit", (e) => {
    e.preventDefault();
    choose(active);
  });

  // -------------------------------------------------------------------------
  // Every frame

  resize();
  camera.position.copy(FRONT).multiplyScalar(home());
  controls.update();
  addEventListener("resize", () => {
    resize();
    measure();
  });

  let last = performance.now(), nextThought = 2.2;
  renderer.setAnimationLoop((time) => {
    const dt = Math.max(0, Math.min(0.05, (time - last) / 1000)); // after a pause (another tab), carry on from here
    last = time;
    now.value += dt;
    shared.born.value = Math.min(1, shared.born.value + dt / 2.2);
    shared.mix_.value = Math.min(1, shared.mix_.value + dt / 0.6);

    if (flight) {
      flight.t = Math.min(1, flight.t + dt / 1.3);
      const e = flight.t < 0.5 ? 4 * flight.t ** 3 : 1 - (-2 * flight.t + 2) ** 3 / 2;
      controls.target.lerpVectors(flight.target0, flight.target1, e);
      camera.position.lerpVectors(flight.eye0, flight.eye1, e);
      if (flight.t === 1) flight = null;
    }
    // Turns slowly by itself, but holds still while someone steers or reads a song's name.
    controls.autoRotate = !still && !flight && pointed < 0 && now.value - lastTouched > 4;
    controls.update(dt);

    for (let k = arriving.length - 1; k >= 0; k--) {
      if (arriving[k].at > now.value) continue;
      const [{ song, then }] = arriving.splice(k, 1);
      if (then) then();
      else flash(song);
    }
    if (picked !== null) {
      if (matches.length && now.value > nextSignal) sendSignals();
    } else if (!still && now.value > nextThought && arriving.length < 300) {
      let i = Math.floor(Math.random() * n);
      for (let k = 0; onlyGenres && k < 60 && !onlyGenres.has(genre[i]); k++) i = Math.floor(Math.random() * n);
      think(i);
      nextThought = now.value + 0.5 + Math.random() * 0.9;
    }

    point();
    placeNames();
    renderer.render(scene, camera);
  });

  const asked = rowOf.get(location.hash.slice(1));
  if (asked !== undefined) pick(asked);
}
