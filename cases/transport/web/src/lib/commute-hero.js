// The opening picture's geometry, shared by the still drawn at build time and the canvas in the browser: the curve of
// each line from a home city to a city of work or study, where each name sits, and when each moving dot leaves home.
// Every count comes from data/revamp/flows.json (BPS 2023, Tables 2 and 19); nothing here is a finding. A dot stands for
// D.dot people; its share of a city's dots follows Table 2's row, and its hour follows Table 19's row for that city.

// A line bends to the right of its direction of travel, so the two directions between a pair of cities stay apart.
export const BEND = 0.17;
export function ctrl(x0, y0, x1, y1, bend = BEND) {
  const dx = x1 - x0, dy = y1 - y0;
  return { x: (x0 + x1) / 2 - dy * bend, y: (y0 + y1) / 2 + dx * bend };
}
export function qpt(x0, y0, cx, cy, x1, y1, u) {
  const a = (1 - u) * (1 - u), b = 2 * (1 - u) * u, c = u * u;
  return [a * x0 + b * cx + c * x1, a * y0 + b * cy + c * y1];
}
export function qlen(x0, y0, cx, cy, x1, y1) {
  let L = 0, px = x0, py = y0;
  for (let i = 1; i <= 12; i++) {
    const [x, y] = qpt(x0, y0, cx, cy, x1, y1, i / 12);
    L += Math.hypot(x - px, y - py);
    px = x; py = y;
  }
  return L;
}

// Whole units shared out in proportion to `values`, so they add up to `total` exactly (largest remainder; ties go to
// the earlier entry, so the result is the same on every run).
export function shares(values, total) {
  const sum = values.reduce((a, b) => a + b, 0);
  if (!sum || total <= 0) return values.map(() => 0);
  const exact = values.map((v) => (total * v) / sum);
  const out = exact.map(Math.floor);
  let left = total - out.reduce((a, b) => a + b, 0);
  exact.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).forEach(([, i]) => {
    if (left > 0) { out[i] += 1; left -= 1; }
  });
  return out;
}

// The moving dots. Each home city gets round(commuters / dot) dots, shared over its lines and the people who leave
// Greater Jakarta (those are not drawn); each line's dots are shared over the six hours of leaving home in the
// proportions of its home city's row of Table 19; within an hour, a city's dots leave evenly, the lines interleaved.
// Time runs in hours of Table 19 (0 to 6, one unit each) and a dot's flight takes FLY_MIN to FLY_MIN + FLY_SPAN units by
// its line's length: on-screen speed, not the trip's.
export const FLY_MIN = 0.32, FLY_SPAN = 0.6;
export function schedule(D) {
  const n = D.units.length;
  const lines = D.pairs.map(([i, j, people], k) => {
    const a = D.units[i], b = D.units[j];
    const c = ctrl(a.x, a.y, b.x, b.y);
    return { k, i, j, people, x0: a.x, y0: a.y, cx: c.x, cy: c.y, x1: b.x, y1: b.y, len: qlen(a.x, a.y, c.x, c.y, b.x, b.y) };
  });
  const LMAX = Math.max(...lines.map((l) => l.len));
  for (const l of lines) l.fly = FLY_MIN + (FLY_SPAN * l.len) / LMAX;
  const byHome = Array.from({ length: n }, () => []);
  for (const l of lines) byHome[l.i].push(l);
  const dots = [];
  const STRIDES = [37, 41, 43, 47, 53, 59, 61, 67];
  for (let h = 0; h < n; h++) {
    const u = D.units[h];
    const mine = byHome[h];
    const total = Math.round(u.out / D.dot);
    const perLine = shares([...mine.map((l) => l.people), u.outside], total).slice(0, mine.length);
    const hours = D.bands.map(() => []);
    mine.forEach((l, m) => shares(u.leave, perLine[m]).forEach((c, b) => { for (let q = 0; q < c; q++) hours[b].push(l); }));
    hours.forEach((list, b) => {
      const len = list.length;
      if (!len) return;
      const s = STRIDES.find((p) => len % p !== 0) ?? 1;
      for (let q = 0; q < len; q++) {
        const l = list[(q * s) % len];
        dots.push({ l, t0: b + (q + 0.5) / len });
      }
    });
  }
  dots.sort((a, b) => a.t0 - b.t0);
  const END = D.bands.length + FLY_MIN + FLY_SPAN;
  return { lines, dots, END, LMAX };
}

// Where each name sits: of eight places around its circle, the one that overlaps least with the other circles and the
// names already set, keeps inside the picture, and turns least from its own direction (away from the region's
// middle). Sizes are in the picture's own units; a name's width is estimated from its letters.
const DIRS = [[1, 0], [0.71, -0.71], [0, -1], [-0.71, -0.71], [-1, 0], [-0.71, 0.71], [0, 1], [0.71, 0.71]];
export function placeNames(items, discs, W, H, fs) {
  const placed = [];
  const over = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
  const discHit = (box, d) => {
    const nx = Math.max(box.x0, Math.min(d.x, box.x1)), ny = Math.max(box.y0, Math.min(d.y, box.y1));
    const g = Math.hypot(nx - d.x, ny - d.y);
    return g < d.r ? (d.r - g) * fs * 3 : 0;
  };
  const order = [...items].sort((a, b) => b.r - a.r);
  const out = new Map();
  for (const it of order) {
    const w = it.text.length * fs * 0.56, h = fs * 1.1;
    let best = null;
    for (const [dx, dy] of DIRS) {
      const gap = it.r + fs * 0.35;
      const ax = it.x + dx * gap, ay = it.y + dy * gap;
      const align = dx > 0.3 ? "left" : dx < -0.3 ? "right" : "center";
      const x0 = align === "left" ? ax : align === "right" ? ax - w : ax - w / 2;
      const yc = dy > 0.3 ? ay + h / 2 : dy < -0.3 ? ay - h / 2 : ay;
      const box = { x0, x1: x0 + w, y0: yc - h / 2, y1: yc + h / 2 };
      let cost = 0;
      for (const d of discs) if (d.id !== it.id) cost += discHit(box, d);
      for (const p of placed) cost += over(box, p) * 4;
      const outX = Math.max(0, -box.x0) + Math.max(0, box.x1 - W), outY = Math.max(0, -box.y0) + Math.max(0, box.y1 - H);
      cost += (outX + outY) * fs * 6;
      const turn = 1 - (dx * it.dir[0] + dy * it.dir[1]) / Math.hypot(dx, dy);
      cost += turn * fs * fs * 0.6;
      if (!best || cost < best.cost) best = { cost, box, align, x: align === "left" ? box.x0 : align === "right" ? box.x1 : (box.x0 + box.x1) / 2, y: (box.y0 + box.y1) / 2 };
    }
    placed.push(best.box);
    out.set(it.id, best);
  }
  return out;
}
