// The small tree at the top of the trees lesson (scripts/home/open-tree.js, pages/learn/trees.astro), grown when the site is built by
// the lesson's own engine, on the points and with the settings of the lesson's part on one tree, which opens with this very tree.
//   points: [x, y, orange, which of the leaves it is in]; rows of the tree (nodes): { asked: the number of its question or 0, says, left, right, depth, share, from }
//   share: how much of it is orange, from: after how many questions it exists; leaves: { node, path, box: [[lo, hi], [lo, hi]], cut:
//   [[lo, hi], [lo, hi]], point } with cut the number of the question that made each side of the box (0: the edge of the plane)
import { OBJECTIVES, growTree, leafOf, makeBins } from "../scripts/learn/gbm.js";
import { makePoints } from "../scripts/learn/toydata.js";

export const GROWN = { shape: "circle", n: 360, noise: 0.04, seed: 2, bins: 64, leaves: 16, minLeaf: 5, questions: 4 };      // as in the lesson

export function firstTree({ shape, n, noise, seed, bins, leaves: most, minLeaf, questions } = GROWN) {
  const D = makePoints(shape, { n, noise, seed, testShare: 0 }), ds = makeBins(D.X, D.n, 2, bins, D.train), L = OBJECTIVES.binary, base = L.init(D.y, D.train);
  const g = Float64Array.from(D.y, (y) => L.grad(base, y)), h = new Float64Array(D.n).fill(L.hess(base)), T = growTree(ds, g, h, D.train, { leaves: most, minLeaf, order: "leaf", steps: questions });
  const N = T.size, up = Array(N).fill(-1), sum = Array.from({ length: N }, () => [0, 0]); for (let k = 0; k < N; k++) if (T.feat[k] >= 0) up[T.left[k]] = up[T.right[k]] = k;
  const home = Array.from({ length: D.n }, (_, i) => leafOf(T, ds.bins, 2, i)); home.forEach((leaf, i) => { for (let k = leaf; k >= 0; k = up[k]) { sum[k][0] += D.y[i]; sum[k][1]++; } });
  const from = (k) => Math.ceil(k / 2), split = (k) => from(T.left[k]), at = (k) => ds.edges[T.feat[k]][T.thr[k] - 1];           // two boxes come with every question, numbered in turn
  const nodes = Array.from({ length: N }, (_, k) => ({ asked: T.feat[k] < 0 ? 0 : split(k), says: T.feat[k] < 0 ? "" : `${"xy"[T.feat[k]]} ≤ ${at(k).toFixed(2)}?`, left: T.feat[k] < 0 ? -1 : T.left[k], right: T.feat[k] < 0 ? -1 : T.right[k], depth: T.depth[k], share: sum[k][0] / sum[k][1], from: from(k) }));
  const leaves = []; (function walk(k, path, box, cut) {
    if (T.feat[k] < 0) { const [[x0, x1], [y0, y1]] = box, mid = [(x0 + x1) / 2, (y0 + y1) / 2], near = (i) => Math.hypot(D.X[2 * i] - mid[0], D.X[2 * i + 1] - mid[1]), mine = home.flatMap((l, i) => (l === k && D.y[i] === (nodes[k].share > 0.5 ? 1 : 0) ? [i] : [])); leaves.push({ node: k, path: [...path, k], box, cut, point: mine.reduce((a, b) => (near(b) < near(a) ? b : a)) }); return; }
    const f = T.feat[k], with_ = (list, side, v) => list.map((r, i) => (i === f ? (side ? [r[0], v] : [v, r[1]]) : r));
    walk(T.left[k], [...path, k], with_(box, 1, at(k)), with_(cut, 1, split(k))); walk(T.right[k], [...path, k], with_(box, 0, at(k)), with_(cut, 0, split(k)));
  })(0, [], [[0, 1], [0, 1]], [[0, 0], [0, 0]]);
  return { points: Array.from({ length: D.n }, (_, i) => [+D.X[2 * i].toFixed(3), +D.X[2 * i + 1].toFixed(3), D.y[i], leaves.findIndex((l) => l.node === home[i])]), nodes, leaves };
}
