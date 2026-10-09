// Short credits for the source line under each chart and the short source lists on the dashboard and plain page.
// Labels only; every name, term and link comes from article.json `sources`. Where a source's terms are an
// attribution it asks for (a licence, a copyright line), the terms travel with the label: the outlines' CC BY-IGO
// and CELIOS's copyright.
export const SHORT = {
  podes: "BPS, Potensi Desa (village census)", bps: "BPS web API", bpk: "BPK audit opinions",
  esdm: "ESDM One Map geoportal, solar street lights", kemendesa: "Kemendesa, Indeks Desa", celios: "CELIOS",
  energy: "openstudy.id, Energy Transition, Measured", codab: "outlines simplified from HDX COD-AB (BPS, BIG)",
  kkpe: "Widhiyanto et al. (2017)",
};
const ATTRIBUTION = new Set(["codab", "celios"]);
// lower-case the first letter only when it starts an ordinary word ("Contains modified …"), never a licence code
const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());

// A source's short name from its own record when it has no label here.
export const regName = (s) => String(s?.name ?? "").split(" (")[0].split(", ")[0];

// [{href, text, terms, licence}] for the given source ids, in that order; unknown ids are skipped.
export function credits(sources, ids) {
  const by = Object.fromEntries((sources ?? []).map((s) => [s.id, s]));
  return ids.map((id) => by[id]).filter(Boolean).map((s) => ({
    id: s.id, href: s.url, text: SHORT[s.id] ?? regName(s),
    terms: ATTRIBUTION.has(s.id) ? lc(s.terms) : "", licence: s.licence_url ?? "",
  }));
}
