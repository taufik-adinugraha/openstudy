// The folds' technical page: two animations on made-up data.
//
//   mountFoldWalk   one test, a fold at a time: which days train, which are tested, the
//                   model's guess for each tested day, and how the misses pool into one score.
//   mountNeighbours the model itself: for any spot, the k nearest examples and their average.
//
// The splits, the model and the score are the lesson engine's own (cv.js).
import { kFold, blockedKFold, timeSeriesSplit, fitNeighbours, crossValidate } from "./cv.js";
import { makeSeries, makeLine } from "./toydata.js";
import { walk, player, COL, text } from "./tech-anim.js";

const f2 = (v) => (Math.abs(v) < 0.005 ? "0.00" : v.toFixed(2));
const N = 120, K = 4, GAP = 6, DRAWS = 70;
export const FOLD_DEMO = { days: N, folds: K, gap: GAP, draws: DRAWS };

export function mountFoldWalk(fig) {
  const cfg = JSON.parse(fig.dataset.lab);
  const S = makeSeries({ n: N, memory: cfg.memory, seed: 131 }), x = S.t, y = S.y;
  const SCHEMES = {
    shuffled: { label: "Shuffled", make: () => kFold(N, K, { shuffle: true, seed: 1 }) },
    blocks: { label: "Blocks", make: () => kFold(N, K) },
    gap: { label: `Blocks, gap of ${GAP}`, make: () => blockedKFold(N, K, { gap: GAP }) },
    forward: { label: "Past → future", make: () => timeSeriesSplit(N, K) },
  };
  const st = { scheme: "shuffled" }; let folds, guess, cv, role;
  function build() {
    folds = SCHEMES[st.scheme].make(); cv = crossValidate(folds, x, y, cfg.k);
    guess = folds.map((f) => { const p = fitNeighbours(x, y, f.train, cfg.k); return Float64Array.from(f.test, (i) => p(x[i])); });
    role = folds.map((f) => { const r = new Uint8Array(N); for (const i of f.train) r[i] = 1; for (const i of f.test) r[i] = 2; for (const i of f.gap) r[i] = 3; return r; });
  }
  build();
  const ROLE = [COL.rule, COL.train, COL.test, COL.gap];
  let ymin = Infinity, ymax = -Infinity; for (const v of y) { ymin = Math.min(ymin, v); ymax = Math.max(ymax, v); }

  function picture(ctx, W, H, j, shown, all) {
    const x0 = 40, x1 = W - 92, X = (i) => x0 + ((i + 0.5) / N) * (x1 - x0), aT = 20, aB = H * 0.6, Y = (v) => aB - ((v - ymin) / (ymax - ymin)) * (aB - aT - 6) - 3;
    text(ctx, `${N} made-up days, memory ${cfg.memory}`, x0, 12, { size: 10, color: COL.faint });
    ctx.strokeStyle = "rgba(155,170,165,0.25)"; ctx.lineWidth = 1; ctx.beginPath(); for (let i = 0; i < N; i++) (i ? ctx.lineTo(X(i), Y(y[i])) : ctx.moveTo(X(i), Y(y[i]))); ctx.stroke();
    const r = role[j];
    for (let i = 0; i < N; i++) {
      ctx.beginPath(); ctx.arc(X(i), Y(y[i]), r[i] === 2 ? 3 : 2.2, 0, 2 * Math.PI);
      if (r[i] === 2) { ctx.lineWidth = 1.6; ctx.strokeStyle = COL.test; ctx.stroke(); } else { ctx.fillStyle = r[i] === 1 ? "#8fa6a0" : r[i] === 3 ? "#c77b6f" : "#34443f"; ctx.fill(); }
    }
    const f = folds[j];
    for (let q = 0; q < shown; q++) {
      const i = f.test[q], gx = X(i), gy = Y(guess[j][q]);
      ctx.strokeStyle = COL.acc; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(gx, Y(y[i])); ctx.lineTo(gx, gy); ctx.stroke();
      ctx.fillStyle = COL.acc; ctx.beginPath(); ctx.arc(gx, gy, 2.6, 0, 2 * Math.PI); ctx.fill();
    }
    // the folds as strips, and each fold's typical miss once it is done
    const sT = aB + 30, rh = Math.min(12, (H - sT - 18) / K - 4), cw = (x1 - x0) / N;
    text(ctx, "the folds", x0, sT - 8, { size: 10, color: COL.faint }); text(ctx, "typical miss", W - 6, sT - 8, { size: 10, color: COL.faint, align: "right" });
    for (let k = 0; k < K; k++) {
      const yy = sT + k * (rh + 4); ctx.globalAlpha = all || k === j ? 1 : 0.4;
      for (let i = 0; i < N; i++) { ctx.fillStyle = ROLE[role[k][i]]; ctx.fillRect(x0 + i * cw, yy, cw + 0.3, rh); }
      ctx.globalAlpha = 1;
      if (k === j && !all) { ctx.strokeStyle = COL.amber; ctx.lineWidth = 1.4; ctx.strokeRect(x0 - 2, yy - 2, x1 - x0 + 4, rh + 4); }
      if (all || k < j || (k === j && shown >= f.test.length)) text(ctx, cv.per[k].toFixed(3), W - 6, yy + rh / 2, { align: "right", base: "middle", size: 11, color: COL.ink });
    }
  }
  const stageOf = (j) => ({
    key: `f${j + 1}`, name: `Fold ${j + 1}`, frames: () => folds[j].test.length, fps: 14, hold: 1500,
    draw(ctx, W, H, pos) { picture(ctx, W, H, j, Math.min(folds[j].test.length, Math.floor(pos) + (pos >= folds[j].test.length ? 0 : 1)), false); },
    read(pos) {
      const f = folds[j], n = f.test.length, shown = Math.min(n, Math.floor(pos) + (pos >= n ? 0 : 1)), q = shown - 1, i = f.test[q];
      let se = 0; for (let k = 0; k < shown; k++) se += (guess[j][k] - y[f.test[k]]) ** 2;
      return `<b>Fold ${j + 1} of ${K}, ${SCHEMES[st.scheme].label.toLowerCase()}.</b> The model keeps ${f.train.length} days to learn from and guesses the ${n} ringed ones` + (f.gap.length ? `; ${f.gap.length} days beside them are left out as a gap` : "") + ". " +
        `Day ${i + 1}: guess ${f2(guess[j][q])}, answer ${f2(y[i])}, miss ${f2(Math.abs(guess[j][q] - y[i]))}. Typical miss over the ${shown} tested so far: <b>${Math.sqrt(se / shown).toFixed(3)}</b>.`;
    },
  });
  const score = {
    key: "score", name: "Score", frames: 1, fps: 0.35, hold: 2200,
    draw(ctx, W, H) { picture(ctx, W, H, K - 1, folds[K - 1].test.length, true); },
    read() {
      const tested = folds.reduce((a, f) => a + f.test.length, 0), mean = cv.per.reduce((a, b) => a + b, 0) / K;
      return `<b>The score.</b> The folds' typical misses are ${cv.per.map((v) => v.toFixed(3)).join(", ")}. Pooling the squared misses of all ${tested} tested days and taking the root gives <b>${cv.mean.toFixed(3)}</b>. ` +
        `The plain average of the ${K} numbers would be ${mean.toFixed(3)}.` + (tested < N ? ` ${N - tested} early days are never tested.` : "");
    },
  };
  const w = walk(fig, [...Array.from({ length: K }, (_, j) => stageOf(j)), score], {
    label: "One test, a fold at a time", stepLabel: "Fold",
    segs: [{ label: "Split", options: Object.entries(SCHEMES).map(([v, s]) => ({ v, label: s.label })), value: st.scheme, onChange: (v) => { st.scheme = v; build(); w.go(0); } }],
  });
  return w;
}

