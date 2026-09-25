// The Learn hub's card for the boosted-trees lesson: the lesson's model training, live.
//
// Every regency is a dot where it is. At tree 0 all of them are the same colour -- the
// national average, the best guess with no clues. Each frame adds trees, and the dots
// move toward the model's guess for them, until the map carries the pattern. The model
// is the lesson's own (gbm.js, the case's settings) on every regency, so this is fitting,
// not testing, and the card says so; the lesson is where the testing happens.
//
// The first pass trains for real, in slices; later passes replay what it recorded.

import { makeBins, growTree, leafOf } from "./gbm.js";

const TREES = 600, LR = 0.03, LEAVES = 15, MIN_LEAF = 10;
const BB = { w: 94.6, e: 141.2, n: 6.3, s: -11.2 };
const AMBER = ["#3b3122", "#66501f", "#98702a", "#c99135", "#efb64f", "#ffdc98", "#fff3d6"];
const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const STOPS = AMBER.map(hex);
// the lesson's colour scale: 3% to 30%, eased so the crowded middle spreads out
function colour(v) {
  const t = Math.pow(Math.min(1, Math.max(0, (v - 3) / 27)), 0.72) * (STOPS.length - 1);
  const k = Math.min(STOPS.length - 2, Math.floor(t)), f = t - k, a = STOPS[k], b = STOPS[k + 1];
  return `rgb(${Math.round(a[0] + (b[0] - a[0]) * f)},${Math.round(a[1] + (b[1] - a[1]) * f)},${Math.round(a[2] + (b[2] - a[2]) * f)})`;
}

