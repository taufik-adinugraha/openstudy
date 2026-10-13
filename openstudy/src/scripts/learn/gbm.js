// Gradient-boosted trees, written small enough to read, following LightGBM's recipe for
// the parts that make it LightGBM:
//
//   * values are sorted into a limited number of bins first, and a question can only be
//     asked at a bin edge -- so finding the best question is a sum over bins, not rows;
//   * a tree grows LEAF-WISE: the next question is asked in whichever leaf it helps most,
//     so trees come out lopsided, deep where the data is hard;
//   * each tree is fitted with first and second derivatives of the loss (gradient and
//     hessian), so the same code does regression (squared error) and yes/no
//     classification (log loss);
//   * every tree's correction is shrunk by the learning rate before it is added.
//
// Not included: row and feature sampling, L1 penalties, and LightGBM's exact bin-finding
// routine (quantile bins stand in for it). The lesson says so.
//
// Pure functions and typed arrays, no DOM, so the same file runs in node for checking
// against LightGBM itself (openstudy/tools/gbm-check).

// ── bins ──
// Bin 0 is "missing". Bins 1..nb[f] hold values; a value is in bin b when it is at most
// edges[f][b-1] (the last bin is unbounded above). Edges come from the rows given (the
// training rows, as in LightGBM), and every row is then binned with them.
export function makeBins(X, n, F, maxBin = 63, from = null) {
  const bins = new Uint8Array(n * F), nb = new Int32Array(F), edges = [];
  const src = from || Int32Array.from({ length: n }, (_, i) => i);
  for (let f = 0; f < F; f++) {
    const vals = [];
    for (const i of src) { const v = X[i * F + f]; if (Number.isFinite(v)) vals.push(v); }
    vals.sort((a, b) => a - b);
    const uniq = vals.filter((v, k) => k === 0 || v !== vals[k - 1]);
    const e = [];
    if (uniq.length <= maxBin) {
      for (let k = 0; k + 1 < uniq.length; k++) e.push((uniq[k] + uniq[k + 1]) / 2);
    } else {
      for (let q = 1; q < maxBin; q++) {
        const at = Math.floor((q / maxBin) * vals.length);
        const lo = vals[at - 1], hi = vals[at], cut = (lo + hi) / 2;
        if (lo !== hi && (!e.length || cut > e[e.length - 1])) e.push(cut);
      }
    }
    edges.push(Float64Array.from(e)); nb[f] = e.length + 1;
    for (let i = 0; i < n; i++) bins[i * F + f] = binOf(e, X[i * F + f]);
  }
  return { bins, nb, edges, n, F };
}
export function binOf(e, v) {
  if (!Number.isFinite(v)) return 0;
  let lo = 0, hi = e.length;                         // first edge >= v
  while (lo < hi) { const m = (lo + hi) >> 1; if (e[m] < v) lo = m + 1; else hi = m; }
  return lo + 1;
}

// ── losses ──
// grad and hess are the first and second derivative of the loss in the raw score F.
const sigmoid = (z) => 1 / (1 + Math.exp(-z));
export const OBJECTIVES = {
  l2: {
    init: (y, rows) => { let s = 0; for (const i of rows) s += y[i]; return s / rows.length; },
    grad: (F, y) => F - y, hess: () => 1,
    out: (F) => F,
    loss: (F, y) => (F - y) ** 2,
  },
  binary: {
    init: (y, rows) => { let s = 0; for (const i of rows) s += y[i]; const p = Math.min(1 - 1e-6, Math.max(1e-6, s / rows.length)); return Math.log(p / (1 - p)); },
    grad: (F, y) => sigmoid(F) - y, hess: (F) => { const p = sigmoid(F); return Math.max(1e-16, p * (1 - p)); },
    out: sigmoid,
    loss: (F, y) => { const p = Math.min(1 - 1e-15, Math.max(1e-15, sigmoid(F))); return -(y * Math.log(p) + (1 - y) * Math.log(1 - p)); },
  },
};

