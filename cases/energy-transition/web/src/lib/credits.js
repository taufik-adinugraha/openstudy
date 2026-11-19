// Short credits for the source line under each chart and the short source lists on the dashboard and plain page.
// Labels only; every name, term and link comes from article.json `sources`. Where a source's terms are an
// attribution it asks for (a licence, the Copernicus notice, OpenStreetMap's), the terms travel with the label.
export const SHORT = {
  bps: "BPS", "esdm-stat": "ESDM, Statistik Ketenagalistrikan", heesi: "ESDM, Handbook of Energy & Economic Statistics of Indonesia",
  "esdm-release": "ESDM press release", iesr: "IESR", ember: "Ember", climatetrace: "Climate TRACE, ownership from Global Energy Monitor",
  gem: "Global Energy Monitor", temis: "KNMI/TEMIS", blackmarble: "NASA Black Marble", xu: "Xu et al.", tzsam: "TransitionZero TZ-SAM",
  flaring: "NOAA, the Payne Institute and the World Bank", geoportal: "ESDM One Map geoportal", osm: "OpenStreetMap",
  geoboundaries: "geoBoundaries", crea: "CREA", celios: "CELIOS", suralaya: "AFP, via Phys.org",
  // context.json's sources: facts from outside the study, beside its measurements on the plain page
  "crea-nickel": "CREA", "ev-sales": "Gaikindo, via KatadataOTO", "byd-blade": "BYD", "wuling-lfp": "detikOto",
  "byd-atto1": "BYD Indonesia, Atto 1", "byd-m6": "BYD Indonesia, M6", "byd-sealion7": "BYD Indonesia, Sealion 7",
  "byd-atto3": "BYD Indonesia, Atto 3", "byd-seal": "BYD Indonesia, Seal",
  lfp: "IEA", "epa-no2": "US EPA", "nasa-no2": "NASA", "noaa-no2": "NOAA", icct: "ICCT", "smm-stainless": "SMM",
  ruptl: "ESDM", "ruptl-enerdata": "Enerdata", "carn-so2": "Carn et al. 2017", rooftop: "Kontan, quoting ESDM", "rooftop-quota": "Kompas", "rooftop-queue": "CNBC Indonesia",
  "permen-2-2024": "Investortrust", oversupply: "Indonesia Business Post", energywatch: "Kontan, quoting Energy Watch",
  "nuclear-first": "Antara", "nuclear-2060": "CNBC Indonesia", thorcon: "Indonesia Business Post",
  "owid-ember": "Ember, via Our World in Data", readiness: "openstudy.id's readiness study",
  "core-nickel": "Bisnis, quoting CORE Indonesia, in the Indonesian Mining Association's digest", "comtrade-mhp": "UN Comtrade (Indonesia's customs data)", "kontan-kni": "Kontan",
  "cnbc-mhp": "CNBC Indonesia", "katadata-hli": "KatadataOTO", "kumparan-hli": "kumparanOTO", "swarajya-hli": "Swarajya",
  "kompas-kona": "Kompas", "kompas-bahlil": "Kompas", "btechnoz-dragon": "Bloomberg Technoz",
  // car.json's sources: what an owner meets
  "heesi-2025": "ESDM's handbook", tariff: "Kompas TV", "tariff-pln": "Kontan, quoting PLN", night: "Liputan6", "hcs-use": "SitusEnergi", hcs3: "Pikiran Lampung", upgrade: "detikFinance",
  "pln-ev": "PLN", fee: "ESDM", petrol: "Okezone", "va-split": "CNBC Indonesia", "va-7700": "CNBC Indonesia", "icct-charge": "ICCT", "installer-va": "Titantek", "wuling-2200": "Kompas",
  "atto-wall": "detikOto", "atto-time": "detikOto", "public-use": "Periskop", "pln-stat": "PLN", chargers: "ESDM, as published by DataIndonesia.id", "charger-pln": "Akurat", "ratio-esdm": "Uzone, quoting ESDM",
  "ratio-bkpm": "Republika", "cars-kemenperin": "Kompas", "charger-plan": "CNN Indonesia", "lebaran-day": "RRI", "lebaran-routes": "Pikiran Lampung", "sales-2025": "Jawa Pos, from Gaikindo",
  "sales-2026": "Jawa Pos, from Gaikindo", "market-2026": "Gaikindo", "atto-price": "BYD", "aira-price": "Otosia", "incentive-end": "CNN Indonesia", "incentive-new": "Kompas.id", "odd-even": "Kompas",
  "road-tax": "Kompas", target: "ESDM", "wb-pv": "World Bank", gsa: "Global Solar Atlas", "roof-price": "PT ICA", "roof-kit": "Suryaqua", "roof-rule": "ESDM Regulation 2/2024", "roof-quota": "Bloomberg Technoz",
  "va-kompas": "Kompas", "charger-private": "Kompas", carvaganza: "Carvaganza", "viva-roof": "VIVA", "dpr-roof": "Indonesia's parliament, research note",
  fe: "US EPA and Department of Energy, fueleconomy.gov", tcl: "US EPA test records", cycles: "US EPA", thomas: "Thomas, Oak Ridge National Laboratory", "doe-gas": "US Department of Energy", "doe-ev": "US Department of Energy",
  "doe-hot": "US Department of Energy", "doe-tests": "US Department of Energy", "epa-range": "US EPA", aaa: "AAA", tomtom: "TomTom", "pln-stat-2024": "PLN, Statistics 2024", "emission-cap": "ESDM's decision of 13 January 2023", "emission-cap-press": "Kontan, quoting ESDM",
  "roof-count": "Bloomberg Technoz", "roof-car": "Masko Electrical", "iesr-night": "Kontan, quoting IESR", "batt-price": "Builder.id",
  "dki-inventory": "DLH DKI Jakarta with Vital Strategies", "embassy-pm25": "US Embassy, from OpenAQ's archive",
};
const ATTRIBUTION = new Set(["temis", "osm", "geoboundaries", "tzsam", "gem", "climatetrace", "ember", "xu", "owid-ember"]);
// lower-case the first letter only when it starts an ordinary word ("Contains modified …"), never a licence code
const lc = (s) => String(s ?? "").replace(/^([A-Z])(?=[a-z])/, (m) => m.toLowerCase());

// A regulation's short name, from its own record: "ESDM Regulation 11/2019", "Presidential Regulation 112/2022".
export const regName = (s) => String(s?.name ?? "").split(" (")[0].split(" on ")[0];

// A source list with some entries replaced by newer ones carrying the same id: article.json's sources are written by a
// script that runs only where the study's data are, so context.json carries the present address of any that moved.
export const withOverrides = (base, overrides) => (base ?? []).map((s) => (overrides ?? []).find((o) => o.id === s.id) ?? s);

// [{href, text, terms, licence}] for the given source ids, in that order; unknown ids are skipped.
export function credits(sources, ids) {
  const by = Object.fromEntries((sources ?? []).map((s) => [s.id, s]));
  return ids.map((id) => by[id]).filter(Boolean).map((s) => ({
    id: s.id, href: s.url, text: SHORT[s.id] ?? regName(s),
    terms: ATTRIBUTION.has(s.id) ? lc(s.terms) : "", licence: s.licence_url ?? "",
  }));
}
