// The words around each check's fixed sentence: what it needed (its pass mark as the code reads it), what it
// found, and the context added after the results (summary.json `after`, which decides nothing and is labelled
// "shown, not tested" wherever it appears). Strings only, composed from the records; the fixed sentences
// themselves (checks.json `verdict`, `plain`) are never edited. The plain-page versions name no statistic.
import { f, pc, int, rho, word, of, join } from "./fmt.js";

const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());
// A rank correlation close to its pass mark is printed to three decimals, so 0.847 never reads as the 0.85 it missed.
export const rho3 = (v) => f(v, 3);

// Check 3's six alternatives, short, for small charts; the full names come from article.json `r3`.
export function altShort(id, S) {
  const p = S?.parts ?? {};
  return ({
    pca: "principal component", without_A: `without ${p.A?.short ?? "A"}`, without_B: `without ${p.B?.short ?? "B"}`,
    without_C: `without ${p.C?.short ?? "C"}`, rank_scaling: "percentile ranks", celios_set: "CELIOS's indicators only",
  })[id] ?? id;
}
// The full name of an alternative as the record gives it.
export const altName = (id, AR) => (AR?.r3?.alternatives ?? []).find((a) => a.id === id)?.name ?? id;

// Check 1's left-out tables in words, wave by wave: "in 2021, crime and corruption for Sulawesi Tenggara; …".
export function leftOutWords(rows) {
  const waves = [...new Set((rows ?? []).map((r) => r.wave))].sort();
  return waves.map((w) => {
    const byProv = new Map();
    for (const r of rows.filter((x) => x.wave === w)) for (const p of r.provinces) byProv.set(p, [...(byProv.get(p) ?? []), r.what]);
    return `in ${w}, ${join([...byProv].map(([p, whats]) => `${join(whats)} for ${p}`))}`;
  });
}

// What the check needed, as the code reads its pass mark.
export function needed(c, th = {}) {
  const n = c.numbers ?? {};
  switch (c.number) {
    case 1: return `every one of the ${n.n_tables} tables within ${pc(th.tolerance, 1)} of BPS's printed totals`;
    case 2: return `${rho(th.rho)} or more in both years`;
    case 3: return `${rho(th.rho)} or more for every alternative`;
    case 4: return `${rho(th.rho)} or more`;
    case 5: return `${rho(th.rho_lighting)} or more for street lighting, and ${rho(th.rho_electricity)} or less for electricity`;
    case 6: return `${rho(th.rho)} or more`;
    default: return "";
  }
}

// What it found.
export function found(c, AR) {
  const n = c.numbers ?? {};
  switch (c.number) {
    case 1: return `${n.n_failed} of ${n.n_tables} tables do not add up`;
    case 2: return `${rho(n.rho_2021)} in 2021 (${int(n.n_2021)} regencies) and ${rho(n.rho_2024)} in 2024 (${int(n.n_2024)})`;
    case 3: return `${rho3(n.weakest_rho)} for the weakest, ${altName(n.weakest, AR)}`;
    case 4: return `${rho(n.rho)} across ${int(n.n)} regencies`;
    case 5: return `${rho(n.rho_lighting)} for street lighting and ${rho(n.rho_electricity)} for electricity, across ${int(n.n)} regencies`;
    case 6: return `${rho(n.rho)} across ${int(n.n)} regencies`;
    default: return "";
  }
}

// Context added after the results, for the dashboard and the article: plain sentences, no markup. Each is shown,
// not tested.
export function context(c, S, AR, th = {}) {
  const A = S.after ?? {};
  const n = c.numbers ?? {};
  switch (c.number) {
    case 1: {
      const w = leftOutWords(A.left_out);
      return w.length ? [`Left out where they do not add up: ${w.join("; ")}.`] : [];
    }
    case 3: {
      const alts = AR?.r3?.alternatives ?? [];
      const below = alts.filter((a) => a.rho < th.rho).sort((a, b) => a.rho - b.rho);
      const rest = alts.length - below.length;
      return below.length ? [`Below the mark: ${join(below.map((a) => `${a.name} (${rho3(a.rho)})`))}; the other ${word(rest)} are at ${rho(th.rho)} or above.`] : [];
    }
    case 5: {
      const cen = A.r5_census, sc = A.r5_scores;
      if (!cen || !sc) return [];
      return [`BPS's census for 2025 counts ${pc(cen.lighting_electric)} of villages with electric street lighting and ${pc(cen.families_not_using)} with families not using electricity. The village ministry's Indeks Desa gives ${pc(sc.electricity_service.share_top)} of desa its top electricity score and ${pc(sc.street_lighting.share_top)} its top street-lighting score, so its electricity score varies little from one village to the next.`];
    }
    case 6: {
      const R = A.renewables_2025, B = A.renewables_by_part;
      const out = [];
      if (R) out.push(`In 2025 the middle regency had ${pc(R.median, 1)} of its villages using renewable energy, across ${int(R.n)} regencies; in ${pc(R.share_zero)} of them none did.`);
      if (B) out.push(`Each part on its own does no better: ${join(["A", "B", "C"].map((k) => `${lc(S.parts[k].name)} ${rho(B[k]?.rho)}`))}.`);
      return out;
    }
    default: return [];
  }
}

// The same, for the plain page: the result against what was needed. No statistic named; "agreement in order" is
// explained on the page before it is used.
export function plainLine(c, th = {}) {
  const n = c.numbers ?? {};
  const order = (v) => `an agreement in order of ${rho(v)}`;
  switch (c.number) {
    case 1: return `Result: ${n.n_failed} of ${n.n_tables} tables do not match BPS's own totals within ${pc(th.tolerance, 1)}; every table had to. Each is left out only where it does not match.`;
    case 2: return `Result: ${order(n.rho_2021)} in 2021 and ${rho(n.rho_2024)} in 2024, where 1 would mean the same order (${rho(th.rho)} needed in both years).`;
    case 3: return `Result: ${order(n.weakest_rho)} with one of the other ways of weighing the parts, where ${rho(th.rho)} was needed for every way tried. The order moved most when only CELIOS's own measures were used.`;
    case 4: return `Result: ${order(n.rho)} between 2021 and 2024, across ${int(n.n)} regencies (${rho(th.rho)} needed).`;
    case 5: return `Result: on street lighting the two agree (${rho(n.rho_lighting)}, where ${rho(th.rho_lighting)} was needed). On electricity they should run opposite ways, with more villages lacking electricity where village scores are low, and they hardly do (${rho(n.rho_electricity)}, where ${rho(th.rho_electricity)} or lower was needed).`;
    case 6: return `Result: ${order(n.rho)} (${rho(th.rho)} needed), across ${int(n.n)} regencies.`;
    default: return "";
  }
}
