// Where each piece stands on the stack of the Stack page (/stack/): round steps, one inside the other, each with a ring of pieces, and
// the server on top. Read by the page, which draws a flat picture of it when the site is built, and by scripts/home/open-layers.js,
// which builds the glossy one, so that the two show the same thing.
//   STEPS[k]: r the step's radius, y the height of its floor, rows the radii its pieces stand on, pitch the room one piece takes
export const SIZE = 12, SERVER = { w: 2.1, h: 3.5, y: 3.6 };
export const STEPS = [
  { r: SIZE, y: 0, rows: [10.95, 9.5], pitch: 1.36 },          // the turntable itself
  { r: 8.2, y: 1.2, rows: [7.25], pitch: 1.28 },
  { r: 5.95, y: 2.4, rows: [5.05], pitch: 1.5 },
  { r: 4.15, y: 3.6, rows: [3.1], pitch: 1.75, from: 0.5 },      // none straight in front of the server
];
// n pieces on step k: [{ x, z, a (the way it faces, outward), s (its size, 1 or less) }], round the ring from the front
export function ring(k, n) {
  const { rows, pitch, from = 0 } = STEPS[k], room = rows.reduce((l, r) => l + (2 * Math.PI * r) / pitch, 0), s = Math.min(1, room / n), all = rows.reduce((l, r) => l + r, 0), out = [];
  let left = n; rows.forEach((r, i) => {
    const m = i === rows.length - 1 ? left : Math.round((n * r) / all); left -= m;
    for (let j = 0; j < m; j++) { const a = ((j + (i % 2 ? 0.5 : from)) / m) * 2 * Math.PI; out.push({ x: r * Math.sin(a), z: r * Math.cos(a), a, s }); }
  });
  return out;
}
