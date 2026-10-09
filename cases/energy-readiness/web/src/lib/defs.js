// Names and classes for codes the records use but do not spell out, so all three pages call each thing the same.
// Words and class names only: no figure lives here. Part and indicator names and units come from summary.json
// (`parts`, `indicators`) and article.json (`parts`).

// The three parts, in their fixed order. Each part's marks take its own colour (case.css): aqua for clean-energy
// initiatives, blue for economic resilience, orange for government capacity, always beside a visible label.
export const PARTS = ["A", "B", "C"];
export const PCLS = { A: "k-A", B: "k-B", C: "k-C" };
// Map fills: one five-step ramp per part (f-a-1 … f-a-5 and so on; step 1 is the lowest), f-na for no data.
export const RAMP = { A: "a", B: "b", C: "c" };

// The outcome of a check, as its pill and the pages say it.
export const STATUS_WORD = { pass: "Passed", fail: "Failed", disclosed: "Disclosed", pending: "Pending" };
export const ICON = { pass: "✓", fail: "✕", disclosed: "◐", pending: "…" };

// Which indicator a census table feeds, so a table left out by check 1 can be named where it removes a value.
// Table numbers are BPS's own, as the check's record lists them; a table that feeds no indicator maps to nothing.
export const TABLE_IND = { "18.4": ["C2"], "2.1": ["B2"], "3.8": ["A1"], "4.1": ["A3"], "10.1": ["C1"], "6.2": ["C1"] };

// Decimals for each indicator's value as the card and the tables print it.
export const IND_DEC = { A1: 1, A2: 2, A3: 1, B1: 1, B2: 1, B3: 1, B4: 0, B5: 1, C1: 1, C2: 1, C3: 0 };

// Regencies and cities in BPS code order, which runs roughly west to east: a neutral order that ranks nothing.
export const byCode = (rows, key = "code") => [...rows].sort((a, b) => String(a[key]).localeCompare(String(b[key])));
// The same, by name, for pickers and alphabetical tables.
export const byName = (rows, key = "name") => [...rows].sort((a, b) => String(a[key]).localeCompare(String(b[key])));
