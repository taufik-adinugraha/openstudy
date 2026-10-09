// The words around each check's fixed sentence: what it needed (its pass mark as the code reads it), what it
// found, and the context lines beside it. A context line is { t, nt }: `nt` marks a figure added after the results
// (summary.json `after`), which decides nothing and is always labelled "shown, not tested". Strings only, composed
// from the records; the fixed sentences themselves (checks.json `verdict`, `plain`) are never edited, and every
// claim that depends on a result is chosen from the result, so it follows the records if they change.
import { f, pc, int, rho, word, join, tlabel } from "./fmt.js";

const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());
// A rank correlation close to its pass mark is printed to three decimals, so 0.847 never reads as the 0.85 it missed.
export const rho3 = (v) => f(v, 3);
// How a rank correlation near zero reads in words: the pages only say "unrelated" where it is.
const weakWord = (v) => (Math.abs(v) < 0.2 ? "almost no link" : Math.abs(v) < 0.4 ? "a weak link" : "");

// Check 3's six alternatives, short, for small charts; the full names come from article.json `r3`. The CELIOS set
// is this study's own indicators, kept to the ones CELIOS also uses: the label says so.
export function altShort(id, S) {
  const p = S?.parts ?? {};
  return ({
    pca: "principal component", without_A: `without ${p.A?.short ?? "A"}`, without_B: `without ${p.B?.short ?? "B"}`,
    without_C: `without ${p.C?.short ?? "C"}`, rank_scaling: "percentile ranks", celios_set: "indicators CELIOS also uses",
  })[id] ?? id;
}
// The full name of an alternative, as the record gives it, except the CELIOS set, named for what it is.
export const altName = (id, AR) => (id === "celios_set" ? "only the indicators CELIOS also uses" : (AR?.r3?.alternatives ?? []).find((a) => a.id === id)?.name ?? id);
const altPlain = (id, S) => ({
  pca: "when the parts were weighted by a standard statistical method", without_A: `when ${lc(S?.parts?.A?.name)} was left out`,
  without_B: `when ${lc(S?.parts?.B?.name)} was left out`, without_C: `when ${lc(S?.parts?.C?.name)} was left out`,
  rank_scaling: "when ranks replaced the 0 to 100 scaling", celios_set: "when only the measures CELIOS also uses were kept",
})[id] ?? "";

// Check 1's left-out tables in words, wave by wave: "in 2021, crime and corruption for Sulawesi Tenggara; …".
export function leftOutWords(rows) {
  const waves = [...new Set((rows ?? []).map((r) => r.wave))].sort();
  return waves.map((w) => {
    const byProv = new Map();
    for (const r of rows.filter((x) => x.wave === w)) for (const p of r.provinces) byProv.set(p, [...(byProv.get(p) ?? []), r.what]);
    return `in ${w}, ${join([...byProv].map(([p, whats]) => `${join(whats)} for ${p}`))}`;
  });
}

// The check numbers behind a list of internal check ids (never printed), in order.
const numbersOf = (ids, AR) => (ids ?? []).map((id) => AR?.rules_registered?.find((r) => r.id === id)?.number).filter((n) => n != null).sort((a, b) => a - b);

// What Amendment 7 decided, from after.check1_as_first_registered: what the rule as first registered would have
// left out, and which checks could not have been run.
export function check1AsFirst(S, AR, short = false) {
  const A = S.after?.check1_as_first_registered;
  if (!A) return "";
  if (short) {
    // the plain page's one line: the consequence, without the list of tables
    const ws = Object.keys(A).filter((k) => /^\d{4}$/.test(k)).sort();
    const none = ws.flatMap((w) => (A[w].parts_without_score ?? []).map((k) => `${lc(S.parts[k].name)} would have had no ${w} score`));
    const ns = numbersOf(A.checks_not_testable, AR);
    const what = [...none, ...(ns.length ? [`check${ns.length > 1 ? "s" : ""} ${join(ns.map(String))} could not have been run`] : [])];
    if (!what.length) return "";
    return `As first written, the rule would have dropped such a table for every regency: ${join(what)}. It was narrowed to the provinces whose books disagree before any score or check was computed.`;
  }
  const nm = (k) => lc(S.indicators?.[k]?.name ?? k);
  const waves = Object.keys(A).filter((k) => /^\d{4}$/.test(k)).sort();
  const outs = waves.filter((w) => (A[w].measures_out_everywhere ?? []).length).map((w) => `in ${w}, ${join(A[w].measures_out_everywhere.map(nm))}`);
  const noScore = waves.flatMap((w) => (A[w].parts_without_score ?? []).map((k) => `${lc(S.parts[k].name)} would have had no ${w} score`));
  const nums = numbersOf(A.checks_not_testable, AR);
  const a7 = AR?.amendments?.find((a) => a.label === "Amendment 7");
  const bits = [];
  if (outs.length) bits.push(`Under the rule as first registered, a table that does not add up would have been left out for every regency: ${outs.join("; ")}`);
  if (noScore.length) bits.push(join(noScore));
  if (nums.length) bits.push(`check${nums.length > 1 ? "s" : ""} ${join(nums.map(String))} could not have been run`);
  if (!bits.length) return "";
  return `${bits.join("; ")}. Amendment 7 narrows the rule to the provinces whose books disagree; it was written${a7 ? ` (${tlabel(a7.when)})` : ""} before any score or check was computed.`;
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
    case 3: return `${rho3(n.weakest_rho)} for the alternative furthest from the registered order: ${altName(n.weakest, AR)}`;
    case 4: return `${rho(n.rho)} across ${int(n.n)} regencies`;
    case 5: return `${rho(n.rho_lighting)} for street lighting and ${rho(n.rho_electricity)} for electricity, across ${int(n.n)} regencies`;
    case 6: return `${rho(n.rho)} across ${int(n.n)} regencies`;
    default: return "";
  }
}

