// The digit network's technical page: one picture walked through the network a layer at a
// time. Eight stages, each showing how one layer's numbers become the next layer's: a filter
// sliding, negatives cut to zero, a patch shrunk to its largest value, the second filter
// reading eight maps at once, and at the end 256 numbers adding up to ten scores and the
// scores turning into shares.
//
// Every value drawn is the engine's (cnn.js) for the chosen digit. The only arithmetic done
// here is the sum before ReLU, which the engine does not keep; it is checked against the
// engine's value after ReLU, and a mismatch is reported to the console.
import { loadModel, forward, prepare, makeActs, SHAPE } from "./cnn.js";
import { DIGITS } from "./digit-strokes.js";
import MODEL from "../../data/digit-cnn.json";
import { walk, COL, divColor, seqColor, inkColor, text, grid, box } from "./tech-anim.js";

const { N, C1, P1, C2, P2, K } = SHAPE, R = (K - 1) / 2;

export function mountLayerWalk(fig) {
  const M = loadModel(MODEL), A = makeActs(), X = new Float32Array(N * N);
  const S = { digit: 7, f1: 0, f2: 0 };
  let z1, z2, z1max, z2max, a1max, a2max, cum, cumMax, neg1, neg2;

  function compute() {
    prepare(DIGITS[S.digit], X); forward(M, X, A);
    z1 = new Float32Array(N * N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      let s = M.c1b[S.f1];
      for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) { const yy = y + i - R, xx = x + j - R; if (yy >= 0 && yy < N && xx >= 0 && xx < N) s += M.c1w[S.f1 * K * K + i * K + j] * X[yy * N + xx]; }
      z1[y * N + x] = s;
    }
    // the second-layer filter that fires most for this digit
    let top = -1; for (let f = 0; f < C2; f++) for (let k = 0; k < P2 * P2; k++) if (A.p2[f * P2 * P2 + k] > top) { top = A.p2[f * P2 * P2 + k]; S.f2 = f; }
    z2 = new Float32Array(P1 * P1);
    for (let y = 0; y < P1; y++) for (let x = 0; x < P1; x++) {
      let s = M.c2b[S.f2];
      for (let c = 0; c < C1; c++) for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) {
        const yy = y + i - R, xx = x + j - R; if (yy >= 0 && yy < P1 && xx >= 0 && xx < P1) s += M.c2w[(S.f2 * C1 + c) * K * K + i * K + j] * A.p1[c * P1 * P1 + yy * P1 + xx];
      }
      z2[y * P1 + x] = s;
    }
    let worst = 0;
    for (let k = 0; k < N * N; k++) worst = Math.max(worst, Math.abs(Math.max(0, z1[k]) - A.c1[S.f1 * N * N + k]));
    for (let k = 0; k < P1 * P1; k++) worst = Math.max(worst, Math.abs(Math.max(0, z2[k]) - A.c2[S.f2 * P1 * P1 + k]));
    if (worst > 1e-3) console.warn("layer walk: the sums drawn differ from the engine by", worst);
    const amax = (a, from = 0, n = a.length) => { let m = 1e-9; for (let k = from; k < from + n; k++) m = Math.max(m, Math.abs(a[k])); return m; };
    z1max = amax(z1); z2max = amax(z2); a1max = amax(A.c1, S.f1 * N * N, N * N); a2max = amax(A.c2, S.f2 * P1 * P1, P1 * P1);
    neg1 = z1.reduce((c, v) => c + (v < 0 ? 1 : 0), 0); neg2 = z2.reduce((c, v) => c + (v < 0 ? 1 : 0), 0);
    // the ten scores after n of the 256 numbers have been added
    const n256 = C2 * P2 * P2; cum = new Float32Array((n256 + 1) * 10); cumMax = 1e-9;
    for (let d = 0; d < 10; d++) { cum[d] = M.db[d]; for (let n = 0; n < n256; n++) { cum[(n + 1) * 10 + d] = cum[n * 10 + d] + M.dw[n * 10 + d] * A.p2[n]; } }
    for (const v of cum) cumMax = Math.max(cumMax, Math.abs(v));
  }

  // three columns: where the numbers come from, what is done to them, where they go
  function lay(W, H) {
    const pad = W < 520 ? 8 : 16, top = 30, s = Math.min(H - top - 12, (W - 2 * pad) * (W < 520 ? 0.36 : 0.33));
    return { pad, top, s, ax: pad, bx: W - pad - s, mx: pad + s, mw: W - 2 * pad - 2 * s, small: W < 520 };
  }
  function heads(ctx, L, a, m, b) {
    text(ctx, a, L.ax, 18, { color: COL.ink, weight: 600, size: L.small ? 10 : 12 });
    text(ctx, b, L.bx + L.s, 18, { color: COL.ink, weight: 600, size: L.small ? 10 : 12, align: "right" });
    const cx = L.mx + L.mw / 2;
    text(ctx, m, cx, L.top + (L.small ? 10 : 14), { color: COL.acc, weight: 600, size: L.small ? 10 : 12, align: "center" });
    ctx.strokeStyle = COL.grid; ctx.lineWidth = 1.2; ctx.beginPath();
    const ya = L.top + L.s / 2; ctx.moveTo(L.mx + 8, ya); ctx.lineTo(L.mx + L.mw - 8, ya); ctx.moveTo(L.mx + L.mw - 14, ya - 5); ctx.lineTo(L.mx + L.mw - 8, ya); ctx.lineTo(L.mx + L.mw - 14, ya + 5); ctx.stroke();
    return cx;
  }
  const mid = (ctx, L, lines, dy = 26) => lines.forEach((s, k) => text(ctx, s, L.mx + L.mw / 2, L.top + L.s / 2 + dy + k * (L.small ? 13 : 16), { align: "center", size: L.small ? 10 : 12, color: k ? COL.muted : COL.ink }));
  const win = (ctx, x0, y0, s, n, r0, c0, r1, c1, color = COL.amber) => {
    const c = s / n; r0 = Math.max(0, r0); c0 = Math.max(0, c0); r1 = Math.min(n - 1, r1); c1 = Math.min(n - 1, c1);
    box(ctx, x0 + c0 * c - 0.5, y0 + r0 * c - 0.5, (c1 - c0 + 1) * c + 1, (r1 - r0 + 1) * c + 1, color, 1.6);
  };
  const fmt = (v) => (Math.abs(v) < 0.005 ? "0.00" : v.toFixed(2));

  // ── 1 and 4: a filter slides, one sum per position ──
  const conv = (second) => ({
    frames: () => (second ? P1 * P1 : N * N), fps: second ? 34 : 130,
    draw(ctx, W, H, pos) {
      const L = lay(W, H), n = second ? P1 : N, z = second ? z2 : z1, zm = second ? z2max : z1max, p = Math.min(n * n - 1, Math.floor(pos)), y = Math.floor(p / n), x = p % n;
      heads(ctx, L, second ? `${C1} shrunk maps, ${P1} × ${P1}` : `Your picture, ${N} × ${N}`, second ? `filter ${S.f2 + 1} of ${C2}` : `filter ${S.f1 + 1} of ${C1}`, `Sums z, ${n} × ${n}`);
      if (!second) { grid(ctx, L.ax, L.top, L.s, N, (i) => inkColor(X[i])); win(ctx, L.ax, L.top, L.s, N, y - R, x - R, y + R, x + R); }
      else {                                                   // the eight maps, three to a row, the same window on each
        const t = (L.s - 8) / 3;
        for (let c = 0; c < C1; c++) { const tx = L.ax + (c % 3) * (t + 4), ty = L.top + Math.floor(c / 3) * (t + 4); grid(ctx, tx, ty, t, P1, (i) => seqColor(A.p1[c * P1 * P1 + i] / a1all)); win(ctx, tx, ty, t, P1, y - R, x - R, y + R, x + R); }
      }
      grid(ctx, L.bx, L.top, L.s, n, (i) => divColor(z[i] / zm), pos >= n * n ? n * n : p + 1);
      box(ctx, L.bx, L.top, L.s, L.s, COL.rule, 1);
      if (pos < n * n) win(ctx, L.bx, L.top, L.s, n, y, x, y, x);
      if (!second) {                                           // the filter's 25 weights
        const fs = Math.min(L.mw * 0.42, L.s * 0.3), fx = L.mx + L.mw / 2 - fs / 2, fy = L.top + L.s / 2 - fs - 12;
        let wm = 1e-9; for (let k = 0; k < K * K; k++) wm = Math.max(wm, Math.abs(M.c1w[S.f1 * K * K + k]));
        if (fy > L.top + 22) grid(ctx, fx, fy, fs, K, (i) => divColor(M.c1w[S.f1 * K * K + i] / wm));
      }
      mid(ctx, L, [`z = ${fmt(z[p])}`, second ? `${C1} × ${K * K} = ${C1 * K * K} products` : `${K * K} products + bias`]);
    },
    read(pos) {
      const n = second ? P1 : N, z = second ? z2 : z1, p = Math.min(n * n - 1, Math.floor(pos)), y = Math.floor(p / n), x = p % n;
      return second
        ? `<b>Filter again.</b> Filter ${S.f2 + 1} of ${C2}, the one that fires most for this digit, reads the same ${K} × ${K} patch of all ${C1} shrunk maps at once. Row ${y + 1}, column ${x + 1}: ${C1 * K * K} values times their weights, plus the bias, add up to <b>${fmt(z[p])}</b>.`
        : `<b>Filter.</b> The ${K} × ${K} window slides over the picture. Row ${y + 1}, column ${x + 1}: the ${K * K} pixels under it, each times its weight, plus the bias, add up to <b>${fmt(z[p])}</b>. Orange is a positive sum, blue a negative one.`;
    },
  });
  let a1all = 1;

  // ── 2 and 5: ReLU, a row at a time ──
  const relu = (second) => ({
    frames: () => (second ? P1 : N), fps: second ? 7 : 12,
    draw(ctx, W, H, pos) {
      const L = lay(W, H), n = second ? P1 : N, z = second ? z2 : z1, zm = second ? z2max : z1max, rows = Math.min(n, Math.floor(pos));
      const a = second ? A.c2.subarray(S.f2 * n * n, (S.f2 + 1) * n * n) : A.c1.subarray(S.f1 * n * n, (S.f1 + 1) * n * n), am = second ? a2max : a1max;
      heads(ctx, L, `Sums z, ${n} × ${n}`, "ReLU", `Values a, ${n} × ${n}`);
      grid(ctx, L.ax, L.top, L.s, n, (i) => divColor(z[i] / zm));
      grid(ctx, L.bx, L.top, L.s, n, (i) => seqColor(a[i] / am), rows * n); box(ctx, L.bx, L.top, L.s, L.s, COL.rule, 1);
      if (rows < n) { const yy = L.top + (rows * L.s) / n; ctx.strokeStyle = COL.amber; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(L.ax, yy); ctx.lineTo(L.ax + L.s, yy); ctx.moveTo(L.bx, yy); ctx.lineTo(L.bx + L.s, yy); ctx.stroke(); }
      mid(ctx, L, ["a = max(0, z)", `${second ? neg2 : neg1} of ${n * n} become 0`]);
    },
    read: () => `<b>ReLU.</b> Every negative sum becomes 0 and every positive one is kept. Here ${second ? neg2 : neg1} of the ${second ? P1 * P1 : N * N} sums were negative. What is left says where the filter's pattern is present, and how strongly.`,
  });

  // ── 3 and 6: max pooling, a patch at a time ──
  const pool = (second) => {
    const n = second ? P1 : N, m = second ? P2 : P1, k = second ? Math.floor(P1 / P2) : N / P1;
    return {
      frames: () => m * m, fps: second ? 3 : 40,
      draw(ctx, W, H, pos) {
        const L = lay(W, H), f = second ? S.f2 : S.f1, a = (second ? A.c2 : A.c1).subarray(f * n * n, (f + 1) * n * n), am = second ? a2max : a1max;
        const out = (second ? A.p2 : A.p1).subarray(f * m * m, (f + 1) * m * m), arg = (second ? A.a2 : A.a1).subarray(f * m * m, (f + 1) * m * m);
        const p = Math.min(m * m - 1, Math.floor(pos)), y = Math.floor(p / m), x = p % m;
        heads(ctx, L, `Values a, ${n} × ${n}`, `largest of ${k} × ${k}`, `Shrunk, ${m} × ${m}`);
        grid(ctx, L.ax, L.top, L.s, n, (i) => seqColor(a[i] / am));
        if (n > m * k) {                                        // rows and columns the last patch never reaches
          const c = L.s / n, u = m * k * c; ctx.fillStyle = "rgba(10,16,18,0.72)"; ctx.fillRect(L.ax + u, L.top, L.s - u, L.s); ctx.fillRect(L.ax, L.top + u, u, L.s - u);
          text(ctx, "not read", L.ax + L.s - 2, L.top + L.s - 4, { align: "right", size: 9, color: COL.faint });
        }
        win(ctx, L.ax, L.top, L.s, n, y * k, x * k, y * k + k - 1, x * k + k - 1);
        const wy = Math.floor(arg[p] / n), wx = arg[p] % n, c = L.s / n;
        ctx.fillStyle = COL.amber; ctx.beginPath(); ctx.arc(L.ax + (wx + 0.5) * c, L.top + (wy + 0.5) * c, Math.max(1.6, c * 0.22), 0, 2 * Math.PI); ctx.fill();
        grid(ctx, L.bx, L.top, L.s, m, (i) => seqColor(out[i] / am), pos >= m * m ? m * m : p + 1); box(ctx, L.bx, L.top, L.s, L.s, COL.rule, 1);
        if (pos < m * m) win(ctx, L.bx, L.top, L.s, m, y, x, y, x);
        mid(ctx, L, [`kept: ${fmt(out[p])}`, `of ${k * k} values`]);
      },
      read(pos) {
        const f = second ? S.f2 : S.f1, p = Math.min(m * m - 1, Math.floor(pos));
        return `<b>Shrink.</b> Each ${k} × ${k} patch keeps only its largest value (the dot); here <b>${fmt((second ? A.p2 : A.p1)[f * m * m + p])}</b>. The map goes from ${n} × ${n} to ${m} × ${m}.` +
          (n > m * k ? ` The last ${n - m * k} rows and columns are never reached.` : "");
      },
    };
  };

  // ── 7: 256 numbers, each with a weight for each digit, added up ──
  function bars(ctx, x, y, w, h, vals, { max, best = -1, share = false }) {
    const rh = h / 10, zero = share ? x + 18 : x + 18 + (w - 18) / 2, span = share ? w - 58 : (w - 18) / 2 - 4;
    if (!share) { ctx.strokeStyle = COL.grid; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(zero, y); ctx.lineTo(zero, y + h); ctx.stroke(); }
    for (let d = 0; d < 10; d++) {
      const cy = y + d * rh + rh / 2, v = vals[d], len = (v / max) * span, top = d === best;
      text(ctx, String(d), x + 4, cy, { base: "middle", color: top ? COL.ink : COL.faint, weight: top ? 600 : 400, size: 11 });
      ctx.fillStyle = share ? (top ? COL.acc : "#2f6f63") : (v >= 0 ? (top ? COL.orange : "#8a5a2c") : "#2f5f8f");
      ctx.fillRect(len >= 0 ? zero : zero + len, cy - Math.min(5, rh * 0.3), Math.abs(len), Math.min(10, rh * 0.6));
      if (share) text(ctx, `${Math.round(v * 100)}%`, x + w, cy, { base: "middle", align: "right", color: top ? COL.ink : COL.muted, size: 10 });
    }
  }
  const scores = {
    frames: () => C2 * P2 * P2, fps: 56,
    draw(ctx, W, H, pos) {
      const L = lay(W, H), n = Math.min(C2 * P2 * P2, Math.floor(pos)), t = (L.s - 9) / 4, at = Math.min(C2 * P2 * P2 - 1, n);
      heads(ctx, L, `${C2} maps of ${P2} × ${P2}: ${C2 * P2 * P2} numbers`, "weighted sum", "Ten scores");
      let pm = 1e-9; for (const v of A.p2) pm = Math.max(pm, v);
      for (let f = 0; f < C2; f++) {
        const tx = L.ax + (f % 4) * (t + 3), ty = L.top + Math.floor(f / 4) * (t + 3), c = t / P2;
        for (let k = 0; k < P2 * P2; k++) { const i = f * P2 * P2 + k; ctx.globalAlpha = i < n ? 1 : 0.3; ctx.fillStyle = seqColor(A.p2[i] / pm); ctx.fillRect(tx + (k % P2) * c, ty + Math.floor(k / P2) * c, c - 0.5, c - 0.5); }
        ctx.globalAlpha = 1;
        if (Math.floor(at / (P2 * P2)) === f && pos < C2 * P2 * P2) { const k = at % (P2 * P2); box(ctx, tx + (k % P2) * c - 0.5, ty + Math.floor(k / P2) * c - 0.5, c + 0.5, c + 0.5, COL.amber, 1.5); }
      }
      const now = cum.subarray(n * 10, n * 10 + 10); let best = 0; for (let d = 1; d < 10; d++) if (now[d] > now[best]) best = d;
      bars(ctx, L.bx, L.top, L.s, L.s, now, { max: cumMax, best });
      mid(ctx, L, [`${n} of ${C2 * P2 * P2} added`, `leading: ${best}`]);
    },
    read(pos) {
      const n = Math.min(C2 * P2 * P2, Math.floor(pos)), now = cum.subarray(n * 10, n * 10 + 10); let best = 0; for (let d = 1; d < 10; d++) if (now[d] > now[best]) best = d;
      return `<b>Scores.</b> Each of the ${C2 * P2 * P2} numbers has one weight for each digit. Value times weight is added to that digit's score, so a bar moves right when the number speaks for the digit and left when it speaks against. ` +
        `After ${n} numbers, <b>${best}</b> leads with ${fmt(now[best])}.`;
    },
  };

  // ── 8: softmax ──
  const shares = {
    frames: 24, fps: 14, hold: 2600,
    draw(ctx, W, H, pos) {
      const L = lay(W, H), u = Math.min(1, pos / 24), e = u * u * (3 - 2 * u), fin = cum.subarray(C2 * P2 * P2 * 10);
      heads(ctx, L, "Ten scores", "softmax", "Ten shares");
      bars(ctx, L.ax, L.top, L.s, L.s, fin, { max: cumMax, best: A.best });
      bars(ctx, L.bx, L.top, L.s, L.s, Array.from(A.prob, (p) => p * e), { max: 1, best: A.best, share: true });
      mid(ctx, L, ["e to the power of each score,", "divided by their total"]);
    },
    read: () => `<b>Shares.</b> Each score becomes e to its power, and the ten results are divided by their total, so they add to 100%. The gap between scores is what counts: ` +
      `<b>${A.best}</b> gets ${Math.round(A.prob[A.best] * 100)}%, and ${A.second} is next with ${(A.prob[A.second] * 100).toFixed(A.prob[A.second] < 0.01 ? 2 : 0)}%.`,
  };

  compute();
  const refreshAll = () => { compute(); a1all = 1e-9; for (const v of A.p1) a1all = Math.max(a1all, v); w.refresh(); w.player.restart(); };
  const w = walk(fig, [
    { key: "conv1", name: "1. Filter", ...conv(false) }, { key: "relu1", name: "2. ReLU", ...relu(false) }, { key: "pool1", name: "3. Shrink", ...pool(false) },
    { key: "conv2", name: "4. Filter again", ...conv(true) }, { key: "relu2", name: "5. ReLU", ...relu(true) }, { key: "pool2", name: "6. Shrink", ...pool(true) },
    { key: "scores", name: "7. Scores", ...scores }, { key: "shares", name: "8. Shares", ...shares },
  ], {
    label: "One digit taken through the network, a layer at a time",
    segs: [
      { label: "Digit", options: DIGITS.map((_, d) => ({ v: d })), value: S.digit, onChange: (v) => { S.digit = +v; refreshAll(); } },
      { label: "First filter", options: Array.from({ length: C1 }, (_, f) => ({ v: f, label: f + 1 })), value: S.f1, onChange: (v) => { S.f1 = +v; refreshAll(); } },
    ],
  });
  a1all = 1e-9; for (const v of A.p1) a1all = Math.max(a1all, v);
  return w;
}
