// A small neural network, written to be read: fully connected layers, a choice of
// activation, a sigmoid output for yes/no answers, log loss, and plain mini-batch
// gradient descent with optional weight shrinkage (L2). Backpropagation is written out
// by hand. No DOM, so the same file runs in node, where openstudy/tools/nn-check
// compares every gradient it computes against a finite-difference estimate.

import { rng } from "./toydata.js";

export const ACTS = {
  relu: { f: (z) => (z > 0 ? z : 0), d: (z, a) => (z > 0 ? 1 : 0) },
  tanh: { f: Math.tanh, d: (z, a) => 1 - a * a },
  sigmoid: { f: (z) => 1 / (1 + Math.exp(-z)), d: (z, a) => a * (1 - a) },
  linear: { f: (z) => z, d: () => 1 },
};
const sig = (z) => 1 / (1 + Math.exp(-z));

// sizes: [inputs, hidden..., 1]. Weights start small and random: Glorot for tanh and
// sigmoid, He for ReLU, so signals neither vanish nor blow up on the way through.
// out: "sigmoid" (a yes/no answer, log loss) or "linear" (a number, squared error).
export function makeNet(sizes, { act = "tanh", seed = 1, out = "sigmoid" } = {}) {
  const r = rng(seed * 2654435761);
  const gauss = () => { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); };
  const L = sizes.length - 1, W = [], b = [];
  for (let l = 1; l <= L; l++) {
    const nIn = sizes[l - 1], nOut = sizes[l], w = new Float64Array(nOut * nIn);
    const s = act === "relu" && l < L ? Math.sqrt(2 / nIn) : Math.sqrt(2 / (nIn + nOut));
    for (let k = 0; k < w.length; k++) w[k] = gauss() * s;
    W.push(w); b.push(new Float64Array(nOut).fill(act === "relu" && l < L ? 0.01 : 0));
  }
  const net = { sizes, act, out, L, W, b };
  // working buffers, reused by every pass
  net.z = sizes.map((n) => new Float64Array(n)); net.a = sizes.map((n) => new Float64Array(n));
  net.d = sizes.map((n) => new Float64Array(n));
  net.gW = W.map((w) => new Float64Array(w.length)); net.gb = b.map((v) => new Float64Array(v.length));
  return net;
}
export function cloneNet(net) {
  const c = makeNet(net.sizes, { act: net.act, out: net.out });
  net.W.forEach((w, l) => c.W[l].set(w)); net.b.forEach((v, l) => c.b[l].set(v));
  return c;
}

// Forward pass for one point; leaves every layer's values in net.a and returns the
// probability of "orange".
export function forward(net, x0, x1) {
  const { sizes, L, W, b, z, a } = net, A = ACTS[net.act].f;
  a[0][0] = x0; a[0][1] = x1;
  for (let l = 1; l <= L; l++) {
    const nIn = sizes[l - 1], nOut = sizes[l], w = W[l - 1], bb = b[l - 1], prev = a[l - 1], zl = z[l], al = a[l];
    for (let j = 0; j < nOut; j++) {
      let s = bb[j]; const o = j * nIn;
      for (let i = 0; i < nIn; i++) s += w[o + i] * prev[i];
      zl[j] = s; al[j] = l === L ? (net.out === "linear" ? s : sig(s)) : A(s);
    }
  }
  return a[L][0];
}

// Add one point's gradient of the loss to net.gW / net.gb. The output error is simply
// (guess - answer), both for a sigmoid with log loss and for a straight output with
// squared error (halved); each layer back hands every weight its share of the blame, in
// proportion to what flowed through it.
export function backward(net, y) {
  const { sizes, L, W, z, a, d, gW, gb } = net, D = ACTS[net.act].d;
  d[L][0] = a[L][0] - y;
  for (let l = L; l >= 1; l--) {
    const nIn = sizes[l - 1], nOut = sizes[l], w = W[l - 1], g = gW[l - 1], gbl = gb[l - 1], prev = a[l - 1], dl = d[l];
    for (let j = 0; j < nOut; j++) { const o = j * nIn, dj = dl[j]; gbl[j] += dj; for (let i = 0; i < nIn; i++) g[o + i] += dj * prev[i]; }
    if (l > 1) {
      const dp = d[l - 1], zp = z[l - 1], ap = a[l - 1];
      for (let i = 0; i < nIn; i++) { let s = 0; for (let j = 0; j < nOut; j++) s += w[j * nIn + i] * dl[j]; dp[i] = s * D(zp[i], ap[i]); }
    }
  }
}
export function zeroGrad(net) { net.gW.forEach((g) => g.fill(0)); net.gb.forEach((g) => g.fill(0)); }

