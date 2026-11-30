// "Is it cheaper? What if": the share of modelled commuter trips on which a day by bus or train costs no more than a
// day by motorbike, under each parking and fuel case the study computed. Only the recorded cases can be picked; nothing
// is worked out between them. The plan's wording rule is applied to the chosen case, and the cost model's failed check
// stays beside it.
import { data, s, f, int, pct, r1, rp, lin, frame, svg, table, legend, say, h } from "./explore-dom.js";

export function initCost(root) {
  const D = data().cost;
  if (!D || !root) return;
  const plot = root.querySelector("[data-plot]"), read = root.querySelector("[data-read]"), tab = root.querySelector('[data-table="cost"]'), big = root.querySelector("[data-big]"), wordEl = root.querySelector("[data-word]");
  const groups = [...root.querySelectorAll("[data-variant]")];
  const [HI, LO] = D.bands, word = (v) => (v >= HI ? D.words[0] : v >= LO ? D.words[1] : D.words[2]);
  const st = { k: "main" };
  const leg = h("ul", { class: "legend xd-leg" });
  plot.before(leg);
  legend(leg, [["zone z0", `below ${LO}%: ${D.words[2]}`], ["zone z1", `${LO}% to ${HI}%: ${D.words[1]}`], ["zone z2", `${HI}% or more: ${D.words[0]}`], ["k-1", "the chosen case", "k-dot"], ["", "the other cases", "k-ring"]]);
  for (const i of leg.querySelectorAll("i.k-ring")) i.style.borderColor = "var(--ink)";
  // each band named inside the track, in the plan's words less "on cost"
  const short = D.words.map((w) => w.replace(" on cost", ""));
  const name = (v) => `${v.group}: ${v.say.toLowerCase()}`;
  // what a day's parking costs in a case, in one form for every case: the motorbike's price first, since the share
  // compares the bus or train with the motorbike; then the car's, which sets only the car's typical day
  const prices = (v) => (v.mb == null && v.carPark == null ? "" : v.mb === 0 && v.carPark === 0 ? "nothing to pay for a motorbike or a car"
    : [v.mb != null && `${rp(v.mb)} a day for a motorbike`, v.carPark != null && `${rp(v.carPark)}${v.mb != null ? "" : " a day"} for a car`].filter(Boolean).join(", "));
  const paren = (v) => (prices(v) ? ` (${prices(v)})` : "");
  const main = D.variants.find((v) => v.k === "main") ?? D.variants[0];

  const paint = frame(plot, (W, narrow) => {
    const H = 122, m = { l: 14, r: 14 }, x = lin(0, 100, m.l, W - m.r), y0 = 26, bh = 60;
    const cur = D.variants.find((v) => v.k === st.k) ?? D.variants[0];
    const el = svg(W, H, "xd-cost", `The share of trips on which the bus or train costs no more than the motorbike, in each case computed: ${D.variants.map((v) => `${name(v)} ${pct(v.share, 0)}`).join("; ")}.`);
    [[0, LO, "z0"], [LO, HI, "z1"], [HI, 100, "z2"]].forEach(([a, b, c]) => el.append(s("rect", { class: `zone ${c}`, x: r1(x(a) + 1), y: y0, width: r1(x(b) - x(a) - 2), height: bh, rx: 3 })));
    // the bands are named inside the track only where all three names fit; otherwise the legend above names them, so
    // the one word on a narrow chart is never a band no case reaches
    const names = [[0, LO, short[2]], [LO, HI, short[1]], [HI, 100, short[0]]];
    if (names.every(([a, b, t]) => t.length * 7.2 + 12 <= x(b) - x(a))) for (const [a, , t] of names) el.append(s("text", { class: "zone-l", x: r1(x(a) + 8), y: y0 + bh - 9 }, t));
    for (const t of [0, LO, HI, 100]) el.append(s("text", { class: "tick", x: r1(x(t)), y: y0 + bh + 16, "text-anchor": t === 0 ? "start" : t === 100 ? "end" : "middle" }, `${t}%`));
    for (const v of D.variants.filter((q) => q !== cur)) el.append(s("circle", { class: "pt k-n", cx: r1(x(v.share)), cy: y0 + 20, r: 6, "data-tip": `${name(v)}\n${pct(v.share, 0)} of trips\n"${word(v.share)}"` }));
    el.append(s("circle", { class: "pt k-1", cx: r1(x(cur.share)), cy: y0 + 20, r: 9, "data-tip": `${name(cur)}\n${pct(cur.share, 0)} of trips\n"${word(cur.share)}"` }));
    el.append(s("text", { class: "end-l", x: r1(x(cur.share)), y: y0 - 8, "text-anchor": cur.share > 85 ? "end" : cur.share < 15 ? "start" : "middle" }, narrow ? pct(cur.share, 0) : `${cur.say}: ${pct(cur.share, 0)}`));
    return el;
  });

  const draw = () => {
    const v = D.variants.find((q) => q.k === st.k) ?? D.variants[0];
    for (const g of groups) for (const b of g.querySelectorAll("button")) b.setAttribute("aria-pressed", b.dataset.v === st.k ? "true" : "false");
    big.textContent = pct(v.share, 0);
    wordEl.textContent = word(v.share);
    const km = (x) => f(x, 1).replace(/\.0$/, "");
    const what = v.kml != null ? `If a motorbike goes ${km(v.kml)} km on a litre${D.kmMain != null ? `, not ${km(D.kmMain)}` : ""}, with paid parking as in the main case${paren(main)}`
      : v.k === "main" ? `With paid parking at work${paren(v)}` : `With ${v.say.toLowerCase()} at work${paren(v)}`;
    say(read, [`${what}, a day by bus or train costs no more than a day by motorbike on `, [pct(v.share, 0)], " of the modelled commuter trips. By the rule set beforehand that reads ", [`"${word(v.share)}"`], ".",
      // a model's figure: said to the thousand, with "about"; the table keeps every digit
      v.car != null ? ` A car's typical day in this case: about ${rp(Math.round(v.car / 1000) * 1000)}.` : "",
      v.bands && v.k !== "main" && D.t6 ? ` With this parking, ${pct(v.bands.share_lt_10000_pct, 0)} of the model's commutes would cost under Rp 10,000 a day (BPS's survey: ${pct(D.t6.bps.share_lt_10000_pct, 1)}) and ${pct(v.bands.share_ge_25000_pct, 0)} would cost Rp 25,000 or more (${pct(D.t6.bps.share_ge_25000_pct, 1)}).` : ""]);
    paint();
  };
  table(tab, "The share of modelled commuter trips on which a day by bus or train costs no more than a day by motorbike, in each case computed", ["Case", "Share of trips (%)", "Reads", "A car's typical day (Rp)"],
    D.variants.map((v) => [`${name(v)}${v.kml != null ? "" : paren(v)}`, f(v.share, 0), word(v.share), v.car != null ? int(v.car) : "—"]));
  for (const g of groups) for (const b of g.querySelectorAll("button")) b.addEventListener("click", () => { st.k = b.dataset.v; draw(); });
  draw();
}
