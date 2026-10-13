// Made-up data for the model lessons: small enough to see every point, shaped to show
// what each method does well and badly. Seeded, so the pages, the hub cards and the
// checks (openstudy/tools/*-check) all draw exactly the same points.

export function rng(seed) {                           // mulberry32
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const gauss = (r) => { let u = 0, v = 0; while (!u) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
const clamp01 = (v) => Math.min(0.995, Math.max(0.005, v));

// Two-colour points on a unit square. label 1 = orange, 0 = blue.
export const SHAPES = {
  moons: { label: "Two moons", make(r) {
    const c = r() < 0.5 ? 0 : 1, t = r() * Math.PI;
    let x = c ? 1 - Math.cos(t) : Math.cos(t), y = c ? 0.5 - Math.sin(t) : Math.sin(t);
    x += gauss(r) * 0.11; y += gauss(r) * 0.11;
    return [clamp01((x + 1.25) / 3.5), clamp01((y + 0.9) / 2.3), c];
  } },
  circle: { label: "Circle", make(r) {
    const x = r(), y = r();
    return [x, y, Math.hypot(x - 0.5, y - 0.5) < 0.3 ? 1 : 0];
  } },
  diagonal: { label: "Diagonal", make(r) { const x = r(), y = r(); return [x, y, y > x ? 1 : 0]; } },
  checker: { label: "Checkerboard", make(r) { const x = r(), y = r(); return [x, y, ((x > 0.5) !== (y > 0.5)) ? 1 : 0]; } },
  spiral: { label: "Spiral", make(r) {
    const c = r() < 0.5 ? 0 : 1, t = 0.35 + r() * 2.7 * Math.PI, rad = t / (3.2 * Math.PI) * 0.46;
    const a = t + c * Math.PI;
    return [clamp01(0.5 + rad * Math.cos(a) + gauss(r) * 0.018), clamp01(0.5 + rad * Math.sin(a) + gauss(r) * 0.018), c];
  } },
};

// n points of a shape; `noise` is the share given the wrong colour; each point is held out
// as "unseen" (test) with chance TEST_SHARE.
export const TEST_SHARE = 0.3;
export function makePoints(shape, { n = 500, noise = 0.1, seed = 1, testShare = TEST_SHARE } = {}) {
  const r = rng(seed * 7919 + Object.keys(SHAPES).indexOf(shape) * 104729 + n);
  const X = new Float64Array(n * 2), y = new Float64Array(n), isTest = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const [a, b, c] = SHAPES[shape].make(r);
    X[i * 2] = a; X[i * 2 + 1] = b;
    y[i] = r() < noise ? 1 - c : c;
    isTest[i] = r() < testShare ? 1 : 0;
  }
  const train = [], test = [];
  for (let i = 0; i < n; i++) (isTest[i] ? test : train).push(i);
  return { X, y, n, train: Int32Array.from(train), test: Int32Array.from(test) };
}

// One-dimensional: a wavy curve plus noise, for the ideas that are clearer on a line.
export const curve = (x) => 0.55 * Math.sin(2 * Math.PI * x * 1.15) + 0.35 * x;
export function makeLine({ n = 120, noise = 0.18, seed = 3, from = 0, to = 1 } = {}) {
  const r = rng(seed * 31337 + n);
  const X = new Float64Array(n), y = new Float64Array(n);
  for (let i = 0; i < n; i++) { const x = from + r() * (to - from); X[i] = x; y[i] = curve(x) + gauss(r) * noise; }
  return { X, y, n };
}

// A series over time in which each day carries over part of the day before: `memory` is
// how much (0: every day a fresh draw; 0.95: today is mostly yesterday). The spread of
// values is the same whatever the memory, so only the dependence between days changes.
export function makeSeries({ n = 240, memory = 0.9, seed = 5 } = {}) {
  const r = rng(seed * 104723 + n);                   // the same shocks whatever the memory
  const y = new Float64Array(n), t = new Float64Array(n), fresh = Math.sqrt(1 - memory * memory);
  y[0] = gauss(r);
  for (let i = 1; i < n; i++) y[i] = memory * y[i - 1] + fresh * gauss(r);
  for (let i = 0; i < n; i++) t[i] = i;
  return { t, y, n, memory };
}
