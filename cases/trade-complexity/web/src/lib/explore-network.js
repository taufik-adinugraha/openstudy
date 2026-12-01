// Two tools of "Explore the data" on the trade page, on the three measurements of the trade network.
//
// 1. The network: the economies that trade most, each a point at the place one fixed layout gave it (the same layout
//    the video uses), drawn on a 2-D canvas with its own turn and perspective, so it needs no 3-D library and loads at
//    once on a phone. A point's size is its PageRank score in the chosen year; its colour is its group in the chosen
//    window; a line joins two economies that trade heavily. The file (public/data/network.json) is small and is
//    fetched once the page is idle; the picture is drawn only while it is on the screen.
// 2. The nickel chain as a flow: where Indonesia's nickel products went, then, as a separate picture, where one of the
//    three largest destinations sells its own stainless steel or lithium-ion cells.
//
// Every figure is a rank, a count or a share from the records; nothing here computes a result. Text is always set with
// textContent.
import { data, h, s, r1, f, int, pct, chips, frame, svg, table, say } from "./explore-dom.js";

const join = (xs) => (xs.length <= 1 ? (xs[0] ?? "") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
const ord = (n) => { const k = Math.round(n), t = k % 100; return `${int(k)}${t >= 11 && t <= 13 ? "th" : ["th", "st", "nd", "rd"][k % 10] ?? "th"}`; };
const SLOT_VAR = ["--s2", "--s1", "--s5", "--s4"];   // the group Indonesia is in, then the others; validated together
const rgb = (hex, fallback) => {
  const m = /^#?([0-9a-f]{6})$/i.exec((hex || "").trim()) ?? /^#?([0-9a-f]{6})$/i.exec(fallback);
  const v = parseInt(m[1], 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
};
const the = (n) => (n === "United States" ? "the United States" : n);
const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

// ── 1. the network ──────────────────────────────────────────────────────────────────────────────────────────────
function initNetwork(el) {
  const D = data(), N = D.net;
  const box = el.querySelector(".net-box"), cv = box.querySelector("canvas"), tip = box.querySelector(".net-tip");
  const lead = el.querySelector("[data-lead]"), range = el.querySelector("[data-year]"), yearOut = el.querySelector("[data-year-out]");
  const playB = el.querySelector("[data-play]"), spinB = el.querySelector("[data-spin]"), pick = el.querySelector("[data-pick]"), leg = el.querySelector("[data-legend]");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const st = { yi: 0, side: "x", win: N.windows[N.windows.length - 1], spin: !reduce, yaw: -0.5, pitch: 0.28, zoom: 1.35, hover: -1, pin: -1, playing: null };
  let V = null, ctx = null, W = 0, Hh = 0, dpr = 1, COL = [], INK, MUTED, NIGHT, GLOW, radius = [], target = [], proj = [], idn = -1, dirty = true, visible = true, smax = { x: 1, m: 1 };

  const groupOf = (n) => V.groups[st.win].find((g) => g.slot === n.g[st.win]);
  const describe = (i) => {
    const n = V.nodes[i], y = V.years[st.yi], g = groupOf(n);
    const where = `In ${st.win.replace("-", "–")} it is in the group of ${join(g.three)}.`;
    if (n.xr[st.yi] == null) return `${n.n}, ${y}: these records count it only inside an older customs grouping in this year. ${where}`;
    return `${n.n}, ${y}: ${ord(n.xr[st.yi])} of ${V.economies[st.yi]} economies on the selling side, ${ord(n.mr[st.yi])} on the buying side. ${where}`;
  };
  const showTip = () => {
    const i = st.hover >= 0 ? st.hover : st.pin;
    if (i < 0) { tip.hidden = true; return; }
    tip.textContent = describe(i);
    tip.hidden = false;
  };
  const setTargets = () => {
    const key = st.side === "x" ? "xs" : "ms", narrow = W < 520;
    target = V.nodes.map((n) => { const v = n[key][st.yi]; return v == null ? 0 : (narrow ? 2.4 : 3) + (narrow ? 12 : 17) * Math.sqrt(v / smax[st.side]); });
    if (reduce || !radius.length) radius = target.slice();
  };
  const update = () => {
    if (!V) return;
    const y = V.years[st.yi], me = V.nodes[idn], g = groupOf(me);
    yearOut.textContent = String(y);
    say(lead, [`In ${y} Indonesia ranked `, [ord(me.xr[st.yi])], ` of ${V.economies[st.yi]} economies on the selling side and `, [ord(me.mr[st.yi])],
      ` on the buying side. Its group in ${st.win.replace("-", "–")}: `, [join(g.three)], `, with ${g.size} economies.`]);
    leg.replaceChildren(...V.groups[st.win].map((x) => h("li", {}, [h("i", { class: `k-sw net-k${x.slot}` }),
      `${join(x.three)}: ${x.size} economies, ${x.shown} shown${x.slot === me.g[st.win] ? " (Indonesia's group)" : ""}`])));
    const order = V.nodes.map((n, i) => i).sort((a, b) => (V.nodes[a].xr[st.yi] ?? 1e9) - (V.nodes[b].xr[st.yi] ?? 1e9));
    table(el.querySelector("[data-table]"), `The ${V.nodes.length} economies shown, ${y}: rank among ${V.economies[st.yi]} economies, and group in ${st.win.replace("-", "–")}`,
      ["Economy", "Selling side, rank", "Buying side, rank", "Group (its three largest)"],
      order.map((i) => { const n = V.nodes[i]; return [n.n, n.xr[st.yi] ?? "—", n.mr[st.yi] ?? "—", join(groupOf(n).three)]; }));
    setTargets();
    showTip();
    dirty = true;
  };

  const fit = () => {
    dpr = Math.min(2, devicePixelRatio || 1);
    W = Math.max(240, box.clientWidth); Hh = Math.max(240, box.clientHeight);
    cv.width = Math.round(W * dpr); cv.height = Math.round(Hh * dpr);
    if (V) setTargets();
    dirty = true;
  };
  const project = () => {
    const cy = Math.cos(st.yaw), sy = Math.sin(st.yaw), cp = Math.cos(st.pitch), sp = Math.sin(st.pitch), R = Math.min(W, Hh) * 0.47 * st.zoom, cam = 3.2;
    proj = V.nodes.map((n) => {
      const [x, y, z] = n.p, x1 = x * cy + z * sy, z1 = -x * sy + z * cy, y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp, k = cam / (cam - z2);
      return { x: W / 2 + x1 * R * k, y: Hh / 2 - y1 * R * k, k, z: z2 };
    });
  };
  const draw = (now) => {
    project();
    const c = ctx, focus = st.hover >= 0 ? st.hover : st.pin;
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, W, Hh);
    c.lineCap = "round";
    for (const [a, b, w] of V.links) {
      const A = proj[a], B = proj[b], mine = a === idn || b === idn, lit = focus >= 0 && (a === focus || b === focus);
      if (!radius[a] || !radius[b]) continue;
      const q = Math.sqrt(w);
      c.strokeStyle = lit ? rgba(INK, 0.5 + 0.4 * q) : mine ? rgba(GLOW, 0.4 + 0.5 * q) : rgba(MUTED, (focus >= 0 ? 0.05 : 0.1) + 0.34 * q);
      c.lineWidth = (lit || mine ? 0.9 : 0.5) + 2.4 * q;
      c.beginPath(); c.moveTo(A.x, A.y); c.lineTo(B.x, B.y); c.stroke();
    }
    if (!reduce) {   // light running along Indonesia's own links
      for (const [a, b, w] of V.links) {
        if (a !== idn && b !== idn) continue;
        const A = proj[idn], B = proj[a === idn ? b : a], t = ((now / 2600) + (a + b) * 0.137) % 1;
        c.fillStyle = rgba(GLOW, 0.9);
        c.beginPath(); c.arc(A.x + (B.x - A.x) * t, A.y + (B.y - A.y) * t, 1.4 + 1.6 * Math.sqrt(w), 0, 6.2832); c.fill();
      }
    }
    const order = V.nodes.map((n, i) => i).sort((a, b) => proj[a].z - proj[b].z);
    for (const i of order) {
      const n = V.nodes[i], P = proj[i], col = COL[n.g[st.win]] ?? MUTED, r = radius[i] * P.k;
      if (r < 0.3) { c.strokeStyle = rgba(MUTED, 0.6); c.lineWidth = 1; c.beginPath(); c.arc(P.x, P.y, 2.5, 0, 6.2832); c.stroke(); continue; }
      const dim = focus >= 0 && focus !== i ? 0.75 : 1;
      const g = c.createRadialGradient(P.x, P.y, r * 0.4, P.x, P.y, r * 2.5);
      g.addColorStop(0, rgba(col, 0.42 * dim)); g.addColorStop(1, rgba(col, 0));
      c.fillStyle = g; c.beginPath(); c.arc(P.x, P.y, r * 2.5, 0, 6.2832); c.fill();
      if (n.g[st.win] === 3) {   // the fourth group is also drawn as a ring, so it is not told apart by colour alone
        c.fillStyle = rgba(NIGHT, 1); c.beginPath(); c.arc(P.x, P.y, r, 0, 6.2832); c.fill();
        c.strokeStyle = rgba(col, 1); c.lineWidth = Math.max(1.6, r * 0.35); c.beginPath(); c.arc(P.x, P.y, r, 0, 6.2832); c.stroke();
      } else {
        c.fillStyle = rgba(col, dim); c.beginPath(); c.arc(P.x, P.y, r, 0, 6.2832); c.fill();
        c.fillStyle = "rgba(255,255,255,0.28)"; c.beginPath(); c.arc(P.x - r * 0.28, P.y - r * 0.3, r * 0.36, 0, 6.2832); c.fill();
      }
      if (i === idn || i === focus) {
        c.strokeStyle = rgba(INK, 1); c.lineWidth = i === idn ? 2 : 1.5;
        c.beginPath(); c.arc(P.x, P.y, r + 3.5, 0, 6.2832); c.stroke();
      }
    }
    // names: Indonesia, the economy pointed at, and the largest few, each kept clear of the ones already written
    const key = st.side === "x" ? "xs" : "ms", few = W < 520 ? 4 : 9;
    const big = V.nodes.map((n, i) => i).filter((i) => i !== idn && i !== focus).sort((a, b) => (V.nodes[b][key][st.yi] ?? 0) - (V.nodes[a][key][st.yi] ?? 0)).slice(0, few);
    const placed = [];
    c.font = `500 ${W < 520 ? 11 : 12}px "IBM Plex Sans", system-ui, sans-serif`; c.textBaseline = "middle"; c.lineJoin = "round";
    for (const i of [idn, ...(focus >= 0 && focus !== idn ? [focus] : []), ...big]) {
      if (!radius[i]) continue;
      const P = proj[i], r = radius[i] * P.k, name = V.nodes[i].n, tw = c.measureText(name).width;
      const right = P.x + r + 8 + tw < W - 4, x = right ? P.x + r + 7 : P.x - r - 7 - tw, y = Math.min(Hh - 9, Math.max(9, P.y));
      if (placed.some((q) => x < q.x + q.w + 4 && x + tw + 4 > q.x && Math.abs(y - q.y) < 14) && i !== idn && i !== focus) continue;
      placed.push({ x, y, w: tw });
      c.strokeStyle = rgba(NIGHT, 0.9); c.lineWidth = 3.5; c.strokeText(name, x, y);
      c.fillStyle = rgba(INK, i === idn || i === focus ? 1 : 0.86); c.fillText(name, x, y);
    }
  };
  const loop = (now) => {
    requestAnimationFrame(loop);
    if (!visible || !V) return;
    let moving = false;
    for (let i = 0; i < radius.length; i++) { const d = target[i] - radius[i]; if (Math.abs(d) > 0.05) { radius[i] += d * 0.16; moving = true; } else radius[i] = target[i]; }
    if (st.spin) st.yaw += 0.0016;
    if (dirty || moving || st.spin || !reduce) { draw(now); dirty = false; }
  };

  const near = (e) => {
    const r = cv.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
    let best = -1, bd = Infinity;
    proj.forEach((P, i) => { const rr = Math.max(14, radius[i] * P.k + 6), d = Math.hypot(P.x - px, P.y - py); if (d < rr && d < bd) { bd = d; best = i; } });
    return best;
  };
  let drag = null;
  cv.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, moved: false }; cv.setPointerCapture?.(e.pointerId); });
  cv.addEventListener("pointermove", (e) => {
    if (!V) return;
    if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (drag.moved || Math.abs(dx) + Math.abs(dy) > 5) {
        drag.moved = true; setSpin(false);
        st.yaw += dx * 0.008; st.pitch = Math.max(-1.2, Math.min(1.2, st.pitch + (e.pointerType === "touch" ? 0 : dy * 0.008)));
        drag.x = e.clientX; drag.y = e.clientY; dirty = true;
      }
      return;
    }
    if (e.pointerType === "mouse") { const i = near(e); if (i !== st.hover) { st.hover = i; cv.style.cursor = i >= 0 ? "pointer" : "grab"; showTip(); dirty = true; } }
  });
  const release = (e) => {
    if (drag && !drag.moved && V) { const i = near(e); st.pin = i === st.pin ? -1 : i; pick.value = st.pin >= 0 ? V.nodes[st.pin].id : ""; showTip(); dirty = true; }
    drag = null;
  };
  cv.addEventListener("pointerup", release);
  cv.addEventListener("pointercancel", () => { drag = null; });
  cv.addEventListener("pointerleave", () => { if (st.hover >= 0) { st.hover = -1; showTip(); dirty = true; } });

  const setSpin = (on) => { st.spin = on; spinB.setAttribute("aria-pressed", on ? "true" : "false"); spinB.textContent = on ? "Turning: on" : "Turning: off"; };
  spinB.addEventListener("click", () => setSpin(!st.spin));
  const stop = () => { if (st.playing) { clearInterval(st.playing); st.playing = null; playB.textContent = "Play the years"; playB.setAttribute("aria-pressed", "false"); } };
  playB.addEventListener("click", () => {
    if (!V) return;
    if (st.playing) { stop(); return; }
    if (st.yi >= V.years.length - 1) st.yi = 0; else st.yi += 1;
    range.value = String(V.years[st.yi]); update();
    playB.textContent = "Pause"; playB.setAttribute("aria-pressed", "true");
    st.playing = setInterval(() => { if (st.yi >= V.years.length - 1) { stop(); return; } st.yi += 1; range.value = String(V.years[st.yi]); update(); }, 650);
  });
  range.addEventListener("input", () => { stop(); if (V) { st.yi = Math.max(0, V.years.indexOf(+range.value)); update(); } });
  chips(el.querySelector("[data-side]"), (v) => { st.side = v; update(); });
  chips(el.querySelector("[data-win]"), (v) => { st.win = v; update(); });
  for (const b of box.querySelectorAll("[data-zoom]")) b.addEventListener("click", () => { st.zoom = Math.max(0.8, Math.min(3.2, st.zoom * (b.dataset.zoom === "in" ? 1.25 : 0.8))); dirty = true; });
  pick.addEventListener("change", () => { if (V) { st.pin = V.nodes.findIndex((n) => n.id === pick.value); showTip(); dirty = true; } });

  let started = false;
  const start = async () => {
    if (started) return;
    started = true;
    try {
      const r = await fetch(`${D.base}/data/network.json`);
      if (!r.ok) throw new Error(String(r.status));
      V = await r.json();
      ctx = cv.getContext("2d");
      const css = getComputedStyle(el);
      COL = SLOT_VAR.map((v) => rgb(css.getPropertyValue(v), "#989DA8"));
      INK = rgb(css.getPropertyValue("--ink"), "#F2F3F5"); MUTED = rgb(css.getPropertyValue("--ink-muted"), "#989DA8");
      NIGHT = rgb(css.getPropertyValue("--night"), "#0B0D11"); GLOW = rgb(css.getPropertyValue("--s2-glow"), "#FFD27A");
      idn = V.nodes.findIndex((n) => n.id === "IDN");
      smax = { x: Math.max(...V.nodes.flatMap((n) => n.xs.map((v) => v ?? 0))), m: Math.max(...V.nodes.flatMap((n) => n.ms.map((v) => v ?? 0))) };
      // a year or an economy chosen before the file arrived is kept
      st.yi = V.years.indexOf(+range.value) >= 0 ? V.years.indexOf(+range.value) : V.years.length - 1;
      pick.append(...[...V.nodes].sort((a, b) => a.n.localeCompare(b.n)).map((n) => h("option", { value: n.id, text: n.n })));
      if (pick.value) st.pin = V.nodes.findIndex((n) => n.id === pick.value);
      setSpin(st.spin);
      fit();
      if ("ResizeObserver" in window) new ResizeObserver(fit).observe(box);
      if ("IntersectionObserver" in window) new IntersectionObserver((es) => { for (const e of es) visible = e.isIntersecting; }).observe(box);
      box.classList.add("on");
      update();
      requestAnimationFrame(loop);
    } catch (e) {
      lead.textContent = "The network picture could not be loaded.";
      console.error("network", e);
    }
  };
  // the file is small, so it is fetched once the page is idle and the picture is ready before the reader arrives
  if ("requestIdleCallback" in window) requestIdleCallback(start, { timeout: 2500 }); else setTimeout(start, 800);
}

