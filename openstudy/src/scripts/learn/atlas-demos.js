// "From signal to picture": the six demos on /learn/satellites/, each on one real scene.
//
// The page imports this module only when the demos' section comes near the screen, and each
// demo fetches its own files only when it is mounted. Every rule from a file's numbers to a
// physical value is read from the demo's own manifest entry (src/data/atlas-demos.json,
// `encoding` and `numbers`), never restated here: a value grid is a lossless 8-bit image, read
// with a canvas, and the manifest says what each step of it means.
//
// Every picture can be read by pointing (mouse), tapping (touch), or with the arrow keys once
// it has focus (Shift moves ten pixels); the readout beside it says what is under the cursor.

import DEMOS from "../../data/atlas-demos.json";

const D = DEMOS.demos;
// Colours the page and this module share (the page draws the keys from the same arrays).
// The date of each pass, in time order, light to dark: one hue, so order reads as order.
// The darkest stays well clear of black (no data) and of the still-cloudy hatch.
export const DATE_RGB = [[225, 248, 242], [180, 234, 220], [136, 216, 197], [98, 195, 175], [66, 173, 155], [40, 150, 135]];
// Still under cloud on every pass so far: a coral hatch (the colour of the page's failures), in
// both views, so it never depends on lightness alone. The key's swatch is the same pattern.
export const HATCH = { on: [150, 70, 60], off: [30, 20, 18] };
export const STILL_CLOUDY_KEY = `background:repeating-linear-gradient(45deg,rgb(${HATCH.on.join(",")}) 0 2px,rgb(${HATCH.off.join(",")}) 2px 6px)`;
// How many times a geostationary pixel is stretched, at these stops.
export const STRETCH_AT = [1, 1.25, 1.75, 2.5, 4, 8];
export const STRETCH_RGB = [[40, 96, 86], [44, 130, 114], [79, 216, 192], [255, 200, 87], [255, 127, 107], [255, 255, 255]];
const fmt = (x, d = 0) => (x == null || Number.isNaN(x) ? "–" : Number(x).toLocaleString("en-GB", { maximumFractionDigits: d, minimumFractionDigits: d }));
const sgn = (x, d = 1) => (x < 0 ? `−${fmt(-x, d)}` : fmt(x, d));
const pct = (x, d = 0) => `${fmt(x * 100, d)}%`;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fileOf = (demo, role, test = () => true) => demo.files.find((f) => f.role === role && test(f));
const url = (demo, f) => `${demo.folder}${typeof f === "string" ? f : f.file}`;
const hex = (rgb) => `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`;

// ── loading ──
const imgCache = new Map();
function loadImage(src) {
  if (!imgCache.has(src)) imgCache.set(src, new Promise((res, rej) => {
    const im = new Image(); im.decoding = "async";
    im.onload = () => res(im); im.onerror = () => rej(new Error(`could not load ${src}`));
    im.src = src;
  }));
  return imgCache.get(src);
}
async function pixels(src) {
  const im = await loadImage(src);
  const c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight;
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(im, 0, 0);
  return { w: c.width, h: c.height, data: g.getImageData(0, 0, c.width, c.height).data };
}

// ── controls ──
// A row of radio buttons (role="radio" inside role="radiogroup"): click, or arrow keys to move.
function radios(group, onChange) {
  const btns = [...group.querySelectorAll('[role="radio"]')];
  const set = (b, fire = true) => {
    for (const x of btns) { const on = x === b; x.setAttribute("aria-checked", String(on)); x.tabIndex = on ? 0 : -1; }
    if (fire) onChange(b.dataset.v, b);
  };
  btns.forEach((b, i) => {
    b.addEventListener("click", () => { if (!b.disabled) set(b); });
    b.addEventListener("keydown", (ev) => {
      const d = ev.key === "ArrowRight" || ev.key === "ArrowDown" ? 1 : ev.key === "ArrowLeft" || ev.key === "ArrowUp" ? -1 : 0;
      if (!d) return;
      ev.preventDefault();
      let j = i;
      for (let k = 0; k < btns.length; k++) { j = (j + d + btns.length) % btns.length; if (!btns[j].disabled) break; }
      btns[j].focus(); set(btns[j]);
    });
  });
  const first = btns.find((b) => b.getAttribute("aria-checked") === "true") ?? btns[0];
  set(first, false);
  return { set: (v) => { const b = btns.find((x) => x.dataset.v === v); if (b) set(b); }, value: () => btns.find((b) => b.getAttribute("aria-checked") === "true")?.dataset.v };
}

// Pointing at a picture: mouse hover, a tap, or the arrow keys.
function picker(frame, w, h, onPick, init, announce) {
  let cur = init ?? [w >> 1, h >> 1];
  const toPx = (ev) => {
    const r = frame.getBoundingClientRect();
    return [clamp(Math.floor(((ev.clientX - r.left) / r.width) * w), 0, w - 1), clamp(Math.floor(((ev.clientY - r.top) / r.height) * h), 0, h - 1)];
  };
  const set = (p, how) => { cur = p; onPick(cur, how); };
  frame.addEventListener("pointermove", (ev) => { if (ev.pointerType === "mouse") set(toPx(ev), "pointer"); });
  frame.addEventListener("pointerdown", (ev) => set(toPx(ev), "pointer"));
  frame.addEventListener("keydown", (ev) => {
    const s = ev.shiftKey ? 10 : 1;
    const d = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[ev.key];
    if (!d) return;
    ev.preventDefault();
    set([clamp(cur[0] + d[0], 0, w - 1), clamp(cur[1] + d[1], 0, h - 1)], "key");
    announce?.();
  });
  return { get: () => cur, set };
}

