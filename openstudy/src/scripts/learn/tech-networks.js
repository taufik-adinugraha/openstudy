// The small network's technical page: one training step, a neuron at a time.
//
// Four stages make one step: the forward pass (each neuron in turn adds up its inputs and
// squashes the total), the loss, the backward pass (each neuron in turn gets its share of
// the blame), and the update (every weight moves). Then the next batch. A fifth stage runs
// the same steps without stopping, so the loss can be seen to fall.
//
// The network, its data and its settings are the lab's (passed in by the page); every number
// drawn is read from the lesson's engine (mlp.js) after it has done the work.
import { makeNet, forward, backward, zeroGrad, step, evaluate, centred, centre, ACTS } from "./mlp.js";
import { makePoints, rng } from "./toydata.js";
import { walk, COL, divColor, text } from "./tech-anim.js";

export function mountStepWalk(fig) {
  const cfg = JSON.parse(fig.dataset.lab), sizes = cfg.sizes, L = sizes.length - 1;
  const D = makePoints(cfg.shape, { n: cfg.n, noise: cfg.noise, seed: 1 }), X = centred(D.X);
  const fwd = [], bwd = [];                              // the order neurons are visited in
  for (let l = 1; l <= L; l++) for (let j = 0; j < sizes[l]; j++) fwd.push([l, j]);
  for (let l = L; l >= 1; l--) for (let j = 0; j < sizes[l]; j++) bwd.push([l, j]);
  const G = 26;
  let net, order, shuf, at, snap, steps, hist, plane, maxW;

  const copy = (arrs) => arrs.map((a) => Float64Array.from(a));
  function refreshPlane() {
    plane = new Float32Array(G * G);
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) plane[j * G + i] = forward(net, centre((i + 0.5) / G), centre(1 - (j + 0.5) / G));
    maxW = 1e-9; for (const w of net.W) for (const v of w) maxW = Math.max(maxW, Math.abs(v));
  }
  function init() {
    net = makeNet(sizes, { act: cfg.act, seed: 1 });
    order = Array.from(D.train); shuf = rng(38); at = order.length; steps = 0; snap = null;
    hist = [evaluate(net, X, D.y, D.test).loss]; refreshPlane();
  }
  function nextBatch() {
    if (at + cfg.batch > order.length) { for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(shuf() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; } at = 0; }
    const batch = order.slice(at, at + cfg.batch); at += cfg.batch; return batch;
  }
  // a new batch, with the forward and backward pass of its first point kept for drawing
  function prepare() {
    const batch = nextBatch(), i0 = batch[0];
    const loss0 = evaluate(net, X, D.y, batch).loss;
    zeroGrad(net); const p = forward(net, X[i0 * 2], X[i0 * 2 + 1]); backward(net, D.y[i0]);
    snap = { batch, i0, y: D.y[i0], p, a: copy(net.a), z: copy(net.z), d: copy(net.d), W: copy(net.W), b: copy(net.b), loss0, applied: false, dW: null, maxD: 0, loss1: 0 };
    refreshPlane();
  }
  function apply() {
    if (snap.applied) return;
    step(net, X, D.y, snap.batch, cfg.lr, 0); steps++;
    snap.dW = net.W.map((w, l) => Float64Array.from(w, (v, k) => v - snap.W[l][k]));
    snap.maxD = 1e-12; for (const d of snap.dW) for (const v of d) snap.maxD = Math.max(snap.maxD, Math.abs(v));
    snap.loss1 = evaluate(net, X, D.y, snap.batch).loss; snap.applied = true;
    hist.push(evaluate(net, X, D.y, D.test).loss); refreshPlane();
  }
  const fresh = () => { if (!snap || snap.applied) prepare(); };

  // ── drawing ──
  const f2 = (v) => (Math.abs(v) < 0.005 ? "0.00" : v.toFixed(2));
  function lay(W, H) {
    const small = W < 560, nw = small ? W : W * 0.6, top = 26, bottom = H - 12;
    const r = Math.max(9, Math.min(20, (bottom - top) / (Math.max(...sizes) * 2.7), nw / (sizes.length * 4.4)));
    const pos = sizes.map((n, l) => Array.from({ length: n }, (_, j) => [24 + r + (l / L) * (nw - 2 * r - 48), (top + bottom) / 2 + (j - (n - 1) / 2) * Math.min(r * 2.9, (bottom - top) / n)]));
    const ps = small ? 0 : Math.min(W - nw - 24, H - 96);
    return { small, nw, r, pos, ps, px: W - ps - 14, py: 30 };
  }
  // mode: which numbers the neurons show. seenF / seenB: how many neurons the pass has reached. cur: the one in hand.
  function drawNet(ctx, W, H, { mode, seenF = fwd.length, seenB = 0, cur = null, flash = false }) {
    const Lz = lay(W, H), { pos, r } = Lz, Wts = snap && !flash ? snap.W : net.W;
    const names = ["inputs", ...Array.from({ length: L - 1 }, (_, k) => `hidden ${k + 1}`), "output"];
    names.forEach((s, l) => text(ctx, s, pos[l][0][0], 14, { align: "center", size: 10, color: COL.faint }));
    for (let l = 1; l <= L; l++) for (let j = 0; j < sizes[l]; j++) for (let i = 0; i < sizes[l - 1]; i++) {
      const w = Wts[l - 1][j * sizes[l - 1] + i], a = pos[l - 1][i], b = pos[l][j];
      const lit = cur && ((mode === "forward" && cur[0] === l && cur[1] === j) || (mode === "backward" && cur[0] === l - 1 && cur[1] === i));
      ctx.strokeStyle = w >= 0 ? COL.orange : COL.blue; ctx.globalAlpha = lit ? 1 : cur ? 0.16 : 0.2 + 0.6 * Math.abs(w) / maxW;
      ctx.lineWidth = 0.6 + 3.2 * Math.abs(w) / maxW; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      if (flash && snap.dW) { const d = Math.abs(snap.dW[l - 1][j * sizes[l - 1] + i]) / snap.maxD; ctx.strokeStyle = COL.amber; ctx.globalAlpha = 0.15 + 0.85 * d; ctx.lineWidth = 0.6 + 2.6 * d; ctx.stroke(); }
    }
    ctx.globalAlpha = 1;
    const reachedF = new Set(fwd.slice(0, seenF).map(([l, j]) => `${l}.${j}`)), reachedB = new Set(bwd.slice(0, seenB).map(([l, j]) => `${l}.${j}`));
    for (let l = 0; l <= L; l++) for (let j = 0; j < sizes[l]; j++) {
      const [x, y] = pos[l][j], key = `${l}.${j}`, isCur = cur && cur[0] === l && cur[1] === j;
      const back = mode === "backward" && reachedB.has(key), has = l === 0 || reachedF.has(key);
      ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fillStyle = "#0c1416"; ctx.fill();
      ctx.lineWidth = isCur ? 2.2 : 1.2; ctx.strokeStyle = isCur ? COL.amber : back ? COL.amber : has ? COL.muted : COL.grid; ctx.stroke();
      if (snap && (has || back)) text(ctx, f2(back ? snap.d[l][j] : snap.a[l][j]), x, y, { align: "center", base: "middle", size: r > 13 ? 10 : 8.5, color: back ? COL.amber : COL.ink });
    }
    return Lz;
  }
  function drawSide(ctx, W, H, Lz) {
    if (!Lz.ps) return;
    const { px, py, ps } = Lz, c = ps / G;
    for (let k = 0; k < G * G; k++) { ctx.fillStyle = divColor((plane[k] - 0.5) * 2); ctx.fillRect(px + (k % G) * c, py + Math.floor(k / G) * c, c + 0.5, c + 0.5); }
    text(ctx, "the network's guess for every spot", px, py - 8, { size: 10, color: COL.faint });
    if (snap) for (const i of snap.batch) {
      const x = px + D.X[i * 2] * ps, y = py + (1 - D.X[i * 2 + 1]) * ps;
      ctx.beginPath(); ctx.arc(x, y, i === snap.i0 ? 4.5 : 2.6, 0, 2 * Math.PI); ctx.fillStyle = D.y[i] > 0.5 ? COL.orange : COL.blue; ctx.fill();
      if (i === snap.i0) { ctx.lineWidth = 1.8; ctx.strokeStyle = COL.amber; ctx.stroke(); }
    }
    // loss on the unseen points after each step
    const gy = py + ps + 14, gh = H - gy - 16, top = Math.max(...hist, 0.7);
    if (gh > 18) {
      ctx.strokeStyle = COL.rule; ctx.lineWidth = 1; ctx.strokeRect(px, gy, ps, gh);
      ctx.strokeStyle = COL.acc; ctx.lineWidth = 1.6; ctx.beginPath();
      const n = Math.max(40, hist.length); hist.forEach((v, k) => { const x = px + (k / (n - 1)) * ps, y = gy + gh - (v / top) * gh; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.stroke();
      text(ctx, `loss on unseen points: ${hist[hist.length - 1].toFixed(3)}`, px, H - 3, { size: 10, color: COL.faint });
    }
  }
  const act = cfg.act, where = (l, j) => (l === L ? "the output neuron" : `hidden layer ${l}, neuron ${j + 1}`);
  const colour = (y) => (y > 0.5 ? "orange" : "blue");

  const stages = [
    { key: "forward", name: "1. Forward", frames: fwd.length, fps: 1.15, hold: 900, onRestart: fresh,
      draw(ctx, W, H, pos) { const k = Math.min(fwd.length - 1, Math.floor(pos)); drawSide(ctx, W, H, drawNet(ctx, W, H, { mode: "forward", seenF: pos >= fwd.length ? fwd.length : k + 1, cur: pos >= fwd.length ? null : fwd[k] })); },
      read(pos) {
        if (pos >= fwd.length) return `<b>Forward, done.</b> For this ${colour(snap.y)} point the network says the chance of orange is <b>${f2(snap.p)}</b>.`;
        const [l, j] = fwd[Math.min(fwd.length - 1, Math.floor(pos))], nIn = sizes[l - 1];
        const terms = Array.from({ length: nIn }, (_, i) => `${f2(snap.W[l - 1][j * nIn + i])} × ${f2(snap.a[l - 1][i])}`).join(" + ");
        return `<b>Forward, ${where(l, j)}.</b> Each input times its weight, plus the bias: ${terms} + ${f2(snap.b[l - 1][j])} = <b>${f2(snap.z[l][j])}</b>. ` +
          (l === L ? `The sigmoid turns it into a chance: <b>${f2(snap.a[l][j])}</b>.` : `Then ${act}: <b>${f2(snap.a[l][j])}</b>.`);
      } },
    { key: "loss", name: "2. Loss", frames: 1, fps: 0.4, hold: 1200, onRestart: fresh,
      draw(ctx, W, H) { drawSide(ctx, W, H, drawNet(ctx, W, H, { mode: "forward", cur: [L, 0] })); },
      read: () => `<b>Loss.</b> The point is ${colour(snap.y)}, so the right answer is ${snap.y}. The network said ${f2(snap.p)}. ` +
        `Its loss is −log ${f2(snap.y > 0.5 ? snap.p : 1 - snap.p)} = <b>${(-Math.log(Math.max(1e-12, snap.y > 0.5 ? snap.p : 1 - snap.p))).toFixed(3)}</b>. Over the batch of ${cfg.batch} points, the mean loss is ${snap.loss0.toFixed(3)}.` },
    { key: "backward", name: "3. Backward", frames: bwd.length, fps: 1.15, hold: 900, onRestart: fresh,
      draw(ctx, W, H, pos) { const k = Math.min(bwd.length - 1, Math.floor(pos)); drawSide(ctx, W, H, drawNet(ctx, W, H, { mode: "backward", seenB: pos >= bwd.length ? bwd.length : k + 1, cur: pos >= bwd.length ? null : bwd[k] })); },
      read(pos) {
        if (pos >= bwd.length) return `<b>Backward, done.</b> Every neuron now has its share of the blame (in amber). A weight's gradient is the blame of the neuron it feeds times the value it carried.`;
        const [l, j] = bwd[Math.min(bwd.length - 1, Math.floor(pos))];
        if (l === L) return `<b>Backward, the output neuron.</b> Its blame is the guess minus the answer: ${f2(snap.p)} − ${snap.y} = <b>${f2(snap.d[l][0])}</b>.`;
        const nOut = sizes[l + 1], slope = ACTS[act].d(snap.z[l][j], snap.a[l][j]);
        const terms = Array.from({ length: nOut }, (_, o) => `${f2(snap.W[l][o * sizes[l] + j])} × ${f2(snap.d[l + 1][o])}`).join(" + ");
        return `<b>Backward, ${where(l, j)}.</b> The blame coming back through its outgoing weights is ${terms}. Times the slope of ${act} at this neuron, ${f2(slope)}, that gives <b>${f2(snap.d[l][j])}</b>.`;
      } },
    { key: "update", name: "4. Update", frames: 2, fps: 0.7, hold: 1600, then: "forward", onRestart() { fresh(); apply(); },
      draw(ctx, W, H) { drawSide(ctx, W, H, drawNet(ctx, W, H, { mode: "forward", flash: true })); },
      read: () => `<b>Update.</b> The same two passes are done for all ${cfg.batch} points of the batch and the gradients averaged. Every weight then moves against its gradient by the learning rate, ${cfg.lr}. ` +
        `The largest move was <b>${snap.maxD.toFixed(4)}</b> (brightest line). The batch's loss went from ${snap.loss0.toFixed(4)} to <b>${snap.loss1.toFixed(4)}</b>. Step ${steps} done; the next batch follows.` },
    { key: "fast", name: "Keep training", frames: Infinity, fps: 30,
      onRestart() { snap = null; },
      onFrame(k) { for (let s = 0; s < 6; s++) { step(net, X, D.y, nextBatch(), cfg.lr, 0); steps++; } if (k % 2 === 0) { hist.push(evaluate(net, X, D.y, D.test).loss); refreshPlane(); } },
      draw(ctx, W, H) { drawSide(ctx, W, H, drawNet(ctx, W, H, { mode: "forward", seenF: 0 })); },
      read() { const e = evaluate(net, X, D.y, D.test); return `<b>Keep training.</b> The same four moves, six steps a frame. After <b>${steps}</b> steps the loss on unseen points is ${e.loss.toFixed(3)} and ${Math.round(e.acc * 100)}% of them get the right colour.`; } },
  ];
  init();
  const w = walk(fig, stages, { label: "One training step of the small network, a neuron at a time",
    segs: [{ label: "Training", options: [{ v: "new", label: "Start over" }], value: null, onChange: () => { init(); w.player.setSeg("Training", "none"); w.go(0); } }] });
  return w;
}
