// "Your city's commute": one city or regency of the thirteen, picked from the menu or on the map. How its commuters
// travel, when they leave, how far and how long they go and what a day costs (BPS's 2023 tables), where they go
// (Table 2), and the residents within a walk of a frequent stop (this study). A second place can be set beside it.
import { data, h, s, int, pct, f, chips, table, legend, say } from "./explore-dom.js";

const FACETS = [["mode", "How they travel", ["k-2", "k-1", ""]], ["leave", "When they leave home"], ["far", "How far they go, one way"], ["long", "How long it takes, one way"], ["pay", "What a day's round trip costs"]];

export function initCity(root) {
  const D = data().city;
  if (!D || !root) return;
  const tool = root.closest(".xd-tool");
  const sel = root.querySelector("[data-city]"), lead = root.querySelector("[data-lead]"), leg = root.querySelector("[data-legend]"), box = root.querySelector("[data-facets]");
  const map = root.querySelector(".xd-map"), flows = map?.querySelector("[data-flows]"), tab = tool.querySelector('[data-table="city"]');
  const bySay = new Map(D.units.map((u) => [u.say, u]));
  const groups = Object.values(D.cmp);
  // one scale for each question over every place, so a bar keeps its length when the city changes
  const top = Object.fromEntries(FACETS.map(([q]) => [q, Math.max(...[...D.units, ...groups].flatMap((u) => u.p[q]))]));
  const st = { bps: sel.value, cmp: "none" };

  // BPS's shares to one decimal, as on the story page (in whole percent a city's three ways of travelling add to 99
  // or 101); a share too small to show at that precision is said so, never shown as 0.0%
  const small = (v, d) => (v > 0 && v < 0.5 * 10 ** -d ? `under ${d ? (10 ** -d).toFixed(d) : 1}%` : pct(v, d));
  const row = (label, v, max, cls, cv, tip, d = 1) => h("div", { class: "xd-row", "data-tip": tip }, [h("span", { text: label }),
    h("span", { class: "xd-bar" }, [h("i", { class: cls || null, style: `width:${Math.max(0, (100 * v) / max).toFixed(1)}%` }), cv != null && h("u", { style: `left:${Math.min(100, (100 * cv) / max).toFixed(1)}%` })]),
    h("span", {}, [small(v, d), cv != null && h("small", { text: ` · ${small(cv, d)}` })])]);
  const facet = (title, rows) => h("div", { class: "xd-facet chart", role: "group", "aria-label": title }, [h("h4", { text: title }), ...rows]);

  const draw = () => {
    const u = D.units.find((x) => x.bps === st.bps) ?? D.units[0], c = st.cmp === "none" ? null : D.cmp[st.cmp];
    say(lead, [[u.say], ": ", [int(u.commuters)], ` people, ${pct(u.cpct, 1)} of its residents aged 5 and over, cross a city or regency boundary to work or school`,
      c ? `. Across ${c.say === "Greater Jakarta" ? "the whole region" : c.say} it is ${pct(c.cpct, 1)}.` : "."]);
    leg.hidden = !c;
    if (c) legend(leg, [["k-n", u.say], ["", c.say === "Greater Jakarta" ? "The whole region" : c.say, "k-tick"]]);
    const vs = (cv, d = 0) => (c ? `\n${c.say}: ${pct(cv, d)}` : "");
    const out = FACETS.map(([q, title, cls]) => facet(title, D.labels[q].map((lab, i) =>
      row(lab, u.p[q][i], top[q], cls?.[i], c ? c.p[q][i] : null, `${lab}\n${u.say}: ${pct(u.p[q][i], 1)} of commuters${vs(c?.p[q][i], 1)}`))));
    const dmax = Math.max(...u.dest.map((x) => x[2]), u.outside?.[1] ?? 0);
    out.push(facet("Where they go", [...u.dest.slice(0, 5).map(([to, n, p]) => row(to, p, dmax, "k-n", null, `${u.say} to ${to}\n${int(n)} commuters\n${pct(p, 1)} of ${u.say}'s commuters`)),
      u.outside && u.outside[0] > 0 && row("Outside Greater Jakarta", u.outside[1], dmax, "", null, `${u.say} to places outside Greater Jakarta\n${int(u.outside[0])} commuters`)]));
    // Jakarta's reach is a minimum (the minibus stops are not counted): said on the card wherever a Jakarta figure stands
    const minimum = D.stops && (u.jakarta || st.cmp === "jakarta" || st.cmp === "region");
    if (u.w500 != null) out.push(facet("Residents near a frequent stop", [
      row("Within a 500 m walk", u.w500, 100, "k-1", c?.w500, `A frequent bus or train stop within a 500 m walk\n${u.say}: ${pct(u.w500, 1)} of residents${vs(c?.w500, 1)}`, 1),
      row("Within a 1 km walk", u.w1k, 100, "k-1", c?.w1k, `A frequent bus or train stop within a 1 km walk\n${u.say}: ${pct(u.w1k, 1)} of residents${vs(c?.w1k, 1)}`, 1),
      minimum && h("p", { class: "xd-hint", text: `${u.jakarta ? "A minimum" : st.cmp === "jakarta" ? "Jakarta's figure is a minimum" : "The region's figure is a minimum in its Jakarta part"}: stops served only by Mikrotrans minibuses are not counted.` })]));
    box.replaceChildren(...out);

    // the map: the city lit, and a line to each place its commuters go
    for (const p of map.querySelectorAll(".xd-unit")) p.classList.toggle("on", p.dataset.bps === u.bps);
    const nmax = Math.max(...u.dest.map((x) => x[1]), 1);
    flows.replaceChildren(...u.dest.flatMap(([to, n]) => {
      const t = bySay.get(to);
      if (!t || t.x == null || u.x == null) return [];
      return [s("line", { class: "xd-flow", x1: u.x, y1: u.y, x2: t.x, y2: t.y, "stroke-width": Math.max(1.5, (18 * n) / nmax).toFixed(1), "stroke-opacity": (0.25 + (0.6 * n) / nmax).toFixed(2) }),
        s("circle", { class: "xd-flow-dot", cx: t.x, cy: t.y, r: 7 })];
    }));

    const rows = FACETS.flatMap(([q, title]) => D.labels[q].map((lab, i) => [`${title}: ${lab}`, pct(u.p[q][i], 1), ...(c ? [pct(c.p[q][i], 1)] : [])]));
    rows.push(...u.dest.map(([to, n, p]) => [`Goes to ${to}`, `${pct(p, 1)} (${int(n)})`, ...(c ? ["—"] : [])]));
    if (u.outside) rows.push(["Goes outside Greater Jakarta", `${pct(u.outside[1], 1)} (${int(u.outside[0])})`, ...(c ? ["—"] : [])]);
    rows.push(["Residents within a 500 m walk of a frequent stop", pct(u.w500, 2), ...(c ? [pct(c.w500, 2)] : [])], ["Residents within a 1 km walk of a frequent stop", pct(u.w1k, 2), ...(c ? [pct(c.w1k, 2)] : [])]);
    table(tab, `${u.say}: commuters who cross a city or regency boundary, BPS's survey of ${D.survey}, as shares of its commuters; and its residents near a frequent stop`, ["", u.say, ...(c ? [c.say] : [])], rows);
  };

  sel.addEventListener("change", () => { st.bps = sel.value; draw(); });
  map.addEventListener("click", (e) => { const p = e.target instanceof Element ? e.target.closest(".xd-unit") : null; if (p) { st.bps = p.dataset.bps; sel.value = st.bps; draw(); } });
  chips(root.querySelector("[data-cmp]"), (v) => { st.cmp = v; draw(); });
  draw();
}