export function mountCardTrees(view, { data, coast, reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const rows = data.rows, n = rows.length, F = data.features.length;
  const X = new Float64Array(n * F), y = new Float64Array(n);
  rows.forEach((r, i) => { y[i] = r[5]; r[6].forEach((v, f) => (X[i * F + f] = v === null ? NaN : v)); });
  const ds = makeBins(X, n, F, 63);
  let ybar = 0; for (let i = 0; i < n; i++) ybar += y[i]; ybar /= n;

  // the recording: every regency's guess after t trees, and the typical miss
  const hist = new Float32Array((TREES + 1) * n), miss = new Float64Array(TREES + 1);
  const pred = new Float64Array(n).fill(ybar), resid = new Float64Array(n);
  const all = Int32Array.from({ length: n }, (_, i) => i), on = new Uint8Array(F).fill(1);
  const score = (t) => { let s = 0; for (let i = 0; i < n; i++) { hist[t * n + i] = pred[i]; s += (y[i] - pred[i]) ** 2; } miss[t] = Math.sqrt(s / n); };
  score(0);
  let trained = 0;
  function trainSome(ms) {
    const t0 = performance.now();
    while (trained < TREES && performance.now() - t0 < ms) {
      for (let i = 0; i < n; i++) resid[i] = y[i] - pred[i];
      const T = growTree(ds, resid, all, { leaves: LEAVES, minLeaf: MIN_LEAF, featOn: on });
      for (let i = 0; i < n; i++) pred[i] += LR * T.value[leafOf(T, ds.bins, F, i)];
      score(++trained);
    }
  }

  // ── drawing ──
  let W = 0, H = 0, dpr = 1, k = 1, ox = 0, oy = 0;
  const bg = document.createElement("canvas");
  function layout() {
    const r = view.getBoundingClientRect(); if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    const mw = BB.e - BB.w, mh = BB.n - BB.s, pad = 26;
    k = Math.min((W - 2 * pad) / mw, (H - 2 * pad - 30) / mh);
    ox = (W - mw * k) / 2; oy = (H - mh * k) / 2 + 6;
    bg.width = canvas.width; bg.height = canvas.height;
    const b = bg.getContext("2d"); b.scale(dpr, dpr);
    const g = b.createRadialGradient(W * 0.45, H * 0.45, 0, W * 0.45, H * 0.45, Math.max(W, H) * 0.75);
    g.addColorStop(0, "#0f1b1d"); g.addColorStop(1, "#060909");
    b.fillStyle = g; b.fillRect(0, 0, W, H);
    b.fillStyle = "#0f1c1e"; b.strokeStyle = "#22322f"; b.lineWidth = 0.7;
    for (const ring of coast) {
      b.beginPath();
      ring.forEach(([lo, la], j) => { const x = ox + (lo - BB.w) * k, yy = oy + (BB.n - la) * k; j ? b.lineTo(x, yy) : b.moveTo(x, yy); });
      b.closePath(); b.fill(); b.stroke();
    }
    return true;
  }
  const PX = rows.map((r) => r[3]), PY = rows.map((r) => r[4]);
  function draw(t, fade = 1) {
    if (!W) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(bg, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const r = Math.max(1.8, Math.min(3.4, k * 0.2));
    const t0 = Math.floor(t), f = t - t0, t1 = Math.min(TREES, t0 + 1);
    ctx.globalAlpha = fade;
    for (let i = 0; i < n; i++) {
      const v = hist[t0 * n + i] + (hist[t1 * n + i] - hist[t0 * n + i]) * f;
      ctx.fillStyle = colour(v);
      ctx.beginPath(); ctx.arc(ox + (PX[i] - BB.w) * k, oy + (BB.n - PY[i]) * k, r, 0, 2 * Math.PI); ctx.fill();
    }
    // the typical miss, shrinking, as a line along the bottom
    const x0 = 18, x1 = Math.min(W - 18, 18 + 170), yb = H - 20, ht = 22, top = miss[0];
    ctx.strokeStyle = "rgba(155,170,165,0.35)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x0, yb); ctx.lineTo(x1, yb); ctx.stroke();
    ctx.strokeStyle = "#4FD8C0"; ctx.lineWidth = 1.6; ctx.beginPath();
    for (let j = 0; j <= t0; j += 3) { const x = x0 + (j / TREES) * (x1 - x0), yy = yb - (miss[j] / top) * ht; j ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); }
    ctx.stroke();
    ctx.globalAlpha = 1;
    if (hud.tree) hud.tree.textContent = String(t0);
    if (hud.miss) hud.miss.textContent = miss[t0].toFixed(1);
  }

  // ── running ──
  let t = 0, speed = 60, target = 60, last = 0, raf = 0, onScreen = true, hold = 0, fade = 1, phase = "grow";
  function tick(now) {
    raf = 0;
    const dt = Math.min(50, last ? now - last : 16); last = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 300));
    if (trained < TREES) trainSome(6);
    if (phase === "grow") {
      // trees per second: quick at first, when each tree changes a lot, then steady
      t = Math.min(trained, TREES, t + (dt / 1000) * speed * (t < 40 ? 0.35 : 1));
      if (t >= TREES) { phase = "hold"; hold = 0; }
    } else if (phase === "hold") {
      hold += dt; if (hold > 2600) phase = "out";
    } else if (phase === "out") {
      fade = Math.max(0, fade - dt / 500);
      if (fade === 0) { t = 0; phase = "in"; }
    } else if (phase === "in") {
      fade = Math.min(1, fade + dt / 500);
      if (fade === 1) phase = "grow";
    }
    draw(t, fade);
    schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }

  new ResizeObserver(() => { if (layout()) draw(t, fade); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (target = 240));
  hoverTarget.addEventListener("pointerleave", () => (target = 60));
  hoverTarget.addEventListener("focusin", () => (target = 240));
  hoverTarget.addEventListener("focusout", () => (target = 60));

  layout();
  if (reducedMotion) {
    // one still: the finished model, trained in slices so the page stays responsive
    const step = () => { trainSome(12); if (trained < TREES) setTimeout(step, 0); else { t = TREES; draw(t); } };
    draw(0); step();
  } else schedule();
  return {};
}
