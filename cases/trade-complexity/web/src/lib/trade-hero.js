// The opening picture's geometry, shared by the still drawn at build time and the canvas in the browser: where each
// trading partner sits around Indonesia, and the curve of the lane each way. Every value comes from
// data/revamp/flows.json (BPS's tables of exports by destination and imports by origin); nothing here is a finding.
// The places on the ring are a drawing choice, roughly by compass direction from Indonesia, and say so on the page.

// angle in degrees, clockwise from the right, on an ellipse around Indonesia
export const ANGLE = { china: -90, korea: -52, japan: -22, usa: 16, rest: 150, eu: 196, asean: 236 };
export const FRAMES = { wide: { w: 1000, h: 440, cx: 500, cy: 238, rx: 400, ry: 178 }, narrow: { w: 600, h: 580, cx: 300, cy: 300, rx: 212, ry: 232 } };

export function place(frame, k) {
  const a = (ANGLE[k] * Math.PI) / 180;
  return { x: frame.cx + frame.rx * Math.cos(a), y: frame.cy + frame.ry * Math.sin(a) };
}
// A lane bends to the right of its direction of travel, so the lane out and the lane in stay apart.
export const BEND = 0.16;
export function ctrl(x0, y0, x1, y1, bend = BEND) {
  const dx = x1 - x0, dy = y1 - y0;
  return { x: (x0 + x1) / 2 - dy * bend, y: (y0 + y1) / 2 + dx * bend };
}
export function qpt(x0, y0, cx, cy, x1, y1, u) {
  const a = (1 - u) * (1 - u), b = 2 * (1 - u) * u, c = u * u;
  return [a * x0 + b * cx + c * x1, a * y0 + b * cy + c * y1];
}
// a lane's width and a partner's circle, from US$ million a year
export const laneW = (v, vmax, wmax) => (v > 0 ? Math.max(1, (wmax * v) / vmax) : 0);
export const discR = (v, vmax, rmax) => Math.max(4, rmax * Math.sqrt(Math.max(0, v) / vmax));
// values at a point in time between two years on record (t in years, may be fractional); null where a side has no
// record for either neighbour
export function at(series, years, t) {
  const y0 = Math.max(years[0], Math.min(years[years.length - 1], Math.floor(t))), y1 = Math.min(years[years.length - 1], y0 + 1);
  const a = series[y0], b = series[y1], u = Math.max(0, Math.min(1, t - y0));
  if (!a) return null;
  if (!b || u === 0) return a;
  const parts = {};
  for (const k of Object.keys(a.parts)) parts[k] = a.parts[k] + (b.parts[k] - a.parts[k]) * u;
  return { total: a.total + (b.total - a.total) * u, parts };
}
