// The wall of all studies at the end of the road (the owner, 31 December 2026: "the rest of the topics can be shown in the end of
// the road where we can show screen like ... 'show all videos'"; "our studies will grow over time, dont expect only 6").
//
//   const w = wall(root, { onPlace });      // root holds [data-wall] with its list, the finding tools and the count
//   w.place()    // { from, top, foot }: where the wall stands on the screen, in pixels, for the picture behind it (road.js)
//   w.open(yes)  // the covers arrive, or go;   w.dispose()
//
// The covers hang on the inside of a round wall, the reader in the middle of it. plan() decides how: as long as every cover can be
// seen at once at a size that reads well, the wall stands still; with more studies it takes more rows, and then it goes on past
// the edges of the screen and turns: by a sideways swipe or scroll, by dragging, by the two arrows and the arrow keys. From
// FIND studies on there are subjects to choose from and a field to search in. Up and down stay the car's (road-drive.js).
export const FIND = 9;                                        // so many studies before the finding tools are worth their place
const GAP = 1.07, LEAN = [1, 0.84, 0.78, 0.72];               // a cover's place is this much wider than the cover; more rows must win by this much
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

// n covers on a screen w wide, with room pixels of height. tall(width, look) is how high a cover of that width is; look 0 has its
// whole picture, 1 (from two rows on) a lower one, 2 a strip of it, for a screen with little height.
// -> { rows, cols, look, cover, high, gap, step, half, d, R, turns: "no" | "ends" | "round" }, step and half (what is seen each side) in radians
export function plan({ n, w, room, tall }) {
  const phone = w < 700, d = phone ? w * 1.5 : Math.max(900, w * 0.95), R = d * 1.02, half = Math.atan(w / 2 / d), least = phone ? 176 : 180, most = phone ? Math.min(300, w * 0.7) : 320;
  // the widest cover, no wider than c, of which r rows fit; 0 if none that reads well does (a narrower one is not always lower: its words take more lines)
  const widest = (r, look, c = most) => { for (c = Math.floor(Math.min(c, most)); c >= least; c -= 2) if (r * tall(c, look) + (r - 1) * Math.round(c * 0.08) <= room) return c; return 0; };
  const made = (rows, look, cover, turns) => ({ rows, cols: Math.ceil(n / rows), look, cover, high: tall(cover, look), gap: Math.round(cover * 0.08), step: (cover * GAP) / R, half, d, R, turns });
  const usual = (r) => (r > 1 ? 1 : 0), tries = [usual, () => 2];
  for (const look of tries) {                                  // every cover at once, if that leaves them large enough
    let best = null, score = 0;
    for (let r = 1; r <= 4; r++) { const cols = Math.ceil(n / r), c = widest(r, look(r), (2 * half * 0.97 * R) / (cols * GAP)); if (c * LEAN[r - 1] > score && (r === 1 || cols > 1 || phone)) { best = made(r, look(r), c, "no"); score = c * LEAN[r - 1]; } }
    if (best) return best;
  }
  let rows = 1, look = widest(1, 0) ? 0 : 2; for (const l of tries) if (rows === 1) for (let r = 2; r <= 4; r++) if (widest(r, l(r)) && Math.ceil(n / r) * least * GAP >= w * 0.9) { rows = r; look = l(r); }      // else as many rows as fit, while they still fill the screen
  const p = made(rows, look, widest(rows, look, phone ? most : 260) || least, "ends"); if (p.cols * p.step > 2 * p.half + 2.2 * p.step) p.turns = "round"; return p;
}
const plain = (s) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");

