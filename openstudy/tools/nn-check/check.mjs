// Checks the networks lesson's engine (src/scripts/learn/mlp.js) two ways and prints JSON
// for src/data/nn-check.json, which /learn/networks/ quotes:
//   1. every backpropagated gradient against a central finite-difference estimate of the
//      same loss, for each activation, on a small random network and batch;
//   2. that plain mini-batch gradient descent actually learns: the lab's default network
//      on the lesson's circle pattern, scored on points it never saw.
// Tiny; runs anywhere node does:  node openstudy/tools/nn-check/check.mjs
import { makeNet, forward, backward, zeroGrad, step, evaluate, centred } from "../../src/scripts/learn/mlp.js";
import { makePoints } from "../../src/scripts/learn/toydata.js";

const lossOn = (net, X, y, rows) => { let s = 0; for (const i of rows) { const p = forward(net, X[i * 2], X[i * 2 + 1]); s += -(y[i] * Math.log(p) + (1 - y[i]) * Math.log(1 - p)); } return s; };
const grads = {};
for (const act of ["tanh", "relu", "sigmoid"]) {
  const d = makePoints("moons", { n: 40, noise: 0.1, seed: 5 }), X = centred(d.X), rows = d.train;
  const net = makeNet([2, 5, 4, 1], { act, seed: 3 });
  zeroGrad(net); for (const i of rows) { forward(net, X[i * 2], X[i * 2 + 1]); backward(net, d.y[i]); }
  let worst = 0, n = 0; const h = 1e-6;
  for (const [P, G] of [[net.W, net.gW], [net.b, net.gb]]) for (let l = 0; l < P.length; l++) for (let k = 0; k < P[l].length; k++) {
    const keep = P[l][k];
    P[l][k] = keep + h; const up = lossOn(net, X, d.y, rows);
    P[l][k] = keep - h; const dn = lossOn(net, X, d.y, rows);
    P[l][k] = keep;
    const num = (up - dn) / (2 * h), ana = G[l][k];
    const rel = Math.abs(num - ana) / Math.max(1e-8, Math.abs(num) + Math.abs(ana));
    if (Math.abs(num) + Math.abs(ana) > 1e-7) worst = Math.max(worst, rel); n++;
  }
  grads[act] = { parameters: n, worst_relative_error: Number(worst.toExponential(2)) };
}
const d = makePoints("circle", { n: 500, noise: 0.1, seed: 1 }), X = centred(d.X);
const net = makeNet([2, 6, 6, 1], { act: "tanh", seed: 1 });
let s = 1; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
const order = Array.from(d.train);
const EPOCHS = 300;
for (let e = 0; e < EPOCHS; e++) {
  for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; }
  for (let k = 0; k < order.length; k += 10) step(net, X, d.y, order.slice(k, k + 10), 0.03, 0);
}
const te = evaluate(net, X, d.y, d.test), tr = evaluate(net, X, d.y, d.train);
console.log(JSON.stringify({ checked: new Date().toISOString().slice(0, 10), gradients: grads,
  training: { pattern: "circle", points: 500, noise: 0.1, layers: [6, 6], activation: "tanh", lr: 0.03, batch: 10, epochs: EPOCHS,
    train_acc: +tr.acc.toFixed(4), test_acc: +te.acc.toFixed(4), test_loss: +te.loss.toFixed(4) } }));
