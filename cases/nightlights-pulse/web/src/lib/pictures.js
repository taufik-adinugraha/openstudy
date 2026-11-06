// The small pictures on the main page that do a share's sum in front of the reader, on the fire-and-haze page's pattern
// (the owner, 5 November 2026: a ratio is built with a picture, never packed into one sentence). Each is drawn at build time
// from numbers the page passes in; nothing here computes a result. The marks are SVG and the words stay in HTML, so words
// never shrink with a picture on a phone. Colours come from the case's tokens through classes in styles/magazine.css:
// --light for light seen from space, --dark-ppl for people where no light is seen, --sky for the sky's glow, the ink tones
// for context. Each pair that has to be told apart was run through the colour-vision check against the page's surface.
// The sparks "fall" once, when the picture comes into view, and never under reduced motion (the animation sits in the
// stylesheet; the final picture is what the markup draws).

const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (x) => Math.round(x * 10) / 10;
// a small seeded generator, so the same record always draws the same picture
const seeded = (seed) => { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
const shuffled = (xs, rand) => { const a = [...xs]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (cls, W, H, aria, body, focus = true) =>
  `<svg class="chart ${cls}" viewBox="0 0 ${r1(W)} ${r1(H)}" role="img"${focus ? ' tabindex="0"' : ""} aria-label="${esc(aria)}">${body}</svg>`;
const tip = (t) => (t ? ` data-tip="${esc(t)}"` : "");
// one falling spark: it starts above the picture, and its delay sets when it lands
const dot = (cx, cy, r, i, step = 14) =>
  `<circle class="drop" cx="${r1(cx)}" cy="${r1(cy)}" r="${r}" style="--d:${i * step}ms;--from:${-r1(cy + 12)}px"/>`;

// The land as `n` equal squares, `cols` to a row, the first `mine` of them the place in question, with `total` sparks of light
// falling onto them: `sparks` shared as evenly as they go over the place's squares, the rest one each on other squares, chosen
// at random. A picture of the proportion, not a map: the squares are not in their real places.
export function landAndLight({ n = 100, mine, sparks, total = 100, cols, aria, tipMine, tipRest, seed = 20261106 }) {
  const c = 30, s0 = 26, rows = Math.ceil(n / cols), W = cols * c - (c - s0), H = rows * c - (c - s0), r = 3.1;
  const rand = seeded(seed), at = (i) => ({ x: (i % cols) * c, y: Math.floor(i / cols) * c });
  let s = "";
  for (let i = 0; i < n; i++) { const { x, y } = at(i); s += `<rect class="${i < mine ? "ls-mine" : "ls-land"}" x="${x}" y="${y}" width="${s0}" height="${s0}" rx="2"/>`; }
  const per = Array.from({ length: mine }, (_, i) => Math.floor(sparks / mine) + (i < sparks % mine ? 1 : 0));
  const side = Math.ceil(Math.sqrt(Math.max(1, ...per))), p = s0 / side, dots = [];
  per.forEach((k, i) => { const { x, y } = at(i);
    for (let j = 0; j < k; j++) dots.push({ cx: x + p * (j % side) + p / 2, cy: y + p * Math.floor(j / side) + p / 2 }); });
  const others = shuffled(Array.from({ length: n - mine }, (_, i) => mine + i), rand).slice(0, Math.max(0, total - sparks));
  for (const i of others) { const { x, y } = at(i); dots.push({ cx: x + s0 / 2, cy: y + s0 / 2 }); }
  shuffled(dots, rand).forEach((d, k) => { s += dot(d.cx, d.cy, r, k); });
  // read-outs: the whole picture for the other squares, the place's own squares on top of it
  s += `<rect class="hit" x="0" y="0" width="${W}" height="${H}"${tip(tipRest)}/>`;
  for (let i = 0; i < mine; i++) { const { x, y } = at(i); s += `<rect class="hit" x="${x}" y="${y}" width="${s0}" height="${s0}"${tip(tipMine)}/>`; }
  return svg("ls-svg", W, H, aria, s);
}

// Marks in named groups, `cols` to a row, drawn in reading order: people, lamps. groups: [{ n, cls, tip }]. A ringed group
// (its class draws a ring) is told apart by its shape, not only its colour.
export function dotBlock(groups, { cols, aria, pitch = 16, r = 5.6, cls = "", focus = true }) {
  const total = groups.reduce((a, g) => a + g.n, 0), rows = Math.ceil(total / cols);
  let s = "", k = 0;
  for (const g of groups) {
    for (let i = 0; i < g.n; i++, k++) {
      const cx = (k % cols) * pitch + pitch / 2, cy = Math.floor(k / cols) * pitch + pitch / 2;
      s += `<circle class="db ${esc(g.cls)}" cx="${r1(cx)}" cy="${r1(cy)}" r="${g.r ?? r}"${tip(g.tip)}/>`;
    }
  }
  return svg(`db-svg ${cls}`.trim(), cols * pitch, rows * pitch, aria, s, focus);
}

// One square for each item, `cols` to a row, in the order given: [{ cls, tip }], so each square can say which regency it is.
export function tiles(items, { cols, aria, size = 14, gap = 3 }) {
  const rows = Math.ceil(items.length / cols), W = cols * (size + gap) - gap, H = rows * (size + gap) - gap;
  let s = "";
  items.forEach((t, k) => {
    const x = (k % cols) * (size + gap), y = Math.floor(k / cols) * (size + gap);
    s += `<rect class="tb ${esc(t.cls)}" x="${x}" y="${y}" width="${size}" height="${size}" rx="2"${tip(t.tip)}/>`;
  });
  return svg("tb-svg", W, H, aria, s);
}

// One street lamp, drawn three ways for the three things other countries' laws ask of a lamp: hooded, so that all of its light
// falls on the ground ("down"); warm-coloured ("warm"); and switched off late at night ("off"). The stars above it are the
// point of each rule; the lamp that is off shows the most of them. Colours come from classes in styles/magazine.css. The words
// of each rule stay in HTML beside the picture.
export function lampRules(kind, aria) {
  const W = 120, H = 110, off = kind === "off";
  const stars = [[14, 14], [34, 8], [52, 18], [88, 10], [104, 22], [112, 42], [96, 34]];
  let s = `<line class="lr-ground" x1="6" x2="${W - 6}" y1="100" y2="100"/>`;
  if (!off) s += `<path class="lr-cone${kind === "warm" ? " warm" : ""}" d="M50 32H84L106 100H28Z"/>`;
  s += `<path class="lr-pole" d="M26 100V36Q26 28 34 28H56"/><path class="lr-head${off ? " dim" : ""}" d="M54 24H80L84 32H50Z"/>`;
  for (const [x, y] of stars) s += `<circle class="lr-star${off ? " big" : ""}" cx="${x}" cy="${y}" r="${off ? 1.8 : 1.3}"/>`;
  return svg("lr-svg", W, H, aria, s, false);
}

// One or more shares on one 0 to 100 scale, in plain boxes so the words keep their size. rows: [{label, say, v, hi?, cls}];
// with `hi`, the stretch from v to hi is the range between the lowest and the highest reading.
export function meters(rows) {
  const w = (v) => `${r1(Math.max(0, Math.min(1, v)) * 100)}%`;
  return `<div class="mts">${rows.map((r) => `<div class="mt"><div class="mt-l"><span>${esc(r.label)}</span><b>${esc(r.say)}</b></div>`
    + `<div class="mt-t" role="img" aria-label="${esc(`${r.label}: ${r.say}`)}">`
    + (r.hi != null ? `<i class="${esc(r.cls)} rng" style="width:${w(r.hi)}"></i>` : "")
    + `<i class="${esc(r.cls)}" style="width:${w(r.v)}"></i></div></div>`).join("")}</div>`;
}
