// The Learn hub's card for the networks lesson: a small neural network learning a circle.
//
// Made-up points (toydata.js), the lesson's own network (mlp.js): two inputs, two middle
// layers of six, one answer. Each frame is one more round of training: the background is
// its guess for every spot, smooth where the trees lesson's is a staircase, and the
// diagram on the right shows its weights thickening as it learns. The first pass trains
// for real; later passes replay what it recorded.

import { makeNet, forward, evaluate, centred, centre, makeAdam, adamStep } from "./mlp.js";
import { makePoints } from "./toydata.js";

const ROUNDS = 160, G = 48;
const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const DARK = hex("#10171a"), CB = hex("#1d4a73"), CO = hex("#6b3f16");

export function mountCardNetworks(view, { reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  const D = makePoints("circle", { n: 400, noise: 0.05, seed: 3 }), X = centred(D.X);
  const net = makeNet([2, 6, 6, 1], { act: "tanh", seed: 7 }), st = makeAdam(net);
  const frames = [];                                  // per round: the guess grid, the weights, the score
  const snap = () => {
    const g = new Float32Array(G * G);
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) g[j * G + i] = forward(net, centre((i + 0.5) / G), centre(1 - (j + 0.5) / G));
    frames.push({ g, W: net.W.map((w) => Float32Array.from(w)), acc: evaluate(net, X, D.y, D.test).acc });
  };
  snap();
  function trainSome(ms) { const t0 = performance.now(); while (frames.length <= ROUNDS && performance.now() - t0 < ms) { adamStep(net, st, X, D.y, D.train, 0.04); snap(); } }

  let W = 0, H = 0, dpr = 1, S = 0, ox = 0, oy = 0;
  const img = document.createElement("canvas"), ictx = img.getContext("2d");
  function layout() {
    const r = view.getBoundingClientRect(); if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    S = Math.min(H - 70, W * 0.52); ox = Math.max(18, W * 0.06); oy = (H - S) / 2 + 4;
    return true;
  }
  function draw(t, fade = 1) {
    if (!W || !frames.length) return;
    const f = frames[Math.min(Math.floor(t), frames.length - 1)];
    img.width = img.height = G; const id = ictx.createImageData(G, G), d = id.data;
    for (let k = 0; k < G * G; k++) {
      const p = f.g[k], q = Math.min(1, Math.abs(p - 0.5) * 2) ** 0.8, c = p < 0.5 ? CB : CO;
      d[k * 4] = DARK[0] + (c[0] - DARK[0]) * q; d[k * 4 + 1] = DARK[1] + (c[1] - DARK[1]) * q; d[k * 4 + 2] = DARK[2] + (c[2] - DARK[2]) * q; d[k * 4 + 3] = 255;
    }
    ictx.putImageData(id, 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#060909"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.globalAlpha = fade;
    ctx.imageSmoothingEnabled = true; ctx.drawImage(img, ox, oy, S, S);
    const r = S > 280 ? 2.6 : 2;
    for (const i of D.train) { ctx.fillStyle = D.y[i] > 0.5 ? "#f0a35e" : "#62aefc"; ctx.beginPath(); ctx.arc(ox + D.X[i * 2] * S, oy + (1 - D.X[i * 2 + 1]) * S, r, 0, 2 * Math.PI); ctx.fill(); }
    ctx.strokeStyle = "#1e2926"; ctx.lineWidth = 1; ctx.strokeRect(ox + 0.5, oy + 0.5, S - 1, S - 1);
    // the network, weights as lines
    const sizes = [2, 6, 6, 1], x0 = ox + S + 40, x1 = W - 30, cols = sizes.map((n, l) => Array.from({ length: n }, (_, j) => [x0 + (l / 3) * (x1 - x0), oy + S / 2 + (j - (n - 1) / 2) * Math.min(26, S / 7)]));
    let m = 1e-6; for (const w of f.W) for (const v of w) m = Math.max(m, Math.abs(v));
    for (let l = 1; l < 4; l++) for (let j = 0; j < sizes[l]; j++) for (let i = 0; i < sizes[l - 1]; i++) {
      const v = f.W[l - 1][j * sizes[l - 1] + i], a = cols[l - 1][i], b = cols[l][j];
      ctx.strokeStyle = v >= 0 ? `rgba(240,163,94,${0.2 + 0.6 * Math.abs(v) / m})` : `rgba(98,174,252,${0.2 + 0.6 * Math.abs(v) / m})`;
      ctx.lineWidth = 0.4 + 3 * Math.abs(v) / m; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    }
    for (const col of cols) for (const [x, y] of col) { ctx.fillStyle = "#0c1416"; ctx.strokeStyle = "#9BAAA5"; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(x, y, 6, 0, 2 * Math.PI); ctx.fill(); ctx.stroke(); }
    ctx.globalAlpha = 1;
    const k = Math.min(Math.floor(t), frames.length - 1);
    if (hud.round) hud.round.textContent = String(k);
    if (hud.acc) hud.acc.textContent = k > 0 ? `${Math.round(f.acc * 100)}%` : "–";
  }
  let t = 0, speed = 30, target = 30, last = 0, raf = 0, onScreen = true, phase = "grow", hold = 0, fade = 1;
  function tick(now) {
    raf = 0; const dt = Math.min(50, last ? now - last : 16); last = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 300));
    trainSome(5);
    if (phase === "grow") { t = Math.min(frames.length - 1, t + (dt / 1000) * speed * (t < 70 ? 0.55 : 1)); if (t >= ROUNDS) { phase = "hold"; hold = 0; } }
    else if (phase === "hold") { hold += dt; if (hold > 2400) phase = "out"; }
    else if (phase === "out") { fade = Math.max(0, fade - dt / 450); if (!fade) { t = 0; phase = "in"; } }
    else { fade = Math.min(1, fade + dt / 450); if (fade === 1) phase = "grow"; }
    draw(t, fade); schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }
  new ResizeObserver(() => { if (layout()) draw(t, fade); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (target = 90));
  hoverTarget.addEventListener("pointerleave", () => (target = 30));
  layout();
  if (reducedMotion) { const go = () => { trainSome(12); if (frames.length <= ROUNDS) setTimeout(go, 0); else draw(ROUNDS); }; go(); }
  else schedule();
  return {};
}
