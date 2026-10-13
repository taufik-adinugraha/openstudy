// The boosted trees' technical page: two animations on one made-up curve.
//
//   mountSplitWalk   how one tree is grown, a question at a time: every bin edge is tried,
//                    its gain worked out from the sums on either side, and the best question
//                    in the best leaf is taken ("best leaf first").
//   mountBoosting    how the model is built, a tree at a time: each tree is fitted to what
//                    the trees before it still get wrong.
//
// The trees are the lesson engine's own (gbm.js: growTree, boost). The gain curve drawn for
// a leaf comes from the engine's splitGains; where its best question is not the one the
// engine took, the console says so.
import { makeBins, binOf, growTree, splitGains, leafAt, boost, OBJECTIVES } from "./gbm.js";
import { makeLine } from "./toydata.js";
import { walk, player, COL, text } from "./tech-anim.js";

const DATA = { n: 140, noise: 0.18, seed: 3 }, MAX_BIN = 24, LEAVES = 4, MIN_LEAF = 8, TREES = 60;
export const TREE_DEMO = { points: DATA.n, bins: MAX_BIN, leaves: LEAVES, minLeaf: MIN_LEAF, trees: TREES };
const f2 = (v) => (Math.abs(v) < 0.005 ? "0.00" : v.toFixed(2));

