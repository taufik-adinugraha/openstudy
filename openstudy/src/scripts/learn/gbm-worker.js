// One of the lab's helpers: trains some of the cross-validation models and reports, tree by
// tree, what each predicts for the regencies it was not shown. The folds are independent,
// so splitting them over the machine's cores is what makes leave-one-province-out (38
// models of 600 trees) quick enough to rerun every time a slider moves.

import { growTree, leafOf } from "./gbm.js";

let job = 0;
self.onmessage = (e) => {
  const m = e.data;
  if (m.type === "cancel") { job = m.job; return; }
  if (m.type !== "job") return;
  job = m.job;
  run(m);
};

function run({ job: me, bins, nb, F, n, y, models, lr, leaves, minLeaf, trees, featOn }) {
  const ds = { bins, nb, F, n };
  const ms = models.map((md) => {
    let s = 0; for (const i of md.rows) s += y[i];
    return { ...md, pred: new Float64Array(n).fill(s / md.rows.length), resid: new Float64Array(n) };
  });
  const nTest = ms.reduce((a, md) => a + md.test.length, 0);
  let t = 0, from = 1;
  let preds = [], se = [];
  const flush = () => {
    if (!preds.length) return;
    const P = new Float32Array(preds.length * nTest); preds.forEach((p, k) => P.set(p, k * nTest));
    const S = Float64Array.from(se);
    self.postMessage({ type: "prog", job: me, from, to: t, preds: P, trainSE: S }, [P.buffer, S.buffer]);
    from = t + 1; preds = []; se = [];
  };
  let last = performance.now();
  function slice() {
    if (job !== me) return;
    const t0 = performance.now();
    while (t < trees && performance.now() - t0 < 30) {
      let s2 = 0;
      const row = new Float32Array(nTest); let o = 0;
      for (const md of ms) {
        for (const i of md.rows) md.resid[i] = y[i] - md.pred[i];
        const T = growTree(ds, md.resid, md.rows, { leaves, minLeaf, featOn });
        for (let k = 0; k < T.size; k++) if (T.feat[k] < 0) T.value[k] *= lr;
        for (const i of md.rows) { md.pred[i] += T.value[leafOf(T, bins, F, i)]; s2 += (y[i] - md.pred[i]) ** 2; }
        for (const i of md.test) { md.pred[i] += T.value[leafOf(T, bins, F, i)]; row[o++] = md.pred[i]; }
      }
      t++; preds.push(row); se.push(s2);
    }
    if (performance.now() - last > 60 || t >= trees) { flush(); last = performance.now(); }
    if (t < trees) setTimeout(slice, 0);
  }
  slice();
}