// The sample each of check 3's alternatives scores, from the record; "" when the record does not hold it.
export function check3Samples(c, AR, S) {
  const nb = c.numbers?.n_by_alternative;
  if (!nb) return "";
  const groups = new Map();
  for (const a of AR?.r3?.alternatives ?? []) if (nb[a.id] != null) groups.set(nb[a.id], [...(groups.get(nb[a.id]) ?? []), a.id]);
  if (!groups.size) return "";
  const all = [...groups].sort((a, b) => a[0] - b[0]);
  const most = all.reduce((m, g) => (g[1].length > m[1].length ? g : m), all[0]);
  return `Each over the regencies it scores: ${join(all.filter((g) => g !== most).map(([n, ids]) => `${int(n)} for ${join(ids.map((id) => altShort(id, S)))}`).concat([`${int(most[0])} for the rest`]))}.`;
}

// Context lines for the dashboard and the article: plain sentences, no markup.
export function context(c, S, AR, th = {}) {
  const A = S.after ?? {};
  const n = c.numbers ?? {};
  const P = S.parts ?? {};
  switch (c.number) {
    case 1: {
      const t = check1AsFirst(S, AR);
      return t ? [{ t, nt: true }] : [];
    }
    case 2:
      return [{ t: "Both indices draw on BPS's village census (CELIOS on its village records, this index on the printed tables), so some agreement is built in.", nt: false }];
    case 3: {
      const out = [];
      const alts = AR?.r3?.alternatives ?? [];
      const below = alts.filter((a) => a.rho < th.rho).sort((a, b) => a.rho - b.rho);
      if (below.length) out.push({ t: `Below the mark: ${join(below.map((a) => `${altName(a.id, AR)} (${rho3(a.rho)})`))}; the other ${word(alts.length - below.length)} are at ${rho(th.rho)} or above.`, nt: false });
      const cm = A.r3_common;
      if (cm?.rho) {
        const cb = Object.entries(cm.rho).filter(([, v]) => v < th.rho).sort((a, b) => a[1] - b[1]);
        out.push({ t: `Over the ${int(cm.n)} regencies every alternative scores, ${cb.length ? `${cb.length === 1 ? "the one" : `the ${word(cb.length)}`} below the mark ${cb.length === 1 ? "is" : "are"} ${join(cb.map(([id, v]) => `${altName(id, AR)} (${rho3(v)})`))}` : `none falls below the mark`}.`, nt: true });
      }
      return out;
    }
    case 4: {
      const W = A.wave_stability;
      if (!W) return [];
      const parts = ["A", "B", "C"].filter((k) => W[k]).sort((a, b) => W[b].rho - W[a].rho);
      const low = parts[parts.length - 1];
      const tail = low === "C" && W.C2 && W.C3 ? ` On ${lc(P.C.name)}, single reported corruption incidents and audit opinions move the order (those two measures alone: ${rho(W.C2.rho)} and ${rho(W.C3.rho)}), so a regency's change on that part says little.` : "";
      return [{ t: `Part by part, the rank correlation between 2021 and 2024 is ${join(parts.map((k) => `${rho(W[k].rho)} for ${lc(P[k].name)}`))}.${tail}`, nt: true }];
    }
    case 5: {
      const cen = A.r5_census, sc = A.r5_scores, top = A.r5_all_top;
      const out = [];
      if (cen && sc) out.push({ t: `BPS's census for 2025 counts ${pc(cen.lighting_electric)} of villages with electric street lighting and ${pc(cen.families_not_using)} with families not using electricity. Indeks Desa puts ${pc(sc.electricity_service.share_top)} of desa at its top electricity score and ${pc(sc.street_lighting.share_top)} at its top street-lighting score.`, nt: true });
      const a5 = sc?.electricity_service?.answers?.["5"];
      if (a5) out.push({ t: `The top electricity score answers “${a5}”: most (more than half of) homes have electricity. BPS counts every village where any family has none, so the two ask different things.`, nt: true });
      if (top) out.push({ t: `In ${int(top.regencies_all_desa_top)} of the ${int(top.compared)} regencies compared, every desa has the top electricity score, so the electricity comparison turns on the rest.`, nt: true });
      return out;
    }
    case 6: {
      const R = A.renewables_2025, B = A.renewables_by_part, G = A.renewables_and_grid;
      const out = [];
      if (G?.households_electricity_2021 && G?.villages_with_families_not_using_2025) {
        const h = G.households_electricity_2021.rho, v = G.villages_with_families_not_using_2025.rho;
        const unrelated = Math.abs(h) < 0.2 && Math.abs(v) < 0.2;
        out.push({ t: `Renewable use in 2025 is ${unrelated ? "also unrelated" : "only weakly related"} to households' access to electricity (rank correlation ${rho(h)} with the 2021 share of households with electricity) and to the share of villages with families not using electricity (${rho(v)})${unrelated ? ", so the data here do not support that explanation either" : ""}.`, nt: true });
      }
      if (R) out.push({ t: `In the typical regency (the middle one), ${pc(R.median, 1)} of villages used some renewable energy in 2025, across ${int(R.n)} regencies; in ${pc(R.share_zero)} of them none did.`, nt: true });
      if (B) out.push({ t: `Each part on its own does no better: ${join(["A", "B", "C"].map((k) => `${lc(P[k].name)} ${rho(B[k]?.rho)}`))}.`, nt: true });
      return out;
    }
    default: return [];
  }
}

