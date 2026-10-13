// The Learn hub's card for the pictures lesson: a digit being written, the 28 x 28 picture
// the network receives, and its ten shares of certainty. The network is the lesson's own
// (cnn.js); each frame is one more piece of the stroke.
import { loadModel, forward, prepare, makeActs } from "./cnn.js";
import { DIGITS } from "./digit-strokes.js";
import MODEL from "../../data/digit-cnn.json";

const ORDER = [3, 7, 2, 9, 4, 0, 8, 5, 6, 1];
export function mountCardCnn(view, { reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas"); canvas.setAttribute("aria-hidden", "true"); view.prepend(canvas);
  const ctx = canvas.getContext("2d"); if (!ctx) return null;
  const M = loadModel(MODEL), A = makeActs(), X = new Float32Array(784);
  let W = 0, H = 0, dpr = 1, k = 0, t = 0, hold = 0, last = 0, raf = 0, onScreen = true, speed = 1;
  function layout() { const r = view.getBoundingClientRect(); if (r.width < 10) return false; dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); return true; }
  function draw() {
    const strokes = DIGITS[ORDER[k]], total = strokes.reduce((a, s) => a + s.length / 2, 0), upto = Math.floor(total * Math.min(1, t));
    let left = upto; const part = [];
    for (const s of strokes) { const n = Math.min(s.length / 2, left); if (n <= 0) break; part.push(s.slice(0, Math.max(2, n * 2))); left -= n; }
    prepare(part, X); forward(M, X, A);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#060909"; ctx.fillRect(0, 0, canvas.width, canvas.height); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const S = Math.min(H - 90, W * 0.42), ox = Math.max(18, W * 0.07), oy = (H - S) / 2;
    ctx.strokeStyle = "#1e2926"; ctx.strokeRect(ox + 0.5, oy + 0.5, S - 1, S - 1);
    ctx.lineCap = ctx.lineJoin = "round"; ctx.strokeStyle = "#E8EFEC"; ctx.lineWidth = Math.max(4, S * 0.06);
    for (const s of part) { ctx.beginPath(); ctx.moveTo(ox + s[0] * S, oy + s[1] * S); if (s.length === 2) ctx.lineTo(ox + s[0] * S + 0.1, oy + s[1] * S); for (let i = 2; i < s.length; i += 2) ctx.lineTo(ox + s[i] * S, oy + s[i + 1] * S); ctx.stroke(); }
    const bx = ox + S + 28, bw = W - bx - 28, bh = (S - 6) / 10;
    ctx.font = "11px ui-monospace, Menlo, monospace"; ctx.textBaseline = "middle";
    for (let d = 0; d < 10; d++) {
      const y = oy + d * (bh + 0.7), top = upto > 4 && d === A.best;
      ctx.fillStyle = top ? "#E8EFEC" : "#73847f"; ctx.fillText(String(d), bx, y + bh / 2);
      ctx.fillStyle = "#1c2a27"; ctx.fillRect(bx + 16, y + bh / 2 - 3, bw - 16, 6);
      ctx.fillStyle = top ? "#4FD8C0" : "#2f6f63"; ctx.fillRect(bx + 16, y + bh / 2 - 3, (bw - 16) * (upto > 4 ? A.prob[d] : 0), 6);
    }
    if (hud.digit) hud.digit.textContent = upto > 4 ? String(A.best) : "–";
    if (hud.sure) hud.sure.textContent = upto > 4 ? `${Math.round(A.prob[A.best] * 100)}%` : "–";
  }
  function tick(now) {
    raf = 0; const dt = Math.min(50, last ? now - last : 16); last = now;
    if (t < 1) t = Math.min(1, t + (dt / 1000) * 0.7 * speed); else { hold += dt; if (hold > 1500) { hold = 0; t = 0; k = (k + 1) % ORDER.length; } }
    draw(); schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }
  new ResizeObserver(() => { if (layout()) draw(); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (speed = 2)); hoverTarget.addEventListener("pointerleave", () => (speed = 1));
  layout(); if (reducedMotion) { t = 1; draw(); } else schedule();
  return {};
}
