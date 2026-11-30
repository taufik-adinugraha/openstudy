// "The share of trips, against its targets": Jakarta's public-transport share of trips year by year, the straight line
// of equal yearly steps from its 2019 value to the 60% target, and the transport agency's own yearly target where a
// verified fact holds one. A switch shows what the share counts: all twelve kinds of transport, or trains and
// TransJakarta only (the agency's table of trips gives that for the latest year alone).
import { data, h, s, f, int, pct, r1, lin, ticks, niceMax, chips, frame, svg, table, legend, say, Word } from "./explore-dom.js";

export function initShare(root) {
  const D = data().share;
  if (!D || !root) return;
  const plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), read = root.querySelector("[data-read]"), tab = root.querySelector('[data-table="share"]'), modes = root.querySelector("[data-modes]");
  const st = { counts: "all", zoom: "path" };
  const [LY, LP, PATH] = D.latest, C = D.counts, T = D.target;
  const own = Object.fromEntries(D.own.map((o) => [o.y, o])), path = Object.fromEntries(D.path), meas = Object.fromEntries(D.series.map((r) => [r[0], r]));
  const sched = () => st.counts === "sched" && C;

  const paint = frame(plot, (W, narrow) => {
    const close = st.zoom === "close", H = narrow ? 270 : 340, m = { t: 22, r: narrow ? 16 : 28, b: 28, l: 42 };
    const X0 = D.series[0][0], X1 = close ? LY : T.year;
    const ymax = close ? niceMax(Math.max(...D.series.map((r) => r[1]), ...D.own.map((o) => o.pct)) * 1.15, 5) : niceMax(T.pct, 5);
    const x = lin(X0, X1, m.l, W - m.r - (close ? 20 : 0)), y = lin(0, ymax, H - m.b, m.t);
    const el = svg(W, H, "xd-share", `Jakarta's public-transport share of trips, ${X0} to ${LY}, against equal yearly steps to ${T.pct}% at the end of ${T.year}${D.own.length ? " and the transport agency's own targets" : ""}.`);
    const defs = s("defs"), clip = s("clipPath", { id: "xd-share-clip" });
    clip.append(s("rect", { x: m.l, y: m.t, width: W - m.r - m.l, height: H - m.b - m.t })); defs.append(clip); el.append(defs);
    for (const t of ticks(0, ymax, narrow ? 4 : 5)) {
      el.append(s("line", { class: `grid${t === 0 ? " zero" : ""}`, x1: m.l, x2: W - m.r, y1: r1(y(t)), y2: r1(y(t)) }));
      el.append(s("text", { class: "tick", x: m.l - 6, y: r1(y(t)) + 4, "text-anchor": "end" }, `${t}%`));
    }
    for (let t = X0; t <= X1; t += narrow && X1 - X0 > 6 ? 2 : 1) el.append(s("text", { class: "tick", x: r1(x(t)), y: H - 8, "text-anchor": "middle" }, narrow ? `’${String(t).slice(2)}` : String(t)));
    el.append(s("path", { class: "ln k-mute dash", "clip-path": "url(#xd-share-clip)", d: D.path.map(([yr, v], i) => `${i ? "L" : "M"}${r1(x(yr))} ${r1(y(v))}`).join("") }));
    if (!close) {
      el.append(s("circle", { class: "pt k-mute", cx: r1(x(T.year)), cy: r1(y(T.pct)), r: 5 }));
      el.append(s("text", { class: "note strong", x: r1(x(T.year) - 8), y: r1(y(T.pct) - 10), "text-anchor": "end" }, `${T.pct}% by the end of ${T.year}`));
    }
    el.append(s("path", { class: "ln k-1", d: D.series.map(([yr, v], i) => `${i ? "L" : "M"}${r1(x(yr))} ${r1(y(v))}`).join("") }));
    for (const [yr, v] of D.series) el.append(s("circle", { class: "pt k-1", cx: r1(x(yr)), cy: r1(y(v)), r: yr === LY ? 5 : 4 }));
    for (const o of D.own) el.append(s("line", { class: "own", x1: r1(x(o.y) - 11), x2: r1(x(o.y) + 11), y1: r1(y(o.pct)), y2: r1(y(o.pct)) }));
    el.append(s("text", { class: "end-l", x: r1(x(LY) + (close ? -10 : 10)), y: r1(y(LP) + (close ? -12 : 4)), "text-anchor": close ? "end" : "start" }, pct(LP, 1)));
    if (sched()) {
      el.append(s("circle", { class: "pt ring k-1", cx: r1(x(LY)), cy: r1(y(C.schedPct)), r: 6 }));
      // the ring's value only, on the side with room: its name is in the legend, so no label runs across earlier years
      el.append(s("text", { class: "end-l", x: r1(x(LY) + (close ? -11 : 11)), y: r1(y(C.schedPct) + 4), "text-anchor": close ? "end" : "start" }, pct(C.schedPct, 1)));
    }
    for (let yr = X0; yr <= X1; yr++) {
      const lines = [String(yr)], r = meas[yr], o = own[yr];
      if (r) lines.push(`${pct(r[1], 2)} of Jakarta's trips by public transport (${r[2]})`);
      if (sched() && yr === LY) lines.push(`Trains and TransJakarta only: ${pct(C.schedPct, 1)}`);
      if (o) lines.push(`The agency's own target: ${pct(o.pct, 2)}${r ? (r[1] >= o.pct ? ", met" : ", not met") : ""}${o.note ? ` (${o.note})` : ""}`);
      if (path[yr] != null && yr > X0) lines.push(`Equal yearly steps to ${T.pct}%: ${pct(path[yr], 1)}`);
      el.append(s("rect", { class: "hit", x: r1(x(yr - 0.5)), y: m.t, width: r1(x(yr + 0.5) - x(yr - 0.5)), height: r1(H - m.b - m.t), "data-tip": lines.join("\n") }));
    }
    return el;
  });

  const draw = () => {
    legend(leg, [["k-1", "The share as the agency counts it", "k-ln"], ["", `Equal yearly steps to ${T.pct}%`, "k-ref"], D.own.length && ["", "The agency's own target", "k-tick"], sched() && ["", "Trains and TransJakarta only", "k-ring"]].filter(Boolean));
    const o = own[LY];
    if (sched()) say(read, ["Counting trains and TransJakarta only, the agency's own table gives ", [pct(C.schedPct, 1)], ` of Jakarta's trips in ${C.year}: ${int(C.sched)} of ${int(C.all)} trips a day. The other `,
      `${f(C.allPct - C.schedPct, 1)} points of its ${pct(C.allPct, 1)} are online ojek, ride-hailing cars, taxis and bajaj, regular buses and angkot, boats and school buses. The table gives ${C.year} only.`]);
    else say(read, [`In ${LY} the agency counted `, [pct(LP, 1)], " of Jakarta's trips by public transport. ",
      o ? `Its own target for ${LY} was ${pct(o.pct, 1)}${LP >= o.pct ? ", so it met it" : ", so it missed it"}${o.note ? ` (the target was ${o.note})` : ""}. ` : "",
      `Equal yearly steps to ${T.pct}% by the end of ${T.year} would put it at `, [pct(PATH, 1)], `: ${f(PATH - LP, 1)} points higher.`]);
    paint();
    if (modes && C) {
      const mx = Math.max(...C.modes.map((r) => r[1]));
      modes.replaceChildren(h("h4", { text: `What the share counts: trips a day in Jakarta, ${C.year}` }), ...C.modes.map(([name, n, g]) =>
        h("div", { class: `xd-row${sched() && g !== "s" ? " dim" : ""}`, "data-tip": `${name}\n${int(n)} trips a day\n${pct((100 * n) / C.all, 1)} of all Jakarta's trips` },
          [h("span", { text: name }), h("span", { class: "xd-bar" }, h("i", { class: g === "s" ? "k-1" : g === "h" ? "k-4" : null, style: `width:${((100 * n) / mx).toFixed(1)}%` })), h("span", { text: int(n) })])));
    }
    const a = h("div"), b = h("div");
    tab.replaceChildren(a, b);
    table(a, "Jakarta's public-transport share of trips (%), the straight line to the target and the agency's own target", ["Year", "Counted share", `Equal steps to ${T.pct}%`, "Own target"],
      D.path.map(([yr, v]) => [yr, meas[yr] ? f(meas[yr][1], 2) : "—", f(v, 1), own[yr] ? f(own[yr].pct, 2) : "—"]));
    // where each year's share is from, under the table: one line for each source, with the years it gives
    const from = new Map();
    for (const [yr, , , src] of D.series) if (src) from.set(src, [...(from.get(src) ?? []), yr]);
    a.append(h("p", { class: "xd-hint", text: `Where each year's share is from. ${[...from].map(([src, yrs]) => `${yrs.length > 1 && yrs[yrs.length - 1] - yrs[0] === yrs.length - 1 ? `${yrs[0]} to ${yrs[yrs.length - 1]}` : yrs.join(", ")}: ${src}`).join("; ")}.` }));
    if (C) table(b, `Trips a day in Jakarta by kind of transport, ${C.year} (${C.source})`, ["Kind", "Trips a day", "% of all trips"],
      [...C.modes.map(([name, n]) => [name, int(n), f((100 * n) / C.all, 2)]), [`All ${Word(C.modes.length).toLowerCase()}`, int(C.publicTrips), f(C.allPct, 2)], ["Trains and TransJakarta", int(C.sched), f(C.schedPct, 2)], ["All trips, public or not", int(C.all), "100"]]);
  };
  chips(root.querySelector("[data-counts]"), (v) => { st.counts = v; draw(); });
  chips(root.querySelector("[data-zoom]"), (v) => { st.zoom = v; draw(); });
  draw();
}
