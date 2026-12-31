// The validation lesson's engine: ways to split rows into training and test, and one
// small model to test with. No DOM, so the same file runs in node, where
// openstudy/tools/cv-check compares every split with scikit-learn's and every prediction
// with its nearest-neighbour model.
//
// A split is an array of folds; each fold is { train, test, gap }, three sorted lists of
// row numbers. `gap` holds rows left out of both because they sit too close to the test.

import { rng } from "./toydata.js";

const range = (a, b) => Int32Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i);
function complement(n, ...drop) {
  const out = new Uint8Array(n); for (const d of drop) for (const i of d) out[i] = 1;
  const keep = []; for (let i = 0; i < n; i++) if (!out[i]) keep.push(i);
  return Int32Array.from(keep);
}

// k folds of (nearly) equal size, as scikit-learn's KFold: the first n % k folds take one
// row more. Without shuffling each fold is one unbroken block of rows; with shuffling the
// rows are dealt out at random first, so a fold is scattered.
export function kFold(n, k, { shuffle = false, seed = 1 } = {}) {
  const idx = range(0, n);
  if (shuffle) { const r = rng(seed * 2246822519 + n * 31 + k); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = idx[i]; idx[i] = idx[j]; idx[j] = t; } }
  const folds = []; let start = 0;
  for (let f = 0; f < k; f++) {
    const size = Math.floor(n / k) + (f < n % k ? 1 : 0);
    const test = idx.slice(start, start + size).sort(); start += size;
    folds.push({ train: complement(n, test), test, gap: new Int32Array(0) });
  }
  return folds;
}

// Unbroken blocks, as kFold without shuffling, but with `gap` rows on each side of the
// test block left out of training too, so no training row sits right next to a test row.
export function blockedKFold(n, k, { gap = 0 } = {}) {
  return kFold(n, k).map(({ test }) => {
    const lo = test[0], hi = test[test.length - 1];
    const g = Int32Array.from([...range(Math.max(0, lo - gap), lo), ...range(hi + 1, Math.min(n, hi + 1 + gap))]);
    return { train: complement(n, test, g), test, gap: g };
  });
}

// Train on the past, test on what comes next, as scikit-learn's TimeSeriesSplit: k test
// blocks of `testSize` rows (n // (k + 1) unless given) at the end of the series, each
// trained on everything before it (`maxTrain` > 0 keeps only that many most recent rows:
// a sliding window), with `gap` rows skipped between the two.
export function timeSeriesSplit(n, k, { gap = 0, maxTrain = 0, testSize = 0 } = {}) {
  const size = testSize || Math.floor(n / (k + 1));
  if (size < 1 || n - gap - size * k <= 0) throw new Error("too few rows for these folds");
  const folds = [];
  for (let start = n - k * size; start < n; start += size) {
    const end = start - gap, from = maxTrain && maxTrain < end ? end - maxTrain : 0;
    folds.push({ train: range(from, end), test: range(start, start + size), gap: range(end, start) });
  }
  return folds;
}

// ── the model: k nearest neighbours along one number ──
// To guess a row, average the answers of the k training rows whose number (a position on
// a line, or a day) is closest to it. Small k follows every wiggle; large k smooths.
// Equal distances go to the smaller number first (the earlier day), so every guess is
// fixed however the rows are ordered.
export function fitNeighbours(x, y, rows, k) {
  const ord = Int32Array.from(rows).sort((a, b) => x[a] - x[b] || a - b);
  const xs = Float64Array.from(ord, (i) => x[i]), ys = Float64Array.from(ord, (i) => y[i]), n = ord.length;
  const kk = Math.min(k, n);
  return function predict(q) {
    let lo = 0, hi = n;                                  // first position with xs >= q
    while (lo < hi) { const m = (lo + hi) >> 1; if (xs[m] < q) lo = m + 1; else hi = m; }
    let l = lo - 1, r = lo, s = 0;
    for (let c = 0; c < kk; c++) {
      if (r >= n || (l >= 0 && q - xs[l] <= xs[r] - q)) s += ys[l--]; else s += ys[r++];
    }
    return s / kk;
  };
}

// The typical size of a miss: the square root of the mean squared error.
export function rmse(pred, x, y, rows) {
  let s = 0; for (const i of rows) { const e = pred(x[i]) - y[i]; s += e * e; }
  return Math.sqrt(s / rows.length);
}

// Score a model on every fold: its error on the fold's test rows, having learned only from
// the fold's training rows. The estimate pools every test row's squared miss and takes the
// root, so it measures the same thing as the error on genuinely new rows. (Averaging the
// folds' own root errors instead, as cross_val_score does with an RMSE scorer, reads a
// little low when the folds differ a lot, as they do on a series.)
export function crossValidate(folds, x, y, k) {
  const per = folds.map((f) => rmse(fitNeighbours(x, y, f.train, k), x, y, f.test));
  let s = 0, n = 0; folds.forEach((f, i) => { s += per[i] * per[i] * f.test.length; n += f.test.length; });
  return { per, mean: Math.sqrt(s / n) };
}

// The truth for a series, which made-up data lets us work out exactly: the model's typical miss over every way the next `ahead` days
// could go (day h ahead has mean memory^h times the last day, and spread sqrt(1 - memory^2h)), having learned from every day so far.
export function seriesTruth(S, k, ahead) {
  const p = fitNeighbours(S.t, S.y, range(0, S.n), k), last = S.y[S.n - 1], m = S.memory; let s = 0;
  for (let h = 1; h <= ahead; h++) { const mu = m ** h * last; s += (mu - p(S.n - 1 + h)) ** 2 + (1 - m ** (2 * h)); }
  return Math.sqrt(s / ahead);
}
