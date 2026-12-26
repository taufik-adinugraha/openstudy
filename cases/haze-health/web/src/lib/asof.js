// When this case was built and what period its data cover, said near the top of every page (the user, 2026-10-17: "the
// story can evolve overtime", so a reader must know which version they are reading). "Built" is the last change to the
// case's pipeline, records or pages (its last git commit, read at build time), not the last rebuild; the data window
// comes from the records, never typed. The build runs in the case's web folder, so the case is its parent.
import { execSync } from "node:child_process";

const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

export function builtISO() {
  try {
    const d = execSync("git log -1 --format=%cs -- ..", { cwd: process.cwd(), stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
    return /^\d{4}-\d{2}-\d{2}$/.test(d) ? d : null;
  } catch {
    return null;
  }
}
// the day a file was first committed, e.g. the spec that wrote the checks down; null when git can't say
export function firstCommitISO(path) {
  try {
    const d = execSync(`git log --diff-filter=A --format=%cs -- ${path}`, { cwd: process.cwd(), stdio: ["ignore", "pipe", "ignore"] })
      .toString().trim().split("\n").pop();
    return /^\d{4}-\d{2}-\d{2}$/.test(d) ? d : null;
  } catch {
    return null;
  }
}
// the day in western Indonesia (UTC+7) of a moment a record gives in UTC
export const wibDay = (utc) => new Date(new Date(utc).getTime() + 7 * 36e5).toISOString().slice(0, 10);
// "2026-10-17" → "17 October 2026"; "2026-08" → "August 2026"; "2019" → "2019"
export function said(iso) {
  const [y, m, d] = String(iso).split("-");
  if (d) return `${Number(d)} ${MON[Number(m) - 1]} ${y}`;
  if (m) return `${MON[Number(m) - 1]} ${y}`;
  return y;
}