// Canvas units per CSS pixel on an overlay canvas, so marks keep their size on screen.
const unit = (cv) => cv.width / Math.max(1, cv.getBoundingClientRect().width || cv.width);
// The cursor on the overlay canvas, at picture coordinates: a box with short ticks.
function drawCursor(cv, p, w, h, box = 1) {
  const g = cv.getContext("2d"), sx = cv.width / w, sy = cv.height / h, u = unit(cv);
  g.clearRect(0, 0, cv.width, cv.height);
  const x = (p[0] + 0.5) * sx, y = (p[1] + 0.5) * sy, half = Math.max(4 * u, (box / 2) * sx + 1.5 * u), t = 9 * u, gap = 3 * u;
  const ticks = () => {
    g.beginPath();
    g.moveTo(x, y - half - gap); g.lineTo(x, y - half - gap - t); g.moveTo(x, y + half + gap); g.lineTo(x, y + half + gap + t);
    g.moveTo(x - half - gap, y); g.lineTo(x - half - gap - t, y); g.moveTo(x + half + gap, y); g.lineTo(x + half + gap + t, y);
    g.stroke();
  };
  g.lineWidth = 3.5 * u; g.strokeStyle = "rgba(0,0,0,0.7)";
  g.strokeRect(x - half, y - half, 2 * half, 2 * half); ticks();
  g.lineWidth = 1.6 * u; g.strokeStyle = "#FFC857";
  g.strokeRect(x - half, y - half, 2 * half, 2 * half); ticks();
}
// Lon/lat of a pixel centre in a crop, linear between its corners (the crops are a few km
// across, so the map projection's curvature is far below a pixel).
function lonlatOf(crop, c, r) {
  const L = crop.lonlat, [w, h] = crop.size_px;
  return [L.west + ((c + 0.5) / w) * (L.east - L.west), L.north - ((r + 0.5) / h) * (L.north - L.south)];
}
const where = (lon, lat) => `${fmt(Math.abs(lat), 4)}° ${lat < 0 ? "S" : "N"}, ${fmt(Math.abs(lon), 4)}° ${lon < 0 ? "W" : "E"}`;
// A colour ramp from a manifest's stops: [{value, rgb}], linear between them, clamped.
function ramp(stops, key) {
  return (v) => {
    if (v <= stops[0][key]) return stops[0].rgb;
    for (let i = 1; i < stops.length; i++) if (v <= stops[i][key]) {
      const a = stops[i - 1], b = stops[i], t = (v - a[key]) / (b[key] - a[key]);
      return a.rgb.map((x, k) => Math.round(x + (b.rgb[k] - x) * t));
    }
    return stops[stops.length - 1].rgb;
  };
}
const live = (root) => root.querySelector("[data-live]");
// On a phone the readout sits below the picture; a one-line chip inside the frame repeats its gist.
const chip = (root, t) => { const c = root.querySelector("[data-chip]"); if (c) c.textContent = t; };
// A colour key belongs to one view only.
const keys = (root, attr, v) => root.querySelectorAll(`[${attr}]`).forEach((k) => (k.hidden = k.getAttribute(attr) !== v));
const say = (root, t) => { const el = live(root); if (el) el.textContent = t; };
function setImg(img, src) { if (img && img.getAttribute("src") !== src) img.src = src; }
function fail(root, err) {
  const p = root.querySelector("[data-status]");
  if (p) { p.hidden = false; p.textContent = "This demo's files could not be loaded. Reload the page to try again."; }
  console.warn(err);
}
function ready(root) { const p = root.querySelector("[data-status]"); if (p) p.hidden = true; root.dataset.ready = "1"; }

