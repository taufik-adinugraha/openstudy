// Names for the codes the records use, so all three pages call each thing the same. Words only: no figure
// lives here. The pillar and indicator wording follows the registered plan (pipeline/config.py PILLARS and
// EXPOSURE), which the web records name by code but do not spell out.

export const PILLARS = {
  A: { name: "Clean power built", short: "Clean power", cls: "k-A", direction: "higher means more clean power",
       plain: "how much renewable power a province has built" },
  B: { name: "Fossil burning", short: "Fossil burning", cls: "k-B", direction: "higher means more coal and gas burned",
       plain: "how much coal and gas a province burns or flares" },
  C: { name: "Access", short: "Access", cls: "k-C", direction: "higher means better connected",
       plain: "how well its people are connected to electricity" },
};

export const INDICATORS = {
  A1: { pillar: "A", name: "renewable capacity per thousand people", unit: "MW per thousand people", d: 3 },
  A2: { pillar: "A", name: "renewable share of installed capacity, all owners", unit: "share", pct: true },
  A3: { pillar: "A", name: "renewable capacity added since the base year, per thousand people", unit: "MW per thousand people", d: 3 },
  B1: { pillar: "B", name: "coal capacity per thousand people, captive plants included", unit: "MW per thousand people", d: 3 },
  B2: { pillar: "B", name: "coal capacity added since the base year, per thousand people", unit: "MW per thousand people", d: 3 },
  B3: { pillar: "B", name: "change in excess NO2 over the province's sources since the base year", unit: "10¹³ molecules/cm²", d: 0 },
  B4: { pillar: "B", name: "gas flared in the latest year", unit: "million m³", d: 1 },
  C1: { pillar: "C", name: "electrification ratio", unit: "% of households", d: 2 },
  C2: { pillar: "C", name: "electricity distributed per person", unit: "kWh", d: 0 },
};

export const EXPOSURE = {
  X1: { name: "revenue sharing from oil, gas, coal and minerals, as a share of regional revenue", short: "Resource revenue share" },
  X2: { name: "mining's share of provincial GDP, current prices", short: "Mining share of GDP", pct: true },
  X3: { name: "operating coal mine capacity", short: "Coal mine capacity", unit: "million tonnes a year" },
};

// ESDM's plant types as the capacity layer names them (definition D13 groups them).
export const RENEWABLE = ["hydro", "geothermal", "bio", "solar", "wind"];
export const COAL = ["coal", "gasified_coal"];
export const TYPE_NAME = {
  hydro: "hydro", geothermal: "geothermal", bio: "bioenergy", solar: "solar", wind: "wind",
  coal: "coal", gasified_coal: "gasified coal", gas: "gas", diesel: "diesel", other: "other",
};

export const KIND = { park: "nickel park", plant: "coal-burning plant" };

// G-T8's five alternative rankings, as the check record keys them.
export const ALTERNATIVE = {
  pca: "pillar weights from principal components",
  without_A: "clean power built left out",
  without_B: "fossil burning left out",
  without_C: "access left out",
  rank_scaling: "ranks in place of the 0–100 scaling",
};

// Island groups by the first digit of the BPS province code (Riau Islands, 21, sits with Sumatra).
const GROUP = { 1: "Sumatra", 2: "Sumatra", 3: "Java", 5: "Bali and Nusa Tenggara", 6: "Kalimantan", 7: "Sulawesi",
  8: "Maluku", 9: "Papua" };
export const island = (code) => GROUP[String(code)[0]] ?? "";

// Provinces in BPS code order, which runs roughly west to east: a neutral order that ranks nothing.
export const byCode = (rows, key = "code") => [...rows].sort((a, b) => String(a[key]).localeCompare(String(b[key])));
