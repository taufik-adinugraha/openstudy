/**
 * Corrections made to published work, newest first.
 *
 * WHY THIS FILE IS EMPTY, AND WHY THAT IS THE POINT. The site has always said that a
 * correction means a new version with a visible supersession trail — a rule that now
 * lives on the page this file feeds, having moved off /publishing/ when that was deleted. It was a promise with
 * no visible instance anywhere on the site, so a reader could not check whether it had
 * ever been kept. An empty list is a CHECKABLE claim — nothing has been corrected yet —
 * where the promise alone was not.
 *
 * The first entry is worth more to this site than any finding on it: a site that publishes
 * its own failed checks and then also publishes what an outsider caught is being audited
 * rather than merely auditing itself.
 *
 * Shape, and every field is required:
 *
 *   {
 *     date: "2026-09-04",              // when the correction shipped, not when reported
 *     page: "/poverty/plain/",         // the page that was wrong
 *     found_by: "name, or Anonymous",  // credited, because that is the whole incentive
 *     affiliation: "optional",         // omit unless they ask for it
 *     was: "what the page said",       // verbatim, so the trail is legible
 *     now: "what it says instead",
 *     why: "what was actually wrong — the reasoning, not just the number",
 *     changed_finding: false,          // did the CONCLUSION move, or only the prose?
 *     issue: 12,                       // GitHub issue number, or null if reported by email
 *   }
 *
 * `changed_finding` matters most. A typo and a wrong conclusion are not the same event,
 * and a reader deciding whether to trust this work needs to see which of the two happened.
 */
export const ERRATA = [];

export const REPO = "https://github.com/taufik-adinugraha/openstudy";

/** A pre-filled correction issue for a given page. */
export function reportUrl(pathname) {
  const body = [
    `Page: https://openstudy.id${pathname}`,
    "",
    "**What looks wrong**",
    "",
    "**What it should say instead**",
    "",
    "**How you know** — a source, a record, or the arithmetic. A hunch is welcome too;",
    "say so and it will be checked rather than dismissed.",
    "",
    "---",
    "Corrections are credited by name at https://openstudy.id/errata/ unless you ask",
    "otherwise. If a correction changes a finding, the page says so and says who found it.",
  ].join("\n");
  return `${REPO}/issues/new?labels=correction`
    + `&title=${encodeURIComponent(`Correction: ${pathname}`)}`
    + `&body=${encodeURIComponent(body)}`;
}