// ════════════════════════════════════════════════════════════════════════════════════════
// 1 · A picture is a grid of numbers
async function mountGrid(root) {
  const G = D.grid, N = G.numbers, step = N.page_step.value;
  const [w, h] = G.crop.size_px;
  const pic = root.querySelector("[data-pic]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const read = root.querySelector("[data-read]"), loupe = root.querySelector("[data-loupe]"), loupeK = root.querySelector("[data-loupe-k]");
  const PICS = { true: "batur-true.webp", false: "batur-false.webp", ndvi: "batur-ndvi.webp" };
  let view = "true";
  setImg(pic, url(G, PICS.true));
  const [rgb, nir] = await Promise.all([pixels(url(G, fileOf(G, "values", (f) => /rgb/.test(f.file)))),
    pixels(url(G, fileOf(G, "values", (f) => /nir/.test(f.file))))]);
  // value grids: R = B04 (red), G = B03 (green), B = B02 (blue); the nir grid is grey (R = G = B = B08)
  const band = (c, r) => { const o = (r * w + c) * 4; return { B04: rgb.data[o] * step, B03: rgb.data[o + 1] * step, B02: rgb.data[o + 2] * step, B08: nir.data[o] * step }; };
  const ndvi = (b) => (b.B08 + b.B04 > 0 ? (b.B08 - b.B04) / (b.B08 + b.B04) : null);
  const NAMES = Object.fromEntries(G.bands.map((b) => [b.band, b]));
  const bandRow = (k, v) => `<tr><th scope="row"><i class="sw sw-${k}"></i>${esc(NAMES[k].name)} <span>${fmt(NAMES[k].centre_um * 1000)} nm</span></th><td>${fmt(v, 3)}</td></tr>`;
  function show(p) {
    drawCursor(cur, p, w, h, 5);
    const b = band(p[0], p[1]), n = ndvi(b), [lon, lat] = lonlatOf(G.crop, p[0], p[1]);
    read.innerHTML = `<p class="rd-where">Column ${p[0] + 1}, row ${p[1] + 1} · ${where(lon, lat)}</p>
      <table class="rd-bands"><caption class="vh">Reflectance of this pixel in each band</caption>
      ${["B02", "B03", "B04", "B08"].map((k) => bandRow(k, b[k])).join("")}
      <tr class="rd-ndvi"><th scope="row">Vegetation index</th><td>${n == null ? "–" : sgn(n, 2)}</td></tr></table>`;
    // the neighbours: the band shown as red in the current view, or the index
    const key = view === "true" ? "B04" : view === "false" ? "B08" : "ndvi";
    loupeK.textContent = key === "ndvi" ? "Its neighbours: the vegetation index" : `Its neighbours: ${NAMES[key].name}`;
    let cells = "";
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const c = p[0] + dx, r = p[1] + dy;
      if (c < 0 || r < 0 || c >= w || r >= h) { cells += '<span class="lp-off"></span>'; continue; }
      const bb = band(c, r), v = key === "ndvi" ? ndvi(bb) : bb[key];
      cells += `<span${dx || dy ? "" : ' class="lp-mid"'}>${v == null ? "–" : key === "ndvi" ? sgn(v, 2) : fmt(v, 3)}</span>`;
    }
    loupe.innerHTML = cells;
    chip(root, `index ${n == null ? "–" : sgn(n, 2)} · red ${fmt(b.B04, 3)}`);
  }
  const farm = D.levels.samples.find((s) => /farm/.test(s.label)) ?? { col: w >> 1, row: h >> 1 };
  const pk = picker(frame, w, h, (p) => show(p), [farm.col, farm.row], () => {
    const p = pk.get(), b = band(p[0], p[1]), n = ndvi(b);
    say(root, `Column ${p[0] + 1}, row ${p[1] + 1}: red ${fmt(b.B04, 3)}, near-infrared ${fmt(b.B08, 3)}, index ${n == null ? "none" : sgn(n, 2)}`);
  });
  radios(root.querySelector('[data-k="view"]'), (v) => { view = v; setImg(pic, url(G, PICS[v])); keys(root, "data-key", v); show(pk.get()); });
  show(pk.get());
  ready(root);
}

