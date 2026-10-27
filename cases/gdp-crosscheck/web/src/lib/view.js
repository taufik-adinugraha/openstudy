// Shapes the exported records into what the charts, keys and tables need. Selection and
// formatting only: every value, window and outcome word is read from checks.json / summary.json /
// portwatch.json / meta.json. Each chart comes back as a {wide, narrow} pair.

import * as K from "./charts.js";
import C from "../data/checks.json";
import S from "../data/summary.json";
import PW from "../data/portwatch.json";
import M from "../data/meta.json";

const { f, sg, pc, tq } = K;
export const BY = Object.fromEntries(C.map((c) => [c.id, c]));
export const W = S.windows;
export const ROLE = M.role_word;
export const WORDS = M.outcome_words;

const NUM = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
export const word = (n) => NUM[n] ?? String(n);
export const Word = (n) => { const w = word(n); return w[0].toUpperCase() + w.slice(1); };
export const join = (xs) => (xs.length < 2 ? xs.join("") : xs.slice(0, -1).join(", ") + " and " + xs[xs.length - 1]);
export const years = (ys) => {
  const s = [...new Set(ys)].sort((a, b) => a - b);
  if (!s.length) return "";
  if (s.length === 1) return String(s[0]);
  const gaps = [];
  for (let y = s[0]; y <= s[s.length - 1]; y++) if (!s.includes(y)) gaps.push(String(y));
  return gaps.length ? `${s[0]}–${s[s.length - 1]} without ${join(gaps)}` : `${s[0]}–${s[s.length - 1]}`;
};
/** A direction word from a sign, never typed: dir(m, "above", "below"). */
export const dir = (v, pos, neg, zero = "at") => (v > 0 ? pos : v < 0 ? neg : zero);
export const fitName = (c) => `the ${c.windows.fitted[0]}–${c.windows.fitted[1]} fitted line`;
export const weakLabel = "weak test";

const pair = (fn, args) => ({ wide: fn({ ...args, size: args.size || "wide" }), narrow: fn({ ...args, size: "narrow" }) });

/** Growth lines, the gap bars and the table for one sector pair (a check or a G-G4 clause). */
export function sector(rec, { title, officialName, evidenceName, size = "wide", plain = false }) {
  const q = rec.freq === "quarterly";
  const pts = rec.series.map((r) => ({ ...r, t: tq(r) }));
  const lastT = Math.max(...pts.filter((p) => p.official != null || p.indicator != null).map((p) => p.t));
  const xDomain = [W.train[0], q ? Math.ceil((lastT + 0.2) * 4) / 4 : Math.ceil(lastT)];
  const shown = pts.filter((p) => p.t >= xDomain[0]);
  const fl = plain ? "what the check expected" : fitName(rec);
  // A year with no value reads "no data", not "—%".
  const val = (v, d, unit) => (v == null ? "no data" : `${f(v, d)}${unit}`);
  const tip = (p) => [p.period, `official ${val(p.official, 2, "%")}`, `${evidenceName} ${val(p.indicator, 1, "%")}`,
    `${fl} ${val(p.fitted, 2, "%")}`, `gap ${p.gap == null ? "no data" : `${sg(p.gap, 2)} points`}`, ROLE[p.role]].join("\n");
  const aria = `${title}: official growth, ${evidenceName} and ${fl}, ${shown[0].period} to ${shown[shown.length - 1].period}.`;
  const lines = [
    { label: evidenceName, cls: "l-indicator", points: shown.map((p) => ({ t: p.t, v: p.indicator })) },
    { label: plain ? "what the check expected" : "fitted line", cls: "l-fitted", points: shown.map((p) => ({ t: p.t, v: p.fitted })) },
    { label: officialName, cls: "l-official", points: shown.map((p) => ({ t: p.t, v: p.official })) },
  ].filter((l) => l.points.some((p) => p.v != null));
  const tips = shown.filter((p) => p.official != null || p.indicator != null).map((p) => ({ t: p.t, text: tip(p) }));
  const growth = pair(K.timeChart, { xDomain, win: rec.windows, step: q ? 0.25 : 1, aria, lines, tips, size,
                                     yLabel: plain ? "% a year" : "% year on year" });
  const gap = pair(K.gapChart, {
    xDomain, win: rec.windows, step: q ? 0.25 : 1, margin: rec.margin_pp, mean: rec.test.m, size,
    aria: `${title}: official growth minus ${fl}, each period, with the registered margin over the tested years.`,
    rows: shown.filter((p) => p.gap != null).map((p) => ({ t: p.t, gap: p.gap, role: p.role, text: tip(p) })),
  });
  const rows = shown.filter((p) => p.official != null || p.indicator != null);
  return { growth, gap, rows, q, fl };
}

