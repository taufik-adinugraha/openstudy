// The Learn hub's card for the satellite atlas: the atlas's launch timeline filling in.
//
// One dot per satellite or instrument in the atlas, by launch year (across) and by what it
// measures (down), stacked like the timeline on the lesson's first screen. A sweep runs from
// the first launch to the last and each dot appears as the sweep passes its year; operating
// ones are filled, those no longer sending data hollow, those not yet public dashed. The data
// is handed over by the hub page (years, families, lists), so the hub never loads the
// satellite inventory itself.

export function mountCardAtlas(view, { data, reducedMotion = false, hud = {}, hoverTarget = view }) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  view.prepend(canvas);
  const ctx = canvas.getContext("2d");
  if (!ctx || !data?.dots?.length) return null;
  const { dots, fams, y0, y1 } = data;
  const years = y1 - y0 + 1;
  // per family and year, the order each dot stacks in
  const slot = new Map(), stackMax = new Array(fams.length).fill(1);
  for (const d of dots) {
    const k = `${d.f}:${d.y}`, n = slot.get(k) ?? 0;
    slot.set(k, n + 1); d.s = n; stackMax[d.f] = Math.max(stackMax[d.f], n + 1);
  }
  let W = 0, H = 0, dpr = 1;
  function layout() {
    const r = view.getBoundingClientRect(); if (r.width < 10 || r.height < 10) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    return true;
  }
  function draw(t, fade = 1) {
    if (!W) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#060909"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.globalAlpha = fade;
    // the years sit above the caption, however many lines it wraps to
    const note = view.querySelector(".hud-n");
    const L = 18, R = 18, T = 52, B = 44 + (note?.offsetHeight ?? 16);
    const colW = (W - L - R) / years;
    const rowsH = H - T - B, total = stackMax.reduce((a, b) => a + b, 0);
    const step = Math.min(colW * 0.9, rowsH / (total + fams.length * 0.8));
    const r = Math.max(1.6, Math.min(4, step * 0.38));
    let yb = T;
    const base = fams.map((f, i) => { yb += (stackMax[i] + 0.8) * step; return yb; });
    // the years
    ctx.font = "10px ui-monospace, Menlo, monospace"; ctx.textAlign = "center";
    for (let y = Math.ceil(y0 / 10) * 10; y <= y1; y += 10) {
      const x = L + (y - y0 + 0.5) * colW;
      ctx.fillStyle = "#1e2926"; ctx.fillRect(x - 0.5, T - 6, 1, H - T - B + 10);
      ctx.fillStyle = "#73847F"; ctx.fillText(String(y), x, H - B + 18);
    }
    ctx.fillStyle = "#1e2926";
    for (const b of base) ctx.fillRect(L, b - step * 0.15, W - L - R, 1);
    // the sweep
    const year = y0 + t * years;
    const sx = L + (year - y0) * colW;
    if (t < 1) { ctx.fillStyle = "rgba(79,216,192,0.5)"; ctx.fillRect(sx, T - 8, 1.2, H - T - B + 12); }
    let shown = 0;
    for (const d of dots) {
      // dots the sweep has not reached yet are drawn faintly, so the card is never empty
      const ghost = d.y > year;
      if (!ghost) shown++;
      ctx.globalAlpha = fade * (ghost ? 0.12 : 1);
      const grow = ghost ? 1 : Math.min(1, (year - d.y) * 1.6);
      const x = L + (d.y - y0 + 0.5) * colW, y = base[d.f] - step * 0.6 - d.s * step;
      const c = fams[d.f].color, rr = r * (0.35 + 0.65 * grow);
      ctx.beginPath(); ctx.arc(x, y, rr, 0, 2 * Math.PI);
      if (d.l === 0) { ctx.fillStyle = c; ctx.fill(); }
      else { ctx.lineWidth = 1.2; ctx.strokeStyle = c; ctx.setLineDash(d.l === 1 ? [1.6, 1.4] : []); ctx.stroke(); ctx.setLineDash([]); }
    }
    ctx.globalAlpha = 1;
    if (hud.year) hud.year.textContent = String(Math.min(y1, Math.floor(year)));
    if (hud.count) hud.count.textContent = String(shown);
  }
  let t = 0, speed = 1, target = 1, last = 0, raf = 0, onScreen = true, phase = "run", hold = 0, fade = 1;
  const RUN = 9000;           // ms for the sweep at normal speed
  function tick(now) {
    raf = 0; const dt = Math.min(50, last ? now - last : 16); last = now;
    speed += (target - speed) * (1 - Math.exp(-dt / 300));
    if (phase === "run") { t = Math.min(1, t + (dt / RUN) * speed); if (t >= 1) { phase = "hold"; hold = 0; } }
    else if (phase === "hold") { hold += dt; if (hold > 3200) phase = "out"; }
    else if (phase === "out") { fade = Math.max(0, fade - dt / 450); if (!fade) { t = 0; phase = "in"; } }
    else { fade = Math.min(1, fade + dt / 450); if (fade === 1) phase = "run"; }
    draw(t, fade); schedule();
  }
  function schedule() { if (!raf && onScreen && !document.hidden && !reducedMotion) raf = requestAnimationFrame(tick); }
  new ResizeObserver(() => { if (layout()) draw(reducedMotion ? 1 : t, fade); }).observe(view);
  new IntersectionObserver((es) => { onScreen = es[0].isIntersecting; schedule(); }, { rootMargin: "60px" }).observe(view);
  document.addEventListener("visibilitychange", () => { last = 0; schedule(); });
  hoverTarget.addEventListener("pointerenter", () => (target = 2.5));
  hoverTarget.addEventListener("pointerleave", () => (target = 1));
  layout();
  if (reducedMotion) draw(1); else schedule();
  return {};
}