export function mountSplitWalk(fig) {
  const D = makeLine(DATA), ds = makeBins(D.X, D.n, 1, MAX_BIN), rows = Int32Array.from({ length: D.n }, (_, i) => i);
  const F0 = OBJECTIVES.l2.init(D.y, rows), g = Float64Array.from(D.y, (y) => F0 - y), h = new Float64Array(D.n).fill(1);
  const T = growTree(ds, g, h, rows, { leaves: LEAVES, minLeaf: MIN_LEAF }), nb = ds.nb[0], edges = ds.edges[0];
  // every node's range of bins, and the gain curve of its rows
  const node = [];
  (function span(k, lo, hi) {
    const r = rows.filter((i) => ds.bins[i] >= lo && ds.bins[i] <= hi), S = splitGains(ds, g, h, r, 0, { minLeaf: MIN_LEAF });
    let best = -1; for (let t = lo; t < hi; t++) if (S.gains[t] > 1e-12 && (best < 0 || S.gains[t] > S.gains[best])) best = t;
    node[k] = { lo, hi, S, best, n: r.length, value: -S.G / S.H };
    if (T.feat[k] >= 0) { if (best !== T.thr[k]) console.warn("split walk: the gain curve and the engine disagree at node", k); span(T.left[k], lo, T.thr[k]); span(T.right[k], T.thr[k] + 1, hi); }
  })(0, 1, nb);
  const splits = []; for (let k = 0; k < T.size; k++) if (T.feat[k] >= 0) splits[T.order[k]] = k;      // node split at step s
  // stage s: the leaves open before question s + 1, and which of them have not been scanned yet
  const open = (s) => node.map((_, k) => k).filter((k) => { const done = T.feat[k] >= 0 && T.order[k] < s; let p = -1; for (let q = 0; q < T.size; q++) if (T.feat[q] >= 0 && (T.left[q] === k || T.right[q] === k)) p = q; return !done && (p < 0 || T.order[p] < s); });
  const fresh = (s) => (s === 0 ? [0] : [T.left[splits[s - 1]], T.right[splits[s - 1]]]);
  const cutsOf = (k) => node[k].hi - node[k].lo;
  const xOfCut = (t) => edges[t - 1];
  const hG = node[0].S.hG;

  function stage(s) {
    const news = fresh(s), frames = news.reduce((a, k) => a + cutsOf(k), 0);
    const gmax = Math.max(1e-9, ...open(s).map((k) => (node[k].best > 0 ? node[k].S.gains[node[k].best] : 0)));   // each question fills its own panel
    const where = (pos) => { let p = Math.min(frames - 1, Math.floor(pos)); for (const k of news) { if (p < cutsOf(k)) return { k, t: node[k].lo + p }; p -= cutsOf(k); } return null; };
    return {
      key: `q${s + 1}`, name: `Question ${s + 1}`, frames, fps: 6.5, hold: 2600,
      draw(ctx, W, H, pos) {
        const done = pos >= frames, at = done ? null : where(pos), x0 = 44, x1 = W - 14, X = (v) => x0 + v * (x1 - x0);
        const aT = 20, aB = H * 0.45, bT = aB + 26, bB = H * 0.68, cT = bB + 26, cB = H - 20;
        const ymin = -1.1, ymax = 1.3, Y = (v) => aB - ((v - ymin) / (ymax - ymin)) * (aB - aT);
        text(ctx, "the points, and the tree so far", x0, 12, { size: 10, color: COL.faint });
        text(ctx, "sum of gradients in each bin: above the line, the model is too high there", x0, bT - 8, { size: 10, color: COL.faint });
        text(ctx, `gain of each possible question (top of the panel: ${f2(gmax)})`, x0, cT - 8, { size: 10, color: COL.faint });
        for (let i = 0; i < D.n; i++) { ctx.fillStyle = "rgba(201,211,207,0.6)"; ctx.beginPath(); ctx.arc(X(D.X[i]), Y(D.y[i]), 2.2, 0, 2 * Math.PI); ctx.fill(); }
        ctx.strokeStyle = COL.faint; ctx.setLineDash([4, 4]); ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x0, Y(F0)); ctx.lineTo(x1, Y(F0)); ctx.stroke(); ctx.setLineDash([]);
        // the gradient histogram
        const gm = Math.max(...Array.from(hG, Math.abs)), mid = (bT + bB) / 2;
        ctx.strokeStyle = COL.grid; ctx.beginPath(); ctx.moveTo(x0, mid); ctx.lineTo(x1, mid); ctx.stroke();
        for (let b = 1; b <= nb; b++) {
          const xa = X(b === 1 ? 0 : edges[b - 2]), xb = X(b === nb ? 1 : edges[b - 1]), hh = (hG[b] / gm) * ((bB - bT) / 2);
          const lit = at && b >= node[at.k].lo && b <= at.t; ctx.globalAlpha = at ? (lit ? 1 : b <= node[at.k].hi && b >= node[at.k].lo ? 0.55 : 0.2) : 0.8;
          ctx.fillStyle = hG[b] >= 0 ? COL.orange : COL.blue; ctx.fillRect(xa + 0.5, hh >= 0 ? mid - hh : mid, Math.max(1, xb - xa - 1), Math.abs(hh));
        }
        ctx.globalAlpha = 1;
        // the leaves open now: their value on the points, their gain curve below
        const leaves = done ? open(s + 1) : open(s), G = (v) => cB - (v / gmax) * (cB - cT - 4);
        ctx.strokeStyle = COL.grid; ctx.beginPath(); ctx.moveTo(x0, cB); ctx.lineTo(x1, cB); ctx.stroke();
        for (const k of leaves) {
          const nd = node[k], xa = X(nd.lo === 1 ? 0 : edges[nd.lo - 2]), xb = X(nd.hi === nb ? 1 : edges[nd.hi - 1]);
          ctx.strokeStyle = COL.acc; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(xa, Y(F0 + nd.value)); ctx.lineTo(xb, Y(F0 + nd.value)); ctx.stroke();
        }
        for (const k of open(s)) {
          const nd = node[k], isNew = news.includes(k), upto = done || !isNew ? nd.hi - 1 : at.k === k ? at.t : news.indexOf(k) < news.indexOf(at.k) ? nd.hi - 1 : nd.lo - 1;
          ctx.strokeStyle = at && at.k === k ? COL.amber : COL.muted; ctx.lineWidth = 1.6; ctx.beginPath(); let pen = false;
          for (let t = nd.lo; t <= upto; t++) { const v = nd.S.gains[t]; if (!(v > 0)) { pen = false; continue; } pen ? ctx.lineTo(X(xOfCut(t)), G(v)) : ctx.moveTo(X(xOfCut(t)), G(v)); pen = true; }
          ctx.stroke();
          if (nd.best > 0 && upto >= nd.best) { ctx.fillStyle = COL.muted; ctx.beginPath(); ctx.arc(X(xOfCut(nd.best)), G(nd.S.gains[nd.best]), 3, 0, 2 * Math.PI); ctx.fill(); }
        }
        // questions already taken, the one being tried, and the one just chosen
        const line = (t, color, dash) => { ctx.strokeStyle = color; ctx.lineWidth = 1.5; ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(X(xOfCut(t)), aT); ctx.lineTo(X(xOfCut(t)), cB); ctx.stroke(); ctx.setLineDash([]); };
        for (let q = 0; q < s; q++) line(T.thr[splits[q]], COL.acc, []);
        if (at) line(at.t, COL.amber, [5, 4]);
        if (done) line(T.thr[splits[s]], COL.amber, []);
        for (const v of [0, 0.5, 1]) text(ctx, String(v), X(v), H - 6, { align: "center", size: 10, color: COL.faint });
      },
      read(pos) {
        const k = splits[s], nd = node[k];
        if (pos >= frames) {
          const a = node[T.left[k]], b = node[T.right[k]], rivals = open(s).filter((q) => q !== k && node[q].best > 0).map((q) => f2(node[q].S.gains[node[q].best]));
          return `<b>Question ${s + 1}: is x at most ${f2(xOfCut(nd.best))}?</b> Its gain, ${f2(nd.S.gains[nd.best])}, is the largest of any question in any open leaf` +
            (rivals.length ? ` (the best elsewhere: ${rivals.join(", ")})` : "") + `. The leaf is split, and each half gets the value −G / H: <b>${f2(a.value)}</b> on the left (${a.n} points) and <b>${f2(b.value)}</b> on the right (${b.n}).`;
        }
        const at = where(pos), S = node[at.k].S, Lf = S.left[at.t], v = S.gains[at.t];
        return `<b>Trying "x at most ${f2(xOfCut(at.t))}"</b> in a leaf of ${S.N} points. Left: ${Lf.N} points, gradients adding to ${f2(Lf.G)}. Right: ${S.N - Lf.N} points, adding to ${f2(S.G - Lf.G)}. ` +
          (v > 0 ? `Gain <b>${f2(v)}</b>.` : `Fewer than ${MIN_LEAF} points on one side, so this question is not allowed.`);
      },
    };
  }
  return walk(fig, splits.map((_, s) => stage(s)), { label: "One tree grown a question at a time", stepLabel: "Tree" });
}

