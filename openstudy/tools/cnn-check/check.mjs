// Checks the pictures lesson's engine (src/scripts/learn/cnn.js) and prints JSON for
// src/data/cnn-check.json, which /learn/cnn/ quotes:
//   1. the model's own sample (tools/cnn-check/test-vector.json): our ten scores against the
//      ten its makers published with it;
//   2. the 10,000 MNIST test digits: how many it reads right, and how sure it was when wrong;
//   3. the same digits moved sideways by 2, 4 and 6 pixels: what the centring step is for;
//   4. the ten digits the page draws by itself (digit-strokes.js), through the page's own
//      strokes-to-picture step.
// Needs the two MNIST test files (t10k-images-idx3-ubyte.gz, t10k-labels-idx1-ubyte.gz) in a
// folder; they are checked against their published MD5 sums. About two minutes in node:
//   node openstudy/tools/cnn-check/check.mjs <folder> > openstudy/src/data/cnn-check.json
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import { loadModel, forward, prepare, makeActs } from "../../src/scripts/learn/cnn.js";
import { DIGITS } from "../../src/scripts/learn/digit-strokes.js";

const here = new URL(".", import.meta.url), folder = process.argv[2];
if (!folder) { console.error("usage: check.mjs <folder with the MNIST test files>"); process.exit(2); }
const doc = JSON.parse(readFileSync(new URL("../../src/data/digit-cnn.json", here)));
const M = loadModel(doc), A = makeActs();

const tv = JSON.parse(readFileSync(new URL("test-vector.json", here)));
forward(M, Float32Array.from(tv.input), A);
let worst = 0; for (let k = 0; k < 10; k++) worst = Math.max(worst, Math.abs(A.logit[k] - tv.output[k]));
const sample = { worst_difference: Number(worst.toExponential(1)), largest_score: Number(Math.max(...tv.output.map(Math.abs)).toFixed(1)) };

const MD5 = { "t10k-images-idx3-ubyte.gz": "9fb629c4189551a2d022fa330f9573f3", "t10k-labels-idx1-ubyte.gz": "ec29112dd5afa0611ce80d1b7f02629c" };
const load = (name) => { const b = readFileSync(`${folder}/${name}`); const h = createHash("md5").update(b).digest("hex"); if (h !== MD5[name]) throw new Error(`${name}: md5 ${h}`); return gunzipSync(b); };
const img = load("t10k-images-idx3-ubyte.gz"), lab = load("t10k-labels-idx1-ubyte.gz"), N = 10000;
const x = new Float32Array(784);
function run(shift) {
  let right = 0, sure90 = 0, sureWrong = 0, sureRight = 0;
  for (let n = 0; n < N; n++) {
    x.fill(0);
    for (let j = 0; j < 28; j++) for (let i = 0; i + shift < 28; i++) x[j * 28 + i + shift] = img[16 + n * 784 + j * 28 + i] / 255;
    forward(M, x, A);
    const p = A.prob[A.best];
    if (A.best === lab[8 + n]) { right++; sureRight += p; } else { sureWrong += p; if (p > 0.9) sure90++; }
  }
  return { right, wrong: N - right, wrong_over_90_sure: sure90, mean_sure_when_wrong: Number((sureWrong / Math.max(1, N - right)).toFixed(3)), mean_sure_when_right: Number((sureRight / Math.max(1, right)).toFixed(3)) };
}
const mnist = { images: N, ...run(0) };
const shifted = [2, 4, 6].map((s) => { const r = run(s); return { pixels: s, right: r.right, wrong_over_90_sure: r.wrong_over_90_sure }; });

const drawn = DIGITS.map((strokes, d) => { forward(M, prepare(strokes), A); return { digit: d, read: A.best, sure: Number(A.prob[A.best].toFixed(3)) }; });
forward(M, new Float32Array(784), A);
const blank = { read: A.best, sure: Number(A.prob[A.best].toFixed(3)) };

console.log(JSON.stringify({ checked: new Date().toISOString().slice(0, 10), weights: doc.parameters, sample, mnist, shifted,
  drawn, drawn_right: drawn.filter((e) => e.read === e.digit).length, blank }, null, 1));
