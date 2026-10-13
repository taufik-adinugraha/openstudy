// Each lesson's lab settings, read out of the lesson page itself at build time.
//
// The technical pages (/learn/<lesson>/technical/) describe what a lab does: its starting
// settings, the choices it offers, its batch size. Typing those numbers a second time would
// let the two pages drift apart the first time a lab changes, with nothing to notice. So they
// are read from the lesson's own source here, and the build stops if a pattern is no longer
// found. Runs only at build time (node); never imported by a browser script.
import { readFileSync } from "node:fs";
import { join } from "node:path";

const source = (lesson) => readFileSync(join(process.cwd(), "src/pages/learn", `${lesson}.astro`), "utf8");
const value = (text) => Function(`"use strict"; return (${text});`)();

export function labSettings(lesson) {
  const src = source(lesson);
  const d = src.match(/const DEFAULTS = (\{[^}]*\})/);
  if (!d) throw new Error(`lab-settings: no DEFAULTS in the ${lesson} lesson`);
  const options = {};
  for (const g of src.matchAll(/data-param="(\w+)">\s*\{\[([^\]]+)\]\.map/g)) options[g[1]] = value(`[${g[2]}]`);
  for (const g of src.matchAll(/data-param="(\w+)">((?:\s*<button[^>]*data-v="[^"]*"[^>]*>[^<]*<\/button>)+)/g))
    options[g[1]] = [...g[2].matchAll(/data-v="([^"]*)"[^>]*>([^<]*)</g)].map((m) => ({ value: m[1], label: m[2].trim() }));
  // one number or list from the lesson's script, by a pattern with one capture group
  const pick = (re, what) => { const m = src.match(re); if (!m) throw new Error(`lab-settings: ${what} not found in the ${lesson} lesson`); return value(m[1]); };
  return { defaults: value(d[1]), options, pick };
}