// ── one tree ──
// Flat arrays. Internal node: feat >= 0, thr (bin: <= thr goes left), missLeft. Leaf:
// feat = -1, value. Nodes are numbered in the order they were created.
function newTree(cap) {
  return { feat: new Int16Array(cap).fill(-1), thr: new Uint8Array(cap), missLeft: new Uint8Array(cap),
    left: new Int32Array(cap), right: new Int32Array(cap), value: new Float64Array(cap),
    count: new Int32Array(cap), gain: new Float64Array(cap), depth: new Uint8Array(cap), order: new Int16Array(cap).fill(-1), size: 0 };
}

// Best question for one leaf, from its histogram: gain is how much the loss would drop,
// in LightGBM's second-order form. null when no question is allowed or none helps.
function bestSplit(hG, hH, hN, G, H, N, nb, off, F, featOn, minLeaf, lambda) {
  let best = null;
  const parent = (G * G) / (H + lambda);
  for (let f = 0; f < F; f++) {
    if (!featOn[f]) continue;
    const o = off[f], m = nb[f];
    const Gm = hG[o], Hm = hH[o], Nm = hN[o];         // missing
    let GL = 0, HL = 0, NL = 0;
    for (let t = 1; t < m; t++) {                    // left = bins 1..t
      GL += hG[o + t]; HL += hH[o + t]; NL += hN[o + t];
      for (let ml = 0; ml < 2; ml++) {
        if (ml === 1 && Nm === 0) break;
        const gl = ml ? GL + Gm : GL, hl = ml ? HL + Hm : HL, nl = ml ? NL + Nm : NL;
        const gr = G - gl, hr = H - hl, nr = N - nl;
        if (nl < minLeaf || nr < minLeaf || hl < 1e-3 || hr < 1e-3) continue;
        const gain = (gl * gl) / (hl + lambda) + (gr * gr) / (hr + lambda) - parent;
        if (gain > 1e-12 && (!best || gain > best.gain)) best = { f, t, missLeft: ml, gain, nl, nr };
      }
    }
  }
  return best;
}

// The gain of every possible question on one column, for the rows of one leaf: what bestSplit
// weighs, laid out so a page can draw it. gains[t] is for "bin <= t goes left" (NaN where the
// question is not allowed); G, H and N are the leaf's totals. Rows with a missing value are
// left out, so use it on columns without any.
export function splitGains(ds, g, h, rows, f, { minLeaf = 20, lambda = 0 } = {}) {
  const { bins, nb, F } = ds, m = nb[f], hG = new Float64Array(m + 1), hH = new Float64Array(m + 1), hN = new Int32Array(m + 1);
  let G = 0, H = 0, N = 0;
  for (const i of rows) { const b = bins[i * F + f]; if (!b) continue; hG[b] += g[i]; hH[b] += h[i]; hN[b]++; G += g[i]; H += h[i]; N++; }
  const gains = new Float64Array(m).fill(NaN), left = [], parent = (G * G) / (H + lambda);
  let GL = 0, HL = 0, NL = 0;
  for (let t = 1; t < m; t++) {
    GL += hG[t]; HL += hH[t]; NL += hN[t]; left[t] = { G: GL, H: HL, N: NL };
    if (NL < minLeaf || N - NL < minLeaf || HL < 1e-3 || H - HL < 1e-3) continue;
    gains[t] = (GL * GL) / (HL + lambda) + ((G - GL) * (G - GL)) / (H - HL + lambda) - parent;
  }
  return { gains, left, G, H, N, hG, hN };
}

