// The two tests at the top of the lesson on validation (scripts/home/open-folds.js, pages/learn/validation.astro), worked out when the
// site is built by the lesson's own engine: what each reports for a made-up series, and the truth. The lesson gives the series its lab
// opens with: { days, ahead (the days after its end that the truth is about), memory, seed, k, folds }.
//   rows: a small picture of each test, five turns over twenty rows of data: 1 learned from, 2 tested on, 0 not used
import { crossValidate, kFold, seriesTruth, timeSeriesSplit } from "../scripts/learn/cv.js";
import { makeSeries } from "../scripts/learn/toydata.js";

const ROWS = 20, parts = (folds) => folds.map((f) => { const r = Array(ROWS).fill(0); for (const i of f.train) r[i] = 1; for (const i of f.test) r[i] = 2; return r; });

export function firstTest({ days, ahead, memory, seed, k, folds }) {
  const S = makeSeries({ n: days, memory, seed }), says = (split) => crossValidate(split, S.t, S.y, k).mean;
  return { days, truth: seriesTruth(S, k, ahead), tests: [
    { name: "Shuffled", says: says(kFold(days, folds, { shuffle: true, seed: 1 })), rows: parts(kFold(ROWS, folds, { shuffle: true, seed: 4 })) },
    { name: "Past → future", says: says(timeSeriesSplit(days, folds, { testSize: ahead })), rows: parts(timeSeriesSplit(ROWS, folds)) },
  ] };
}
