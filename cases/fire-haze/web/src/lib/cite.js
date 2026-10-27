// A short label for a source in a running citation: "Kyba et al. (2023)" for an author list, the outlet or body for the
// rest ("detikJabar", "Province of West Java"). The full name goes in the link's title and in the source list.
export function cite(src) {
  const nm = String(src?.name ?? "");
  const auth = nm.match(/^([A-Z][\p{L}'’-]+), (?:[A-Z]\.\s?)+/u);
  const yr = nm.match(/\((\d{4})\)/);
  if (auth) {
    const head = nm.slice(0, yr?.index ?? 90);
    const many = /&|\bet al\b/.test(head) || (head.match(/,/g) ?? []).length > 2;
    return `${auth[1]}${many ? " et al." : ""}${yr ? ` ${yr[1]}` : ""}`;
  }
  // a law is cited as its text, since the sentence already names the country
  if (/^Law\b/.test(String(src?.terms ?? ""))) return "legal text";
  return nm.split(",")[0].replace(/\s*\([^)]*\)/g, "").trim();
}