// Grow one tree from gradients g and hessians h over the rows listed in `rows`.
// order: "leaf" (LightGBM: next question where it helps most) or "level" (every leaf at
// one depth before any deeper). leaves caps the size, maxDepth the depth, and steps stops
// early, for showing a tree being grown one question at a time.
//
// As LightGBM does: the rows live in one array partitioned in place as leaves split,
// each open leaf owns one histogram buffer from a pool, and a split counts only its
// smaller child, taking the larger as the parent minus it.
const POOL = { HB: 0, G: [], H: [], N: [] };
function buffers(HB, k) {
  if (POOL.HB !== HB) { POOL.HB = HB; POOL.G = []; POOL.H = []; POOL.N = []; }
  while (POOL.G.length < k) { POOL.G.push(new Float64Array(HB)); POOL.H.push(new Float64Array(HB)); POOL.N.push(new Int32Array(HB)); }
  return POOL;
}
export function growTree(ds, g, h, rows, { leaves = 31, minLeaf = 20, featOn = null, order = "leaf", maxDepth = Infinity, steps = Infinity, lambda = 0 }) {
  const { bins, nb, F } = ds;
  const on = featOn || new Uint8Array(F).fill(1);
  const off = new Int32Array(F + 1); for (let f = 0; f < F; f++) off[f + 1] = off[f] + nb[f] + 1;
  const HB = off[F];
  const T = newTree(2 * leaves + 1);
  const pool = buffers(HB, leaves + 2), free = []; for (let k = leaves + 1; k >= 0; k--) free.push(k);
  const idx = Int32Array.from(rows);
  const fill = (b, a, z) => {
    const hG = pool.G[b], hH = pool.H[b], hN = pool.N[b]; hG.fill(0); hH.fill(0); hN.fill(0);
    for (let k = a; k < z; k++) {
      const i = idx[k], gi = g[i], hi = h[i], o = i * F;
      for (let f = 0; f < F; f++) { const q = off[f] + bins[o + f]; hG[q] += gi; hH[q] += hi; hN[q]++; }
    }
  };
  const make = (b, a, z, depth) => {
    const id = T.size++, hG = pool.G[b], hH = pool.H[b];
    let G = 0, H = 0; for (let t = 0; t <= nb[0]; t++) { G += hG[t]; H += hH[t]; }  // any one feature's bins sum to the leaf
    const N = z - a;
    T.feat[id] = -1; T.value[id] = -G / (H + lambda); T.count[id] = N; T.depth[id] = depth;
    const s = N >= 2 * minLeaf && depth < maxDepth ? bestSplit(hG, hH, pool.N[b], G, H, N, nb, off, F, on, minLeaf, lambda) : null;
    return { id, b, a, z, s, depth, born: id };
  };
  const root = free.pop(); fill(root, 0, idx.length);
  const open = [make(root, 0, idx.length, 0)];
  if (!open[0].s) free.push(open.pop().b);
  let nLeaves = 1, step = 0;
  while (nLeaves < leaves && step < steps && open.length) {
    let pick = 0;
    for (let k = 1; k < open.length; k++) {
      const L = open[k], P = open[pick];
      if (order === "leaf" ? L.s.gain > P.s.gain : (L.depth < P.depth || (L.depth === P.depth && L.born < P.born))) pick = k;
    }
    const L = open[pick]; open.splice(pick, 1);
    const { f, t, missLeft, gain } = L.s;
    let lo = L.a, hi = L.z - 1;
    const goesLeft = (i) => { const b = bins[i * F + f]; return b === 0 ? missLeft === 1 : b <= t; };
    while (lo <= hi) {
      if (goesLeft(idx[lo])) lo++;
      else { const tmp = idx[lo]; idx[lo] = idx[hi]; idx[hi] = tmp; hi--; }
    }
    const mid = lo, nl = mid - L.a, nr = L.z - mid;
    const small = free.pop(), smallLeft = nl <= nr;
    smallLeft ? fill(small, L.a, mid) : fill(small, mid, L.z);
    { const pG = pool.G[L.b], pH = pool.H[L.b], pN = pool.N[L.b], sG = pool.G[small], sH = pool.H[small], sN = pool.N[small];
      for (let k = 0; k < HB; k++) { pG[k] -= sG[k]; pH[k] -= sH[k]; pN[k] -= sN[k]; } }
    const [bl, br] = smallLeft ? [small, L.b] : [L.b, small];
    T.feat[L.id] = f; T.thr[L.id] = t; T.missLeft[L.id] = missLeft; T.gain[L.id] = gain; T.order[L.id] = step;
    const A = make(bl, L.a, mid, L.depth + 1), B = make(br, mid, L.z, L.depth + 1);
    T.left[L.id] = A.id; T.right[L.id] = B.id;
    for (const C of [A, B]) { if (C.s) open.push(C); else free.push(C.b); }
    nLeaves++; step++;
  }
  for (const L of open) free.push(L.b);
  return T;
}