export function mountBoosting(fig) {
  const D = makeLine(DATA), ds = makeBins(D.X, D.n, 1, MAX_BIN), rows = Int32Array.from({ length: D.n }, (_, i) => i);
  const GRID = 240, gb = Array.from({ length: GRID }, (_, q) => [binOf(ds.edges[0], (q + 0.5) / GRID)]);
  const S = { lr: 0.3 }; let snaps, raws, loss;
  function fit() {
    snaps = []; raws = [];
    const grid = new Float32Array(GRID);
    const run = boost(ds, D.y, { objective: "l2", lr: S.lr, leaves: LEAVES, minLeaf: MIN_LEAF, trees: TREES, train: rows, sliceMs: Infinity }, {
      onTree(T, t, st) { if (t === 1) { grid.fill(st.base); snaps.push(Float32Array.from(grid)); raws.push(new Float32Array(D.n).fill(st.base)); } for (let q = 0; q < GRID; q++) grid[q] += T.value[leafAt(T, gb[q])]; snaps.push(Float32Array.from(grid)); raws.push(Float32Array.from(st.raw)); },
    });
    loss = run.state.trainLoss;
  }
  fit();
  const p = player(fig, {
    frames: TREES, fps: 5, hold: 2600, aspect: 2.1, minHeight: 300, label: "The model after each tree",
    segs: [{ label: "Step size η", options: [{ v: 0.1 }, { v: 0.3 }, { v: 1 }], value: S.lr, onChange: (v) => { S.lr = +v; fit(); p.restart(); } }],
    draw(ctx, W, H, pos) {
      const t = Math.min(TREES, Math.floor(pos)), x0 = 44, x1 = W - 14, X = (v) => x0 + v * (x1 - x0), aT = 20, aB = H * 0.62, bT = aB + 28, bB = H - 20;
      const ymin = -1.1, ymax = 1.3, Y = (v) => aB - ((v - ymin) / (ymax - ymin)) * (aB - aT), mid = (bT + bB) / 2, R = (v) => mid - v * ((bB - bT) / 2) / 0.9;
      text(ctx, `the points, and the model after ${t} tree${t === 1 ? "" : "s"}`, x0, 12, { size: 10, color: COL.faint });
      text(ctx, "what is still wrong at each point: the next tree is fitted to this", x0, bT - 8, { size: 10, color: COL.faint });
      for (let i = 0; i < D.n; i++) { ctx.fillStyle = "rgba(201,211,207,0.6)"; ctx.beginPath(); ctx.arc(X(D.X[i]), Y(D.y[i]), 2.2, 0, 2 * Math.PI); ctx.fill(); }
      const path = (g, color, width) => { ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); for (let q = 0; q < GRID; q++) { const x = X((q + 0.5) / GRID), y = Y(g[q]); q ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); };
      if (t > 0) path(snaps[t - 1], "rgba(79,216,192,0.3)", 1.2);
      path(snaps[t], COL.acc, 2.2);
      ctx.strokeStyle = COL.grid; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x0, mid); ctx.lineTo(x1, mid); ctx.stroke();
      for (let i = 0; i < D.n; i++) { const r = D.y[i] - raws[t][i]; ctx.strokeStyle = r >= 0 ? COL.orange : COL.blue; ctx.lineWidth = 1.4; ctx.globalAlpha = 0.85; ctx.beginPath(); ctx.moveTo(X(D.X[i]), mid); ctx.lineTo(X(D.X[i]), R(r)); ctx.stroke(); }
      ctx.globalAlpha = 1;
      text(ctx, `typical miss ${loss[t].toFixed(3)}`, x1, 12, { align: "right", size: 11, color: COL.ink, weight: 600 });
      for (const v of [0, 0.5, 1]) text(ctx, String(v), X(v), H - 6, { align: "center", size: 10, color: COL.faint });
    },
    read(pos) {
      const t = Math.min(TREES, Math.floor(pos));
      return t === 0 ? `<b>Before any tree.</b> The model is one number, the mean of the answers, and its typical miss on these points is ${loss[0].toFixed(3)}.`
        : `<b>After ${t} tree${t === 1 ? "" : "s"}.</b> Each tree has ${LEAVES} leaves and is fitted to what the model still gets wrong; ${S.lr === 1 ? "all" : `${Math.round(S.lr * 100)}%`} of its correction is added. ` +
          `Typical miss on these points: <b>${loss[t].toFixed(3)}</b>, from ${loss[0].toFixed(3)} at the start. These are the points it learns from, so the number flatters it.`;
    },
  });
  return p;
}
