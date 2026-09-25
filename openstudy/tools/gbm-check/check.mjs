// The browser engine (src/scripts/learn/gbm.js) on the lesson's data, scored three ways.
// Prints JSON. Writes folds.json so lgb_reference.py scores on exactly the same folds.
import { readFileSync, writeFileSync } from "fs";
import { makeBins, boost } from "./gbm.js";
const D = JSON.parse(readFileSync("regencies.json", "utf8"));
const n = D.rows.length, F = D.features.length;
const X = new Float64Array(n * F), y = new Float64Array(n);
D.rows.forEach((r, i) => { y[i] = r[5]; r[6].forEach((v, f) => (X[i * F + f] = v === null ? NaN : v)); });
const ds = makeBins(X, n, F, 63);
// Folds exactly as the page makes them (trees.astro): provinces by sorted code, and a
// seeded shuffle dealt into ten for random.
const provs = [...new Set(D.rows.map((r) => r[2]))].sort();
const lopo = Int32Array.from(D.rows.map((r) => provs.indexOf(r[2])));
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const idx = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
const rand = new Int32Array(n); idx.forEach((row, k) => (rand[row] = k % 10));
writeFileSync("folds.json", JSON.stringify({ lopo: Array.from(lopo), rand: Array.from(rand) }));
const P = { lr: 0.03, leaves: 15, minLeaf: 10, trees: 600, maxBin: 63 };
const run = (folds) => new Promise((ok) => boost(ds, y, { ...P, folds, sliceMs: 1e9 }, { onDone: ok }));
const fit = await run(null), lo = await run(lopo), ra = await run(rand);
console.log(JSON.stringify({ params: P, fit_r2: +fit.trainR2[600].toFixed(4), lopo_r2: +lo.testR2[600].toFixed(4), random_r2: +ra.testR2[600].toFixed(4),
  lopo_best_trees: lo.testRmse.reduce((b, v, k) => (v < lo.testRmse[b] ? k : b), 0), provinces: provs.length }));
