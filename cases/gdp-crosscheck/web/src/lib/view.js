// Shapes the exported records into what the charts and tables need. Selection and
// formatting only: every value is read from checks.json / summary.json / portwatch.json.

import * as K from "./charts.js";
import C from "../data/checks.json";
import S from "../data/summary.json";
import PW from "../data/portwatch.json";

const { f, sg, pc, tq } = K;
export const BY = Object.fromEntries(C.map((c) => [c.id, c]));
export const W = S.windows;
export const SET_WORD = { train: "fitted", excluded: "not used", test: "tested", before: "before the fit" };
export const CLAUSE_NAME = { coal: "Coal mining", metal_ores: "Metal-ore mining" };

// numbers as words for sentences that start with one ("Four of the eight checks…")
const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
export const word = (n) => WORDS[n] ?? String(n);
export const Word = (n) => { const w = word(n); return w[0].toUpperCase() + w.slice(1); };

/** Growth lines, the gap bars and the table for one sector pair (a check or a G-G4 clause). */
export function sector(rec, { title, officialName, evidenceName, w = 880 }) {
  const q = rec.freq === "quarterly";
  const pts = rec.series.map((r) => ({ ...r, t: tq(r) }));
  const lastT = Math.max(...pts.filter((p) => p.official != null || p.indicator != null).map((p) => p.t));
  const xDomain = [W.train[0], q ? Math.ceil((lastT + 0.2) * 4) / 4 : Math.ceil(lastT)];
  const shown = pts.filter((p) => p.t >= xDomain[0]);
  const tip = (p) => [p.period, `official ${f(p.official, 2)}%`, `${evidenceName} ${f(p.indicator, 1)}%`,
    `evidence-implied ${f(p.fitted, 2)}%`, `gap ${sg(p.gap, 2)} pp`, SET_WORD[p.set]].join("\n");
  const aria = `${title}: official growth and ${evidenceName} growth, ${W.train[0]} to ${shown[shown.length - 1].period}`;
  const growth = K.timeChart({
    xDomain, windows: W, step: q ? 0.25 : 1, aria, w, h: w < 800 ? 320 : 300,
    lines: [
      { label: evidenceName, cls: "l-indicator", points: shown.map((p) => ({ t: p.t, v: p.indicator })) },
      { label: "evidence-implied", cls: "l-fitted", points: shown.map((p) => ({ t: p.t, v: p.fitted })) },
      { label: officialName, cls: "l-official", points: shown.map((p) => ({ t: p.t, v: p.official })) },
    ],
    tips: shown.filter((p) => p.official != null || p.indicator != null).map((p) => ({ t: p.t, text: tip(p) })),
  });
  const gap = K.gapChart({
    xDomain, windows: W, step: q ? 0.25 : 1, margin: rec.margin_pp, mean: rec.test.m, w,
    aria: `${title}: gap between official growth and the evidence-implied figure, with the registered margin`,
    rows: shown.filter((p) => p.gap != null).map((p) => ({ t: p.t, gap: p.gap, set: p.set, text: tip(p) })),
  });
  const rows = shown.filter((p) => p.official != null || p.indicator != null);
  return { growth, gap, rows, q };
}

export function g5() {
  const c = BY["G-G5"];
  const years = c.years.map((y) => ({ ...y, text: `${y.year}\nrank correlation ${f(y.rho, 2)}\n${y.n} provinces\n${SET_WORD[y.set]}` }));
  const chart = K.rhoChart({ years, agree: c.threshold.agree_rho, disagree: c.threshold.disagree_rho,
    medianTest: c.median_rho_test, medianTrain: c.median_rho_train, windows: W,
    aria: "Rank correlation across provinces between electricity growth and official growth, each year" });
  const test = c.years.filter((y) => y.set === "test");
  const all = test.flatMap((y) => y.provinces);
  const lim = (k) => { const v = all.map((p) => p[k]).sort((a, b) => a - b); return [v[0], v[v.length - 1]]; };
  const dom = { x: lim("electricity"), y: lim("official") };
  const panels = test.map((y) => ({
    year: y.year, rho: y.rho, n: y.n,
    svg: K.scatter({ dom, title: `${y.year} · rank correlation ${f(y.rho, 2)}`, xLabel: "electricity growth, %",
      yLabel: "official growth, %", aria: `${y.year}: official growth against electricity growth by province`,
      pts: y.provinces.map((p) => ({ x: p.electricity, y: p.official,
        text: `${title(p.province)}\nofficial ${f(p.official, 2)}%\nelectricity ${f(p.electricity, 1)}%` })) }),
  }));
  return { c, chart, panels };
}

