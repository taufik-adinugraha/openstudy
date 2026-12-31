// The ways to contribute, by what a person already has and not by a job title. Read by the page (pages/contribute.astro) for its list, its
// sections and the doors in its picture (scripts/home/open-doors.js), in this order.
//   open    true: open now. false: real, but there is little time for it, so ask first
export const PATHS = [
  { anchor: "published", colour: "#22CDB3", open: true, short: "A published paper", have: "A published paper, and the data behind it", path: "An interactive study built on it" },
  { anchor: "interpret", colour: "#FFB31A", open: true, short: "A subject you know", have: "A subject you know, and no data or code", path: "What a result here means in your field" },
  { anchor: "new", colour: "#6FB0FF", open: true, short: "A question and data", have: "A question and a source of data, with no analysis yet", path: "A new study, its pass marks agreed first" },
  { anchor: "attack", colour: "#FF7F6B", open: true, short: "Skills and time", have: "Skills and time, and no particular subject", path: "Trying to break a study that is here" },
  { anchor: "bring", colour: "#D6E27A", open: false, short: "A study of your own", have: "A study that you built yourself", path: "Bringing it here, with someone to interpret it" },
  { anchor: "simulation", colour: "#AD98FF", open: false, short: "Simulation output", have: "Output of a simulation or model that others cannot open", path: "A version that opens in a browser" },
];