// The same, for the plain page: the result against what was needed, in plain words. "Rank correlation" is explained
// on the page before it is used.
export function plainLine(c, th = {}, S) {
  const n = c.numbers ?? {};
  const A = S?.after ?? {};
  const rc = (v) => `a rank correlation of ${rho(v)}`;
  switch (c.number) {
    case 1: return `Result: in ${n.n_failed} of ${n.n_tables} tables, the provincial books' figures do not add up to BPS's national book (within ${pc(th.tolerance, 1)}). Where they do not, that table is left out for that province and year, and the part rests on the measures that remain.`;
    case 2: return `Result: ${rc(n.rho_2021)} in 2021 and ${rho(n.rho_2024)} in 2024, on a scale from −1 to 1 where 1 is the same order (${rho(th.rho)} needed in both years).`;
    case 3: {
      const alts = Object.values(n.rho ?? {});
      const short = alts.filter((v) => v < th.rho).length;
      return `Result: ${rc(n.weakest_rho)} at worst; ${word(short)} of the ${word(alts.length)} other ways of combining the parts fell short of ${rho(th.rho)}. The order moved most ${altPlain(n.weakest, S)}.`;
    }
    case 4: return `Result: ${rc(n.rho)} between 2021 and 2024, across ${int(n.n)} regencies (${rho(th.rho)} needed).`;
    case 5: {
      const cen = A.r5_census, sc = A.r5_scores;
      const okL = n.rho_lighting >= th.rho_lighting, okE = n.rho_electricity <= th.rho_electricity;
      const why = cen && sc ? `: the census finds ${pc(cen.families_not_using)} of villages with families not using electricity, while ${pc(sc.electricity_service.share_top)} of desa reach the village ministry's top electricity score, so that score barely varies` : "";
      return `Result: the Ministry of Villages (Kementerian Desa dan Pembangunan Daerah Tertinggal) runs its own yearly survey of desa, Indeks Desa. On street lighting the two ${okL ? "agree" : "do not agree"} (${rc(n.rho_lighting)}; ${rho(th.rho_lighting)} needed). On electricity they ${okE ? "agree" : "do not"} (${rho(n.rho_electricity)}; ${rho(th.rho_electricity)} or lower needed)${okE ? "" : why}.`;
    }
    case 6: {
      const w = weakWord(n.rho);
      return `Result: ${rc(n.rho)}${w ? `, ${w}` : ""} (${rho(th.rho)} needed), across ${int(n.n)} regencies.`;
    }
    default: return "";
  }
}

// What a reader can rely on, and what not, from the checks' outcomes: passed checks by their plain sentence, failed
// ones by what they rule out (checks.json `plain`, `rules_out`).
export function relyOn(C) {
  return { can: C.filter((c) => c.status === "pass").map((c) => c.plain), cannot: C.filter((c) => c.status === "fail" && c.rules_out).map((c) => c.rules_out) };
}