export const title = (s) => s.toLowerCase().replace(/(^|[\s.(])([a-z])/g, (m, a, b) => a + b.toUpperCase())
  .replace(/^Di /, "DI ").replace(/^Dki /, "DKI ").replace(/^Kep\. /, "Kep. ");

export function g6() {
  const c = BY["G-G6"];
  const n = c.national;
  const rows = [
    { label: "Indonesia", strong: true, lo: n.lo, hi: n.hi, train_mean: n.train_mean, test_mean: n.test_mean,
      in_band: n.in_band, text: `Indonesia (shown beside, decides nothing)\nusual gap ${f(n.train_mean, 1)} pp, range ${f(n.lo, 1)} to ${f(n.hi, 1)}\ngap since ${W.test_from}: ${f(n.test_mean, 1)} pp` },
    ...[...c.provinces].sort((a, b) => a.train_mean - b.train_mean).map((p) => ({
      label: title(p.province), lo: p.lo, hi: p.hi, train_mean: p.train_mean, test_mean: p.test_mean, in_band: p.in_band,
      text: `${title(p.province)}\nusual gap ${f(p.train_mean, 1)} pp (${p.n_train} years), range ${f(p.lo, 1)} to ${f(p.hi, 1)}\ngap since ${W.test_from}: ${f(p.test_mean, 1)} pp · ${p.in_band ? "inside" : "outside"}` })),
  ];
  const chart = K.bandRows({ rows, xLabel: "accounts growth minus survey growth, percentage points",
    aria: "Each province's usual gap between household consumption in the accounts and survey spending, and its gap since the test began" });
  return { c, chart, rows };
}

export function g7() {
  const c = BY["G-G7"];
  const rows = c.series.map((r) => ({ ...r, text: `${r.year}\nfixed partners ${f(r.ratio, 3)}\nall reporters ${f(r.ratio_all, 3)} (${r.reporters_all})\n${SET_WORD[r.set]}` }));
  const chart = K.ratioChart({ rows, band: c.band, windows: W,
    aria: "Partners' recorded imports from Indonesia divided by Indonesia's recorded exports, each year, with the registered band" });
  return { c, chart, rows };
}

export function g8() {
  const c = BY["G-G8"];
  const names = { manufacturing: "Manufacturing (G-G1 pair)", sea_transport: "Sea transport (G-G2 pair)" };
  const groups = Object.entries(c.pairs).map(([k, p]) => ({
    label: names[k],
    bars: ["base", "mid", "late"].map((per) => {
      const P = p.periods[per];
      const v = per === "base" ? 1 : p.relative_to_base[per];
      return { cls: per, label: `${P.years[0]}–${P.years[1]}`, v,
        text: `${names[k]} · ${P.years[0]}–${P.years[1]}\nspread of official ${f(P.sd_official, 2)} · of evidence ${f(P.sd_indicator, 2)}\nratio ${f(P.ratio, 3)} · ÷ first period ${f(v, 2)}` };
    }),
  }));
  const chart = K.steadyChart({ groups, floor: c.ratio_floor,
    aria: "How the spread of official growth compares with the spread of its evidence, relative to 2011 to 2014" });
  return { c, chart, groups, names };
}

export function portwatch() {
  const qs = PW.quarters.map((r) => ({ ...r, t: tq(r) }));
  const xDomain = [Math.floor(qs[0].t), Math.ceil((qs[qs.length - 1].t + 0.2) * 4) / 4];
  const mk = (a, al, b, bl, what) => K.timeChart({
    xDomain, shade: false, w: 600, h: 280, step: 0.25, xEvery: 1, windows: W,
    aria: `${al} against ${bl}, year-on-year, quarterly`,
    lines: [{ label: al, cls: "l-indicator", points: qs.map((r) => ({ t: r.t, v: r[a] })) },
            { label: bl, cls: "l-official", points: qs.map((r) => ({ t: r.t, v: r[b] })) }],
    tips: qs.map((r) => ({ t: r.t, text: `${r.period}\n${al} ${f(r[a], 1)}%\n${bl} ${f(r[b], 1)}%` })),
  });
  return {
    calls: mk("calls_yoy", "ship calls", "sea_transport_yoy", "official sea transport"),
    cargo: mk("cargo_yoy", "ship cargo", "goods_trade_yoy", "official goods trade"),
    rows: PW.quarters,
  };
}

export function share(w = 880) {
  const x = S.context;
  const other = 1 - x.covered_share - x.services_unmeasured_share;
  return {
    svg: K.shareBar({ aria: "Share of GDP the checks pair with an independent measure, and the share of services they cannot see",
      parts: [{ cls: "covered", share: x.covered_share, label: "paired with evidence" },
              { cls: "services", share: x.services_unmeasured_share, label: "services, no measure here" },
              { cls: "other", share: other, label: "farming, building, oil and gas, taxes" }] }),
    other,
  };
}