// ── 2. the nickel chain as a flow ───────────────────────────────────────────────────────────────────────────────
// One source on the left, its destinations on the right, a band as thick as the share. rows: [{name, share}], shares
// in percent of the source; what is left of 100 is drawn as one last band.
function flow(W, narrow, source, rows, rest, cls, aria) {
  const lw = narrow ? 22 : 150, rw = narrow ? 172 : 200, k = (narrow ? 2.3 : 2.6), slotMin = 22, gap = 6;
  const all = [...rows, ...(rest ? [{ name: narrow ? rest.short : rest.name, share: rest.share, rest: true }] : [])];
  const hs = all.map((r) => Math.max(1.5, r.share * k)), slots = hs.map((x) => Math.max(x, slotMin));
  const top = narrow ? 30 : 10, total = all.reduce((t, r) => t + r.share, 0) * k, right = slots.reduce((t, x) => t + x + gap, -gap);
  const H = top + Math.max(total, right) + 10, x0 = lw, x1 = W - rw, g = svg(W, H, "flow", aria);
  const y0 = top + Math.max(0, (right - total) / 2);
  if (narrow) g.append(s("text", { class: "row-label strong", x: 0, y: 14 }, source));
  else { const parts = source.split("\n"); parts.forEach((t, i) => g.append(s("text", { class: "row-label strong", x: lw - 10, y: r1(y0 + total / 2 + 4 + (i - (parts.length - 1) / 2) * 16), "text-anchor": "end" }, t))); }
  g.append(s("rect", { class: `bar ${cls}`, x: x0 - (narrow ? 14 : 0), y: r1(y0), width: 12, height: r1(total), rx: 2 }));
  let ya = y0, yb = top + Math.max(0, (total - right) / 2);
  const xa = x0 - (narrow ? 14 : 0) + 12, mid = (xa + x1) / 2;
  all.forEach((r, i) => {
    const hh = hs[i], b0 = yb + (slots[i] - hh) / 2, c = r.rest ? "k-mute" : cls;
    g.append(s("path", { class: `rib ${c}`, d: `M${r1(xa)} ${r1(ya)}C${r1(mid)} ${r1(ya)} ${r1(mid)} ${r1(b0)} ${r1(x1)} ${r1(b0)}V${r1(b0 + hh)}C${r1(mid)} ${r1(b0 + hh)} ${r1(mid)} ${r1(ya + hh)} ${r1(xa)} ${r1(ya + hh)}Z` }),
      s("rect", { class: `bar ${c}`, x: r1(x1), y: r1(b0), width: 8, height: r1(hh), rx: 1.5 }),
      s("text", { class: "row-label", x: r1(x1 + 14), y: r1(b0 + hh / 2 + 4) }, r.name.length > (narrow ? 14 : 24) ? `${r.name.slice(0, narrow ? 13 : 23)}…` : r.name),
      s("text", { class: "val", x: W - 2, y: r1(b0 + hh / 2 + 4), "text-anchor": "end" }, pct(r.share, 1)),
      s("rect", { class: "hit", x: r1(xa), y: r1(yb), width: r1(W - xa), height: r1(slots[i]), "data-tip": `${r.name}\n${pct(r.share, 1)} of ${source.replace("\n", " ")}` }));
    ya += hh; yb += slots[i] + gap;
  });
  return g;
}