// One step downhill on a batch: average the gradients, shrink the weights a little if
// asked (L2), and move every weight and bias against its gradient by the learning rate.
export function step(net, X, y, batch, lr, l2 = 0) {
  zeroGrad(net);
  for (const i of batch) { forward(net, X[i * 2], X[i * 2 + 1]); backward(net, y[i]); }
  const m = batch.length;
  for (let l = 0; l < net.L; l++) {
    const w = net.W[l], g = net.gW[l], bb = net.b[l], gb = net.gb[l];
    for (let k = 0; k < w.length; k++) w[k] -= lr * (g[k] / m + l2 * w[k]);
    for (let k = 0; k < bb.length; k++) bb[k] -= lr * (gb[k] / m);
  }
}

// Mean log loss and share right over some rows.
export function evaluate(net, X, y, rows) {
  let s = 0, ok = 0;
  for (const i of rows) {
    const p = Math.min(1 - 1e-12, Math.max(1e-12, forward(net, X[i * 2], X[i * 2 + 1])));
    s += -(y[i] * Math.log(p) + (1 - y[i]) * Math.log(1 - p)); ok += (p > 0.5) === (y[i] > 0.5) ? 1 : 0;
  }
  return { loss: s / rows.length, acc: ok / rows.length };
}

// The points' coordinates run 0..1 on the page; the network sees them centred, -1..1.
export const centre = (v) => (v - 0.5) * 2;
export function centred(X) { const out = new Float64Array(X.length); for (let k = 0; k < X.length; k++) out[k] = centre(X[k]); return out; }

// Adam: gradient descent that keeps a running average of each weight's recent gradients
// and of their size, and steps by the one scaled by the other. Used where the page trains
// a network for you, so the demo converges in a moment; the lab itself uses plain steps.
export const ADAM = { b1: 0.9, b2: 0.999, eps: 1e-8, lr: 0.02 };
export function makeAdam(net) {
  return { t: 0, mW: net.W.map((w) => new Float64Array(w.length)), vW: net.W.map((w) => new Float64Array(w.length)),
    mb: net.b.map((v) => new Float64Array(v.length)), vb: net.b.map((v) => new Float64Array(v.length)) };
}
export function adamStep(net, st, X, y, rows, lr = ADAM.lr, dim = 2) {
  zeroGrad(net);
  for (const i of rows) { dim === 2 ? forward(net, X[i * 2], X[i * 2 + 1]) : forward1(net, X[i]); backward(net, y[i]); }
  st.t++;
  const { b1, b2 } = ADAM, c1 = 1 - b1 ** st.t, c2 = 1 - b2 ** st.t, m = rows.length;
  for (const [P, G, M, V] of [[net.W, net.gW, st.mW, st.vW], [net.b, net.gb, st.mb, st.vb]]) {
    for (let l = 0; l < P.length; l++) for (let k = 0; k < P[l].length; k++) {
      const g = G[l][k] / m;
      M[l][k] = b1 * M[l][k] + (1 - b1) * g; V[l][k] = b2 * V[l][k] + (1 - b2) * g * g;
      P[l][k] -= (lr * (M[l][k] / c1)) / (Math.sqrt(V[l][k] / c2) + ADAM.eps);
    }
  }
}
// one-input networks, for curves: the first layer reads a single number
export function forward1(net, x) {
  const { sizes, L, W, b, z, a } = net, A = ACTS[net.act].f;
  a[0][0] = x;
  for (let l = 1; l <= L; l++) {
    const nIn = sizes[l - 1], nOut = sizes[l], w = W[l - 1], bb = b[l - 1], prev = a[l - 1], zl = z[l], al = a[l];
    for (let j = 0; j < nOut; j++) { let s = bb[j]; const o = j * nIn; for (let i = 0; i < nIn; i++) s += w[o + i] * prev[i]; zl[j] = s; al[j] = l === L ? (net.out === "linear" ? s : sig(s)) : A(s); }
  }
  return a[L][0];
}
