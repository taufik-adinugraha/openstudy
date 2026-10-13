// A small convolutional network, run forward by hand: the engine of the pictures lesson.
//
// The weights are not ours. They are the ONNX Model Zoo's MNIST network (MIT licence),
// trained by others on 60,000 handwritten digits; openstudy/tools/cnn-check/build.py unpacks
// them into src/data/digit-cnn.json without changing a number. This file only runs them:
//
//   28x28 picture -> 8 filters of 5x5 (padded) -> ReLU -> largest of each 2x2
//                 -> 16 filters of 5x5 over those 8 maps (padded) -> ReLU -> largest of each 3x3
//                 -> 256 numbers -> 10 scores, one per digit -> softmax
//
// Besides the answer it keeps every unit's value and which unit won each pooling window, so
// a page can show the whole network at work, and trace an answer back to the pixels.
// openstudy/tools/cnn-check/check.mjs checks it against the model's own sample and against
// the 10,000 MNIST test digits. No dependencies; runs in a browser and in node.

const f32 = (b64) => { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return new Float32Array(u.buffer); };

export const SHAPE = { N: 28, C1: 8, P1: 14, C2: 16, P2: 4, K: 5, OUT: 10 };

export function loadModel(doc) {
  const w = doc.weights;
  return { c1w: f32(w.c1w), c1b: f32(w.c1b), c2w: f32(w.c2w), c2b: f32(w.c2b), dw: f32(w.dw), db: f32(w.db) };
}

export function makeActs() {
  return {
    x: new Float32Array(784),
    c1: new Float32Array(8 * 784), p1: new Float32Array(8 * 196), a1: new Int32Array(8 * 196),
    c2: new Float32Array(16 * 196), p2: new Float32Array(256), a2: new Int32Array(256),
    logit: new Float32Array(10), prob: new Float32Array(10), best: 0, second: 1,
  };
}

// x: 784 values, 0 (background) to 1 (ink), row by row from the top. Fills and returns A.
export function forward(M, x, A = makeActs()) {
  const { c1, p1, a1, c2, p2, a2, logit, prob } = A;
  A.x.set(x);
  for (let f = 0; f < 8; f++) {
    const w0 = f * 25, o0 = f * 784, b = M.c1b[f];
    for (let y = 0; y < 28; y++) for (let xx = 0; xx < 28; xx++) {
      let s = b;
      for (let dy = 0; dy < 5; dy++) {
        const yy = y + dy - 2; if (yy < 0 || yy > 27) continue;
        for (let dx = 0; dx < 5; dx++) { const xi = xx + dx - 2; if (xi < 0 || xi > 27) continue; s += M.c1w[w0 + dy * 5 + dx] * x[yy * 28 + xi]; }
      }
      c1[o0 + y * 28 + xx] = s > 0 ? s : 0;
    }
    for (let y = 0; y < 14; y++) for (let xx = 0; xx < 14; xx++) {
      let m = -1, at = 0;
      for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) { const k = (y * 2 + dy) * 28 + xx * 2 + dx; if (c1[o0 + k] > m) { m = c1[o0 + k]; at = k; } }
      p1[f * 196 + y * 14 + xx] = m; a1[f * 196 + y * 14 + xx] = at;
    }
  }
  for (let f = 0; f < 16; f++) {
    const o0 = f * 196, b = M.c2b[f];
    for (let y = 0; y < 14; y++) for (let xx = 0; xx < 14; xx++) {
      let s = b;
      for (let c = 0; c < 8; c++) {
        const w0 = (f * 8 + c) * 25, i0 = c * 196;
        for (let dy = 0; dy < 5; dy++) {
          const yy = y + dy - 2; if (yy < 0 || yy > 13) continue;
          for (let dx = 0; dx < 5; dx++) { const xi = xx + dx - 2; if (xi < 0 || xi > 13) continue; s += M.c2w[w0 + dy * 5 + dx] * p1[i0 + yy * 14 + xi]; }
        }
      }
      c2[o0 + y * 14 + xx] = s > 0 ? s : 0;
    }
    for (let y = 0; y < 4; y++) for (let xx = 0; xx < 4; xx++) {
      let m = -1, at = 0;
      for (let dy = 0; dy < 3; dy++) for (let dx = 0; dx < 3; dx++) { const k = (y * 3 + dy) * 14 + xx * 3 + dx; if (c2[o0 + k] > m) { m = c2[o0 + k]; at = k; } }
      p2[f * 16 + y * 4 + xx] = m; a2[f * 16 + y * 4 + xx] = at;
    }
  }
  let top = -Infinity;
  for (let k = 0; k < 10; k++) { let s = M.db[k]; for (let i = 0; i < 256; i++) s += M.dw[i * 10 + k] * p2[i]; logit[k] = s; if (s > top) top = s; }
  let z = 0; for (let k = 0; k < 10; k++) { prob[k] = Math.exp(logit[k] - top); z += prob[k]; }
  let best = 0, second = -1;
  for (let k = 0; k < 10; k++) { prob[k] /= z; if (prob[k] > prob[best]) best = k; }
  for (let k = 0; k < 10; k++) if (k !== best && (second < 0 || prob[k] > prob[second])) second = k;
  A.best = best; A.second = second;
  return A;
}

