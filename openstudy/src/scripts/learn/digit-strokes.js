// Ten digits as pen strokes, for the pictures lesson to draw by itself before a reader does.
// Each stroke is a few hand-placed points on a unit square (y downwards), joined by a smooth
// curve; a third value of 1 marks a corner, where the pen turns sharply. They are drawn, not
// taken from any data set. openstudy/tools/cnn-check/check.mjs records what the network makes
// of each one.
const SHAPES = [
  [[[0.5, 0.12], [0.34, 0.2], [0.26, 0.42], [0.29, 0.68], [0.44, 0.86], [0.6, 0.84], [0.72, 0.64], [0.74, 0.38], [0.64, 0.17], [0.48, 0.12]]],
  [[[0.36, 0.3], [0.53, 0.13, 1], [0.53, 0.87]]],
  [[[0.29, 0.3], [0.4, 0.16], [0.58, 0.15], [0.69, 0.28], [0.63, 0.47], [0.44, 0.67], [0.28, 0.85, 1], [0.74, 0.85]]],
  [[[0.3, 0.2], [0.48, 0.13], [0.66, 0.22], [0.63, 0.4], [0.45, 0.48, 1], [0.64, 0.56], [0.7, 0.71], [0.56, 0.85], [0.3, 0.81]]],
  [[[0.36, 0.14], [0.3, 0.57, 1], [0.76, 0.57]], [[0.64, 0.13], [0.64, 0.88]]],
  [[[0.69, 0.15], [0.36, 0.15, 1], [0.33, 0.46, 1], [0.5, 0.41], [0.67, 0.5], [0.7, 0.68], [0.56, 0.84], [0.3, 0.81]]],
  [[[0.64, 0.13], [0.43, 0.29], [0.32, 0.55], [0.36, 0.77], [0.52, 0.86], [0.67, 0.75], [0.65, 0.57], [0.5, 0.49], [0.34, 0.6]]],
  [[[0.27, 0.17], [0.73, 0.17, 1], [0.45, 0.87]]],
  [[[0.5, 0.48], [0.65, 0.37], [0.63, 0.19], [0.5, 0.13], [0.37, 0.19], [0.35, 0.36], [0.5, 0.48], [0.67, 0.61], [0.67, 0.79], [0.5, 0.87], [0.33, 0.79], [0.33, 0.62], [0.5, 0.48]]],
  [[[0.66, 0.28], [0.52, 0.14], [0.36, 0.21], [0.33, 0.39], [0.47, 0.49], [0.62, 0.41], [0.67, 0.22, 1], [0.66, 0.52], [0.59, 0.87]]],
];

// Catmull-Rom through the points of each smooth run, then stepped evenly along its length
function curve(pts, step) {
  const runs = [[]];
  for (const p of pts) { runs[runs.length - 1].push(p); if (p[2]) runs.push([p]); }
  const dense = [];
  for (const r of runs) {
    if (r.length < 2) continue;
    for (let i = 0; i + 1 < r.length; i++) {
      const a = r[Math.max(0, i - 1)], b = r[i], c = r[i + 1], d = r[Math.min(r.length - 1, i + 2)];
      for (let k = 0; k < 16; k++) {
        const t = k / 16, t2 = t * t, t3 = t2 * t;
        dense.push(0.5 * (2 * b[0] + (c[0] - a[0]) * t + (2 * a[0] - 5 * b[0] + 4 * c[0] - d[0]) * t2 + (3 * b[0] - a[0] - 3 * c[0] + d[0]) * t3),
          0.5 * (2 * b[1] + (c[1] - a[1]) * t + (2 * a[1] - 5 * b[1] + 4 * c[1] - d[1]) * t2 + (3 * b[1] - a[1] - 3 * c[1] + d[1]) * t3));
      }
    }
    const e = r[r.length - 1]; dense.push(e[0], e[1]);
  }
  const out = [dense[0], dense[1]]; let need = step;
  for (let i = 2; i < dense.length; i += 2) {
    let ax = dense[i - 2], ay = dense[i - 1]; const bx = dense[i], by = dense[i + 1];
    let L = Math.hypot(bx - ax, by - ay);
    while (L >= need) { const t = need / L; ax += (bx - ax) * t; ay += (by - ay) * t; out.push(ax, ay); L -= need; need = step; }
    need -= L;
  }
  out.push(dense[dense.length - 2], dense[dense.length - 1]);
  return out;
}

export const DIGITS = SHAPES.map((strokes) => strokes.map((s) => curve(s, 0.012)));

// Drawings that are not one of the ten digits the network knows: for the lesson's section on
// where it fails. What it reads is whatever the
// network says when the page runs; nothing about them is tuned.
const ODD = {
  a: { label: "The letter A", strokes: [[[0.26, 0.86], [0.5, 0.14, 1], [0.74, 0.86]], [[0.36, 0.6], [0.64, 0.6]]] },
  star: { label: "A star", strokes: [[[0.5, 0.12, 1], [0.67, 0.85, 1], [0.2, 0.4, 1], [0.8, 0.4, 1], [0.33, 0.85, 1], [0.5, 0.12]]] },
  house: { label: "A house", strokes: [[[0.28, 0.86], [0.28, 0.46, 1], [0.72, 0.46, 1], [0.72, 0.86, 1], [0.28, 0.86]], [[0.2, 0.5], [0.5, 0.16, 1], [0.8, 0.5]]] },
  face: { label: "A face", strokes: [[[0.5, 0.12], [0.24, 0.24], [0.14, 0.5], [0.24, 0.76], [0.5, 0.88], [0.76, 0.76], [0.86, 0.5], [0.76, 0.24], [0.5, 0.12]], [[0.37, 0.38], [0.37, 0.44]], [[0.63, 0.38], [0.63, 0.44]], [[0.34, 0.6], [0.5, 0.72], [0.66, 0.6]]] },
};
export const ODD_ONES = Object.fromEntries(Object.entries(ODD).map(([k, o]) => [k, { label: o.label, strokes: o.strokes.map((s) => curve(s, 0.012)) }]));