export function leafOf(T, bins, F, i) {
  let k = 0;
  while (T.feat[k] >= 0) { const b = bins[i * F + T.feat[k]]; k = (b === 0 ? T.missLeft[k] : b <= T.thr[k]) ? T.left[k] : T.right[k]; }
  return k;
}
// the same walk from bins given directly (a point on the plane, not a row)
export function leafAt(T, b) {
  let k = 0;
  while (T.feat[k] >= 0) { const v = b[T.feat[k]]; k = (v === 0 ? T.missLeft[k] : v <= T.thr[k]) ? T.left[k] : T.right[k]; }
  return k;
}
export function pathAt(T, b) {
  const p = [0]; let k = 0;
  while (T.feat[k] >= 0) { const v = b[T.feat[k]]; k = (v === 0 ? T.missLeft[k] : v <= T.thr[k]) ? T.left[k] : T.right[k]; p.push(k); }
  return p;
}
// Each leaf's box: for every feature, the range of bins [lo, hi] that reaches it.
export function leafBoxes(T, nb) {
  const out = new Map();
  (function walk(k, box) {
    if (T.feat[k] < 0) { out.set(k, box); return; }
    const f = T.feat[k], t = T.thr[k];
    const L = box.map((r) => r.slice()), R = box.map((r) => r.slice());
    L[f][1] = Math.min(L[f][1], t); R[f][0] = Math.max(R[f][0], t + 1);
    walk(T.left[k], L); walk(T.right[k], R);
  })(0, Array.from(nb, (m) => [1, m]));
  return out;
}

// ── boosting ──
// Trains on the rows in `train`, scores the rows in `test` after every tree, and keeps
// every tree. Runs in slices of a few milliseconds; returns { state, cancel }.
export function boost(ds, y, { objective = "l2", lr = 0.1, leaves = 31, minLeaf = 20, trees = 100, order = "leaf", maxDepth = Infinity,
  train, test = new Int32Array(0), sliceMs = 12 }, { onTree, onProgress, onDone } = {}) {
  const O = OBJECTIVES[objective], n = ds.n, F = ds.F;
  const base = O.init(y, train);
  const raw = new Float64Array(n).fill(base), g = new Float64Array(n), h = new Float64Array(n);
  const state = { t: 0, trees: [], base, raw, objective, done: false, total: trees,
    trainLoss: new Float64Array(trees + 1), testLoss: new Float64Array(trees + 1),
    trainAcc: new Float64Array(trees + 1), testAcc: new Float64Array(trees + 1) };
  const score = (t) => {
    for (const [rows, L, A] of [[train, state.trainLoss, state.trainAcc], [test, state.testLoss, state.testAcc]]) {
      if (!rows.length) continue;
      let s = 0, c = 0;
      for (const i of rows) { s += O.loss(raw[i], y[i]); if (objective === "binary") c += (raw[i] > 0) === (y[i] > 0.5) ? 1 : 0; }
      L[t] = objective === "l2" ? Math.sqrt(s / rows.length) : s / rows.length;
      A[t] = objective === "binary" ? c / rows.length : NaN;
    }
  };
  score(0);
  let t = 0, cancelled = false;
  function slice() {
    if (cancelled) return;
    const t0 = performance.now();
    while (t < trees && performance.now() - t0 < sliceMs) {
      for (const i of train) { g[i] = O.grad(raw[i], y[i]); h[i] = O.hess(raw[i]); }
      const T = growTree(ds, g, h, train, { leaves, minLeaf, order, maxDepth });
      for (let k = 0; k < T.size; k++) if (T.feat[k] < 0) T.value[k] *= lr;
      for (let i = 0; i < n; i++) raw[i] += T.value[leafOf(T, ds.bins, F, i)];
      state.trees.push(T); t++; state.t = t; score(t);
      onTree?.(T, t, state);
    }
    onProgress?.(state);
    if (t < trees) setTimeout(slice, 0);
    else { state.done = true; onDone?.(state); }
  }
  if (sliceMs === Infinity) { sliceMs = 1e12; slice(); } else setTimeout(slice, 0);
  return { state, cancel: () => { cancelled = true; } };
}
