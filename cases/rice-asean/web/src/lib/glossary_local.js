// Case-local adjustments to the shared glossary, for Rice Season Watch only. The shared entries stay as
// they are for the other cases; here "regency" must not say cities are counted separately (Java's list
// holds its regencies and its cities together), and "main season" points at Thailand's major rice.
import { GLOSSARY } from "../data/glossary.js";

const REGENCY = {
  term: "regency",
  plain: "The English name for a kabupaten, Indonesia's administrative level below a province. On these pages Java's areas are its regencies and its cities (kota), counted together.",
};

export function localGlossary(list, text) {
  const out = list.map((e) => (e.term === "regency" ? REGENCY : e));
  if (/main[- ]season/i.test(text) && !out.includes(GLOSSARY["major rice"])) out.push(GLOSSARY["major rice"]);
  return out;
}
