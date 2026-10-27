// Short credits for the source line under each chart and the short source lists on the dashboard and plain page.
// Labels only; every name, term and link comes from article.json `sources`. Where a source's terms are an
// attribution it asks for (a licence, the Copernicus notice, OpenStreetMap's), the terms travel with the label.
export const SHORT = {
  bps: "BPS", "esdm-stat": "ESDM, Statistik Ketenagalistrikan", heesi: "ESDM, Handbook of Energy & Economic Statistics of Indonesia",
  "esdm-release": "ESDM press release", iesr: "IESR", ember: "Ember", climatetrace: "Climate TRACE, ownership from Global Energy Monitor",
  gem: "Global Energy Monitor", temis: "KNMI/TEMIS", blackmarble: "NASA Black Marble", xu: "Xu et al.", tzsam: "TransitionZero TZ-SAM",
  flaring: "NOAA, the Payne Institute and the World Bank", geoportal: "ESDM One Map geoportal", osm: "OpenStreetMap",
  geoboundaries: "geoBoundaries", crea: "CREA", celios: "CELIOS", suralaya: "Reuters, via Malay Mail",
  // context.json's sources: facts from outside the study, beside its measurements on the plain page
  "crea-nickel": "CREA", "ev-sales": "Gaikindo, via KatadataOTO", "byd-blade": "CnEVPost", "wuling-lfp": "detikOto",
  lfp: "Climate Home News, citing the IEA", "epa-no2": "US EPA", "nasa-no2": "NASA", "noaa-no2": "NOAA", icct: "ICCT", "smm-stainless": "SMM",
  ruptl: "Enerdata", rooftop: "Kontan, quoting ESDM", "rooftop-quota": "Kompas", "rooftop-queue": "CNBC Indonesia",
  "permen-2-2024": "Investortrust", oversupply: "Indonesia Business Post", energywatch: "Kontan, quoting Energy Watch",
  "nuclear-first": "Antara", "nuclear-2060": "CNBC Indonesia", thorcon: "Indonesia Business Post",
  "owid-ember": "Ember, via Our World in Data", readiness: "openstudy.id's readiness study",
  "core-nickel": "CORE Indonesia, via Bisnis", "comtrade-mhp": "UN Comtrade (Indonesia's customs data)", "kontan-kni": "Kontan",
  "cnbc-mhp": "CNBC Indonesia", "katadata-hli": "KatadataOTO", "kumparan-hli": "kumparanOTO", "swarajya-hli": "Swarajya",
  "kompas-kona": "Kompas", "kompas-bahlil": "Kompas", "btechnoz-dragon": "Bloomberg Technoz",
};
const ATTRIBUTION = new Set(["temis", "osm", "geoboundaries", "tzsam", "gem", "climatetrace", "ember", "xu", "owid-ember"]);
// lower-case the first letter only when it starts an ordinary word ("Contains modified …"), never a licence code
const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());

// A regulation's short name, from its own record: "ESDM Regulation 11/2019", "Presidential Regulation 112/2022".
export const regName = (s) => String(s?.name ?? "").split(" (")[0].split(" on ")[0];

// [{href, text, terms, licence}] for the given source ids, in that order; unknown ids are skipped.
export function credits(sources, ids) {
  const by = Object.fromEntries((sources ?? []).map((s) => [s.id, s]));
  return ids.map((id) => by[id]).filter(Boolean).map((s) => ({
    id: s.id, href: s.url, text: SHORT[s.id] ?? regName(s),
    terms: ATTRIBUTION.has(s.id) ? lc(s.terms) : "", licence: s.licence_url ?? "",
  }));
}
