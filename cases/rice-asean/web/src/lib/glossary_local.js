// Case-local adjustments to the shared glossary, for Rice Season Watch only. The shared entries stay as
// they are for the other cases; here "regency" must not say cities are counted separately (Java's list
// holds its regencies and its cities together), and "main season" points at Thailand's major rice.
import { GLOSSARY } from "../data/glossary.js";

const REGENCY = {
  term: "regency",
  plain: "The English name for a kabupaten, Indonesia's administrative level below a province. On these pages Java's areas are its regencies and its cities (kota), counted together.",
};

// Shared entries the matcher picks up here from other words (it matches without regard to case): "MAE" from the
// Thai names Mae Klong and Mae Wong, "DJF, JAS" from a variable name. They stay only where the capitals appear.
// "a look" (one satellite pass) and "coverage" (of a forecast range) are other senses than these pages use.
const CASE_SENSITIVE = { MAE: /\bMAE\b/, "DJF, JAS": /\b(?:DJF|JAS)\b/ };
const OTHER_SENSE = new Set(["a look", "coverage"]);

export function localGlossary(list, text) {
  const out = list
    .filter((e) => !OTHER_SENSE.has(e.term) && !(CASE_SENSITIVE[e.term] && !CASE_SENSITIVE[e.term].test(text)))
    .map((e) => (e.term === "regency" ? REGENCY : e));
  if (/main[- ]season/i.test(text) && !out.includes(GLOSSARY["major rice"])) out.push(GLOSSARY["major rice"]);
  return out;
}
