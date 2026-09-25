// The validation lesson's engine (src/scripts/learn/cv.js), written out for
// sk_reference.py to compare with scikit-learn: every fold of every split, and every guess
// of the neighbour model. Also checks, here, what scikit-learn has no equivalent for: that
// shuffled folds still use every row exactly once as a test row, and that the gaps and
// the time order really hold.
import { writeFileSync } from "fs";
import { kFold, blockedKFold, timeSeriesSplit, fitNeighbours } from "./cv.js";
import { makeLine } from "./toydata.js";

const arr = (a) => Array.from(a);
const dump = { kfold: [], tss: [], knn: null };
for (const n of [10, 23, 60, 200, 300]) for (const k of [2, 3, 5, 8, 10]) if (k <= n)
  dump.kfold.push({ n, k, folds: kFold(n, k).map((f) => ({ train: arr(f.train), test: arr(f.test) })) });
for (const n of [50, 200, 300]) for (const k of [3, 5, 8]) for (const gap of [0, 5, 15]) for (const maxTrain of [0, 40, 90]) for (const testSize of [0, 30]) {
  let folds = null;
  try { folds = timeSeriesSplit(n, k, { gap, maxTrain, testSize }).map((f) => ({ train: arr(f.train), test: arr(f.test) })); } catch (e) { folds = "error"; }
  dump.tss.push({ n, k, gap, maxTrain, testSize, folds });
}
{
  const d = makeLine({ n: 200, noise: 0.25, seed: 5 });
  const train = Int32Array.from({ length: 140 }, (_, i) => i), q = [...arr(d.X.slice(140)), ...Array.from({ length: 51 }, (_, i) => i / 50)];
  const preds = {};
  for (const k of [1, 2, 5, 10, 20, 50, 100]) { const p = fitNeighbours(d.X, d.y, train, k); preds[k] = q.map(p); }
  dump.knn = { X: arr(d.X.slice(0, 140)), y: arr(d.y.slice(0, 140)), q, preds };
}
writeFileSync("data.json", JSON.stringify(dump));

// what scikit-learn can't check
let partitions = 0, gaps = 0, order = 0;
for (const n of [37, 200, 300]) for (const k of [3, 5, 8]) for (const seed of [1, 2, 3]) {
  const seen = new Uint8Array(n);
  for (const f of kFold(n, k, { shuffle: true, seed })) {
    for (const i of f.test) seen[i]++;
    if (f.train.length + f.test.length !== n || f.train.some((i) => f.test.includes(i))) throw new Error("shuffled fold overlaps");
  }
  if (seen.some((c) => c !== 1)) throw new Error("a row was tested other than once"); partitions++;
}
for (const n of [100, 300]) for (const k of [3, 5]) for (const gap of [0, 7, 15]) for (const f of blockedKFold(n, k, { gap })) {
  const lo = f.test[0], hi = f.test[f.test.length - 1];
  if (f.train.some((i) => i >= lo - gap && i <= hi + gap)) throw new Error("training row inside the gap");
  if (f.train.length + f.test.length + f.gap.length !== n) throw new Error("rows lost"); gaps++;
}
for (const n of [100, 300]) for (const k of [3, 5]) for (const gap of [0, 7]) for (const f of timeSeriesSplit(n, k, { gap })) {
  if (f.train[f.train.length - 1] >= f.test[0] - gap) throw new Error("trained on the future"); order++;
}
console.log(JSON.stringify({ shuffled_folds_partition: partitions, blocked_gaps_hold: gaps, time_order_holds: order }));