// ── from pen strokes to the 28x28 picture the network was trained to read ──
// MNIST digits were scaled to fit a 20x20 box and then placed in 28x28 with their centre of
// mass in the middle. The same is done here, from the strokes themselves, so a digit drawn
// large or small, anywhere on the pad, reaches the network at the size and place it expects,
// with one pen width. strokes: arrays [x0, y0, x1, y1, ...] in any one unit, y downwards.
export const PEN = 1.35, SOFT = 0.55;             // pen radius and edge softness, in pixels of the 28x28
export const BOX = 20;                             // the drawing's longer side, pen included, in those pixels
// fit: false skips the scaling and centring and takes the strokes as drawn on a pad one unit wide.
export function prepare(strokes, out = new Float32Array(784), { fit = true } = {}) {
  out.fill(0);
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, n = 0;
  for (const s of strokes) for (let i = 0; i + 1 < s.length; i += 2) { n++; if (s[i] < x0) x0 = s[i]; if (s[i] > x1) x1 = s[i]; if (s[i + 1] < y0) y0 = s[i + 1]; if (s[i + 1] > y1) y1 = s[i + 1]; }
  if (!n) return out;
  const span = Math.max(x1 - x0, y1 - y0, 1e-6), sc = fit ? (BOX - 2 * PEN) / span : 28;
  if (!fit) { x0 = 0; x1 = 1; y0 = 0; y1 = 1; }
  const segs = [];
  for (const s of strokes) {
    if (s.length === 2) { segs.push(s[0], s[1], s[0], s[1]); continue; }
    for (let i = 0; i + 3 < s.length; i += 2) segs.push(s[i], s[i + 1], s[i + 2], s[i + 3]);
  }
  const m = segs.length / 4, S = new Float32Array(segs.length);
  const paint = (ox, oy) => {
    for (let k = 0; k < m * 4; k += 2) { S[k] = (segs[k] - (x0 + x1) / 2) * sc + ox; S[k + 1] = (segs[k + 1] - (y0 + y1) / 2) * sc + oy; }
    let sum = 0, sx = 0, sy = 0;
    for (let j = 0; j < 28; j++) for (let i = 0; i < 28; i++) {
      const px = i + 0.5, py = j + 0.5; let d2 = 1e9;
      for (let k = 0; k < m * 4; k += 4) {
        const ax = S[k], ay = S[k + 1], bx = S[k + 2] - ax, by = S[k + 3] - ay, L = bx * bx + by * by;
        let t = L > 0 ? ((px - ax) * bx + (py - ay) * by) / L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
        const ex = px - ax - t * bx, ey = py - ay - t * by, e = ex * ex + ey * ey;
        if (e < d2) d2 = e;
      }
      let v = (PEN + SOFT - Math.sqrt(d2)) / (2 * SOFT); v = v < 0 ? 0 : v > 1 ? 1 : v; v = v * v * (3 - 2 * v);
      out[j * 28 + i] = v; sum += v; sx += v * px; sy += v * py;
    }
    return sum > 0 ? [sx / sum, sy / sum] : [14, 14];
  };
  const [cx, cy] = paint(14, 14);
  if (!fit) return out;
  const lim = (v) => Math.max(-3.5, Math.min(3.5, v));
  if (Math.abs(14 - cx) > 0.05 || Math.abs(14 - cy) > 0.05) paint(14 + lim(14 - cx), 14 + lim(14 - cy));
  return out;
}