function initChainFlow(el) {
  const N = data().net.n3, lead1 = el.querySelector("[data-lead]"), lead2 = el.querySelector("[data-lead2]");
  const span = `${N.years[0]}–${N.years[1]}`, S1 = N.stage1.by_destination, n1 = 5;
  const rows1 = S1.slice(0, n1), rest1 = { name: `${N.stage1.destinations - n1} other economies`, short: `${N.stage1.destinations - n1} others`, share: 100 - rows1.reduce((t, r) => t + r.share, 0) };
  frame(el.querySelector("[data-chart]"), (W, narrow) => flow(W, narrow, "Indonesia's exports\nof the nickel chain", rows1, rest1, "k-2",
    `Where Indonesia's exports of the nickel chain went, ${span}, share of their value.`));
  say(lead1, [`Of Indonesia's exports of the nickel chain in ${span}, `, [pct(S1[0].share, 1)], ` went to ${S1[0].name}, `, [pct(S1[1].share, 1)], ` to ${S1[1].name} and `, [pct(S1[2].share, 1)], ` to ${S1[2].name}.`]);
  const st = { exporter: N.stage1.three[0], good: Object.keys(N.stage2.goods)[Object.keys(N.stage2.goods).length - 1] };
  let rows2 = [], rest2 = null, src = "", aria = "";
  const paint = frame(el.querySelector("[data-chart2]"), (W, narrow) => flow(W, narrow, src, rows2, rest2, "k-1", aria));
  const update = () => {
    const x = N.stage2.by_exporter_and_good.find((q) => q.exporter === st.exporter && q.good === st.good), n2 = 6;
    rows2 = x.largest.slice(0, n2); rest2 = { name: `${x.destinations - n2} other economies`, short: `${x.destinations - n2} others`, share: 100 - rows2.reduce((t, r) => t + r.share, 0) };
    src = `${st.exporter}'s exports\nof ${st.good}`;
    aria = `Where ${st.exporter}'s exports of ${st.good} went, ${span}, share of their value.`;
    say(lead2, [`Of ${st.exporter}'s exports of ${st.good} in ${span}, `, [pct(rows2[0].share, 1)], ` went to ${the(rows2[0].name)} and `, [pct(rows2[1].share, 1)], ` to ${the(rows2[1].name)}. They are `,
      [pct(x.of_all, 1)], " of everything counted in this second step. The count holds all such goods the economy exports, made from any nickel or from none."]);
    table(el.querySelector("[data-table]"), `The nickel chain as a flow, ${span}: shares of value`, ["From", "Goods", "To", "Share"],
      [...S1.slice(0, 10).map((r) => ["Indonesia", "the nickel chain", r.name, pct(r.share, 1)]), ...x.largest.map((r) => [st.exporter, st.good, r.name, pct(r.share, 1)])]);
    paint();
  };
  chips(el.querySelector("[data-exporter]"), (v) => { st.exporter = v; update(); });
  chips(el.querySelector("[data-good]"), (v) => { st.good = v; update(); });
  update();
}

const root = document.getElementById("xd");
if (root && data().net) {
  for (const [k, init] of [["network", initNetwork], ["chainflow", initChainFlow]]) {
    try { const el = root.querySelector(`[data-tool="${k}"]`); if (el) init(el); } catch (e) { console.error(`explore: ${k}`, e); }
  }
}
