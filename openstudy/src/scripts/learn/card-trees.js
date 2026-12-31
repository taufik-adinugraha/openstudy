// The Learn hub's card for the trees lesson: a boosted-tree model learning two moons.
//
// Made-up points (toydata.js), the lesson's own engine (gbm.js) at LightGBM's default
// settings. Each frame shows the model after a few more trees: the background is its guess
// for every spot, the line where it changes its mind. The first pass trains for real, in
// slices; later passes replay what it recorded.

import { makeBins, binOf, leafBoxes, boost } from "./gbm.js";
import { makePoints } from "./toydata.js";

const TREES = 150;
const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const DARK = hex("#10171a"), CB = hex("#1d4a73"), CO = hex("#6b3f16");
const sigmoid = (z) => 1 / (1 + Math.exp(-z));

export function mountCardTrees(view, { reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const D = makePoints("moons", { n: 500, noise: 0.08, seed: 1 });
  const ds = makeBins(D.X, D.n, 2, 64, D.train);
  const nx = ds.nb[0], ny = ds.nb[1], nc = nx * ny;
  const frames = [];                                 // the guess in every cell, after t trees
  let acc = [], trained = 0, cur = null;
  boost(ds, D.y, { objective: "binary", lr: 0.1, leaves: 31, minLeaf: 20, trees: TREES, train: D.train, test: D.test, sliceMs: 5 }, {
    onTree: (T, t, st) => {
      if (!cur) { cur = new Float64Array(nc).fill(st.base); frames.push(Float32Array.from(cur)); }
      for (const [leaf, b] of leafBoxes(T, ds.nb)) for (let by = b[1][0]; by <= b[1][1]; by++) for (let bx = b[0][0]; bx <= b[0][1]; bx++) cur[(by - 1) * nx + bx - 1] += T.value[leaf];
      frames.push(Float32Array.from(cur)); trained = t; acc = st.testAcc;
    },
  });

  let W = 0, H = 0, dpr = 1, S = 0, ox = 0, oy = 0, colB = null, rowB = null, R = 0;
  const img = document.createElement("canvas"), ictx = img.getContext("2d");
  function layout() {
    const r = view.getBoundingClientRect(); if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    S = Math.min(W - 40, H - 70); ox = (W - S) / 2; oy = (H - S) / 2 + 4;
    R = Math.min(360, Math.round(S * dpr)); img.width = img.height = R;
    colB = new Int32Array(R); rowB = new Int32Array(R);
    for (let p = 0; p < R; p++) { colB[p] = binOf(ds.edges[0], (p + 0.5) / R); rowB[p] = binOf(ds.edges[1], 1 - (p + 0.5) / R); }
    return true;
  }
  function draw(t, fade = 1) {
    if (!W || !frames.length) return;
    const f = frames[Math.min(Math.floor(t), frames.length - 1)];
    const id = ictx.createImageData(R, R), d = id.data;
    const cols = new Uint8ClampedArray(nc * 3);
    for (let k = 0; k < nc; k++) {
      const p = sigmoid(f[k]), q = Math.min(1, Math.abs(p - 0.5) * 2) ** 0.8, c = p < 0.5 ? CB : CO;
      cols[k * 3] = DARK[0] + (c[0] - DARK[0]) * q; cols[k * 3 + 1] = DARK[1] + (c[1] - DARK[1]) * q; cols[k * 3 + 2] = DARK[2] + (c[2] - DARK[2]) * q;
    }
    let o = 0;
    for (let py = 0; py < R; py++) { const rb = (rowB[py] - 1) * nx; for (let px = 0; px < R; px++) { const k = (rb + colB[px] - 1) * 3; d[o] = cols[k]; d[o + 1] = cols[k + 1]; d[o + 2] = cols[k + 2]; d[o + 3] = 255; o += 4; } }
    ictx.putImageData(id, 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = "#06161C"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.globalAlpha = fade;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(img, ox, oy, S, S);
    // where the model changes its mind
    const ex = ds.edges[0], ey = ds.edges[1], X = (v) => ox + v * S, Y = (v) => oy + (1 - v) * S;
    const lo = (e, b) => (b <= 1 ? 0 : e[b - 2]), hi = (e, b, n) => (b >= n ? 1 : e[b - 1]);
    ctx.strokeStyle = "rgba(232,239,236,0.85)"; ctx.lineWidth = 1.3; ctx.beginPath();
    for (let by = 1; by <= ny; by++) for (let bx = 1; bx <= nx; bx++) {
      const a = f[(by - 1) * nx + bx - 1] > 0;
      if (bx < nx && a !== f[(by - 1) * nx + bx] > 0) { const x = X(ex[bx - 1]); ctx.moveTo(x, Y(lo(ey, by))); ctx.lineTo(x, Y(hi(ey, by, ny))); }
      if (by < ny && a !== f[by * nx + bx - 1] > 0) { const yv = Y(ey[by - 1]); ctx.moveTo(X(lo(ex, bx)), yv); ctx.lineTo(X(hi(ex, bx, nx)), yv); }
    }
    ctx.stroke();
    const r = S > 300 ? 2.8 : 2.2;
    for (const i of D.train) { ctx.fillStyle = D.y[i] > 0.5 ? "#f0a35e" : "#62aefc"; ctx.beginPath(); ctx.arc(X(D.X[i * 2]), Y(D.X[i * 2 + 1]), r, 0, 2 * Math.PI); ctx.fill(); }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = "#1e2926"; ctx.lineWidth = 1; ctx.strokeRect(ox + 0.5, oy + 0.5, S - 1, S - 1);
    const k = Math.min(Math.floor(t), trained);
    if (hud.tree) hud.tree.textContent = String(k);
    if (hud.acc) hud.acc.textContent = k > 0 && acc[k] ? `${Math.round(acc[k] * 100)}%` : "–";
  }

  let t = 0, speed = 14, target = 14, last = 0, raf = 0, onScreen = true, phase = "grow", hold = 0, fade = 1;
  function tick(now) {
    raf = 0;
    const dt = Math.min(50, last ? now - last : 16); last = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 300));
    if (phase === "grow") { t = Math.min(trained, t + (dt / 1000) * speed * (t < 20 ? 0.45 : 1)); if (t >= TREES) { phase = "hold"; hold = 0; } }
    else if (phase === "hold") { hold += dt; if (hold > 2400) phase = "out"; }
    else if (phase === "out") { fade = Math.max(0, fade - dt / 450); if (!fade) { t = 0; phase = "in"; } }
    else { fade = Math.min(1, fade + dt / 450); if (fade === 1) phase = "grow"; }
    draw(t, fade);
    schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }
  new ResizeObserver(() => { if (layout()) draw(t, fade); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (target = 45));
  hoverTarget.addEventListener("pointerleave", () => (target = 14));
  layout();
  if (reducedMotion) { const wait = () => (trained >= TREES ? draw(TREES) : setTimeout(wait, 50)); wait(); }
  else schedule();
  return {};
}