// ── where the answer came from ──
// Unit addresses: [layer, map, row, column], layers 0 input, 1 conv1, 2 pool1, 3 conv2,
// 4 pool2, 5 output (map 0, row = digit, column 0).
// trace(): the strongest evidence for one digit, followed back to the picture. At each
// weighted step a unit's support is weight x value of the unit below, and only support in
// favour is followed; at a pooling step the one unit that won the window. Returns links
// { from, to, s } with s in 0..1 (from is the lower layer), strongest paths first.
// How much is followed: `top` supporters of the digit; for the `deep` strongest of them, `fan` inputs
// each; the `first` strongest first-layer units; `pix` pixels each.
export const TRACE = { top: 22, deep: 9, fan: 3, first: 14, pix: 3 };
export function trace(M, A, digit, { top = TRACE.top, deep = TRACE.deep, fan = TRACE.fan, pix = TRACE.pix } = {}) {
  const links = [];
  const rank = (list, k) => list.filter((e) => e.v > 0).sort((a, b) => b.v - a.v).slice(0, k);
  const out = [];
  for (let i = 0; i < 256; i++) out.push({ i, v: M.dw[i * 10 + digit] * A.p2[i] });
  const first = rank(out, top); if (!first.length) return links;
  const vmax = first[0].v;
  const seen1 = new Map();
  first.forEach((e, n) => {
    const f = e.i >> 4, y = (e.i >> 2) & 3, x = e.i & 3, s = Math.sqrt(e.v / vmax);
    links.push({ from: [4, f, y, x], to: [5, 0, digit, 0], s });
    const at = A.a2[e.i], cy = Math.floor(at / 14), cx = at % 14;
    links.push({ from: [3, f, cy, cx], to: [4, f, y, x], s });
    if (n >= deep) return;
    const ins = [];
    for (let c = 0; c < 8; c++) for (let dy = 0; dy < 5; dy++) for (let dx = 0; dx < 5; dx++) {
      const yy = cy + dy - 2, xx = cx + dx - 2; if (yy < 0 || yy > 13 || xx < 0 || xx > 13) continue;
      ins.push({ c, yy, xx, v: M.c2w[(f * 8 + c) * 25 + dy * 5 + dx] * A.p1[c * 196 + yy * 14 + xx] });
    }
    const best = rank(ins, fan); if (!best.length) return;
    for (const b of best) {
      const s2 = s * Math.sqrt(b.v / best[0].v);
      links.push({ from: [2, b.c, b.yy, b.xx], to: [3, f, cy, cx], s: s2 });
      const key = b.c * 196 + b.yy * 14 + b.xx;
      if (!seen1.has(key) || seen1.get(key).s < s2) seen1.set(key, { c: b.c, yy: b.yy, xx: b.xx, s: s2 });
    }
  });
  for (const u of [...seen1.values()].sort((a, b) => b.s - a.s).slice(0, TRACE.first)) {
    const at = A.a1[u.c * 196 + u.yy * 14 + u.xx], cy = Math.floor(at / 28), cx = at % 28;
    links.push({ from: [1, u.c, cy, cx], to: [2, u.c, u.yy, u.xx], s: u.s });
    const ins = [];
    for (let dy = 0; dy < 5; dy++) for (let dx = 0; dx < 5; dx++) {
      const yy = cy + dy - 2, xx = cx + dx - 2; if (yy < 0 || yy > 27 || xx < 0 || xx > 27) continue;
      ins.push({ yy, xx, v: M.c1w[u.c * 25 + dy * 5 + dx] * A.x[yy * 28 + xx] });
    }
    const best = rank(ins, pix);
    for (const b of best) links.push({ from: [0, 0, b.yy, b.xx], to: [1, u.c, cy, cx], s: u.s * Math.sqrt(b.v / best[0].v) });
  }
  return links;
}

// What one unit looks at in the layer below: { box: [layer, map, row0, col0, row1, col1] } for
// every patch it reads (the corners are enough to draw it), or, for an output unit, its
// strongest inputs for and against as { from, v } with v signed.
export function looksAt(M, A, [layer, map, row, col]) {
  const clip = (a, n) => Math.max(0, Math.min(n - 1, a));
  if (layer === 1) return { boxes: [[0, 0, clip(row - 2, 28), clip(col - 2, 28), clip(row + 2, 28), clip(col + 2, 28)]] };
  if (layer === 2) return { boxes: [[1, map, row * 2, col * 2, row * 2 + 1, col * 2 + 1]] };
  if (layer === 3) return { boxes: Array.from({ length: 8 }, (_, c) => [2, c, clip(row - 2, 14), clip(col - 2, 14), clip(row + 2, 14), clip(col + 2, 14)]) };
  if (layer === 4) return { boxes: [[3, map, row * 3, col * 3, row * 3 + 2, col * 3 + 2]] };
  if (layer === 5) {
    const all = []; for (let i = 0; i < 256; i++) all.push({ from: [4, i >> 4, (i >> 2) & 3, i & 3], v: M.dw[i * 10 + row] * A.p2[i] });
    all.sort((a, b) => Math.abs(b.v) - Math.abs(a.v));
    return { inputs: all.slice(0, 40).filter((e) => e.v !== 0) };
  }
  return { boxes: [] };
}
