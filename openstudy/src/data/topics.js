// The short label over each study's card, and the subject the wall of all studies sorts it under (pages/index.astro).
// A study that joins LISTED (cases.js) needs a line here: the wall's page does not build without one.
export const TOPIC = {
  nightlights: "Light at night",
  elnino: "Rice and El Niño",
  "electric-car": "Electric cars",
  fire: "Fire season",
  forest: "Forest loss",
  gdp: "Economic growth",
};
export const SUBJECT = {
  nightlights: "Economy",
  gdp: "Economy",
  elnino: "Food",
  "electric-car": "Energy and transport",
  fire: "Land and forest",
  forest: "Land and forest",
};
// The colour of a study's words on the dark: its topic and its short answer (the road's stops and the Questions page's plates).
export const COLOUR = { nightlights: "#EDB04F", elnino: "#D6E27A", "electric-car": "#B9A6FF", fire: "#FF9E70", forest: "#74DDAA", gdp: "#9CCBFF" };
// How many sentences of a study's answer are its short answer, where that is not one
export const LEAD = { "electric-car": 2 };
