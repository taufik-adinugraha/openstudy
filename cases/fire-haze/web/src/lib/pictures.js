// The small pictures on the main page that build a ratio in steps a reader can follow (the owner, 5 November 2026: a ratio is
// built with a visual, never packed into one sentence). Each is drawn at build time from numbers the page passes in; nothing
// here computes a result. The marks are SVG or plain boxes and the words stay in HTML, so words never shrink with a picture on a
// phone. Colours come from the case's tokens through classes in styles/magazine.css: --fire for fire detections only, --clean
// for peat, as on the page's chart of 2026 against 2015, the ink tones for context. Each pair that has to be told apart was run
// through the colour-vision check against the page's surface. The dots "fall" once, when the picture comes into view, and
// never under reduced motion (the animation sits in the stylesheet; the final picture is what the markup draws).

const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
// a small seeded generator, so the same record always draws the same picture
const seeded = (seed) => { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const shuffled = (xs, rand) => { const a = [...xs]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (cls, W, H, aria, body, focus = true) =>
  `<svg class="chart ${cls}" viewBox="0 0 ${W} ${r1(H)}" role="img"${focus ? ' tabindex="0"' : ""} aria-label="${esc(aria)}">${body}</svg>`;
const tip = (t) => (t ? ` data-tip="${esc(t)}"` : "");
// one falling dot: it starts above the picture, and its delay sets when it lands
const dot = (cx, cy, r, i, step = 16) =>
  `<circle class="drop" cx="${r1(cx)}" cy="${r1(cy)}" r="${r}" style="--d:${i * step}ms;--from:${-r1(cy + 12)}px"/>`;

// A row of equal pieces of land, the first one the piece in question, with `total` dots piled on them: `on` on the first and the
// rest shared among the others. The piles sit on the pieces, so the heights do the telling.
export function piecesOfLand({ n, on, total = 100, aria, tipFirst, tipRest }) {
  const W = 700, gap = 6, bw = (W - gap * (n - 1)) / n, bh = 30, pitch = 14.5, r = 6, top = 12;
  const perRow = Math.max(1, Math.floor((bw + 2) / pitch));
  const rest = total - on, others = n - 1;
  const counts = Array.from({ length: n }, (_, i) => (i === 0 ? on : Math.floor(rest / others) + (i - 1 < rest % others ? 1 : 0)));
  const rows = Math.ceil(Math.max(...counts) / perRow);
  const base = top + rows * pitch + 3, H = base + bh;
  const rand = seeded(20261105), dots = [];
  let s = "";
  counts.forEach((c, i) => {
    const x0 = i * (bw + gap);
    s += `<rect class="${i === 0 ? "pc-first" : "pc-land"}" x="${r1(x0)}" y="${r1(base)}" width="${r1(bw)}" height="${bh}" rx="3"/>`;
    for (let k = 0; k < c; k++) {
      const row = Math.floor(k / perRow), col = k - row * perRow, inRow = Math.min(perRow, c - row * perRow);
      const cx = x0 + bw / 2 + (col - (inRow - 1) / 2) * pitch + (rand() - 0.5) * 1.4;
      dots.push({ cx, cy: base - pitch / 2 - row * pitch + (rand() - 0.5) * 1.2, row });
    }
  });
  // lower rows land first, so each pile grows from the piece up
  const order = shuffled(dots, rand).sort((a, b) => a.row - b.row);
  order.forEach((d, i) => { s += dot(d.cx, d.cy, r, i); });
  counts.forEach((_, i) => { s += `<rect class="hit" x="${r1(i * (bw + gap))}" y="0" width="${r1(bw)}" height="${r1(H)}"${tip(i === 0 ? tipFirst : tipRest)}/>`; });
  return svg("pc-svg", W, H, aria, s);
}

// How many squares a side, so that `n` squares make a wide rectangle
const gridShape = (n) => { const rows = Math.max(1, Math.round(Math.sqrt(n / 2.1))); return { rows, cols: Math.ceil(n / rows) }; };

// A grid of `n` squares standing for the land, `marked` of them lit, with `total` dots falling onto it: `on` into lit squares and
// the rest into others. A picture of the proportion, not a map: the squares are not in their real places.
export function squaresGrid({ n, marked, on, total = 100, aria, tipAll }) {
  const { rows, cols } = gridShape(n), c = 11, s0 = 9, W = cols * c - (c - s0), H = rows * c - (c - s0);
  const rand = seeded(20151026);
  const lit = new Set();
  for (let i = 0; i < marked; i++) lit.add(Math.min(n - 1, Math.floor(((i + rand()) * n) / marked)));   // one in each even stretch
  const at = (i) => ({ x: (i % cols) * c, y: Math.floor(i / cols) * c });
  let s = `<defs><pattern id="gs-cell" width="${c}" height="${c}" patternUnits="userSpaceOnUse"><rect class="gs-cell" width="${s0}" height="${s0}" rx="1"/></pattern></defs>`
    + `<rect x="0" y="0" width="${W}" height="${r1(H)}" fill="url(#gs-cell)"/>`;
  let d = "";
  for (const i of lit) { const { x, y } = at(i); d += `M${x} ${y}h${s0}v${s0}h-${s0}z`; }
  s += `<path class="gs-lit" d="${d}"/>`;
  const allLit = shuffled([...lit], rand).slice(0, on);
  const dim = [];
  for (let i = 0; i < n; i++) if (!lit.has(i)) dim.push(i);
  const allDim = shuffled(dim, rand).slice(0, total - on);
  const falling = shuffled([...allLit, ...allDim], rand);
  falling.forEach((i, k) => { const { x, y } = at(i); s += dot(x + s0 / 2, y + s0 / 2, 3.7, k, 18); });
  s += `<rect class="hit" x="0" y="0" width="${W}" height="${r1(H)}"${tip(tipAll)}/>`;
  return svg("gs-svg", W, H, aria, s);
}

// Rows of ten embers, some lit: "for every ten in 2015, about seven in 2026"
export function emberRows(rows, of, aria) {
  const W = of * 26 - 2;
  const row = (r) => `<div class="em-r"><span class="em-l">${esc(r.label)}</span><svg viewBox="0 0 ${W} 24" aria-hidden="true">`
    + Array.from({ length: of }, (_, i) => `<circle class="${i < r.lit ? "em-on" : "em-off"}" cx="${i * 26 + 12}" cy="12" r="${i < r.lit ? 10 : 9.2}"/>`).join("")
    + `</svg><span class="em-n">${esc(r.say)}</span></div>`;
  return `<div class="em" role="img" aria-label="${esc(aria)}">${rows.map(row).join("")}</div>`;
}

// A row of hectares: each square one in `of`, a dot on those with a fire mark close by
export function hectares({ of, on, aria }) {
  const pitch = 44, s0 = 40, W = of * pitch - (pitch - s0);
  let s = "";
  for (let i = 0; i < of; i++) {
    s += `<rect class="${i < on ? "ha-on" : "ha-off"}" x="${i * pitch}" y="0" width="${s0}" height="${s0}" rx="3"/>`;
    if (i < on) s += dot(i * pitch + s0 / 2, s0 / 2, 7, i, 60);
  }
  return svg("ha-svg", W, s0, aria, s, false);
}

// Two heaps of dots side by side, bottom-aligned: 100 and 52
export function heaps(a, b, aria) {
  const perRow = 10, pitch = 13.6, r = 5.2, gap = 34, wPile = perRow * pitch, H = Math.ceil(Math.max(a, b) / perRow) * pitch + 2;
  const rand = seeded(20260820), dots = [];
  [a, b].forEach((n, p) => {
    const x0 = p * (wPile + gap);
    for (let k = 0; k < n; k++) {
      const row = Math.floor(k / perRow), col = k - row * perRow, inRow = Math.min(perRow, n - row * perRow);
      dots.push({ cx: x0 + wPile / 2 + (col - (inRow - 1) / 2) * pitch, cy: H - pitch / 2 - row * pitch, row });
    }
  });
  let s = "";
  shuffled(dots, rand).sort((x, y) => x.row - y.row).forEach((d, i) => { s += dot(d.cx, d.cy, r, i, 12); });
  return svg("hp-svg", wPile * 2 + gap, H, aria, s, false);
}

// A block of tiles in named groups, drawn in order: the works' condition, or the land that burned more than once
export function tileBlock(groups, { cols, aria, size = 16 }) {
  const gap = 3, total = groups.reduce((a, g) => a + g.n, 0), rows = Math.ceil(total / cols);
  const W = cols * (size + gap) - gap, H = rows * (size + gap) - gap;
  let s = "", k = 0;
  for (const g of groups) {
    for (let i = 0; i < g.n; i++, k++) {
      const x = (k % cols) * (size + gap), y = Math.floor(k / cols) * (size + gap);
      s += `<rect class="tb ${g.cls}" x="${x}" y="${y}" width="${size}" height="${size}" rx="2"${tip(g.tip)}/>`;
    }
  }
  return svg("tb-svg", W, H, aria, s);
}

// One or more shares on one 0 to 100 scale, in plain boxes so the words keep their size. rows: [{label, say, v, hi?, cls}]; with
// `hi`, the stretch from v to hi is the range between two readings.
export function meters(rows) {
  const w = (v) => `${r1(Math.max(0, Math.min(1, v)) * 100)}%`;
  return `<div class="mts">${rows.map((r) => `<div class="mt"><div class="mt-l"><span>${esc(r.label)}</span><b>${esc(r.say)}</b></div>`
    + `<div class="mt-t" role="img" aria-label="${esc(`${r.label}: ${r.say}`)}">`
    + (r.hi != null ? `<i class="${esc(r.cls)} rng" style="width:${w(r.hi)}"></i>` : "")
    + `<i class="${esc(r.cls)}" style="width:${w(r.v)}"></i></div></div>`).join("")}</div>`;
}

// The peat as 100 equal squares, `near` of them close to a canal or road, with 100 marks: one on each square, then `moved` of the
// far squares' marks moved onto near squares. The same seed in each panel, so a mark that has moved stays moved in the next one.
export function peatSquares({ near, moved, aria, seed = 20261106 }) {
  const c = 11, s0 = 10, W = 10 * c - (c - s0), rand = seeded(seed), at = (i) => ({ x: Math.floor(i / 10) * c, y: (i % 10) * c });
  const nearI = shuffled(Array.from({ length: near }, (_, i) => i), rand), farI = shuffled(Array.from({ length: 100 - near }, (_, i) => near + i), rand);
  const gone = new Set(farI.slice(0, moved)), twice = new Set(nearI.slice(0, moved));
  let s = "", k = 0;
  for (let i = 0; i < 100; i++) { const { x, y } = at(i); s += `<rect class="${i < near ? "ps-near" : "ps-far"}" x="${x}" y="${y}" width="${s0}" height="${s0}" rx="1.4"/>`; }
  for (let i = 0; i < 100; i++) { const { x, y } = at(i), cx = x + s0 / 2, cy = y + s0 / 2;
    if (gone.has(i)) { s += `<circle class="ps-hole" cx="${cx}" cy="${cy}" r="2.3"/>`; continue; }
    if (twice.has(i)) { s += dot(x + 3.1, y + 6.9, 2.2, k++, 7) + dot(x + 6.9, y + 3.1, 2.2, k++, 7); } else s += dot(cx, cy, 2.5, k++, 7); }
  return svg("ps-svg", W, W, aria, s, false);
}

// One square of each kind side by side, with how many marks each holds on average: a whole mark is a disc, part of one a slice of
// its disc (so the area is the share) inside a dashed ring the size of a whole one.
export function oneSquareEach({ near, far, aria }) {
  const B = 120, gap = 72, W = 2 * B + gap, y = B / 2, R = 15;
  const slice = (cx, fr) => { const a = fr * 2 * Math.PI; return `<circle class="ps-maybe" cx="${r1(cx)}" cy="${y}" r="${R + 3}"/><path class="ps-slice" d="M${r1(cx)} ${y}L${r1(cx)} ${y - R}A${R} ${R} 0 ${fr > 0.5 ? 1 : 0} 1 ${r1(cx + R * Math.sin(a))} ${r1(y - R * Math.cos(a))}Z"/>`; };
  let s = `<rect class="ps-near" x="0" y="0" width="${B}" height="${B}" rx="6"/><rect class="ps-far" x="${B + gap}" y="0" width="${B}" height="${B}" rx="6"/>`;
  s += dot(B * 0.3, y, R, 0, 90) + slice(B * 0.7, near - Math.floor(near)) + slice(B + gap + B / 2, far);
  return svg("ps-svg ps-two", W, B, aria, s, false);
}

// A calendar ribbon, month by month, with numbered pins and the worst week marked. Dates are ISO days; `span` is the first and the
// last month shown. Everything is placed in percent, so it fits any width.
export function ribbon({ from, to, months, pins, block, arrow, aria }) {
  const t = (iso) => Date.parse(`${iso}T00:00:00Z`), a = t(from), z = t(to);
  const at = (iso) => `${r1(((t(iso) - a) / (z - a)) * 100)}%`;
  const wid = (x, y) => `${r1(((t(y) - t(x)) / (z - a)) * 100)}%`;
  return `<div class="rib" role="img" aria-label="${esc(aria)}"><div class="rib-t">`
    + `<div class="rib-arrow" style="left:${at(arrow.from)};width:${wid(arrow.from, arrow.to)}"><span>${esc(arrow.label)}</span></div>`
    + `<div class="rib-base"></div>`
    + months.map((m) => `<i class="rib-tick" style="left:${at(m.iso)}"></i>`).join("")
    + `<i class="rib-week" style="left:${at(block.from)};width:${wid(block.from, block.to)}" title="${esc(block.label)}"></i>`
    + pins.map((p) => `<b class="rib-pin" style="left:${at(p.iso)}" title="${esc(p.say)}">${esc(p.n)}</b>`).join("")
    + `</div><div class="rib-m">${months.map((m) => `<span style="left:${at(m.iso)}">${esc(m.label)}</span>`).join("")}</div></div>`;
}

// Fifteen seasons as two ranked columns, worst at the top: where the forecast put each, and where the fire put it. One thread,
// the season the forecast put out of place, is drawn in the page's strongest ink.
export function rankLines(rows, { aria, leftHead, rightHead, emphasis }) {
  const W = 340, x0 = 70, x1 = W - 70, top = 30, step = 21, H = top + (rows.length - 1) * step + 14;
  const y = (rank) => top + (rank - 1) * step;
  let s = `<text class="rl-h" x="${x0}" y="14" text-anchor="middle">${esc(leftHead)}</text><text class="rl-h" x="${x1}" y="14" text-anchor="middle">${esc(rightHead)}</text>`;
  const ordered = [...rows].sort((a, b) => (a.season === emphasis) - (b.season === emphasis));
  for (const r of ordered) {
    const on = r.season === emphasis;
    s += `<line class="rl-l${on ? " on" : ""}" x1="${x0}" y1="${y(r.left)}" x2="${x1}" y2="${y(r.right)}"/>`
      + `<circle class="rl-d${on ? " on" : ""}" cx="${x0}" cy="${y(r.left)}" r="${on ? 4.5 : 3}"/><circle class="rl-d${on ? " on" : ""}" cx="${x1}" cy="${y(r.right)}" r="${on ? 4.5 : 3}"/>`
      + `<text class="rl-y${on ? " on" : ""}" x="${x0 - 10}" y="${y(r.left) + 4.5}" text-anchor="end">${r.season}</text>`
      + `<text class="rl-y${on ? " on" : ""}" x="${x1 + 10}" y="${y(r.right) + 4.5}">${r.season}</text>`
      + `<rect class="hit" x="0" y="${y(Math.min(r.left, r.right)) - step / 2}" width="${W}" height="${Math.abs(y(r.left) - y(r.right)) + step}" fill="transparent"${tip(r.tip)}/>`;
  }
  return svg("rl-svg", W, H, aria, s);
}
