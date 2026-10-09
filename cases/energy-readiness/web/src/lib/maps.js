// Colour classes for the regency maps. A part's score (0 to 100) is drawn in the same equal bins the opening map
// uses (hero.json `edges`): five steps of the part's own ramp. A share (villages using renewable energy) takes the
// window of a 1-3-10 ladder that leaves no class nearly empty, so its breaks come from the values themselves.
// Nothing here is a result; it only decides which colour a value is drawn in, and what the key says.
const LADDER = [0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000];

export function ladderBreaks(pos) {
  const max = Math.max(...pos);
  let best = null;
  for (let i = 0; i + 3 < LADDER.length; i++) {
    const br = LADDER.slice(i, i + 4);
    if (br[3] >= max) break;
    const counts = [0, 0, 0, 0, 0];
    for (const v of pos) counts[br.filter((b) => v >= b).length]++;
    const score = Math.min(...counts);
    if (!best || score >= best.score) best = { br, score };
  }
  return best ? best.br : [max / 5, (2 * max) / 5, (3 * max) / 5, (4 * max) / 5];
}

// The bin of a value: 0 for no data, 1 (lowest) to breaks.length + 1.
export const binOf = (v, br) => (v == null || !isFinite(v) ? 0 : br.filter((b) => v >= b).length + 1);
// The fill class of a bin on a ramp ("a", "b", "c").
export const fillOf = (bin, ramp) => (bin ? `f-${ramp}-${bin}` : "f-na");

// The key's entries, lowest first: [{cls, text}]. fmt formats one break.
export function legend(br, ramp, fmt, { none = "no data" } = {}) {
  const out = [{ cls: `f-${ramp}-1`, text: `under ${fmt(br[0])}` }];
  for (let i = 1; i < br.length; i++) out.push({ cls: `f-${ramp}-${i + 1}`, text: `${fmt(br[i - 1])} to ${fmt(br[i])}` });
  out.push({ cls: `f-${ramp}-${br.length + 1}`, text: `${fmt(br[br.length - 1])} or more` });
  if (none) out.push({ cls: "f-na", text: none });
  return out;
}

// The regencies too small to see at map scale (their area in square degrees under `limit`): each gets a round mark
// and hover target at its label point.
export const smallOnes = (shapes, limit = 0.015) => shapes.regencies.filter((r) => r.area < limit);
// All province outlines as one path, drawn over a map as a thin overlay.
export const provinceLines = (shapes) => shapes.provinces.map((p) => p.d).join(" ");
