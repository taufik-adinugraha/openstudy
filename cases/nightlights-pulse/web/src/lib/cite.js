// A short label for a source in a running citation: "Kyba et al. 2023" for three or more authors, "Daldjoeni & Hidayat
// 1987" for two, the outlet or body for the rest ("detikJabar", "Province of West Java"). The full name goes in the link's
// title and in the source list.
export function cite(src) {
  const nm = String(src?.name ?? "");
  const auth = nm.match(/^([A-Z][\p{L}'’-]+), (?:[A-Z]\.\s?)+/u);
  const yr = nm.match(/\((\d{4})\)/);
  if (auth) {
    const head = nm.slice(0, yr?.index ?? 90);
    // two authors: "Family, I. & Family, I." (the first part holds one comma, between its family name and initials)
    const pair = head.split(" & ");
    if (pair.length === 2 && (pair[0].match(/,/g) ?? []).length === 1 && !/\bet al\b/.test(head)) {
      return `${auth[1]} & ${pair[1].split(",")[0].trim()}${yr ? ` ${yr[1]}` : ""}`;
    }
    const many = /&|\bet al\b/.test(head) || (head.match(/,/g) ?? []).length > 2;
    return `${auth[1]}${many ? " et al." : ""}${yr ? ` ${yr[1]}` : ""}`;
  }
  // a law is cited as its text, since the sentence already names the country
  if (/^Law\b/.test(String(src?.terms ?? ""))) return "legal text";
  return nm.split(",")[0].replace(/\s*\([^)]*\)/g, "").trim();
}
