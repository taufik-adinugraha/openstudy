// The small player behind every animation on the technical pages (/learn/<lesson>/technical/).
//
// An animation here is a list of numbered frames and a function that draws any position in
// it; the numbers it shows come from the lesson's own engine, never from this file. The
// player adds what every one of them needs: a canvas that follows its box, play / pause,
// one-step and start-again buttons, optional choices (a filter, a speed), a line of text
// that says in words what the current frame shows, and good manners: it runs only while on
// screen, and for a reader who asked for less motion it starts still, on its last frame.
//
//   player(figure, { frames, fps, draw(ctx, W, H, pos), read(pos), segs, onFrame, onRestart })

export const COL = { blue: "#62aefc", orange: "#f0a35e", acc: "#4FD8C0", ink: "#E8EFEC", muted: "#9BAAA5", faint: "#73847f",
  amber: "#FFD27A", bg: "#0a1012", cell: "#10171a", rule: "#1e2926", grid: "#2c3a36", train: "#3f5f58", test: "#d9b35f", gap: "#8a4f47" };
const rgb = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const DARK = rgb(COL.cell), B = rgb("#2f6fa8"), O = rgb("#a5621f"), T = rgb(COL.acc), PALE = rgb("#e9fff9");
const css = (c) => `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})`;
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
// v from -1 (blue: takes away) through 0 (dark) to 1 (orange: adds), as on the lessons
export const divColor = (v) => css(lerp(DARK, v < 0 ? B : O, Math.min(1, Math.abs(v)) ** 0.8));
// v from 0 (dark) to 1 (bright): how strongly a unit fires
export const seqColor = (v) => { const t = Math.max(0, Math.min(1, v)) ** 0.75; return css(t < 0.7 ? lerp(DARK, T, t / 0.7) : lerp(T, PALE, (t - 0.7) / 0.3)); };
export const inkColor = (v) => css(lerp(DARK, rgb(COL.ink), Math.max(0, Math.min(1, v))));

let FONT = null;
export function text(ctx, s, x, y, { color = COL.muted, align = "left", size = 11, weight = 400, base = "alphabetic" } = {}) {
  FONT ??= getComputedStyle(document.documentElement).getPropertyValue("--sans").trim() || "sans-serif";
  ctx.font = `${weight} ${size}px ${FONT}`; ctx.fillStyle = color; ctx.textAlign = align; ctx.textBaseline = base; ctx.fillText(s, x, y);
}
// a grid of n x n cells in the square (x, y, s), each filled by colour(i) for i = row * n + col
export function grid(ctx, x, y, s, n, colour, upTo = n * n) {
  const c = s / n, gapless = c < 5 ? 0 : 0.5;
  for (let i = 0; i < upTo; i++) { ctx.fillStyle = colour(i); ctx.fillRect(x + (i % n) * c, y + Math.floor(i / n) * c, c - gapless, c - gapless); }
}
export function box(ctx, x, y, w, h, color = COL.amber, width = 1.5) { ctx.strokeStyle = color; ctx.lineWidth = width; ctx.strokeRect(x, y, w, h); }

