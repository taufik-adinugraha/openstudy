// Names for codes the records use but do not spell out, so all three pages call each thing the same. Words only:
// no figure lives here. Pillar and indicator names and units are not here: they come from article.json
// (`pillars`, `exposure`, `units`).

// The colour class of each pillar's marks (case.css); exposure is drawn in a neutral tone.
export const PCLS = { A: "k-A", B: "k-B", C: "k-C" };

// ESDM's plant types as the capacity layer names them (Decision 13 groups them).
export const RENEWABLE = ["hydro", "geothermal", "bio", "solar", "wind"];
export const COAL = ["coal", "gasified_coal"];
export const TYPE_NAME = {
  hydro: "hydro", geothermal: "geothermal", bio: "bioenergy", solar: "solar", wind: "wind",
  coal: "coal", gasified_coal: "gasified coal", gas: "gas", diesel: "diesel", other: "other",
};

// The two kinds of source in the NO2 source list, with the words the opening map's key uses.
export const KIND = { park: "nickel industrial park", plant: "power plant" };
export const FUEL = { coal: "coal", gas: "gas", oil: "oil", biomass: "biomass", other_fossil: "other fossil fuel" };

// Check 8's five alternative orders, as its record keys them.
export const ALTERNATIVE = {
  pca: "pillar weights from principal components",
  without_A: "clean power built left out",
  without_B: "coal and gas flaring left out",
  without_C: "access to electricity left out",
  rank_scaling: "ranks in place of the 0–100 scaling",
};
export const ALTERNATIVE_SHORT = {
  pca: "principal components", without_A: "without clean power", without_B: "without coal and flaring",
  without_C: "without access", rank_scaling: "ranks, not 0–100",
};

// Island groups by the first digit of the BPS province code (Riau Islands, 21, sits with Sumatra).
const GROUP = { 1: "Sumatra", 2: "Sumatra", 3: "Java", 5: "Bali and Nusa Tenggara", 6: "Kalimantan", 7: "Sulawesi",
  8: "Maluku", 9: "Papua" };
export const island = (code) => GROUP[String(code)[0]] ?? "";

// Provinces in BPS code order, which runs roughly west to east: a neutral order that ranks nothing.
export const byCode = (rows, key = "code") => [...rows].sort((a, b) => String(a[key]).localeCompare(String(b[key])));
