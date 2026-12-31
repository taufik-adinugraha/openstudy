// The colour of each lesson, by its address under /learn/: the same on the turntable at the top of the Learn page
// (scripts/home/open-lessons.js), in the list beside it and on the lesson's own plate (pages/learn/index.astro).
export const LESSON_COLOUR = { orbits: "#22CDB3", satellites: "#FFC247", trees: "#8FDB62", networks: "#AD98FF", cnn: "#FF9A5A", validation: "#6FB0FF" };

// A handwritten 3 as the picture lesson's network gets it: a grid of squares, each lit as far as the pen covered it.
const PEN = ["............", "...oxxxxo...", "..oxxxxxxo..", "..xo...oxx..", ".......oxx..", "....xxxxo...", "....xxxxxo..", "........oxx.", ".........xx.", "..xx...oxx..", "..xxxxxxxo..", "...oxxxxo..."];
export const DIGIT = PEN.map((r) => [...r].map((c) => (c === "x" ? 1 : c === "o" ? 0.5 : 0)));
