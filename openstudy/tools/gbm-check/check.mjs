// The lesson's engine (src/scripts/learn/gbm.js) on the lesson's own made-up data
// (src/scripts/learn/toydata.js), at LightGBM's default settings. Prints JSON and writes
// data.json so lgb_reference.py trains LightGBM on exactly the same points.
import { writeFileSync } from "fs";
import { makeBins, boost } from "./gbm.js";
import { makePoints, makeLine } from "./toydata.js";
const P = { lr: 0.1, leaves: 31, minLeaf: 20, trees: 100, maxBin: 255 };      // LightGBM's defaults
const out = { params: P, shapes: {}, line: null };
const dump = { shapes: {}, line: null };
for (const shape of ["moons", "circle", "diagonal", "checker", "spiral"]) {
  const d = makePoints(shape, { n: 500, noise: 0.1, seed: 1 });
  const ds = makeBins(d.X, d.n, 2, P.maxBin, d.train);
  const s = await new Promise((ok) => boost(ds, d.y, { objective: "binary", ...P, train: d.train, test: d.test, sliceMs: Infinity }, { onDone: ok }));
  out.shapes[shape] = { test_acc: +s.testAcc[P.trees].toFixed(4), test_logloss: +s.testLoss[P.trees].toFixed(4), train_acc: +s.trainAcc[P.trees].toFixed(4) };
  dump.shapes[shape] = { X: Array.from(d.X), y: Array.from(d.y), train: Array.from(d.train), test: Array.from(d.test) };
}
{
  const tr = makeLine({ n: 300, seed: 3 }), te = makeLine({ n: 300, seed: 4 });
  const n = 600, X = new Float64Array(n), y = new Float64Array(n);
  X.set(tr.X); X.set(te.X, 300); y.set(tr.y); y.set(te.y, 300);
  const train = Int32Array.from({ length: 300 }, (_, i) => i), test = Int32Array.from({ length: 300 }, (_, i) => i + 300);
  const ds = makeBins(X, n, 1, P.maxBin, train);
  const s = await new Promise((ok) => boost(ds, y, { objective: "l2", ...P, train, test, sliceMs: Infinity }, { onDone: ok }));
  out.line = { test_rmse: +s.testLoss[P.trees].toFixed(4) };
  dump.line = { X: Array.from(X), y: Array.from(y), train: Array.from(train), test: Array.from(test) };
}
writeFileSync("data.json", JSON.stringify(dump));
console.log(JSON.stringify(out));