export const title = (s) => s.toLowerCase().replace(/(^|[\s.(])([a-z])/g, (m, a, b) => a + b.toUpperCase())
  .replace(/^Di /, "DI ").replace(/^Dki /, "DKI ").replace(/^Kep\. /, "Kep. ");
export const short = (s) => title(s).replace(/^Sumatera /, "Sum. ").replace(/^Kalimantan /, "Kal. ")
  .replace(/^Sulawesi /, "Sul. ").replace(/^Nusa Tenggara /, "N.T. ").replace("Kep. Bangka Belitung", "Bangka Bel.")
  .replace("DI Yogyakarta", "Yogyakarta").replace("DKI Jakarta", "Jakarta");

export function g5(size = "wide") {
  const c = BY["G-G5"];
  const ys = c.years.map((y) => ({ ...y, text: `${y.year}\nrank correlation ${f(y.rho, 2)}\n${y.n} provinces\n${ROLE[y.role] ?? y.role}` }));
  const chart = pair(K.rhoChart, { years: ys, agree: c.threshold.agree_rho, disagree: c.threshold.disagree_rho,
    medianTest: c.median_rho_test, win: c.windows, size,
    aria: `Rank correlation across provinces between electricity growth and official growth, each year ${c.years[0].year} to ${c.years[c.years.length - 1].year}.` });
  const test = c.years.filter((y) => y.role === "tested");
  const all = test.flatMap((y) => y.provinces);
  const lim = (k) => { const v = all.map((p) => p[k]).sort((a, b) => a - b); return [v[0], v[v.length - 1]]; };
  const dom = { x: lim("electricity"), y: lim("official") };
  const panels = test.map((y) => ({
    year: y.year, rho: y.rho, n: y.n,
    svg: K.scatter({ dom, title: `${y.year} · rank correlation ${f(y.rho, 2)}`, xLabel: "electricity growth, %",
      yLabel: "official growth, %", aria: `${y.year}: official growth against electricity growth, ${y.n} provinces.`,
      pts: y.provinces.map((p) => ({ x: p.electricity, y: p.official,
        text: `${title(p.province)}\nofficial ${f(p.official, 2)}%\nelectricity ${f(p.electricity, 1)}%` })) }),
  }));
  const provinces = [...new Set(all.map((p) => p.province))].sort();
  const grid = provinces.map((p) => ({ province: title(p), cells: test.map((y) => y.provinces.find((x) => x.province === p) ?? null) }));
  return { c, chart, panels, grid, testYears: test.map((y) => y.year) };
}

export function g6(size = "wide") {
  const c = BY["G-G6"];
  const n = c.national;
  const rows = [
    { label: "Indonesia", short: "Indonesia", strong: true, lo: n.lo, hi: n.hi, train_mean: n.train_mean, test_mean: n.test_mean,
      in_band: n.in_band, text: `Indonesia (shown beside, decides nothing)\nusual gap ${sg(n.train_mean, 1)} points, range ${f(n.lo, 1)} to ${f(n.hi, 1)}\ngap since ${W.test_from}: ${sg(n.test_mean, 1)} points` },
    ...[...c.provinces].sort((a, b) => a.train_mean - b.train_mean).map((p) => ({
      label: title(p.province), short: short(p.province), lo: p.lo, hi: p.hi, train_mean: p.train_mean, test_mean: p.test_mean,
      in_band: p.in_band, n_train: p.n_train, band_years: p.band_years,
      text: `${title(p.province)}\nusual gap ${sg(p.train_mean, 1)} points (${p.band_years[0]}–${p.band_years[1]}), range ${f(p.lo, 1)} to ${f(p.hi, 1)}\ngap since ${W.test_from}: ${sg(p.test_mean, 1)} points · ${p.in_band ? "inside" : "outside"}` })),
  ];
  const chart = pair(K.bandRows, { rows, size, xLabel: "accounts growth minus survey growth, points",
    aria: "Each province's usual gap between the growth of household consumption in the accounts and of survey spending per person, and its gap since the test began." });
  return { c, chart, rows };
}

// `rec` replaces the September record when a later vintage of the same check is passed in (the article passes the
// October one: partners kept reporting, so the latest years' ratios moved).
export function g7(size = "wide", rec = null) {
  const c = rec ?? BY["G-G7"];
  const rows = c.series.map((r) => ({ ...r, text: `${r.year}\nall reporters ${f(r.ratio_all, 3)} (${r.reporters_all} reporters)\nsame partners ${f(r.ratio_panel_matched, 3)}\n${ROLE[r.role] ?? r.role}` }));
  const win = { fitted: c.band.years, fittedWord: "band", tested: [c.test_years[0], c.test_years[c.test_years.length - 1]], excluded: W.excluded };
  const chart = pair(K.ratioChart, { rows, band: c.band, win, size,
    aria: `Partners' recorded imports from Indonesia divided by Indonesia's recorded exports, each year ${rows[0].year} to ${rows[rows.length - 1].year}, with the registered band.` });
  return { c, chart, rows };
}

export function g8(size = "wide") {
  const c = BY["G-G8"];
  const names = { manufacturing: "Manufacturing (G-G1 pair)", sea_transport: "Sea transport (G-G2 pair)" };
  const shorts = { manufacturing: "Manufacturing", sea_transport: "Sea transport" };
  const groups = Object.entries(c.pairs).map(([k, p]) => ({
    label: names[k], short: shorts[k],
    bars: ["base", "mid", "late"].map((per) => {
      const P = p.periods[per];
      const v = per === "base" ? 1 : p.relative_to_base[per];
      return { cls: per, label: `${P.years[0]}–${P.years[1]}`, short: `${String(P.years[0]).slice(2)}–${String(P.years[1]).slice(2)}`, v,
        text: `${names[k]} · ${P.years[0]}–${P.years[1]}\nspread of official growth ${f(P.sd_official, 2)} · of the evidence ${f(P.sd_indicator, 2)}\nratio ${f(P.ratio, 3)} · ÷ first period ${f(v, 2)}` };
    }),
  }));
  const b = c.base_years;
  const chart = pair(K.steadyChart, { groups, floor: c.ratio_floor, size,
    aria: `How the spread of official growth compares with the spread of its evidence, relative to ${b[0]}–${b[1]}.` });
  return { c, chart, groups, names };
}

export function portwatch(size = "wide") {
  const qs = PW.quarters.map((r) => ({ ...r, t: tq(r) }));
  const xDomain = [Math.floor(qs[0].t), Math.ceil((qs[qs.length - 1].t + 0.2) * 4) / 4];
  const mk = (a, al, b, bl) => ({
    wide: K.timeChart({ xDomain, shade: false, step: 0.25, size: "narrow", h: 260,
      aria: `${al} against ${bl}, year-on-year, each quarter ${qs[0].period} to ${qs[qs.length - 1].period}.`,
      lines: [{ label: al, cls: "l-indicator", points: qs.map((r) => ({ t: r.t, v: r[a] })) },
              { label: bl, cls: "l-official", points: qs.map((r) => ({ t: r.t, v: r[b] })) }],
      tips: qs.map((r) => ({ t: r.t, text: `${r.period}\n${al} ${f(r[a], 1)}%\n${bl} ${f(r[b], 1)}%` })) }),
  });
  const calls = mk("calls_yoy", "ship calls", "sea_transport_yoy", "official sea transport");
  const cargo = mk("cargo_yoy", "ship cargo", "goods_trade_yoy", "official goods trade");
  return { calls: { wide: calls.wide, narrow: calls.wide }, cargo: { wide: cargo.wide, narrow: cargo.wide }, rows: PW.quarters };
}

export function share() {
  const x = S.context;
  const cls = { covered: "covered", services: "services" };
  return {
    html: K.shareBar({ aria: "The whole economy by the parts the checks can and cannot see; the parts add to 100%.",
      parts: x.slices.map((s) => ({ cls: cls[s.key] || "other " + s.key, share: s.share, label: s.label })) }),
  };
}
