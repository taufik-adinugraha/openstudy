// Where each bead stands on the abacus of the page on how results are checked (/standards/): a rod for each study, a bead for each
// check, sorted by how the checks came out, with a small gap between the outcomes. Read by the page, which draws a flat picture of it
// when the site is built, and by scripts/home/open-abacus.js, which builds the glossy one, so that the two show the same thing.
//   abacus([[passed, failed, cannot tell, not scored], ...]): the frame's sizes, and rows [{ y, beads: [{ x, o }] }], the first study on top
export const EDGE = 0.75, PANEL = 6.6;                         // the frame's bars; the board with the studies' names, left of the rods
export function abacus(counts) {
  const most = Math.max(...counts.map((c) => c.reduce((l, x) => l + x, 0))), high = Math.min(1.75, 17 / counts.length), pitch = Math.min(0.68, 19 / most), gap = 0.36, free = 2.4;
  const room = most * pitch + (counts[0].length - 1) * gap + free, W = PANEL + room + EDGE, H = counts.length * high + 2 * EDGE, left = PANEL - W / 2, right = left + room;
  const rows = counts.map((c, i) => { let x = left + 0.2 + pitch / 2; const beads = []; c.forEach((k, o) => { for (let j = 0; j < k; j++) { beads.push({ x, o }); x += pitch; } if (k) x += gap; }); return { y: H - EDGE - (i + 0.5) * high, beads }; });
  return { W, H, left, right, high, pitch, r: 0.43 * high, rows, size: Math.hypot(W / 2, 1.8) + 0.5 };
}
