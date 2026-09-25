// The Learn hub's card for the validation lesson: one model, one series, tested two ways,
// then checked against what really comes next.
//
// A made-up series in which each day carries over most of the day before (toydata.js), and
// the lesson's own model and splits (cv.js): the model averages the 5 nearest days it has
// seen. First the days are shuffled into five folds, and the test days sit between training
// days; then each fold learns only from the past and is tested on the 20 days that follow;
// last, the model trained on everything faces the real next 20 days. Each test's score
// appears as it is earned, so the gap between the first and the other two is the lesson.

import { kFold, timeSeriesSplit, fitNeighbours, rmse } from "./cv.js";
import { makeSeries, rng } from "./toydata.js";

const N = 150, H = 20, K = 5, FOLD_MS = 950, TRUTH_MS = 3200, Z80 = 1.2816;
const AMB = "#FFD27A", ACC = "#4FD8C0", INK = "#E8EFEC", TRAIN = "#8fa6a0", FAINT = "rgba(201,211,207,0.22)";
const CELL = ["#141d1b", "#3f5f58", "#d9b35f"];

export function mountCardCv(view, { reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const S = makeSeries({ n: N, memory: 0.9, seed: 30 }), all = Int32Array.from({ length: N }, (_, i) => i);
  const lanes = [
    { name: "Shuffled folds", folds: kFold(N, 5, { shuffle: true, seed: 1 }) },
    { name: "Past → future", folds: timeSeriesSplit(N, 5, { testSize: H }) },
  ];
  for (const ln of lanes) {                          // every fold's model, guesses and miss, once
    ln.fits = ln.folds.map((f) => { const p = fitNeighbours(S.t, S.y, f.train, K); return { p, miss: rmse(p, S.t, S.y, f.test), role: roleOf(f) }; });
    ln.score = Math.sqrt(ln.fits.reduce((s, q, i) => s + q.miss * q.miss * ln.folds[i].test.length, 0) / ln.folds.reduce((s, f) => s + f.test.length, 0));
  }
  const pAll = fitNeighbours(S.t, S.y, all, K), last = S.y[N - 1], m = S.memory;
  let tsq = 0; for (let h = 1; h <= H; h++) tsq += (m ** h * last - pAll(N - 1 + h)) ** 2 + (1 - m ** (2 * h));
  const truth = Math.sqrt(tsq / H);
  const future = (() => { const r = rng(9), g = () => { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }; const out = [last]; for (let h = 1; h <= H; h++) out.push(m * out[h - 1] + Math.sqrt(1 - m * m) * g()); return out; })();
  function roleOf(f) { const r = new Uint8Array(N); for (const i of f.train) r[i] = 1; for (const i of f.test) r[i] = 2; return r; }

  let W = 0, Ht = 0, dpr = 1;
  function layout() {
    const r = view.getBoundingClientRect(); if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; Ht = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(Ht * dpr);
    return true;
  }

  // a timeline: lane 0 fold by fold, lane 1 fold by fold, then the truth
  const STEPS = 10, T_ALL = STEPS * FOLD_MS + TRUTH_MS;
  function draw(t, fade = 1) {
    if (!W) return;
    const step = Math.min(STEPS, Math.floor(t / FOLD_MS)), inTruth = t >= STEPS * FOLD_MS;
    const lane = inTruth ? null : lanes[step < 5 ? 0 : 1], fi = step % 5, fit = lane ? lane.fits[fi] : null;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#060909"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.globalAlpha = fade;
    const RH = 4, RG = 2, laneH = 5 * (RH + RG) + 22, L = 18, R = 18, top = 86, span = N + H;
    const plotH = Math.max(56, Ht - top - 2 * laneH - 26 - 28);     // the lanes always fit above the footnote
    const X = (d) => L + ((d + 0.5) / span) * (W - L - R), Y = (v) => top + (1 - (Math.max(-3.2, Math.min(3.2, v)) + 3.2) / 6.4) * plotH;
    // the future
    ctx.fillStyle = "rgba(255,255,255,0.035)"; ctx.fillRect(X(N - 0.5), top - 6, W - R - X(N - 0.5), plotH + 12);
    if (inTruth) {
      const q = Math.min(1, (t - STEPS * FOLD_MS) / 1400), upto = Math.max(1, Math.round(q * H));
      ctx.fillStyle = "rgba(232,239,236,0.1)"; ctx.beginPath();
      for (let h = 0; h <= H; h++) { const sd = Math.sqrt(1 - m ** (2 * h)); ctx[h ? "lineTo" : "moveTo"](X(N - 1 + h), Y(m ** h * last + Z80 * sd)); }
      for (let h = H; h >= 0; h--) { const sd = Math.sqrt(1 - m ** (2 * h)); ctx.lineTo(X(N - 1 + h), Y(m ** h * last - Z80 * sd)); }
      ctx.fill();
      ctx.strokeStyle = ACC; ctx.lineWidth = 2.2; ctx.beginPath(); for (let h = 1; h <= H; h++) ctx[h > 1 ? "lineTo" : "moveTo"](X(N - 1 + h), Y(pAll(N - 1 + h))); ctx.stroke();
      ctx.strokeStyle = INK; ctx.lineWidth = 1.4; ctx.beginPath(); for (let h = 0; h <= upto; h++) ctx[h ? "lineTo" : "moveTo"](X(N - 1 + h), Y(future[h])); ctx.stroke();
    }
    // the series and this fold's roles
    ctx.strokeStyle = FAINT; ctx.lineWidth = 1; ctx.beginPath(); for (let i = 0; i < N; i++) ctx[i ? "lineTo" : "moveTo"](X(i), Y(S.y[i])); ctx.stroke();
    const role = fit ? fit.role : null, r = W > 520 ? 2.1 : 1.7;
    for (let i = 0; i < N; i++) {
      const ro = role ? role[i] : 1; if (ro === 2) continue;
      ctx.fillStyle = ro === 1 ? TRAIN : "#34443f"; ctx.globalAlpha = fade * (ro === 1 ? 0.85 : 0.5);
      ctx.beginPath(); ctx.arc(X(i), Y(S.y[i]), r, 0, 2 * Math.PI); ctx.fill();
    }
    ctx.globalAlpha = fade;
    if (fit) {
      const test = lane.folds[fi].test;
      ctx.strokeStyle = "rgba(255,210,122,0.5)"; ctx.lineWidth = 1;
      for (const i of test) { ctx.beginPath(); ctx.moveTo(X(i), Y(S.y[i])); ctx.lineTo(X(i), Y(fit.p(i))); ctx.stroke(); }
      ctx.strokeStyle = ACC; ctx.lineWidth = 2;
      if (lane === lanes[1]) { ctx.beginPath(); test.forEach((i, j) => ctx[j ? "lineTo" : "moveTo"](X(i), Y(fit.p(i)))); ctx.stroke(); }
      else for (const i of test) { ctx.beginPath(); ctx.moveTo(X(i) - 3, Y(fit.p(i))); ctx.lineTo(X(i) + 3, Y(fit.p(i))); ctx.stroke(); }
      ctx.strokeStyle = AMB; ctx.lineWidth = 1.4;
      for (const i of test) { ctx.beginPath(); ctx.arc(X(i), Y(S.y[i]), r + 1.3, 0, 2 * Math.PI); ctx.stroke(); }
    }
    // the two lanes of folds
    const laneTop = top + plotH + 26;
    lanes.forEach((ln, li) => {
      const y0 = laneTop + li * laneH, active = lane === ln;
      ctx.fillStyle = active ? INK : "#73847f"; ctx.font = '10px "IBM Plex Mono", ui-monospace, monospace'; ctx.fillText(ln.name, L, y0 - 5);
      ln.folds.forEach((f, k) => {
        const on = active && k === fi, cw = (W - L - R) / span, ro = ln.fits[k].role;
        ctx.globalAlpha = fade * (on ? 1 : active ? 0.45 : 0.3);
        let i = 0; while (i < N) { let j = i; while (j + 1 < N && ro[j + 1] === ro[i]) j++; ctx.fillStyle = CELL[ro[i]]; ctx.fillRect(L + i * cw, y0 + k * (RH + RG), (j - i + 1) * cw, RH); i = j + 1; }
      });
      ctx.globalAlpha = fade;
    });
    // readouts
    const done0 = inTruth || step >= 5, done1 = inTruth;
    if (hud.phase) hud.phase.textContent = inTruth ? "For real: the next 20 days" : `${lane.name} · fold ${fi + 1} of 5`;
    if (hud.est) {
      const line = (label, v, col) => `<span style="color:${col}">${label}</span> <b>${v}</b>`;
      const so = (ln, done, k) => done ? ln.score.toFixed(2) : k > 0 ? Math.sqrt(ln.fits.slice(0, k).reduce((s, q) => s + q.miss * q.miss, 0) / k).toFixed(2) : "–";
      hud.est.innerHTML = [line("Shuffled says", so(lanes[0], done0, step < 5 ? fi + 1 : 5), AMB),
        line("Past → future says", step >= 5 || inTruth ? so(lanes[1], done1, step >= 5 && !inTruth ? fi + 1 : 5) : "–", ACC),
        line("The truth", inTruth ? truth.toFixed(2) : "–", INK)].join("<br>");
    }
  }

  let t = 0, speed = 1, target = 1, last0 = 0, raf = 0, onScreen = true, phase = "run", hold = 0, fade = 1;
  function tick(now) {
    raf = 0; const dt = Math.min(50, last0 ? now - last0 : 16); last0 = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 300));
    if (phase === "run") { t = Math.min(T_ALL, t + dt * speed); if (t >= T_ALL) { phase = "out"; } }
    else if (phase === "out") { fade = Math.max(0, fade - dt / 450); if (!fade) { t = 0; phase = "in"; } }
    else { fade = Math.min(1, fade + dt / 450); if (fade === 1) phase = "run"; }
    draw(t, fade); schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }
  new ResizeObserver(() => { if (layout()) draw(t, fade); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last0 = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (target = 2.2));
  hoverTarget.addEventListener("pointerleave", () => (target = 1));
  layout();
  if (reducedMotion) { t = T_ALL - 1; draw(t); } else schedule();
  return {};
}