export function player(fig, opts) {
  const o = { frames: 100, fps: 12, hold: 1800, loop: true, aspect: 2.4, minHeight: 200, segs: [], ...opts };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const el = (tag, cls, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; parent?.append(e); return e; };
  const view = el("div", "anim-view"), bar = el("div", "anim-bar"), read = el("p", "anim-read");
  fig.prepend(view, bar, read);
  const canvas = el("canvas", "", view), ctx = canvas.getContext("2d");
  canvas.setAttribute("role", "img"); if (o.label) canvas.setAttribute("aria-label", o.label);
  read.setAttribute("aria-live", "off");
  const btn = (label, title) => { const b = el("button", "anim-btn", bar); b.type = "button"; b.textContent = label; if (title) b.title = title; return b; };
  const bPlay = btn("❚❚"), bStep = btn("Step", "One step forward"), bAgain = btn("Again", "Start again");
  bPlay.classList.add("play");
  const segEls = {};
  for (const s of o.segs) {
    const g = el("div", "anim-grp", bar); el("span", "anim-lbl", g).textContent = s.label;
    const seg = el("div", "seg", g); seg.setAttribute("role", "radiogroup"); seg.setAttribute("aria-label", s.label); segEls[s.label] = seg;
    for (const op of s.options) {
      const b = el("button", "", seg); b.type = "button"; b.setAttribute("role", "radio"); b.textContent = op.label ?? op.v; b.dataset.v = op.v;
      b.setAttribute("aria-checked", String(op.v === s.value));
      b.addEventListener("click", () => { seg.querySelectorAll("button").forEach((x) => x.setAttribute("aria-checked", String(x === b))); s.value = op.v; s.onChange(op.v); });
    }
  }

  let pos = 0, whole = 0, playing = !reduced, held = 0, last = 0, raf = 0, visible = false, W = 0, H = 0, dpr = 1, shown = null, dirty = true;
  const fps = () => (typeof o.fps === "function" ? o.fps(pos) : o.fps);
  function size() {
    const w = view.clientWidth; if (w < 20) return false;
    const a = typeof o.aspect === "function" ? o.aspect(w) : o.aspect;
    W = w; H = Math.max(o.minHeight, Math.round(w / a)); dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.style.height = `${H}px`; canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    return true;
  }
  function crossed() { while (whole < Math.floor(pos)) { whole++; o.onFrame?.(whole); } }
  function paint() {
    if (!W && !size()) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    o.draw(ctx, W, H, pos);
    const html = o.read?.(pos) ?? ""; if (html !== shown) read.innerHTML = shown = html;
    bPlay.textContent = playing ? "❚❚" : "▶"; bPlay.setAttribute("aria-label", playing ? "Pause" : "Play");
    dirty = false;
  }
  function tick(now) {
    raf = 0; const dt = Math.min(120, last ? now - last : 16); last = now;
    if (playing) {
      if (pos < o.frames) { pos = Math.min(o.frames, pos + (dt / 1000) * fps()); crossed(); }
      else if (o.loop) { held += dt; if (held > o.hold) { held = 0; o.onEnd?.(); restart(false); } }
      else playing = false;
    }
    paint(); schedule();
  }
  function schedule() { if (!raf && visible && !document.hidden && (playing || dirty)) { raf = requestAnimationFrame(tick); } else if (!playing) last = 0; }
  function restart(play = true) { pos = 0; whole = 0; held = 0; o.onRestart?.(); if (play) playing = true; dirty = true; last = 0; schedule(); }
  bPlay.addEventListener("click", () => { if (!playing && pos >= o.frames && Number.isFinite(o.frames)) restart(); else { playing = !playing; last = 0; dirty = true; schedule(); } });
  bStep.addEventListener("click", () => {
    playing = false;
    if (pos >= o.frames) { o.onEnd?.(); restart(false); } else { pos = Math.min(o.frames, o.next ? o.next(pos) : Math.floor(pos) + 1); crossed(); }
    dirty = true; schedule();
  });
  bAgain.addEventListener("click", () => restart());
  new ResizeObserver(() => { if (size()) { dirty = true; schedule(); } }).observe(view);
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; last = 0; schedule(); }, { rootMargin: "80px" }).observe(fig);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  // a reader who asked for less motion sees the finished picture, and can step or play from there
  if (reduced && Number.isFinite(o.frames)) { o.onRestart?.(); pos = o.frames; crossed(); } else o.onRestart?.();
  return {
    restart, repaint() { dirty = true; schedule(); },
    set(next) { Object.assign(o, next); },
    setSeg(label, v) { segEls[label]?.querySelectorAll("button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.v === String(v)))); },
    finish() { if (Number.isFinite(o.frames)) { pos = o.frames; crossed(); } dirty = true; schedule(); },
    get pos() { return pos; }, get playing() { return playing; },
  };
}

// A walk: one figure, several stages played in turn, each one step of a method (how one layer
// becomes the next, one question of a tree, one fold of a test). A row of buttons jumps to any
// stage, and whatever in the figure carries data-stage="<key>" (its formula) shows only with
// its stage. stages: [{ key, name, frames, fps, draw, read, onRestart, onFrame, next, hold, then }]
// where frames may be a function, and `then` names the stage that follows (default: the next).
export function walk(fig, stages, { segs = [], label, stepLabel = "Step" } = {}) {
  let cur = 0;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const parts = [...fig.querySelectorAll("[data-stage]")];
  const of = (st) => ({ frames: typeof st.frames === "function" ? st.frames() : st.frames, fps: st.fps ?? 12, draw: st.draw, read: st.read,
    next: st.next, onFrame: st.onFrame, onRestart: st.onRestart, hold: st.hold ?? 1500 });
  const show = () => { for (const e of parts) e.hidden = e.dataset.stage !== stages[cur].key; p?.setSeg(stepLabel, cur); };
  const stageSeg = { label: stepLabel, options: stages.map((st, i) => ({ v: i, label: st.name })), value: 0, onChange: (v) => go(+v) };
  const p = player(fig, { ...of(stages[0]), segs: [stageSeg, ...segs], loop: true, label,
    onEnd: () => { const t = stages[cur].then; cur = t ? stages.findIndex((st) => st.key === t) : (cur + 1) % stages.length; p.set(of(stages[cur])); show(); } });
  function go(i, play = true) { cur = i; p.set(of(stages[cur])); show(); p.restart(play && !reduced); if (reduced) p.finish(); }
  show();
  return { go, player: p, get stage() { return stages[cur].key; }, refresh() { p.set(of(stages[cur])); p.repaint(); } };
}
