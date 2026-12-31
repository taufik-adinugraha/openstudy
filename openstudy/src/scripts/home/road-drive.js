// Driving by a push in a direction (the owner, 31 December 2026: "once scrolled let it drive/move to destination, dont stop midway.
// so the scroll is more like trigger to go to which direction"; and "i scroll down, the car moves forward" felt wrong).
//
//   const drive = makeDrive({ stops: 5, start: 0, onGo, onNudge });      // drive.step(dt) moves it and returns q
//   const off = listen(drive, { active });                              // scroll, swipe and keys; off() removes them
//
// SCROLLING UP DRIVES FORWARD, scrolling down goes back: FORWARD below is the only place that says so. One push is one whole
// journey to the next stop; while the car is on its way more pushes in the same direction are ignored, and a push the other way
// turns it round. A trackpad goes on sending movement after the fingers have left it, so what follows a push without a pause
// belongs to that push.
export const FORWARD = -1;                                    // the sign of a wheel's deltaY that means forward: scrolling up
const TIME = 3.6, MORE = 0.9, LONGEST = 6.5;                  // seconds: one stop, each further one, and the most

export function makeDrive({ stops, start = 0, onGo, onNudge }) {
  let q = start, to = start, T = 0, t = 0, c = null, bump = 0, lean = 0;
  const drive = {
    wake: null, get q() { return q; }, get to() { return to; }, get moving() { return c !== null || lean > 0; }, get driving() { return c !== null; },
    go(i, secs) {                                             // to a stop, from wherever the car is and however fast it goes
      i = Math.max(0, Math.min(stops - 1, i)); if (i === to && (c || q === i)) return false;
      const v = c ? drive.speed : 0, far = Math.abs(i - q); to = i; T = secs ?? Math.min(LONGEST, TIME * Math.min(1, 0.45 + 0.55 * far) + MORE * Math.max(0, far - 1)); t = 0; lean = 0;
      const D = i - q, b = v * T; c = [q, b, 0, 10 * D - 6 * b, -15 * D + 8 * b, 6 * D - 3 * b];        // the smoothest way there: no jolt at either end
      onGo?.(i); drive.wake?.(); return true;
    },
    push(s) {                                                 // s +1 forward, -1 back
      if (c) { if (s === Math.sign(to - c[0]) || to === c[0]) return false; return drive.go(s > 0 ? Math.ceil(q) : Math.floor(q)); }
      if (to + s < 0 || to + s > stops - 1) { bump = s; lean = 0.7; onNudge?.(s); drive.wake?.(); return false; }
      return drive.go(to + s);
    },
    put(i) { q = to = Math.max(0, Math.min(stops - 1, i)); c = null; lean = 0; drive.wake?.(); },
    get speed() { if (!c) return 0; const u = t / T; return (c[1] + 3 * c[3] * u ** 2 + 4 * c[4] * u ** 3 + 5 * c[5] * u ** 4) / T; },
    step(dt) {
      if (c) { t += dt; const u = t / T; if (u >= 1) { q = to; c = null; } else q = c[0] + c[1] * u + c[3] * u ** 3 + c[4] * u ** 4 + c[5] * u ** 5; }
      else if (lean > 0) { lean = Math.max(0, lean - dt); const u = 1 - lean / 0.7; q = to + (lean ? bump * 0.028 * Math.sin(Math.PI * u) * (1 - u) : 0); }          // nothing further that way: the car leans and comes back
      return q;
    },
  };
  return drive;
}

export function listen(drive, { active = () => true, root = window } = {}) {
  let sum = 0, when = -1e9, across = -1e9, spent = false, size = 0, touch = null;
  // something under the pointer that can still scroll that way itself (the assistant's answers, a panel taller than the screen) keeps its scroll
  const own = (el, dy) => { for (; el && el !== document.body && el.nodeType === 1; el = el.parentElement) { if (el.matches("dialog, [data-own-scroll], textarea, select, input")) return true; const o = getComputedStyle(el).overflowY; if ((o === "auto" || o === "scroll") && el.scrollHeight > el.clientHeight + 2 && (dy < 0 ? el.scrollTop > 1 : el.scrollTop + el.clientHeight < el.scrollHeight - 1)) return true; } return false; };
  const wheel = (e) => {
    if (!active() || e.ctrlKey || e.metaKey) return; if (own(e.target, e.deltaY)) { when = e.timeStamp; spent = true; return; } e.preventDefault();
    // sideways is not the car's (it turns the wall at the road's end); fingers that move sideways also waver up and down a little
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { if (Math.abs(e.deltaX) >= 4) across = e.timeStamp; return; } if (e.timeStamp - across < 160 && Math.abs(e.deltaY) < 3 * Math.abs(e.deltaX) + 8) return;
    const dy = e.deltaY * (e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? 400 : 1), a = Math.abs(dy), now = e.timeStamp;
    // a new push: after a pause, the other way, or clearly harder than the fading end of the last one. A short pause in which the
    // movement only went on fading is a busy moment of the machine's, not a lifted finger
    const gap = now - when, fading = spent && a < 60 && a <= size * 1.05 && Math.sign(dy) === Math.sign(sum);
    if (gap > 700 || (gap > 170 && !fading) || (sum && Math.sign(dy) !== Math.sign(sum) && a > 3) || (spent && a > 30 && a > 2.2 * size)) { sum = 0; spent = false; size = 0; }
    when = now; size = size ? size * 0.7 + a * 0.3 : a; sum += dy; if (!spent && Math.abs(sum) > 7) { spent = true; drive.push(Math.sign(sum) === FORWARD ? 1 : -1); }
  };
  const down = (e) => { touch = active() && e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY, el: e.target, done: false } : null; };
  const move = (e) => {
    if (!touch || e.touches.length !== 1) { touch = null; return; } const dx = e.touches[0].clientX - touch.x, dy = e.touches[0].clientY - touch.y;     // (a finger moving down pulls the page down: a scroll up)
    if (touch.own === undefined) { if (Math.hypot(dx, dy) < 6) return; touch.own = Math.abs(dx) > Math.abs(dy) || own(touch.el, -dy); } if (touch.own) return;
    if (e.cancelable) e.preventDefault(); if (!touch.done && Math.abs(dy) > 34) { touch.done = true; drive.push(Math.sign(-dy) === FORWARD ? 1 : -1); }
  };
  const key = (e) => {
    if (!active() || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.("input, textarea, select, dialog, [contenteditable], [data-own-scroll]")) return; const k = e.key;
    if (k === " " && e.target.closest?.("button, a, summary")) return;
    if (k === "ArrowUp" || k === "PageUp" || (k === " " && !e.shiftKey)) { e.preventDefault(); if (!e.repeat) drive.push(1); } else if (k === "ArrowDown" || k === "PageDown" || k === " ") { e.preventDefault(); if (!e.repeat) drive.push(-1); }
    else if (k === "Home") { e.preventDefault(); drive.go(0); } else if (k === "End") { e.preventDefault(); drive.go(1e9); }
  };
  root.addEventListener("wheel", wheel, { passive: false }); root.addEventListener("touchstart", down, { passive: true }); root.addEventListener("touchmove", move, { passive: false }); root.addEventListener("keydown", key);
  return () => { root.removeEventListener("wheel", wheel); root.removeEventListener("touchstart", down); root.removeEventListener("touchmove", move); root.removeEventListener("keydown", key); };
}
