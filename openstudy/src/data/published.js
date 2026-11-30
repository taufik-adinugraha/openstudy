// When each study was published on openstudy.id (the owner, 30 November 2026: "in case cards, also show the date this
// study published, both in homepage and in questions page").
//
// Read at build time, never typed: a study's date is the first time openstudy.id served it as a listed study, that is
// the first promotion to production, from the site's launch on, whose commit has the study in cases.js's SHOWN list.
// The promotions come from the server's log (/srv/demo/promotions.log, written by ops/promote: one line per promotion
// with its time, snapshot and commit; the launch line names the snapshot openstudy.id first served); the lists come
// from git at each of those commits. The day is the day in Jakarta (WIB).
//
// Where the log cannot be read (a build anywhere but the server), no date is shown. A study listed on staging but not
// yet promoted has no date either: once the promotion that lists it is done, rebuild the root and promote again.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const LOG = process.env.OPENSTUDY_PROMOTIONS_LOG || "/srv/demo/promotions.log";

function git(args) {
  try { return execFileSync("git", args, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }); } catch { return null; }
}

const shownCache = new Map();
function shownAt(commit) {
  if (!shownCache.has(commit)) {
    const src = git(["show", `${commit}:openstudy/src/data/cases.js`]);
    const m = src && src.match(/const SHOWN = \[([^\]]*)\]/);
    shownCache.set(commit, m ? [...m[1].matchAll(/"([^"]+)"/g)].map((x) => x[1]) : []);
  }
  return shownCache.get(commit);
}

function load() {
  let text;
  try { text = readFileSync(LOG, "utf8"); } catch { return {}; }
  const commitOfProd = {};
  const events = [];          // { time, commit }: what openstudy.id served from that moment, from the launch on
  let launched = false;
  for (const line of text.split("\n")) {
    const [time, kind] = line.trim().split(/\s+/);
    if (!time || !kind) continue;
    const prod = line.match(/\bprod=(prod-\S+)/)?.[1];
    const commit = line.match(/\bcommit=([0-9a-f]{7,40})\b/)?.[1];
    if (kind === "promote" && prod && commit) {
      commitOfProd[prod] = commit;
      if (launched) events.push({ time, commit });
    } else if (kind === "launch") {
      const served = line.match(/\/srv\/demo\/(prod-\d{8}T\d{6}Z)/)?.[1];
      if (served && commitOfProd[served]) { launched = true; events.push({ time, commit: commitOfProd[served] }); }
    }
  }
  const first = {};
  for (const e of events.sort((a, b) => a.time.localeCompare(b.time))) {
    for (const slug of shownAt(e.commit)) if (!(slug in first)) first[slug] = e.time;
  }
  const out = {};
  for (const [slug, time] of Object.entries(first)) {
    const d = new Date(time);
    if (Number.isNaN(d.getTime())) continue;
    const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Jakarta", year: "numeric", month: "2-digit", day: "2-digit" })
      .formatToParts(d).map((p) => [p.type, p.value]));
    out[slug] = {
      iso: `${parts.year}-${parts.month}-${parts.day}`,
      said: new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Jakarta", day: "numeric", month: "long", year: "numeric" }).format(d),
    };
  }
  return out;
}

export const PUBLISHED = load();
