// The small network at the top of the lesson on networks (scripts/home/open-net.js, pages/learn/networks.astro), trained when the site
// is built by the lesson's own engine, on the points and with the settings of the lesson's part on more neurons, with four of them.
//   points: [x, y, orange], the points it learns from; middle: neurons in the middle; unseen: the share of points it was not shown that
//   it gets right; nets: the network after so many rounds, one after another: [two weights for each middle neuron ..., their biases
//   ..., the answer's weight for each ..., the answer's bias]
import { adamStep, centred, evaluate, makeAdam, makeNet } from "../scripts/learn/mlp.js";
import { makePoints } from "../scripts/learn/toydata.js";

export const BEND = { shape: "circle", n: 400, noise: 0.04, seed: 2, act: "tanh", start: 11, rounds: 1500, rate: 0.03 };      // as in the lesson
const LOOK = [0, 2, 5, 12, 30, 55, 70, 80, 88, 96, 104, 112, 120, 130, 142, 158, 180, 215, 280, 420, 800, 1500];

export function firstNet({ shape, n, noise, seed, act, start, rounds, rate } = BEND, middle = 4) {
  const D = makePoints(shape, { n, noise, seed }), X = centred(D.X), net = makeNet([2, middle, 1], { act, seed: start + middle }), st = makeAdam(net), nets = [];
  for (let k = 0; k <= rounds; k++) { if (LOOK.includes(k)) nets.push([...net.W[0], ...net.b[0], ...net.W[1], ...net.b[1]].map((v) => +v.toFixed(2))); if (k < rounds) adamStep(net, st, X, D.y, D.train, rate); }
  return { points: Array.from(D.train, (i) => [+D.X[2 * i].toFixed(3), +D.X[2 * i + 1].toFixed(3), D.y[i]]), middle, unseen: evaluate(net, X, D.y, D.test).acc, nets };
}
// what a network of that kind says of a place on the plane (0 blue, 1 orange); mid, if given, takes what its middle neurons say (-1 to 1)
export function answer(w, middle, x, y, mid) {
  const u = 2 * x - 1, v = 2 * y - 1, b = 2 * middle, o = 3 * middle; let s = w[4 * middle];
  for (let j = 0; j < middle; j++) { const a = Math.tanh(w[2 * j] * u + w[2 * j + 1] * v + w[b + j]); if (mid) mid[j] = a; s += w[o + j] * a; }
  return 1 / (1 + Math.exp(-s));
}