export function mountNeighbours(fig) {
  const D = makeLine({ n: DRAWS, noise: 0.25, seed: 5 }), rows = Int32Array.from({ length: D.n }, (_, i) => i), STEPS = 220;
  const S = { k: 5 }; let predict, curve;
  const fit = () => { predict = fitNeighbours(D.X, D.y, rows, S.k); curve = Float64Array.from({ length: STEPS + 1 }, (_, q) => predict(q / STEPS)); };
  fit();
  // the k nearest, nearest first; equal distances go to the smaller x, as in the engine
  const nearest = (q) => Array.from(rows).sort((a, b) => Math.abs(D.X[a] - q) - Math.abs(D.X[b] - q) || D.X[a] - D.X[b]).slice(0, Math.min(S.k, D.n));
  const p = player(fig, {
    frames: STEPS, fps: 26, hold: 1800, aspect: 2.5, minHeight: 240, label: "The nearest-neighbour model, one spot at a time",
    segs: [{ label: "Neighbours k", options: [{ v: 1 }, { v: 5 }, { v: 20 }], value: S.k, onChange: (v) => { S.k = +v; fit(); p.restart(); } }],
    draw(ctx, W, H, pos) {
      const q = Math.min(STEPS, Math.floor(pos)), qx = q / STEPS, x0 = 40, x1 = W - 14, X = (v) => x0 + v * (x1 - x0), T = 20, B = H - 22, Y = (v) => B - ((v + 1.2) / 2.8) * (B - T);
      const near = nearest(qx), set = new Set(near), m = curve[q];
      text(ctx, "made-up examples, and the model's guess so far", x0, 12, { size: 10, color: COL.faint });
      for (const i of near) { ctx.strokeStyle = "rgba(255,210,122,0.45)"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(X(D.X[i]), Y(D.y[i])); ctx.lineTo(X(D.X[i]), Y(m)); ctx.stroke(); }
      for (let i = 0; i < D.n; i++) { ctx.beginPath(); ctx.arc(X(D.X[i]), Y(D.y[i]), set.has(i) ? 3.6 : 2.4, 0, 2 * Math.PI); ctx.fillStyle = set.has(i) ? COL.amber : "rgba(201,211,207,0.6)"; ctx.fill(); }
      ctx.strokeStyle = COL.acc; ctx.lineWidth = 2; ctx.beginPath(); for (let k = 0; k <= q; k++) (k ? ctx.lineTo(X(k / STEPS), Y(curve[k])) : ctx.moveTo(X(0), Y(curve[0]))); ctx.stroke();
      ctx.strokeStyle = COL.amber; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(X(qx), T); ctx.lineTo(X(qx), B); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = COL.acc; ctx.beginPath(); ctx.arc(X(qx), Y(m), 4.5, 0, 2 * Math.PI); ctx.fill();
      for (const v of [0, 0.5, 1]) text(ctx, String(v), X(v), H - 6, { align: "center", size: 10, color: COL.faint });
    },
    read(pos) {
      const q = Math.min(STEPS, Math.floor(pos)), qx = q / STEPS, near = nearest(qx), mean = near.reduce((a, i) => a + D.y[i], 0) / near.length;
      if (Math.abs(mean - curve[q]) > 1e-9) console.warn("neighbours: the examples marked are not the ones the engine averaged at", qx);
      return `<b>At x = ${f2(qx)}.</b> The ${S.k === 1 ? "nearest example" : `${near.length} nearest examples`} (amber) ${S.k === 1 ? "has the answer" : "have answers that average"} <b>${f2(curve[q])}</b>. That is the guess. ` +
        (S.k === 1 ? "With one neighbour the guess follows every wiggle of the examples." : S.k >= 20 ? "With many neighbours the guess is smooth, and flattens the curve's bends." : "");
    },
  });
  return p;
}
