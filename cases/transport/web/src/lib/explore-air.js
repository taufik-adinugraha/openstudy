// "The air on days with less traffic": NO2 over Jakarta against the level the weather alone predicts, on Sundays and
// over Lebaran, year by year, each with its 95% range; the same measure over the power plants and industry to the
// west beside it; and fine dust beside NO2 on the Sundays that have both. Values are shown as a percentage of the
// weather-predicted level, so 100% means "as predicted". The tool states what was measured and claims no cause.
import { data, s, f, r1, lin, ticks, lower, chips, frame, svg, table, legend, say, word, join } from "./explore-dom.js";

export function initAir(root) {
  const D = data().air;
  if (!D || !root) return;
  const plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), read = root.querySelector("[data-read]"), tab = root.querySelector('[data-table="air"]'), beside = root.querySelector("[data-beside]");
  const st = { view: "sunday" };
  const S = D.sunday, L = D.lebaran;
  const JK = "NO2 over Jakarta", WEST = "NO2 over the plants and industry to the west", DUST = "Fine dust in Jakarta";
  const range = (o) => (o.lo != null ? `${lower(o.lo)} to ${lower(o.hi)}` : "—");
  // the Lebaran years in the total, said as the story says them ("over the six years together"), and the years left out
  const TOGETHER = `The ${word(L.pooledYears.length)} years together`;
  const outYears = L.years.filter(([, , , why]) => why);

  // each row: a label and one or two marks {o, cls, name, unit}
  const rows = () => (st.view === "sunday" ? [
    ...S.years.map(([y, o]) => ({ label: String(y), marks: [{ o, cls: "k-1", name: JK, unit: "Sundays" }] })),
    { label: `All ${S.all.n} Sundays`, short: "All Sundays", strong: true, gap: true, marks: [{ o: S.all, cls: "k-1", name: JK, unit: "Sundays" }] },
    S.control && { label: "Over the plants to the west", short: "Plants, west", marks: [{ o: S.control, cls: "k-mute", name: WEST, unit: "Sundays" }] },
    S.same?.no2 && { label: `NO2, the ${S.same.n} Sundays with fine-dust readings`, short: `NO2, ${S.same.n} Sundays`, gap: true, marks: [{ o: S.same.no2, cls: "k-1", name: JK, unit: "Sundays" }] },
    S.same?.pm25 && { label: `Fine dust, the same ${S.same.n} Sundays`, short: `Dust, same ${S.same.n}`, marks: [{ o: S.same.pm25, cls: "k-2", name: DUST, unit: "Sundays" }] },
  ] : [
    ...L.years.map(([y, j, c, why]) => ({ label: `${y}${why ? ` (${why})` : ""}`, short: `${y}${why ? " (left out)" : ""}`, marks: [j && { o: j, cls: "k-1", name: JK, unit: "holiday days with a reading" }, c && { o: c, cls: "k-mute", name: WEST, unit: null }].filter(Boolean) })),
    L.pooled && { label: TOGETHER, short: "Together", strong: true, gap: true, marks: [{ o: L.pooled, cls: "k-1", name: JK, unit: "holiday days with a reading" }, L.control && { o: L.control, cls: "k-mute", name: WEST, unit: "holiday days with a reading" }].filter(Boolean) },
  ]).filter(Boolean);

  const paint = frame(plot, (W, narrow) => {
    const R = rows(), lw = narrow ? 118 : 290, rh = st.view === "sunday" ? 28 : 34, m = { t: 26, r: 16, b: 30 };
    const all = R.flatMap((r) => r.marks.map((k) => k.o));
    const lo = Math.max(0, Math.floor((Math.min(...all.map((o) => o.lo ?? o.v)) * 100) / 10) * 10), hi = Math.min(160, Math.ceil((Math.max(...all.map((o) => o.hi ?? o.v), 1.05) * 100) / 10) * 10);
    const gaps = R.filter((r) => r.gap).length, H = m.t + R.length * rh + gaps * 10 + m.b, x = lin(lo, hi, lw, W - m.r);
    const el = svg(W, H, "forest", `${st.view === "sunday" ? "Sundays" : "Lebaran"}: NO2 as a percentage of the level the weather predicts, with 95% ranges.`);
    for (const t of ticks(lo, hi, narrow ? 4 : 6)) {
      el.append(s("line", { class: "grid", x1: r1(x(t)), x2: r1(x(t)), y1: m.t - 6, y2: H - m.b }));
      el.append(s("text", { class: "tick", x: r1(x(t)), y: H - 12, "text-anchor": "middle" }, `${t}%`));
    }
    el.append(s("line", { class: "refline pass", x1: r1(x(100)), x2: r1(x(100)), y1: m.t - 8, y2: H - m.b }));
    el.append(s("text", { class: "note strong", x: r1(x(100)), y: 12, "text-anchor": x(100) > W - 120 ? "end" : "middle" }, "as the weather predicts"));
    let y = m.t;
    for (const r of R) {
      if (r.gap) y += 10;
      const cy = y + rh / 2;
      el.append(s("text", { class: `row-label${r.strong ? " strong" : ""}`, x: lw - 10, y: r1(cy + 4), "text-anchor": "end" }, narrow ? r.short ?? r.label : r.label));
      r.marks.forEach((k, i) => {
        const o = k.o, my = r.marks.length > 1 ? cy + (i ? 6 : -6) : cy, cutHi = o.hi != null && o.hi * 100 > hi;
        const a = x(Math.max(lo, (o.lo ?? o.v) * 100)), b = x(Math.min(hi, (o.hi ?? o.v) * 100));
        const tip = `${r.label}: ${k.name}\n${lower(o.v)} than the weather predicts (${f(o.v * 100, 0)}% of that level)\n95% range: ${range(o)}${o.n != null && k.unit ? `\n${o.n} ${k.unit}` : ""}`;
        el.append(s("line", { class: `iv${cutHi ? " cut" : ""}`, x1: r1(a), x2: r1(b), y1: r1(my), y2: r1(my) }));
        el.append(s("circle", { class: `pt ${k.cls}`, cx: r1(x(Math.min(hi, o.v * 100))), cy: r1(my), r: r.strong ? 6 : 4.5 }));
        el.append(s("rect", { class: "hit", x: r1(a - 6), y: r1(my - (r.marks.length > 1 ? 6 : rh / 2)), width: r1(Math.max(12, b - a + 12)), height: r.marks.length > 1 ? 12 : rh, "data-tip": tip }));
      });
      y += rh;
    }
    return el;
  });

  const draw = () => {
    const sun = st.view === "sunday";
    legend(leg, [["k-1", JK], ["k-mute", WEST], sun && S.same?.pm25 && ["k-2", DUST], ["", "95% range", "k-iv"]].filter(Boolean).map(([c, t, shape]) => [c, t, shape ?? "k-dot"]));
    for (const i of leg.querySelectorAll("i.k-dot")) i.style.background = i.classList.contains("k-1") ? "var(--s1)" : i.classList.contains("k-2") ? "var(--s2)" : "var(--mute-line)";
    if (sun) say(read, [`Over ${S.all.n} Sundays, NO2 over Jakarta was `, [lower(S.all.v)], ` than on a midweek day with the same weather (95% range: ${range(S.all)}).`,
      S.control ? ` Over the power plants and industry to the west it was ${lower(S.control.v)}.` : "",
      S.same?.pm25 ? ` Fine dust, on the ${S.same.n} Sundays that have readings, was ${lower(S.same.pm25.v)}, with a range from ${range(S.same.pm25)}${S.same.pm25.lo < 1 && S.same.pm25.hi > 1 ? ": no clear change" : ""}.` : "",
      // the story's own sentence, wherever the Sunday figure stands: lower air on Sundays is not shown to be the traffic's doing
      L.failed && L.controlFailed ? " The Sunday comparison has no test that singles out traffic, and the one check built with such a test, over the Lebaran holiday, failed on it (see \"Lebaran, year by year\")." : ""]);
    else say(read, L.pooled ? [`Over Lebaran, taking the ${word(L.pooledYears.length)} years ${join(L.pooledYears.map(String))} together (${L.pooled.n} holiday days with a reading), NO2 over Jakarta was `, [lower(L.pooled.v)], ` than the weather predicts (95% range: ${range(L.pooled)})`,
      L.control ? `; over the power plants and industry to the west it was ${lower(L.control.v)}.` : ".", " A year with one or two usable days has a wide range.",
      outYears.length ? ` Not in that figure: ${join(outYears.map(([y, , , why]) => `${y} (${why})`))}.` : "",
      " A range that goes past the right edge is cut there; the table has its end."] : []);
    if (beside) beside.hidden = sun;
    paint();
    const pc = (o) => (o ? f(o.v * 100, 1) : "—"), rg = (o) => (o && o.lo != null ? `${f(o.lo * 100, 1)} to ${f(o.hi * 100, 1)}` : "—");
    table(tab, `${sun ? "Sundays" : "Lebaran"}: NO2 and fine dust as a percentage of the level the weather predicts (100 = as predicted), with 95% ranges`, ["", "What", "% of predicted", "95% range", "Days"],
      rows().flatMap((r) => r.marks.map((k) => [r.label, k.name, pc(k.o), rg(k.o), k.o.n ?? "—"])));
  };
  chips(root.querySelector("[data-view]"), (v) => { st.view = v; draw(); });
  draw();
}
