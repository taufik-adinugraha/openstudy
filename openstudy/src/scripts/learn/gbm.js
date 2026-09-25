// Gradient-boosted regression trees, written small enough to read, following LightGBM's
// recipe for the parts that make it LightGBM:
//
//   * values are sorted into a few dozen bins first, and a question can only be asked at
//     a bin edge -- so finding the best question is a sum over bins, not over regencies;
//   * a tree grows LEAF-WISE: the next question is asked in whichever leaf it helps most,
//     so trees come out lopsided, deep where the data is hard;
//   * a missing value is sent down whichever branch makes the question better;
//   * every tree's correction is shrunk by the learning rate before it is added.
//
// Squared error, so a tree is fitted to plain residuals (what the model so far got
// wrong), and a leaf's correction is the mean residual of the regencies in it.
//
// Not included, deliberately: row and feature sampling (the poverty case samples 80% of
// each), L1/L2 penalties (LightGBM's defaults are zero), and its exact bin-finding
// routine. Quantile bins stand in for it. The page says so.
//
// Pure functions and typed arrays; no DOM, so the same file runs in node for checking
// against LightGBM itself.

// ── bins ──
// Bin 0 is "missing". Bins 1..nb[f] hold values; a row is in bin b when its value is at
// most edges[f][b-1] (the last bin is unbounded above).
export function makeBins(X, n, F, maxBin = 63) {
  const bins = new Uint8Array(n * F), nb = new Int32Array(F), edges = [];
  for (let f = 0; f < F; f++) {
    const vals = [];
    for (let i = 0; i < n; i++) { const v = X[i * F + f]; if (Number.isFinite(v)) vals.push(v); }
    vals.sort((a, b) => a - b);
    const uniq = vals.filter((v, k) => k === 0 || v !== vals[k - 1]);
    let e = [];
    if (uniq.length <= maxBin) {
      for (let k = 0; k + 1 < uniq.length; k++) e.push((uniq[k] + uniq[k + 1]) / 2);
    } else {
      for (let q = 1; q < maxBin; q++) {
        const lo = vals[Math.floor((q / maxBin) * vals.length) - 1], hi = vals[Math.floor((q / maxBin) * vals.length)];
        const cut = (lo + hi) / 2;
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

// ── one tree ──
// A tree is flat arrays. Internal node: feat >= 0, thr (bin: <= thr goes left), missLeft.
// Leaf: feat = -1, value. Nodes are numbered in the order they were created.
function newTree(cap) {
  return { feat: new Int16Array(cap).fill(-1), thr: new Uint8Array(cap), missLeft: new Uint8Array(cap),
    left: new Int32Array(cap), right: new Int32Array(cap), value: new Float64Array(cap),
    count: new Int32Array(cap), gain: new Float64Array(cap), depth: new Uint8Array(cap), order: new Int16Array(cap).fill(-1), size: 0 };
}

// Best question for one leaf, from its histogram. Returns null when no question is allowed
// (too few regencies either side) or none reduces the error.
function bestSplit(hG, hN, G, N, nb, off, F, featOn, minLeaf) {
  let best = null;
  const parent = (G * G) / N;
  for (let f = 0; f < F; f++) {
    if (!featOn[f]) continue;
    const o = off[f], m = nb[f];
    const Gm = hG[o], Nm = hN[o];                    // missing
    let GL = 0, NL = 0;
    for (let t = 1; t < m; t++) {                    // left = bins 1..t
      GL += hG[o + t]; NL += hN[o + t];
      for (let ml = 0; ml < 2; ml++) {
        if (ml === 1 && Nm === 0) break;
        const gl = ml ? GL + Gm : GL, nl = ml ? NL + Nm : NL;
        const gr = G - gl, nr = N - nl;
        if (nl < minLeaf || nr < minLeaf) continue;
        const gain = (gl * gl) / nl + (gr * gr) / nr - parent;
        if (gain > 1e-12 && (!best || gain > best.gain)) best = { f, t, missLeft: ml, gain, nl, nr };
      }
    }
  }
  return best;
}

// Grow one tree on residuals r (length n) over the rows listed in `rows`.
// order: "leaf" (LightGBM: the leaf where a question helps most, next) or "level" (every
// leaf at one depth before any deeper). leaves caps it; steps stops early (for showing a
// tree being grown one question at a time).
//
// Speed matters here -- the lab grows some 23,000 of these per setting -- so, as LightGBM
// does: the rows live in one array that is partitioned in place as leaves split, each
// open leaf owns one histogram buffer from a pool, and a split counts only its smaller
// child, taking the larger as the parent minus it, in the parent's own buffer.
const POOL = { HB: 0, G: [], N: [] };
function buffers(HB, k) {
  if (POOL.HB !== HB) { POOL.HB = HB; POOL.G = []; POOL.N = []; }
  while (POOL.G.length < k) { POOL.G.push(new Float64Array(HB)); POOL.N.push(new Int32Array(HB)); }
  return POOL;
}
export function growTree(ds, r, rows, { leaves = 15, minLeaf = 10, featOn, order = "leaf", steps = Infinity }) {
  const { bins, nb, F } = ds;
  const off = new Int32Array(F + 1); for (let f = 0; f < F; f++) off[f + 1] = off[f] + nb[f] + 1;
  const HB = off[F];
  const T = newTree(2 * leaves + 1);
  const pool = buffers(HB, leaves + 2), free = []; for (let k = leaves + 1; k >= 0; k--) free.push(k);
  const idx = Int32Array.from(rows);
  const fill = (b, a, z) => {
    const hG = pool.G[b], hN = pool.N[b]; hG.fill(0); hN.fill(0);
    for (let k = a; k < z; k++) {
      const i = idx[k], g = r[i], o = i * F;
      for (let f = 0; f < F; f++) { const h = off[f] + bins[o + f]; hG[h] += g; hN[h]++; }
    }
  };
  const make = (b, a, z, depth) => {
    const id = T.size++, hG = pool.G[b];
    let G = 0; for (let t = 0; t <= nb[0]; t++) G += hG[t];                 // any one clue's bins sum to the leaf
    const N = z - a;
    T.feat[id] = -1; T.value[id] = G / N; T.count[id] = N; T.depth[id] = depth;
    const s = N >= 2 * minLeaf ? bestSplit(hG, pool.N[b], G, N, nb, off, F, featOn, minLeaf) : null;
    return { id, b, a, z, s, depth, born: id };
  };
  const root = free.pop(); fill(root, 0, idx.length);
  const open = [make(root, 0, idx.length, 0)];
  let nLeaves = 1, step = 0;
  while (nLeaves < leaves && step < steps) {
    let pick = -1;
    for (let k = 0; k < open.length; k++) {
      const L = open[k]; if (!L.s) continue;
      if (pick < 0) { pick = k; continue; }
      const P = open[pick];
      if (order === "leaf" ? L.s.gain > P.s.gain : (L.depth < P.depth || (L.depth === P.depth && L.born < P.born))) pick = k;
    }
    if (pick < 0) break;
    const L = open[pick]; open.splice(pick, 1);
    const { f, t, missLeft, gain } = L.s;
    // partition the leaf's rows in place: left first, then right
    let lo = L.a, hi = L.z - 1;
    const goesLeft = (i) => { const b = bins[i * F + f]; return b === 0 ? missLeft === 1 : b <= t; };
    while (lo <= hi) {
      if (goesLeft(idx[lo])) lo++;
      else { const tmp = idx[lo]; idx[lo] = idx[hi]; idx[hi] = tmp; hi--; }
    }
    const mid = lo, nl = mid - L.a, nr = L.z - mid;
    const small = free.pop();
    const smallLeft = nl <= nr;
    smallLeft ? fill(small, L.a, mid) : fill(small, mid, L.z);
    { const pG = pool.G[L.b], pN = pool.N[L.b], sG = pool.G[small], sN = pool.N[small];
      for (let k = 0; k < HB; k++) { pG[k] -= sG[k]; pN[k] -= sN[k]; } }
    const [bl, br] = smallLeft ? [small, L.b] : [L.b, small];
    T.feat[L.id] = f; T.thr[L.id] = t; T.missLeft[L.id] = missLeft; T.gain[L.id] = gain; T.order[L.id] = step;
    const A = make(bl, L.a, mid, L.depth + 1), B = make(br, mid, L.z, L.depth + 1);
    T.left[L.id] = A.id; T.right[L.id] = B.id;
    // a leaf that can never split gives its buffer back
    for (const C of [A, B]) { if (C.s) open.push(C); else free.push(C.b); }
    nLeaves++; step++;
  }
  return T;
}

export function leafOf(T, bins, F, i) {
  let k = 0;
  while (T.feat[k] >= 0) { const b = bins[i * F + T.feat[k]]; k = (b === 0 ? T.missLeft[k] : b <= T.thr[k]) ? T.left[k] : T.right[k]; }
  return k;
}
export function pathOf(T, bins, F, i) {
  const p = [0]; let k = 0;
  while (T.feat[k] >= 0) { const b = bins[i * F + T.feat[k]]; k = (b === 0 ? T.missLeft[k] : b <= T.thr[k]) ? T.left[k] : T.right[k]; p.push(k); }
  return p;
}

// ── boosting, with cross-validation run in lockstep ──
// folds: Int32Array of fold ids per row (-1 = never tested), or null for no test. Every
// fold's model grows its tree t before any grows tree t+1, so the learning curve fills in
// from left to right while training runs. A "full" model on every row is trained
// alongside, and its trees are kept: that is the model a reader inspects.
//
// Runs in slices of a few milliseconds; returns { state, cancel }. state fills in as it goes.
export function boost(ds, y, { lr = 0.03, leaves = 15, minLeaf = 10, trees = 600, featOn, folds = null, sliceMs = 12 },
                      { onProgress, onDone } = {}) {
  const n = ds.n, F = ds.F;
  const on = featOn || new Uint8Array(F).fill(1);
  const foldIds = folds ? [...new Set(Array.from(folds).filter((v) => v >= 0))].sort((a, b) => a - b) : [];
  const models = [{ fold: null, rows: Int32Array.from({ length: n }, (_, i) => i) }];
  for (const k of foldIds) {
    const tr = []; for (let i = 0; i < n; i++) if (folds[i] !== k) tr.push(i);
    const te = []; for (let i = 0; i < n; i++) if (folds[i] === k) te.push(i);
    models.push({ fold: k, rows: Int32Array.from(tr), test: Int32Array.from(te) });
  }
  let ybar = 0; for (let i = 0; i < n; i++) ybar += y[i]; ybar /= n;
  let sst = 0; for (let i = 0; i < n; i++) sst += (y[i] - ybar) ** 2;
  for (const m of models) {
    let s = 0; for (const i of m.rows) s += y[i]; m.base = s / m.rows.length;   // boost from the average
    m.pred = new Float64Array(n).fill(m.base); m.resid = new Float64Array(n);
  }
  const tested = folds !== null && foldIds.length > 0;
  const state = {
    t: 0, trees, lr, done: false, tested, n,
    base: models[0].base, fullTrees: [], fullPred: models[0].pred,
    // per tree count: typical error (root mean square) on rows trained on and on rows held out
    trainRmse: new Float64Array(trees + 1), testRmse: new Float64Array(trees + 1),
    testR2: new Float64Array(trees + 1), trainR2: new Float64Array(trees + 1),
    // held-out prediction of every row after t trees, t = 0..trees
    oof: tested ? new Float32Array((trees + 1) * n) : null,
    sst, ybar,
  };
  const oofNow = new Float64Array(n);
  function score(t) {
    // train: every fold model on its own training rows, pooled (the full model when untested)
    let se = 0, cnt = 0;
    const src = tested ? models.slice(1) : models.slice(0, 1);
    for (const m of src) for (const i of m.rows) { se += (y[i] - m.pred[i]) ** 2; cnt++; }
    state.trainRmse[t] = Math.sqrt(se / cnt);
    let tr = 0; for (let i = 0; i < n; i++) tr += (y[i] - models[0].pred[i]) ** 2;
    state.trainR2[t] = 1 - tr / sst;
    if (tested) {
      for (const m of models.slice(1)) for (const i of m.test) oofNow[i] = m.pred[i];
      let s2 = 0; for (let i = 0; i < n; i++) { s2 += (y[i] - oofNow[i]) ** 2; state.oof[t * n + i] = oofNow[i]; }
      state.testRmse[t] = Math.sqrt(s2 / n); state.testR2[t] = 1 - s2 / sst;
    }
  }
  score(0);
  let t = 0, mi = 0, cancelled = false;
  function slice() {
    if (cancelled) return;
    const t0 = performance.now();
    while (t < trees && performance.now() - t0 < sliceMs) {
      const m = models[mi];
      for (const i of m.rows) m.resid[i] = y[i] - m.pred[i];
      const T = growTree(ds, m.resid, m.rows, { leaves, minLeaf, featOn: on });
      for (let k = 0; k < T.size; k++) if (T.feat[k] < 0) T.value[k] *= lr;
      for (let i = 0; i < n; i++) m.pred[i] += T.value[leafOf(T, ds.bins, F, i)];
      if (mi === 0) state.fullTrees.push(T);
      if (++mi === models.length) { mi = 0; t++; score(t); state.t = t; }
    }
    onProgress?.(state);
    if (t < trees) setTimeout(slice, 0);
    else { state.done = true; onDone?.(state); }
  }
  setTimeout(slice, 0);
  return { state, cancel: () => { cancelled = true; } };
}

// The full model's prediction for row i after t trees, and each tree's share of it.
export function contributions(state, ds, i, t = state.fullTrees.length) {
  const out = new Float64Array(t);
  for (let k = 0; k < t; k++) { const T = state.fullTrees[k]; out[k] = T.value[leafOf(T, ds.bins, ds.F, i)]; }
  return out;
}
export function predictFull(state, ds, i, t = state.fullTrees.length, binsOverride = null) {
  const bins = binsOverride || ds.bins;
  let p = state.base;
  for (let k = 0; k < t; k++) { const T = state.fullTrees[k]; p += T.value[leafOf(T, bins, ds.F, i)]; }
  return p;
}