// ════════════════════════════════════════════════════════════════════════════════════════
// 2 · What arrives is not a photograph
async function mountLevels(root) {
  const L = D.levels, G = D.grid, [w, h] = L.crop.size_px, step = G.numbers.page_step.value;
  const pic = root.querySelector("[data-pic]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const read = root.querySelector("[data-read]"), sread = root.querySelector("[data-sample]");
  const VIEWS = { toa: url(L, "batur-toa-true.webp"), surface: url(G, "batur-true.webp"), diff: url(L, "batur-toa-minus-surface-blue.webp") };
  setImg(pic, VIEWS.toa);
  const [toa, sur] = await Promise.all([pixels(url(L, fileOf(L, "values", (f) => /values/.test(f.file)))),
    pixels(url(G, fileOf(G, "values", (f) => /rgb/.test(f.file))))]);
  const S = L.samples, offset = -L.numbers.l1c_add_offset.value, q = L.numbers.l1c_quantification_value.value;
  let sel = 0;
  const marks = (g, sx, sy) => {
    const u = unit(cur);
    S.forEach((s, i) => {
      const x = (s.col + 0.5) * sx, y = (s.row + 0.5) * sy;
      g.beginPath(); g.arc(x, y, (i === sel ? 10 : 8.5) * u, 0, 2 * Math.PI);
      g.fillStyle = i === sel ? "#FFC857" : "rgba(10,14,13,0.82)"; g.fill();
      g.lineWidth = 1.5 * u; g.strokeStyle = i === sel ? "#0A0E0D" : "#FFC857"; g.stroke();
      g.fillStyle = i === sel ? "#0A0E0D" : "#FFC857"; g.font = `600 ${11 * u}px 'IBM Plex Sans', sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(String(i + 1), x, y + 0.5 * u);
    });
  };
  function show(p) {
    drawCursor(cur, p, w, h, 1);
    marks(cur.getContext("2d"), cur.width / w, cur.height / h);
    const o = (p[1] * w + p[0]) * 4, [lon, lat] = lonlatOf(L.crop, p[0], p[1]);
    const t = [toa.data[o + 2], toa.data[o + 1], toa.data[o]].map((v) => v * step);       // blue, green, red
    const s = [sur.data[o + 2], sur.data[o + 1], sur.data[o]].map((v) => v * step);
    read.innerHTML = `<p class="rd-where">Column ${p[0] + 1}, row ${p[1] + 1} · ${where(lon, lat)}</p>
      <table class="rd-bands"><caption class="vh">Reflectance at the top of the atmosphere and at the surface</caption>
      <thead><tr><th scope="col"></th><th scope="col">As recorded</th><th scope="col">At the surface</th></tr></thead>
      ${["blue", "green", "red"].map((n, i) => `<tr><th scope="row"><i class="sw sw-${["B02", "B03", "B04"][i]}"></i>${n}</th><td>${fmt(t[i], 3)}</td><td>${fmt(s[i], 3)}</td></tr>`).join("")}</table>
      <p class="rd-small">Near-infrared is in the sample pixel's bars only.</p>`;
    chip(root, `blue ${fmt(t[0], 3)} → ${fmt(s[0], 3)}`);
  }
  const BANDS = [["B02", "blue"], ["B03", "green"], ["B04", "red"], ["B08", "near-infrared"]];
  function showSample() {
    const s = S[sel], max = Math.max(...BANDS.flatMap(([k]) => [s.level_1c[k].reflectance, s.level_2a[k].reflectance]));
    const ex = s.level_1c.B02;
    sread.innerHTML = `<p class="rd-where"><b>${esc(s.label[0].toUpperCase() + s.label.slice(1))}</b> · column ${s.col + 1}, row ${s.row + 1}</p>
      <p class="rd-rule">Blue as stored: ${fmt(ex.stored)}. As reflectance: (${fmt(ex.stored)} − ${fmt(offset)}) ÷ ${fmt(q)} = ${fmt(ex.reflectance, 4)}.</p>
      <div class="bars2" role="img" aria-label="${esc(`${s.label}: reflectance as recorded and at the surface, in four bands`)}">
      ${BANDS.map(([k, n]) => {
        const a = s.level_1c[k].reflectance, b = s.level_2a[k].reflectance, share = s.share_of_toa_removed[k];
        return `<div class="b2"><span class="b2-n"><i class="sw sw-${k}"></i>${n}</span>
          <span class="b2-bars"><i class="b2-a" style="width:${(a / max) * 100}%"></i><i class="b2-b" style="width:${(b / max) * 100}%"></i></span>
          <span class="b2-v">${fmt(a, 3)} → ${fmt(b, 3)}<small>${share >= 0 ? `${pct(share)} removed` : `${pct(-share)} added`}</small></span></div>`;
      }).join("")}</div>
      <p class="rd-small b2-key"><i class="b2-a"></i>as recorded <i class="b2-b"></i>at the surface</p>`;
    show(pk.get());
  }
  const pk = picker(frame, w, h, (p) => show(p), [S[0].col, S[0].row], () => {
    const p = pk.get(), o = (p[1] * w + p[0]) * 4;
    say(root, `Column ${p[0] + 1}, row ${p[1] + 1}: blue as recorded ${fmt(toa.data[o + 2] * step, 3)}, at the surface ${fmt(sur.data[o + 2] * step, 3)}`);
  });
  radios(root.querySelector('[data-k="view"]'), (v) => { setImg(pic, VIEWS[v]); keys(root, "data-key", v); });
  radios(root.querySelector('[data-k="sample"]'), (v) => { sel = +v; pk.set([S[sel].col, S[sel].row]); showSample(); });
  showSample();
  ready(root);
}

// ════════════════════════════════════════════════════════════════════════════════════════
// 3 · Stitching
async function mountMosaic(root) {
  const M = D.mosaic, [w, h] = M.crop.size_px, items = M.scene.items, N = M.numbers;
  const cv = root.querySelector("[data-canvas]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const slider = root.querySelector("[data-k='passes']"), out = root.querySelector("[data-filled]"), read = root.querySelector("[data-read]");
  const thumbs = [...root.querySelectorAll("[data-thumb]")];
  thumbs.forEach((b) => { const im = b.querySelector("img"); if (im && im.dataset.src) im.src = im.dataset.src; });
  const [scenes, clear, valid] = await Promise.all([
    Promise.all(items.map((it) => pixels(url(M, it.file)))),
    pixels(url(M, "wbali-clear.png")), pixels(url(M, "wbali-valid.png")),
  ]);
  const g = cv.getContext("2d"), img = g.createImageData(w, h);
  const NO_DATA = [0, 0, 0];
  const hatched = (p) => ((p % w) + ((p / w) | 0)) % 6 < 2;
  let k = +slider.value, mode = "picture";
  const src = new Int16Array(w * h);
  function compose() {
    const d = img.data;
    for (let p = 0; p < w * h; p++) {
      const cb = clear.data[p * 4], vb = valid.data[p * 4];
      let s = -1, lastValid = -1;
      for (let i = k - 1; i >= 0; i--) { if (s < 0 && cb & (1 << i)) s = i; if (lastValid < 0 && vb & (1 << i)) lastValid = i; }
      src[p] = s;
      const o = p * 4;
      if (s >= 0) {
        if (mode === "picture") { const sd = scenes[s].data; d[o] = sd[o]; d[o + 1] = sd[o + 1]; d[o + 2] = sd[o + 2]; }
        else { const c = DATE_RGB[s]; d[o] = c[0]; d[o + 1] = c[1]; d[o + 2] = c[2]; }
      } else if (lastValid >= 0) {
        const c = hatched(p) ? HATCH.on : HATCH.off;
        d[o] = c[0]; d[o + 1] = c[1]; d[o + 2] = c[2];
      } else { d[o] = NO_DATA[0]; d[o + 1] = NO_DATA[1]; d[o + 2] = NO_DATA[2]; }
      d[o + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    const f = N.filled_after_each_scene.value[k - 1];
    out.textContent = `After ${k} ${k === 1 ? "pass" : "passes"}, ${pct(f, 1)} of the area has been seen clear at least once.`;
    slider.setAttribute("aria-valuetext", `${k} ${k === 1 ? "pass" : "passes"}: ${pct(f, 1)} seen clear`);
    thumbs.forEach((b, i) => b.setAttribute("aria-pressed", String(i < k)));
    show(pk.get());
  }
  const day = (iso) => new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" });
  function show(p) {
    drawCursor(cur, p, w, h, 1);
    const s = src[p[1] * w + p[0]], vb = valid.data[(p[1] * w + p[0]) * 4];
    const it = s >= 0 ? items[s] : null;
    let any = false; for (let i = 0; i < k; i++) if (vb & (1 << i)) any = true;
    read.innerHTML = it ? `This pixel comes from the pass of <b>${esc(day(it.acquired_utc))}</b> (${esc(it.satellite)}).`
      : any ? "This pixel has been under cloud, or cloud shadow, on every pass so far." : "No pass so far has covered this pixel.";
    chip(root, it ? day(it.acquired_utc) : any ? "still cloudy" : "not covered yet");
  }
  const pk = picker(frame, w, h, (p) => show(p), [w >> 1, h >> 1], () => say(root, read.textContent));
  slider.addEventListener("input", () => { k = +slider.value; compose(); });
  thumbs.forEach((b, i) => b.addEventListener("click", () => { k = i + 1; slider.value = String(k); compose(); }));
  radios(root.querySelector('[data-k="mview"]'), (v) => { mode = v; root.dataset.mode = v; keys(root, "data-key", v); compose(); });
  compose();
  ready(root);
}

// ════════════════════════════════════════════════════════════════════════════════════════
// 4 · Radar in decibels
async function mountRadar(root) {
  const R = D.radar, [w, h] = R.crop.size_px, N = R.numbers;
  const pic = root.querySelector("[data-pic]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const read = root.querySelector("[data-read]");
  // the value grid's rule, read from its manifest: dB = value x step - floor; 255 = no data
  const m = /dB = value x ([\d.]+) - ([\d.]+)/.exec(R.encoding.values), nodata = /(\d+) = no data/.exec(R.encoding.values);
  const dbStep = m ? +m[1] : null, dbFloor = m ? +m[2] : null, ND = nodata ? +nodata[1] : null;
  const PIC = { lin: "manado-vv-linear.webp", lin99: "manado-vv-linear-p99.webp", db: "manado-vv-db.webp", "db-mean3": "manado-vv-db-mean3.webp", "db-mean7": "manado-vv-db-mean7.webp" };
  let scale = "db", filter = "none";
  const filterGroup = root.querySelector('[data-k="filter"]');
  const paint = () => {
    const key = scale === "db" && filter !== "none" ? `db-${filter}` : scale;
    setImg(pic, url(R, PIC[key]));
    for (const b of filterGroup.querySelectorAll("button")) b.disabled = scale !== "db";
    keys(root, "data-scale-key", scale);
    root.querySelector("[data-filter-note]").hidden = scale === "db";
  };
  paint();
  const vals = await pixels(url(R, fileOf(R, "values")));
  // the two boxes whose medians the text quotes
  const box = (b) => {
    const L = R.crop.lonlat, x0 = ((b.west - L.west) / (L.east - L.west)) * w, x1 = ((b.east - L.west) / (L.east - L.west)) * w;
    const y0 = ((L.north - b.north) / (L.north - L.south)) * h, y1 = ((L.north - b.south) / (L.north - L.south)) * h;
    return [x0, y0, x1, y1];
  };
  const BOXES = [["Sea", N.sea_median_db], ["City", N.city_median_db]].map(([n, v]) => ({ n, v, r: box(v.box) }));
  function show(p) {
    drawCursor(cur, p, w, h, 1);
    const g = cur.getContext("2d"), sx = cur.width / w, sy = cur.height / h, u = unit(cur);
    for (const b of BOXES) {
      const [x0, y0, x1, y1] = b.r;
      g.setLineDash([5 * u, 4 * u]); g.lineWidth = 1.5 * u;
      g.strokeStyle = "rgba(0,0,0,0.6)"; g.strokeRect(x0 * sx + u, y0 * sy + u, (x1 - x0) * sx, (y1 - y0) * sy);
      g.strokeStyle = "#7FE3D2"; g.strokeRect(x0 * sx, y0 * sy, (x1 - x0) * sx, (y1 - y0) * sy);
      g.setLineDash([]); g.font = `600 ${12 * u}px 'IBM Plex Sans', sans-serif`; g.textAlign = "left"; g.textBaseline = "top";
      const label = `${b.n}: median ${sgn(b.v.value)} dB`;
      g.fillStyle = "rgba(6,9,9,0.88)"; g.fillRect(x0 * sx + 4 * u, y0 * sy + 4 * u, g.measureText(label).width + 10 * u, 19 * u);
      g.fillStyle = "#E8EFEC"; g.fillText(label, x0 * sx + 9 * u, y0 * sy + 7 * u);
    }
    const v = vals.data[(p[1] * w + p[0]) * 4], [lon, lat] = lonlatOf(R.crop, p[0], p[1]);
    if (dbStep == null || v === ND) { read.innerHTML = `<p class="rd-where">Column ${p[0] + 1}, row ${p[1] + 1}</p><p>No value here.</p>`; return; }
    const db = v * dbStep - dbFloor, lin = 10 ** (db / 10);
    read.innerHTML = `<p class="rd-where">Column ${p[0] + 1}, row ${p[1] + 1} · ${where(lon, lat)}</p>
      <p class="rd-big"><b>${sgn(db, 2)}</b> dB</p>
      <p class="rd-small">Echo power ${lin < 0.01 ? fmt(lin, 4) : lin < 1 ? fmt(lin, 3) : fmt(lin, 2)}: ${lin >= N.sea_median_db.linear ? `${fmt(lin / N.sea_median_db.linear, lin >= N.city_median_db.linear ? 0 : 1)} times the sea's median` : `the sea's median is ${fmt(N.sea_median_db.linear / lin, 1)} times this`}.</p>`;
    chip(root, `${sgn(db, 2)} dB`);
  }
  const pk = picker(frame, w, h, (p) => show(p), [Math.round(w * 0.75), Math.round(h * 0.5)], () => say(root, read.textContent));
  radios(root.querySelector('[data-k="scale"]'), (v) => { scale = v; paint(); });
  radios(filterGroup, (v) => { filter = v; paint(); });
  show(pk.get());
  ready(root);
}

// ════════════════════════════════════════════════════════════════════════════════════════
// 5 · Swath to grid
async function mountSwath(root) {
  const S = D.swath, N = S.numbers;
  const pic = root.querySelector("[data-pic]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const chart = root.querySelector("[data-chart]"), slider = root.querySelector("[data-k='sample']"), read = root.querySelector("[data-read]");
  const VIEWS = { whole: fileOf(S, "picture", (f) => /swath/.test(f.file)), edge: fileOf(S, "picture", (f) => /edge/.test(f.file)),
    grid: fileOf(S, "picture", (f) => /grid/.test(f.file)), nadir: fileOf(S, "picture", (f) => /nadir/.test(f.file)) };
  const caps = root.querySelectorAll("[data-cap]");
  function view(v) {
    const f = VIEWS[v];
    pic.width = f.size_px[0]; pic.height = f.size_px[1];
    frame.style.aspectRatio = `${f.size_px[0]} / ${f.size_px[1]}`;
    cur.width = f.size_px[0] * 2; cur.height = f.size_px[1] * 2;
    setImg(pic, url(S, f));
    caps.forEach((c) => (c.hidden = c.dataset.cap !== v));
    pic.alt = root.querySelector(`[data-cap="${v}"]`)?.textContent.trim() ?? "";
    const g = cur.getContext("2d"); g.clearRect(0, 0, cur.width, cur.height);
    if (v === "whole") {   // where the edge close-up sits in the whole pass
      const e = S.crop.edge_window_in_swath_picture, sx = cur.width / f.size_px[0], sy = cur.height / f.size_px[1];
      const u = unit(cur);
      g.lineWidth = 2 * u; g.strokeStyle = "#FFC857";
      g.strokeRect(e.left * sx, e.top * sy, (e.right - e.left) * sx - u, (e.bottom - e.top) * sy);
    }
  }
  const viewGroup = radios(root.querySelector('[data-k="sview"]'), view);
  view(viewGroup.value());
  const P = await (await fetch(url(S, fileOf(S, "values")))).json();
  // the pixel-size chart: along the scan and along the track, sample by sample
  const W = 640, H = 230, L = 46, Rr = 12, T = 14, B = 34;
  const n = P.sample.length, xmax = P.sample[n - 1], ymax = Math.ceil(Math.max(...P.along_scan_km, ...P.along_track_km) * 2) / 2;
  const X = (s) => L + (s / xmax) * (W - L - Rr), Y = (km) => T + (1 - km / ymax) * (H - T - B);
  const line = (arr) => arr.map((v, i) => `${i ? "L" : "M"}${X(P.sample[i]).toFixed(1)},${Y(v).toFixed(1)}`).join("");
  let ticks = "";
  for (let y = 0; y <= ymax + 1e-9; y += 0.5) ticks += `<line x1="${L}" x2="${W - Rr}" y1="${Y(y)}" y2="${Y(y)}" class="ch-grid"/><text x="${L - 6}" y="${Y(y) + 4}" text-anchor="end" class="ch-t">${fmt(y, 1)}</text>`;
  const nadirS = N.along_scan_nadir_km.sample;
  chart.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Size of a VIIRS pixel on the ground, across the whole scan: smallest below the satellite, about twice as long at both edges">
    ${ticks}
    <text x="${L}" y="${H - 8}" class="ch-t">One edge of the swath</text>
    <text x="${X(nadirS)}" y="${H - 8}" text-anchor="middle" class="ch-t">Below the satellite</text>
    <text x="${W - Rr}" y="${H - 8}" text-anchor="end" class="ch-t">The other edge</text>
    <line x1="${X(nadirS)}" x2="${X(nadirS)}" y1="${T}" y2="${H - B}" class="ch-grid" stroke-dasharray="3 4"/>
    <path d="${line(P.along_track_km)}" class="ch-l2"/>
    <path d="${line(P.along_scan_km)}" class="ch-l1"/>
    <line data-mark x1="0" x2="0" y1="${T}" y2="${H - B}" class="ch-mark"/>
    <circle data-d1 r="4" class="ch-d1"/><circle data-d2 r="4" class="ch-d2"/>
    <text data-v1 class="ch-v" text-anchor="start"></text>
    <text x="${L + 6}" y="${T + 12}" class="ch-t">km</text>
  </svg>`;
  const mark = chart.querySelector("[data-mark]"), d1 = chart.querySelector("[data-d1]"), d2 = chart.querySelector("[data-d2]"), v1 = chart.querySelector("[data-v1]");
  const nadirIdx = P.sample.indexOf(nadirS) >= 0 ? P.sample.indexOf(nadirS) : n >> 1;
  const fp = root.querySelector("[data-footprint]");
  function at(i) {
    const s = P.sample[i], a = P.along_scan_km[i], t = P.along_track_km[i], z = P.sensor_zenith_deg[i];
    const a0 = P.along_scan_km[nadirIdx], t0 = P.along_track_km[nadirIdx];
    mark.setAttribute("x1", X(s)); mark.setAttribute("x2", X(s));
    d1.setAttribute("cx", X(s)); d1.setAttribute("cy", Y(a)); d2.setAttribute("cx", X(s)); d2.setAttribute("cy", Y(t));
    const right = X(s) < W - 140;
    v1.setAttribute("x", X(s) + (right ? 8 : -8)); v1.setAttribute("y", Math.min(Y(a), Y(t)) - 8);
    v1.setAttribute("text-anchor", right ? "start" : "end"); v1.textContent = `${fmt(a, 2)} × ${fmt(t, 2)} km`;
    const ratio = (a * t) / (a0 * t0);
    read.innerHTML = `<p class="rd-where">Pixel ${fmt(s + 1)} of ${fmt(N.granule_lines_samples.value[1])} across the sweep, seen ${fmt(z, 1)}° from straight down</p>
      <p class="rd-big"><b>${fmt(a, 2)} × ${fmt(t, 2)}</b> km</p>
      <p class="rd-small">across the sweep × along the track: ${fmt(ratio, 2)} times the ground of a pixel straight below the satellite.</p>`;
    // the two footprints to the same scale
    const k = 34 / Math.max(a0, t0, 0.1);
    fp.innerHTML = `<svg viewBox="0 0 220 110" role="img" aria-label="${esc(`Footprint here, ${fmt(a, 2)} by ${fmt(t, 2)} km, beside one below the satellite, ${fmt(a0, 2)} by ${fmt(t0, 2)} km`)}">
      <rect x="${30 - (a0 * k) / 2}" y="${50 - (t0 * k) / 2}" width="${a0 * k}" height="${t0 * k}" class="fp-a"/>
      <text x="30" y="104" text-anchor="middle" class="ch-t">below</text>
      <rect x="${140 - (a * k) / 2}" y="${50 - (t * k) / 2}" width="${a * k}" height="${t * k}" class="fp-b"/>
      <text x="140" y="104" text-anchor="middle" class="ch-t">here</text></svg>`;
    slider.setAttribute("aria-valuetext", `pixel ${s + 1} across the sweep: ${fmt(a, 2)} by ${fmt(t, 2)} km`);
  }
  slider.max = String(n - 1);
  slider.value = "0";
  slider.addEventListener("input", () => at(+slider.value));
  root.querySelectorAll("[data-jump]").forEach((b) => b.addEventListener("click", () => {
    const i = b.dataset.jump === "mid" ? nadirIdx : b.dataset.jump === "end" ? n - 1 : 0;
    slider.value = String(i); at(i);
  }));
  at(0);
  ready(root);
}

// ════════════════════════════════════════════════════════════════════════════════════════
// 6 · Geostationary to map
async function mountGeo(root) {
  const H8 = D.geostationary, N = H8.numbers, disk = H8.crop.disk_grid, hp = N.header_projection.value;
  const pic = root.querySelector("[data-pic]"), cv = root.querySelector("[data-canvas]"), cur = root.querySelector("[data-cur]"), frame = root.querySelector("[data-frame]");
  const read = root.querySelector("[data-read]"), fp = root.querySelector("[data-footprint]");
  const panes = root.querySelectorAll("[data-pane]");
  const DW = 512, DH = 512;
  // the footprint grid's rule, from its manifest: km = value / 10; 254 = that or more; 255 = off the disk
  const fm = /km = value \/ (\d+)/.exec(H8.encoding.footprint), FDIV = fm ? +fm[1] : null;
  const PLACES = N.footprint_places.value;
  let place = 0, viewName = "disk", foot = null;
  // Longitude and latitude to the disk picture's pixel, by the geostationary projection in the
  // manifest (the satellite's height and the Earth's radii from the file header; the column
  // and line rule from the scan-angle factors).
  const sub = N.subpoint_lon.value * Math.PI / 180;
  function toDisk(lon, lat) {
    const Req = hp.Req_km, Rpol = hp.Rpol_km, Rs = hp.Rs_km, e2 = (Req * Req - Rpol * Rpol) / (Req * Req);
    const phi = lat * Math.PI / 180, lam = lon * Math.PI / 180;
    const c = Math.atan((Rpol * Rpol) / (Req * Req) * Math.tan(phi));
    const rl = Rpol / Math.sqrt(1 - e2 * Math.cos(c) ** 2);
    const r1 = Rs - rl * Math.cos(c) * Math.cos(lam - sub), r2 = -rl * Math.cos(c) * Math.sin(lam - sub), r3 = rl * Math.sin(c);
    const rn = Math.hypot(r1, r2, r3);
    const x = Math.atan(-r2 / r1) * 180 / Math.PI, y = Math.asin(-r3 / rn) * 180 / Math.PI;
    const col = disk.COFF + (x * disk.CFAC) / 65536, line = disk.LOFF + (y * disk.LFAC) / 65536;   // columns and lines counted from 1
    return [((col - 0.5) / disk.size_px[0]) * DW, ((line - 0.5) / disk.size_px[1]) * DH];
  }
  const stretchColour = (s) => {
    if (s <= STRETCH_AT[0]) return STRETCH_RGB[0];
    for (let i = 1; i < STRETCH_AT.length; i++) if (s <= STRETCH_AT[i]) {
      const t = (s - STRETCH_AT[i - 1]) / (STRETCH_AT[i] - STRETCH_AT[i - 1]);
      return STRETCH_RGB[i - 1].map((x, k) => Math.round(x + (STRETCH_RGB[i][k] - x) * t));
    }
    return STRETCH_RGB[STRETCH_RGB.length - 1];
  };
  const base = N.pixel_at_subpoint_km.value;
  function paintStretch() {
    if (!foot) return;
    const g = cv.getContext("2d"), im = g.createImageData(DW, DH);
    for (let p = 0; p < DW * DH; p++) {
      const v = foot.data[p * 4], o = p * 4;
      if (v === 255) { im.data[o + 3] = 0; continue; }
      const c = stretchColour(v / FDIV / base);
      im.data[o] = c[0]; im.data[o + 1] = c[1]; im.data[o + 2] = c[2]; im.data[o + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  }
  function view(v) {
    viewName = v;
    panes.forEach((p) => (p.hidden = p.dataset.pane !== (v === "stretch" ? "disk" : v)));
    if (v === "disk" || v === "stretch") {
      pic.hidden = v !== "disk"; cv.hidden = v !== "stretch";
      if (v === "stretch") paintStretch();
    }
    root.querySelector("[data-stretch-key]").hidden = v !== "stretch";
    showPlace();
  }
  function showPlace() {
    const P = PLACES[place];
    if (viewName === "disk" || viewName === "stretch") {
      const [x, y] = toDisk(P.lon, P.lat), g = cur.getContext("2d"), sx = cur.width / DW, u = unit(cur);
      g.clearRect(0, 0, cur.width, cur.height);
      g.beginPath(); g.arc(x * sx, y * sx, 9 * u, 0, 2 * Math.PI); g.lineWidth = 4 * u; g.strokeStyle = "rgba(0,0,0,0.7)"; g.stroke();
      g.beginPath(); g.arc(x * sx, y * sx, 9 * u, 0, 2 * Math.PI); g.lineWidth = 2 * u; g.strokeStyle = "#FFC857"; g.stroke();
      g.beginPath(); g.arc(x * sx, y * sx, 2.5 * u, 0, 2 * Math.PI); g.fillStyle = "#FFC857"; g.fill();
    }
    const k = 36 / Math.max(P.along_km, 2);
    fp.innerHTML = `<p class="rd-where"><b>${esc(P.place[0].toUpperCase() + P.place.slice(1))}</b> · seen ${fmt(P.view_zenith_deg, 1)}° from straight down</p>
      <p class="rd-big"><b>${fmt(P.across_km, 2)} × ${fmt(P.along_km, 2)}</b> km</p>
      <p class="rd-small">${fmt(P.across_km, 2)} km across by ${fmt(P.along_km, 2)} km along the line of sight: ${fmt(P.stretch, 2)} times as long as a pixel straight below the satellite (${fmt(base, 1)} km).</p>
      <svg viewBox="0 0 240 ${Math.max(70, P.along_km * k + 26)}" class="fp" role="img" aria-label="${esc(`A pixel at ${P.place} drawn to scale beside one below the satellite`)}">
        <rect x="${40 - (base * k) / 2}" y="10" width="${base * k}" height="${base * k}" class="fp-a"/>
        <text x="40" y="${base * k + 24}" text-anchor="middle" class="ch-t">below it</text>
        <rect x="${150 - (P.across_km * k) / 2}" y="10" width="${P.across_km * k}" height="${P.along_km * k}" class="fp-b"/>
        <text x="150" y="${P.along_km * k + 24}" text-anchor="middle" class="ch-t">here</text></svg>`;
  }
  const viewGroup = radios(root.querySelector('[data-k="gview"]'), view);
  radios(root.querySelector('[data-k="place"]'), (v) => { place = +v; showPlace(); });
  setImg(pic, url(H8, fileOf(H8, "picture", (f) => /disk/.test(f.file))));
  root.querySelectorAll("img[data-src]").forEach((im) => (im.src = im.dataset.src));
  foot = await pixels(url(H8, fileOf(H8, "values")));
  view(viewGroup.value());
  // pointing at the disk reads the stretch under the pointer
  const pk = picker(frame, DW, DH, (p) => {
    if (viewName !== "disk" && viewName !== "stretch") return;
    const v = foot.data[(p[1] * DW + p[0]) * 4];
    chip(root, v === 255 ? "space" : `${fmt(v / FDIV / base, 2)}×`);
    read.textContent = v === 255 ? "Off the disk: space."
      : v >= 254 ? `Here a pixel is ${fmt(v / FDIV, 1)} km or more along the line of sight: at least ${fmt(v / FDIV / base, 0)} times its size below the satellite.`
      : `Here a pixel is ${fmt(v / FDIV, 1)} km along the line of sight: ${fmt(v / FDIV / base, 2)} times its size below the satellite.`;
    showPlace();
    const g = cur.getContext("2d"), sx = cur.width / DW, u = unit(cur);
    g.strokeStyle = "rgba(0,0,0,0.7)"; g.lineWidth = 3.5 * u; g.strokeRect((p[0] - 3) * sx, (p[1] - 3) * sx, 7 * sx, 7 * sx);
    g.strokeStyle = "#E8EFEC"; g.lineWidth = 1.6 * u; g.strokeRect((p[0] - 3) * sx, (p[1] - 3) * sx, 7 * sx, 7 * sx);
  }, [DW >> 1, DH >> 1], () => say(root, read.textContent));
  ready(root);
}

const MOUNT = { grid: mountGrid, levels: mountLevels, mosaic: mountMosaic, radar: mountRadar, swath: mountSwath, geostationary: mountGeo };
export function mount(name, root) {
  if (root.dataset.mounted) return;
  root.dataset.mounted = "1";
  MOUNT[name]?.(root).catch((err) => fail(root, err));
}
