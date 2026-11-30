// "The jam clock": how much longer a trip takes than on empty roads, each hour of the week (TomTom's yearly index), for the city
// centre or the metro area. The reader picks an hour to leave, on the grid or with the two menus, and reads that hour;
// below, the same measure on highways and on other roads, where TomTom's record splits them.
import { data, h, s, f, r1, chips, frame, svg, table, legend, say, hourSaid } from "./explore-dom.js";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

export function initClock(root) {
  const D = data().clock;
  if (!D || !root) return;
  const plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), read = root.querySelector("[data-read]"), tab = root.querySelector('[data-table="clock"]'), roads = root.querySelector("[data-roads]");
  const day = root.querySelector("[data-day]"), hour = root.querySelector("[data-hour]");
  const st = { area: "center", i: Number(day.value) * 24 + Number(hour.value) };
  // one whole number serves the colour and the words, so a band's edge and "0%" cannot disagree with what is said
  const E = D.steps, whole = (c) => Math.round(c), q = (v) => { let k = 0; while (k < E.length && whole(v) >= E[k]) k++; return k; };
  const longer = (c) => (whole(c) > 0 ? `${whole(c)}% longer than on empty roads` : "no longer than on empty roads");
  const YEAR = D.year != null ? `, ${D.year}` : "";

  const paint = frame(plot, (W, narrow) => {
    const A = D.areas[st.area], lw = narrow ? 30 : 44, ch = narrow ? 20 : 24, top = 20, cw = (W - lw - 2) / 24, H = top + 7 * (ch + 2) + 4;
    const el = svg(W, H, "heat", `How much longer a trip takes than on empty roads, each hour of the week, ${A.say}${YEAR}.`);
    for (let c = 0; c < 24; c += narrow ? 6 : 3) el.append(s("text", { class: "tick", x: r1(lw + c * cw + cw / 2), y: 13, "text-anchor": "middle" }, narrow ? String(c) : hourSaid(c)));
    DAYS.forEach((d, r) => el.append(s("text", { class: "row-label", x: lw - 6, y: r1(top + r * (ch + 2) + ch / 2 + 4), "text-anchor": "end" }, d.slice(0, 3))));
    let sel = null;
    A.c.forEach((c, i) => {
      if (c == null) return;
      const rect = s("rect", { class: `heat-c q${q(c)}${i === st.i ? " top" : ""}`, x: r1(lw + (i % 24) * cw), y: r1(top + Math.floor(i / 24) * (ch + 2)), width: r1(cw), height: ch, rx: 2, "data-i": i,
        "data-tip": `${DAYS[Math.floor(i / 24)]}s, ${hourSaid(i % 24)}\n${longer(c)}\n${f(A.v[i], 1)} km/h on average` });
      if (i === st.i) sel = rect; else el.append(rect);
    });
    if (sel) el.append(sel);      // the chosen hour last, so its ring is not covered
    return el;
  });

  const draw = () => {
    const A = D.areas[st.area], d = Math.floor(st.i / 24), hh = st.i % 24, c = A.c[st.i];
    const dayC = A.c.slice(d * 24, d * 24 + 24), worst = dayC.indexOf(Math.max(...dayC));
    legend(leg, [...E.map((e, k) => [`q${k}`, k ? `${E[k - 1]}% to ${e}%` : `under ${e}%`]), [`q${E.length}`, `${E[E.length - 1]}% or more`]]);
    say(read, ["Leaving at ", [hourSaid(hh)], " on a ", [DAYS[d]], `, a trip in ${A.say} takes `, [longer(c)],
      whole(c) > 0 ? `: what takes 30 minutes on empty roads takes about ${f(30 * (1 + c / 100), 0)} minutes. ` : ". ", `Traffic moves at ${f(A.v[st.i], 1)} km/h on average. `,
      // "most delayed", not "slowest": the hour with the longest extra time is not always the hour with the lowest speed
      worst === hh ? `That is ${DAYS[d]}'s most delayed hour.` : `${DAYS[d]}'s most delayed hour is ${hourSaid(worst)}: ${longer(dayC[worst])}.`]);
    paint();
    if (roads) {
      const rows = A.roads.flatMap(([name, r]) => [[`${name}, whole day`, r.base], [`${name}, morning peak (${hourSaid(r.amH)})`, r.am], [`${name}, evening peak (${hourSaid(r.pmH)})`, r.pm]]).filter(([, v]) => v != null);
      const mx = Math.max(...rows.map(([, v]) => v));
      roads.replaceChildren(h("h4", { text: `By kind of road, ${A.say}: extra travel time over empty roads` }), ...rows.map(([lab, v]) =>
        h("div", { class: "xd-row", "data-tip": `${lab}\n${longer(v)}` }, [h("span", { text: lab }), h("span", { class: "xd-bar" }, h("i", { class: "k-2", style: `width:${((100 * v) / mx).toFixed(1)}%` })), h("span", { text: `+${whole(v)}%` })])));
    }
    table(tab, `Extra travel time over empty roads (%), each hour of the week, ${A.say}${YEAR}`, ["", ...Array.from({ length: 24 }, (_, k) => String(k))], DAYS.map((dn, r) => [dn, ...A.c.slice(r * 24, r * 24 + 24).map((v) => (v == null ? "—" : String(whole(v))))]));
  };
  const pick = (i) => { st.i = i; day.value = String(Math.floor(i / 24)); hour.value = String(i % 24); draw(); };
  plot.addEventListener("click", (e) => { const c = e.target instanceof Element ? e.target.closest("[data-i]") : null; if (c) pick(Number(c.dataset.i)); });
  day.addEventListener("change", () => pick(Number(day.value) * 24 + Number(hour.value)));
  hour.addEventListener("change", () => pick(Number(day.value) * 24 + Number(hour.value)));
  chips(root.querySelector("[data-area]"), (v) => { st.area = v; draw(); });
  draw();
}