export function wall(root, { onPlace } = {}) {
  const $ = (s) => root.querySelector(s), box = $("[data-wall]"), ul = $("[data-wall] ul"), find = $("[data-find]"), field = $("[data-find] input"), said = $("[data-found]"), arrows = [...root.querySelectorAll("[data-turn]")];
  const chips = [...root.querySelectorAll("[data-subject-choice]")], off = [], on = (el, k, f, o) => { el.addEventListener(k, f, o); off.push(() => el.removeEventListener(k, f, o)); };
  const L = [...ul.children].map((li, i) => ({ li, a: li.querySelector("a"), i, subject: li.dataset.subject, text: plain(li.dataset.text), on: true, x: 0, y: 0, ox: 0, oy: 0, s: 1, k: 0, seen: null }));
  let P = null, W = 0, turn = 0, to = 0, pace = 0, range = 0, lo = 0, hi = 0, subject = "", drag = null, dragged = -1e9, here = false, moved = false, open = 0, raf = 0, last = 0, place = null, dead = false;
  find.hidden = L.length < FIND; root.classList.toggle("many", !find.hidden);

  // how high a cover of this width is: the page's own answer, asked once for each width
  let known = {};
  const tall = (c, look) => { const k = `${Math.floor(c / 8) * 8}/${look}`; return (known[k] ??= (() => { ul.classList.add("asking"); ul.style.setProperty("--cover", `${Math.floor(c / 8) * 8}px`); ul.dataset.look = look; let h = 0; for (const o of L) h = Math.max(h, o.a.offsetHeight); ul.classList.remove("asking"); return h + 5; })()); };

  function lay(first) {
    W = root.clientWidth; const room = box.clientHeight, from = root.offsetTop + box.offsetTop; if (!W || !room) return;
    if (first) { known = {}; P = null; }
    const fit = L.filter((o) => o.on), was = P, g = { w: W, room, tall }, full = plan({ ...g, n: L.length });
    P = fit.length === L.length ? full : plan({ ...g, n: Math.max(1, fit.length) });
    if (first) {                                               // the wall for all studies says where the picture's ground lies; a choice of fewer does not move it
      const h = full.rows * full.high + (full.rows - 1) * full.gap, spare = Math.max(0, room - h), foot = from + room - spare * (W < 700 ? 0.42 : 0.45); place = { from, top: foot - h, foot }; onPlace?.(place);
    }
    ul.style.setProperty("--cover", `${P.cover}px`); ul.style.setProperty("--high", `${P.high}px`); ul.dataset.look = P.look;
    const mid = (place.top + place.foot) / 2 - from; box.style.setProperty("--mid", `${mid}px`); box.style.perspective = `${P.d}px`; ul.style.transform = `translateZ(${P.d}px)`;
    // one row and walls that stand still are read as lines; a wall that turns is read column by column, the first at the left
    const { rows, cols, step, half } = P, byRow = P.turns === "no";
    fit.forEach((o, n) => {
      const r = byRow ? Math.floor(n / cols) : n % rows, c = byRow ? n % cols : Math.floor(n / rows), short = byRow && r === rows - 1 ? cols * rows - fit.length : 0;
      const x = byRow ? (c + short / 2 - (cols - 1) / 2) * step : c * step, y = (r - (rows - 1) / 2) * (P.high + P.gap);
      if (was && o.seen !== null) { o.ox += o.x - x; o.oy += o.y - y; if (was.cover !== P.cover) o.s *= was.cover / P.cover; } o.x = x; o.y = y;
    });
    range = P.turns === "round" ? cols * step : 0; const edge = W < 700 ? 0 : Math.max(0, half - step * 0.62);
    hi = P.turns === "no" ? 0 : -edge; lo = P.turns === "no" ? 0 : Math.min(hi, -((cols - 1) * step - edge)); if (first) turn = to = moved ? (range ? to : clamp(to, lo, hi)) : hi;
    for (const b of arrows) b.hidden = P.turns === "no"; ends(); stir();
  }
  const ends = () => { for (const b of arrows) b.disabled = !range && (Number(b.dataset.turn) > 0 ? to <= lo + 1e-3 : to >= hi - 1e-3); };
  const bound = (v) => (range ? v : clamp(v, lo, hi)), wrap = (a) => (range ? ((((a + range / 2) % range) + range) % range) - range / 2 : a);
  const goTo = (v) => { moved = true; pace = 0; to = bound(v); ends(); stir(); };

  function draw(dt) {
    let more = false; const ease = (k) => 1 - Math.exp(-dt * k);
    if (!drag && Math.abs(pace) > 0.02) { to = bound(to + pace * dt); pace *= Math.exp(-dt * 3.2); more = true; if (Math.abs(pace) <= 0.02) { settle(); ends(); } }
    turn += (to - turn) * ease(drag ? 30 : 8); if (Math.abs(to - turn) > 2e-4) more = true; else turn = to;
    const want = here ? 1 : 0; if (open !== want) { open = here ? Math.min(1, open + dt / 1.1) : Math.max(0, open - dt / 0.4); more = true; }
    for (const o of L) {
      const e = ease(6.5); o.ox -= o.ox * e; o.oy -= o.oy * e; o.s += (1 - o.s) * e; o.k += ((o.on ? 1 : 0) - o.k) * ease(9); if (Math.abs(o.k - (o.on ? 1 : 0)) < 0.01) o.k = o.on ? 1 : 0;
      if (Math.abs(o.ox) + Math.abs(o.oy) * 1e-3 + Math.abs(1 - o.s) + Math.abs(o.k - (o.on ? 1 : 0)) > 2e-3) more = true; else { o.ox = o.oy = 0; o.s = 1; }
      const A = wrap(o.x + turn) + o.ox, late = clamp(Math.abs(A) / P.half, 0, 1) * 0.45, t = clamp((open - late) / 0.55, 0, 1), up = t * t * (3 - 2 * t), seen = o.k * up > 0.01 && Math.abs(A) < P.half + P.step * 0.7;
      if (seen !== o.seen) { o.seen = seen; o.li.classList.toggle("off", !seen); } if (!seen) continue;       // (one that is out of sight waits outside the screen; the keyboard can still reach it)
      o.li.style.transform = `rotateY(${((-A * 180) / Math.PI).toFixed(3)}deg) translate3d(0, ${(o.y + o.oy).toFixed(1)}px, ${(-P.R * (1 + 0.45 * (1 - up) + 0.5 * (1 - o.k))).toFixed(1)}px) scale(${o.s.toFixed(3)})`;
      o.li.style.opacity = (o.k * up).toFixed(3); o.a.style.setProperty("--lean", (A / P.half).toFixed(3));
    }
    return more;
  }
  const settle = () => { if (W < 700 && P.turns !== "no") to = bound(-Math.round(-to / P.step) * P.step); };          // on a phone a cover comes to rest in the middle
  function frame(now) { raf = 0; if (dead || !P) return; const dt = clamp((now - last) / 1000, 0, 0.05); last = now; if (draw(dt)) raf = requestAnimationFrame(frame); }
  function stir() { if (!raf && !dead) { last = performance.now(); raf = requestAnimationFrame(frame); } }

  // ── finding ──
  function choose() {
    const words = plain(field.value).split(/\s+/).filter(Boolean); let n = 0;
    for (const o of L) { o.on = (!subject || o.subject === subject) && words.every((w) => o.text.includes(w)); if (o.on) n++; o.a.tabIndex = o.on ? 0 : -1; o.li.setAttribute("aria-hidden", String(!o.on)); }
    for (const c of chips) c.setAttribute("aria-pressed", String(c.dataset.subjectChoice === subject));
    said.textContent = !subject && !words.length ? "" : n ? `${n} ${n === 1 ? "study" : "studies"}` : "No study on this yet."; root.classList.toggle("none", !n);
    lay(); goTo(hi);
  }
  for (const c of chips) on(c, "click", () => { subject = c.dataset.subjectChoice; choose(); });
  on(field, "input", choose); on(field, "keydown", (e) => { if (e.key === "Escape" && field.value) { field.value = ""; choose(); } });

  // ── turning: a finger or a mouse that moves sideways, a sideways scroll, the arrows, the keys, and a cover that gets the focus ──
  on(root, "pointerdown", (e) => { if (e.button || !P || e.target.closest("button, input, [data-foot]")) return; drag = { x: e.clientX, y: e.clientY, from: to, id: e.pointerId, far: false, lx: e.clientX, lt: e.timeStamp, v: 0 }; pace = 0; });
  on(window, "pointermove", (e) => {
    if (!drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!drag.far) { if (Math.hypot(dx, dy) < 7) return; if (Math.abs(dy) > Math.abs(dx)) { drag = null; return; } drag.far = moved = true; root.classList.add("held"); }
    to = bound(drag.from + dx / P.d); const dt = e.timeStamp - drag.lt; if (dt > 8) { drag.v = ((e.clientX - drag.lx) / P.d / dt) * 1000; drag.lx = e.clientX; drag.lt = e.timeStamp; } stir();
  }, { passive: true });
  for (const k of ["pointerup", "pointercancel"]) on(window, k, (e) => { if (!drag || e.pointerId !== drag.id) return; if (drag.far) { dragged = e.timeStamp; pace = e.timeStamp - drag.lt < 90 ? clamp(drag.v, -2.4, 2.4) : 0; if (Math.abs(pace) <= 0.02) settle(); } drag = null; root.classList.remove("held"); ends(); stir(); });
  on(ul, "click", (e) => { if (e.timeStamp - dragged < 80) e.preventDefault(); }, true); on(ul, "dragstart", (e) => e.preventDefault());          // the end of a drag opens nothing
  on(root, "wheel", (e) => { if (!P || P.turns === "no" || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return; e.preventDefault(); moved = true; pace = 0; to = bound(to - (e.deltaX * (e.deltaMode ? 18 : 1)) / P.d); ends(); stir(); }, { passive: false });
  const shift = (k) => { if (P && P.turns !== "no") goTo(to - k * P.step * Math.max(1, Math.floor((2 * P.half) / P.step) - 1)); };
  for (const b of arrows) on(b, "click", () => shift(Number(b.dataset.turn)));
  on(window, "keydown", (e) => { const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!k || !here || e.target === field || e.altKey || e.ctrlKey || e.metaKey) return; e.preventDefault(); shift(k); });
  for (const o of L) on(o.a, "focus", () => { if (!P || !o.a.matches(":focus-visible")) return; const A = wrap(o.x + to); if (Math.abs(A) > P.half - P.step * 0.5) goTo(to - A + Math.sign(A) * Math.max(0, P.half - P.step * 0.6)); box.scrollLeft = box.scrollTop = 0; });

  // ── back from a study, the wall stands as it was left ──
  const KEY = "road-wall", leave = () => { try { sessionStorage.setItem(KEY, JSON.stringify([subject, field.value, to])); } catch { /* it starts anew then */ } };
  on(window, "pagehide", leave);
  const ro = new ResizeObserver(() => { const h = `${root.clientWidth}/${box.clientHeight}`; if (h !== ro.was) { ro.was = h; lay(true); } }); ro.observe(root); ro.observe(box); document.fonts?.ready.then(() => dead || lay(true));
  ro.was = `${root.clientWidth}/${box.clientHeight}`; lay(true);
  if (performance.getEntriesByType?.("navigation")[0]?.type === "back_forward") try { const [s, q, v] = JSON.parse(sessionStorage.getItem(KEY)); if (chips.some((c) => c.dataset.subjectChoice === s)) subject = s; field.value = q; if (subject || q) choose(); moved = true; turn = to = bound(v); ends(); } catch { /* nothing was left */ }

  return {
    place: () => place, get plan() { return P; }, open(yes) { if (here !== yes) { here = yes; stir(); } },
    dispose() { dead = true; cancelAnimationFrame(raf); ro.disconnect(); off.forEach((f) => f()); find.hidden = true; root.classList.remove("many", "held", "none"); box.style.cssText = ul.style.cssText = ""; for (const o of L) { o.li.style.cssText = ""; o.li.classList.remove("off"); o.li.removeAttribute("aria-hidden"); o.a.tabIndex = 0; } for (const b of arrows) b.hidden = true; said.textContent = ""; },
  };
}
