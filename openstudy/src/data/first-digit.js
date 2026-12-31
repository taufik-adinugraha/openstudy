// The digits the opening of the picture lesson writes (/learn/cnn/, scripts/home/open-digit.js), and when the pen reaches each square.
// The strokes are the lesson's own (scripts/learn/digit-strokes.js), brought to the network's 28 by 28 squares by its own step (prepare,
// scripts/learn/cnn.js), so what stands on the turntable is what the network is given.
import { BOX, PEN, forward, makeActs, prepare } from "../scripts/learn/cnn.js";
import { DIGITS } from "../scripts/learn/digit-strokes.js";

export const WRITTEN = [3, 7, 2, 9];

// ink: how far the pen covers each square, 0 to 1. when: how much of the writing is done as it does, 0 to 1. path: the pen's way, in squares
export function penned(strokes) {
  const ink = prepare(strokes, new Float32Array(784)), P = strokes.flatMap((s) => Array.from({ length: s.length / 2 }, (_, i) => [s[2 * i], s[2 * i + 1]])), range = (k) => { const v = P.map((p) => p[k]); return [Math.min(...v), Math.max(...v)]; };
  const [x0, x1] = range(0), [y0, y1] = range(1), size = (BOX - 2 * PEN) / Math.max(x1 - x0, y1 - y0, 1e-6), middle = (k) => P.reduce((a, p) => a + p[k], 0) / P.length, mx = middle(0), my = middle(1);
  const path = P.map(([x, y]) => [14 + (x - mx) * size, 14 + (y - my) * size]), when = new Float32Array(784).fill(2);
  for (let i = 0; i < 784; i++) if (ink[i] > 0) { const x = (i % 28) + 0.5, y = Math.floor(i / 28) + 0.5; let near = 1e9, at = 0; path.forEach(([a, b], k) => { const d = Math.hypot(a - x, b - y); if (d < near - 1e-6) { near = d; at = k; } }); when[i] = at / (path.length - 1); }
  return { ink, when, path };
}
export const firstDigits = (M) => ({ M, list: WRITTEN.map((d) => ({ d, ...penned(DIGITS[d]) })) });
// what the network makes of the first of them, for the page's own words and flat picture
export function firstReading(M) { const { ink } = penned(DIGITS[WRITTEN[0]]), A = forward(M, ink, makeActs()); return { d: WRITTEN[0], ink, A }; }
