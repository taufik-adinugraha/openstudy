// Runs the lab's training: the model on every regency (whose trees a reader inspects) on
// the page's own thread, and the cross-validation models -- one per held-out province, or
// per random tenth -- on helper threads. Progress comes back tree by tree, so the
// learning curve draws itself while training runs, and a new setting cancels the old run.
//
// Without Worker support everything runs on the page's thread, slower but the same.

import { boost } from "./gbm.js";

export function createTrainer(ds, y) {
  const n = ds.n;
  let ybar = 0; for (let i = 0; i < n; i++) ybar += y[i]; ybar /= n;
  let sst = 0; for (let i = 0; i < n; i++) sst += (y[i] - ybar) ** 2;

  let pool = [];
  try {
    const k = Math.max(1, Math.min(6, (navigator.hardwareConcurrency || 2) - 1));
    for (let i = 0; i < k; i++) pool.push(new Worker(new URL("./gbm-worker.js", import.meta.url), { type: "module" }));
  } catch (e) { pool = []; }

  let jobId = 0, fullRun = null, mainCv = null;

  function train({ lr, leaves, minLeaf, trees, featOn, folds }, { onProgress, onDone } = {}) {
    const job = ++jobId;
    fullRun?.cancel(); mainCv?.cancel(); mainCv = null;
    for (const w of pool) { w.onmessage = null; w.postMessage({ type: "cancel", job }); }
    const tested = !!folds;
    const S = {
      job, trees, tested, n, sst, ybar, t: 0, fullT: 0, full: null, done: false,
      testRmse: new Float64Array(trees + 1).fill(NaN), testR2: new Float64Array(trees + 1).fill(NaN),
      trainRmse: new Float64Array(trees + 1).fill(NaN),
      oof: tested ? new Float32Array((trees + 1) * n) : null,
      started: performance.now(), threads: tested ? Math.max(1, pool.length) : 1,
    };
    let cvDone = !tested, fullDone = false;
    const emit = () => {
      if (job !== jobId) return;
      S.done = cvDone && fullDone;
      onProgress?.(S);
      if (S.done) { S.ms = performance.now() - S.started; onDone?.(S); }
    };

    fullRun = boost(ds, y, { lr, leaves, minLeaf, trees, featOn, folds: null }, {
      onProgress: (s) => {
        S.full = s; S.fullT = s.t;
        if (!tested) { for (let t = S.t; t <= s.t; t++) S.trainRmse[t] = s.trainRmse[t]; S.t = s.t; }
        emit();
      },
      onDone: (s) => { S.full = s; S.fullT = s.t; fullDone = true; emit(); },
    });
    if (!tested) return S;

    // the cross-validation models
    const ids = [...new Set(Array.from(folds))].filter((v) => v >= 0).sort((a, b) => a - b);
    const specs = ids.map((k) => {
      const rows = [], test = [];
      for (let i = 0; i < n; i++) (folds[i] === k ? test : rows).push(i);
      let s = 0; for (const i of rows) s += y[i];
      for (const i of test) S.oof[i] = s / rows.length;                  // t = 0: the average
      return { fold: k, rows: Int32Array.from(rows), test: Int32Array.from(test) };
    });
    const score = (t) => {
      let s2 = 0; const o = t * n;
      for (let i = 0; i < n; i++) s2 += (y[i] - S.oof[o + i]) ** 2;
      S.testRmse[t] = Math.sqrt(s2 / n); S.testR2[t] = 1 - s2 / sst;
    };
    score(0);
    { // t = 0 on the training side: each fold's rows against their fold's average
      let s2 = 0, c = 0;
      for (const sp of specs) { let m = 0; for (const i of sp.rows) m += y[i]; m /= sp.rows.length; for (const i of sp.rows) { s2 += (y[i] - m) ** 2; c++; } }
      S.trainRmse[0] = Math.sqrt(s2 / c);
    }

    if (!pool.length) {
      mainCv = boost(ds, y, { lr, leaves, minLeaf, trees, featOn, folds }, {
        onProgress: (s) => {
          for (let t = S.t + 1; t <= s.t; t++) { S.oof.set(s.oof.subarray(t * n, (t + 1) * n), t * n); S.testRmse[t] = s.testRmse[t]; S.testR2[t] = s.testR2[t]; S.trainRmse[t] = s.trainRmse[t]; }
          S.t = s.t; emit();
        },
        onDone: () => { cvDone = true; emit(); },
      });
      return S;
    }

    // deal the folds out to the helpers, one at a time in turn
    const parts = pool.map(() => ({ specs: [], done: 0, se: new Float64Array(trees + 1), rowsN: 0 }));
    specs.forEach((sp, k) => { const p = parts[k % pool.length]; p.specs.push(sp); p.rowsN += sp.rows.length; });
    const totalRows = parts.reduce((a, p) => a + p.rowsN, 0);
    const advance = () => {
      let minT = trees;
      for (const p of parts) if (p.specs.length) minT = Math.min(minT, p.done);
      for (let t = S.t + 1; t <= minT; t++) {
        score(t);
        let se = 0; for (const p of parts) se += p.se[t];
        S.trainRmse[t] = Math.sqrt(se / totalRows);
      }
      if (minT > S.t) S.t = minT;
      if (S.t >= trees) cvDone = true;
      emit();
    };
    parts.forEach((p, w) => {
      if (!p.specs.length) return;
      const testIdx = Int32Array.from(p.specs.flatMap((sp) => Array.from(sp.test)));
      pool[w].onmessage = (e) => {
        const m = e.data; if (m.job !== job || m.type !== "prog") return;
        const m0 = testIdx.length;
        for (let t = m.from; t <= m.to; t++) {
          const src = (t - m.from) * m0, o = t * n;
          for (let k = 0; k < m0; k++) S.oof[o + testIdx[k]] = m.preds[src + k];
          p.se[t] = m.trainSE[t - m.from];
        }
        p.done = m.to; advance();
      };
      pool[w].postMessage({ type: "job", job, bins: ds.bins, nb: ds.nb, F: ds.F, n, y,
        models: p.specs, lr, leaves, minLeaf, trees, featOn });
    });
    return S;
  }
  return { train, threads: pool.length };
}
