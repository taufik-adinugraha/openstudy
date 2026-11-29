// "Riders, system by system": boardings on the systems the reader chooses, as counts or as a percentage of each
// system's own 2019 level, by month or by year. The monthly table holds four systems; LRT Jabodebek and the airport
// train have yearly counts only, so they join in the yearly view. A month is set against an average month of 2019,
// over the months the system ran that year.
import { data, h, s, f, int, r1, mil, lin, ticks, niceMax, chips, frame, svg, table, legend, say, ymSaid } from "./explore-dom.js";

export function initRiders(root) {
  const D = data().riders;
  if (!D || !root) return;
  const plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), read = root.querySelector("[data-read]"), tab = root.querySelector('[data-table="riders"]');
  const sysBox = root.querySelector("[data-sys]"), rangeBox = root.querySelector("[data-range-box]");
  const st = { sys: [], measure: "count", period: "month", range: "2023" };
  const pressed = () => [...sysBox.querySelectorAll('button[aria-pressed="true"]')].filter((b) => !b.disabled).map((b) => b.dataset.v);
  const lock = () => {
    for (const b of sysBox.querySelectorAll("button[data-yearly]")) { b.disabled = st.period === "month"; b.title = b.disabled ? "Yearly counts only: switch to Year" : ""; }
    rangeBox.hidden = st.period !== "month";
    st.sys = pressed();
  };

  // the points of each chosen system in the chosen view: x in years, v the boardings, val what is drawn
  const series = () => D.sys.filter((y) => st.sys.includes(y.k)).map((y) => {
    const pct = st.measure === "pct";
    const pts = st.period === "month"
      ? (y.monthly ?? []).filter(([m]) => st.range === "all" || m >= st.range).map(([m, v]) => ({ key: m, x: Number(m.slice(0, 4)) + (Number(m.slice(5, 7)) - 1) / 12, v, val: pct ? (y.base ? (100 * v) / y.base : null) : v, src: y.msrc }))
      : y.yearly.map(([yr, v, src]) => ({ key: String(yr), x: yr, v, val: pct ? (y.y2019 ? (100 * v) / y.y2019 : null) : v, src }));
    return { ...y, pts: pts.filter((p) => p.val != null) };
  }).filter((y) => y.pts.length);

  let gaps = false;      // whether the picture just drawn has a dotted join
  const paint = frame(plot, (W, narrow) => {
    const S = series(), pct = st.measure === "pct", month = st.period === "month";
    const H = narrow ? 260 : 330, m = { t: 28, r: narrow ? 12 : 104, b: 28, l: 46 };
    const el = svg(W, H, "xd-riders", `Boardings ${month ? "a month" : "a year"}${pct ? ", as a percentage of each system's 2019 level" : ""}: ${S.map((y) => y.say).join(", ")}.`);
    if (!S.length) { el.append(s("text", { class: "note", x: W / 2, y: H / 2, "text-anchor": "middle" }, "Choose a system above.")); return el; }
    const all = S.flatMap((y) => y.pts), x0 = Math.min(...all.map((p) => p.x)), x1 = Math.max(...all.map((p) => p.x));
    const unit = pct ? 1 : 1e6, ymax = niceMax(Math.max(...all.map((p) => p.val / unit), pct ? 100 : 0), narrow ? 4 : 5);
    const x = lin(x0, x1 === x0 ? x0 + 1 : x1, m.l, W - m.r), y = lin(0, ymax, H - m.b, m.t);
    const yt = ticks(0, ymax, narrow ? 4 : 5), step = yt[1] - yt[0] || 1, d = pct || step >= 1 ? 0 : step >= 0.1 ? 1 : 2;
    for (const t of yt) {
      el.append(s("line", { class: `grid${t === 0 ? " zero" : ""}`, x1: m.l, x2: W - m.r, y1: r1(y(t)), y2: r1(y(t)) }));
      el.append(s("text", { class: "tick", x: m.l - 6, y: r1(y(t)) + 4, "text-anchor": "end" }, pct ? `${f(t, 0)}%` : f(t, d)));
    }
    el.append(s("text", { class: "axis-label", x: 0, y: 11 }, pct ? (month ? "% of an average month of 2019" : "% of 2019") : `million boardings ${month ? "a month" : "a year"}`));
    const span = Math.floor(x1) - Math.ceil(x0), every = Math.max(1, Math.ceil(span / (narrow ? 4 : 10)));
    for (let t = Math.ceil(x0); t <= Math.floor(x1); t += every) el.append(s("text", { class: "tick", x: r1(x(t)), y: H - 8, "text-anchor": "middle" }, narrow && span > 4 ? `’${String(t).slice(2)}` : String(t)));
    if (pct) { el.append(s("line", { class: "refline", x1: m.l, x2: W - m.r, y1: r1(y(100)), y2: r1(y(100)) })); el.append(s("text", { class: "note", x: m.l + 4, y: r1(y(100)) - 5 }, "the 2019 level")); }
    const gap = month ? 1 / 12 + 0.01 : 1.01, ends = [];
    gaps = false;
    for (const sy of S) {
      // a line joins only neighbouring months or years; where the table has a gap the line stops
      // by year, a system with no count for the years between (2019, then 2024) is joined by a dotted line
      let run = [], before = null;
      const flush = () => {
        if (!month && before && before.v > 0 && run.length) { gaps = true; el.append(s("path", { class: `ln gap ${sy.cls}`, d: `M${r1(x(before.x))} ${r1(y(before.val / unit))}L${r1(x(run[0].x))} ${r1(y(run[0].val / unit))}` })); }
        if (run.length) before = run[run.length - 1];
        if (run.length > 1) el.append(s("path", { class: `ln ${sy.cls}${sy.monthly ? "" : " dash"}`, d: run.map((p, i) => `${i ? "L" : "M"}${r1(x(p.x))} ${r1(y(p.val / unit))}`).join("") }));
        if (run.length === 1 || !month) for (const p of run) el.append(s("circle", { class: `pt ${sy.cls}`, cx: r1(x(p.x)), cy: r1(y(p.val / unit)), r: run.length === 1 || sy.pts.length < 8 ? 4.5 : 3 }));
        run = [];
      };
      sy.pts.forEach((p, i) => { if (i && p.x - sy.pts[i - 1].x > gap) flush(); run.push(p); });
      flush();
      const last = sy.pts[sy.pts.length - 1];
      ends.push({ say: sy.say, x: x(last.x), y: y(last.val / unit) });
    }
    if (!narrow) {
      // each line named at its end; names that would collide are moved apart
      ends.sort((a, b) => a.y - b.y);
      for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
      for (const e of ends) el.append(s("text", { class: "end-l", x: r1(e.x + 8), y: r1(e.y + 4) }, e.say));
    }
    const keys = [...new Map(all.map((p) => [p.key, p.x])).entries()].sort((a, b) => a[1] - b[1]);
    keys.forEach(([key, kx], i) => {
      const a = i ? (x(keys[i - 1][1]) + x(kx)) / 2 : m.l, b = i < keys.length - 1 ? (x(kx) + x(keys[i + 1][1])) / 2 : W - m.r;
      const lines = [month ? ymSaid(key) : key], src = new Set();
      for (const sy of S) { const p = sy.pts.find((q) => q.key === key); if (!p) continue; lines.push(`${sy.say}: ${int(p.v)} boardings${pct ? ` (${f(p.val, 0)}% of ${month ? "an average month of 2019" : "2019"})` : ""}`); if (p.src) src.add(p.src); }
      for (const t of src) lines.push(`Source: ${t}`);
      el.append(s("rect", { class: "hit", x: r1(a), y: m.t, width: r1(Math.max(1, b - a)), height: r1(H - m.b - m.t), "data-tip": lines.join("\n") }));
    });
    return el;
  });

  const draw = () => {
    lock();
    const S = series(), pct = st.measure === "pct", month = st.period === "month";
    const parts = [];
    for (const y of S) {
      const p = y.pts[y.pts.length - 1];
      parts.push([y.say], `: ${mil(p.v)} boardings in ${month ? ymSaid(p.key) : p.key}`, pct ? `, ${f(p.val, 0)}% of ${month ? "an average month of 2019" : "2019"}` : "", ". ");
    }
    for (const y of D.sys.filter((q) => st.sys.includes(q.k))) {
      if (pct && y.opened) parts.push(`${y.say} opened in ${y.opened} 2019, so its 2019 level covers ${y.months2019} ${y.months2019 === 1 ? "month" : "months"}. `);
      if (pct && !y.y2019 && y.note2019) parts.push(`${y.say} has no 2019 level (${y.note2019}). `);
    }
    paint();
    if (gaps) parts.push("A dotted line joins two yearly counts where the records hold none for the years between: it is not a measurement of those years. ");
    legend(leg, [...S.map((y) => [y.cls, y.say, "k-ln"]), gaps && ["", "no yearly count between", "k-gap"]].filter(Boolean));
    say(read, parts);
    const keys = [...new Map(S.flatMap((y) => y.pts.map((p) => [p.key, p.x]))).entries()].sort((a, b) => a[1] - b[1]);
    table(tab, `Boardings ${month ? "a month" : "a year"}${pct ? ", with the percentage of each system's 2019 level" : ""}`, [month ? "Month" : "Year", ...S.map((y) => y.say)],
      keys.map(([key]) => [month ? ymSaid(key) : key, ...S.map((y) => { const p = y.pts.find((q) => q.key === key); return p ? `${int(p.v)}${pct ? ` (${f(p.val, 0)}%)` : ""}` : "—"; })]));
    if (!month) tab.append(h("p", { class: "xd-hint", text: `Sources of the yearly counts: ${[...new Set(S.flatMap((y) => y.pts.map((p) => `${y.say} ${p.key}: ${p.src}`)))].join("; ")}.` }));
  };

  chips(sysBox, () => draw(), { single: false });
  chips(root.querySelector("[data-measure]"), (v) => { st.measure = v; draw(); });
  chips(root.querySelector("[data-period]"), (v) => { st.period = v; draw(); });
  chips(root.querySelector("[data-range]"), (v) => { st.range = v; draw(); });
  draw();
}
