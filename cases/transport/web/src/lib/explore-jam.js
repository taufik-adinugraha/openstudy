// "What the jams take from a year": the delay of an average commuter who rides or drives to another city or regency,
// in hours, then valued. The reader picks motorbike or car and what an hour is worth (a city's minimum wage, or a
// monthly wage typed in), and sees the hours, the time's value, the fuel and the total, with the arithmetic. The hours
// are the record's regional averages; no reader's own trip is computed. The cards say "about" and round to a tenth of
// a million, as the story does: these are a model's estimates. The arithmetic and the table keep every digit.
import { data, h, s, f, int, r1, rp, rpM, chips, frame, svg, table, legend, say } from "./explore-dom.js";

// the largest monthly wage the box reads: a guard on the box, not a figure of the study
const WAGE_MAX = 1e9;
// A wage as people type it: "6000000", "6.000.000" (the Indonesian way), "6,000,000", "Rp 6 000 000", "6000000,50".
// Returns {empty}, {v} or {bad: "unreadable" | "large"}.
export const readWage = (raw) => {
  const t = String(raw ?? "").trim();
  if (!t) return { empty: true };
  const digits = t.replace(/^rp\.?\s*/i, "").replace(/[.,]\d{1,2}$/, "").replace(/[.,\s]/g, "");
  if (!/^\d+$/.test(digits) || Number(digits) <= 0) return { bad: "unreadable" };
  if (Number(digits) > WAGE_MAX) return { bad: "large" };
  return { v: Number(digits) };
};

export function initJam(root) {
  const D = data().jam;
  if (!D || !root) return;
  const stats = root.querySelector("[data-stats]"), plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), sums = root.querySelector("[data-sums]"), tab = root.querySelector('[data-table="jam"]');
  const home = root.querySelector("[data-home]"), wage = root.querySelector("[data-wage]"), read = root.querySelector("[data-read]"), msg = root.querySelector("[data-wage-msg]"), homeNote = root.querySelector("[data-home-note]");
  const st = { mode: "motorbike" };
  const IN = D.inputs, SAY = { motorbike: "motorbike", car: "car" }, WHO = { motorbike: "rides a motorbike", car: "drives a car" };

  const calc = () => {
    const hours = D.hours[st.mode], city = D.wage.find((w) => w[0] === home.value) ?? D.wage[0];
    const w = wage && IN?.hours_per_month ? readWage(wage.value) : { empty: true }, own = w.v != null;
    // the hour's value is rounded to the rupiah first, so the line "hours × Rp an hour" gives the sum it prints
    const rate = own ? Math.round(w.v / IN.hours_per_month) : city[2];
    const lph = IN?.queue_l_per_h?.[st.mode] ?? null, price = IN?.fuel_rp_per_l ?? null, exact = lph != null && price != null;
    const time = Math.round(hours * rate), fuel = Math.round(exact ? hours * lph * price : D.mean.fuel);
    return { hours, city, own, typed: w.v ?? null, bad: w.bad ?? null, rate, lph, price, time, fuel, total: time + fuel, exact };
  };
  let R = calc();
  const share = (v) => f((100 * v) / R.total, 0);
  const paint = frame(plot, (W) => {
    const H = 46, wT = (W * R.time) / R.total, cls = st.mode === "car" ? "k-3" : "k-2";
    const el = svg(W, H, "xd-jam", `Of about ${rpM(R.total)} a year, about ${rpM(R.time)} is time and about ${rpM(R.fuel)} is fuel.`);
    el.append(s("rect", { class: "bar k-n", x: 0, y: 4, width: r1(Math.max(0, wT - 1)), height: 18, rx: 3, "data-tip": `Time, valued\nabout ${rpM(R.time)} a year\n${share(R.time)}% of the total` }));
    el.append(s("rect", { class: `bar ${cls}`, x: r1(wT + 1), y: 4, width: r1(Math.max(2, W - wT - 1)), height: 18, rx: 3, "data-tip": `Fuel burned in queues\nabout ${rpM(R.fuel)} a year\n${share(R.fuel)}% of the total` }));
    el.append(s("text", { class: "tick", x: 0, y: 40 }, `time ${share(R.time)}%`));
    el.append(s("text", { class: "tick", x: W, y: 40, "text-anchor": "end" }, `fuel ${share(R.fuel)}%`));
    return el;
  });
  const stat = (k, big, small, cls = "") => h("div", { class: `xd-stat ${cls}` }, [h("span", { text: k }), h("b", { text: big }), h("small", { text: small })]);
  const draw = () => {
    R = calc();
    const month = Math.round(R.total / 12 / 10000) * 10000, valued = R.own ? `a monthly wage of ${rp(R.typed)}` : `${R.city[1]}'s minimum wage`;
    // a typed wage sets the hour's value, so the city menu is switched off while one stands, and says why
    home.disabled = R.own;
    if (homeNote) homeNote.hidden = !R.own;
    if (msg) {
      msg.hidden = !R.bad;
      msg.textContent = R.bad === "large" ? `This box reads a monthly wage up to ${rp(WAGE_MAX)}. ${R.city[1]}'s minimum wage is used until then.`
        : R.bad ? `That is not an amount this box can read. Type the rupiah in digits, for example 6000000 or 6.000.000. ${R.city[1]}'s minimum wage is used until then.` : "";
    }
    stats.replaceChildren(
      stat("Hours a year", `${f(R.hours, 0)} hours`, D.days ? `about ${f((R.hours * 60) / D.days, 0)} minutes every working day, by ${SAY[st.mode]}` : `by ${SAY[st.mode]}`),
      stat("The time, valued", `about ${rpM(R.time)}`, `at ${rp(R.rate)} an hour: ${valued}`),
      stat("Fuel burned in queues", `about ${rpM(R.fuel)}`, R.exact ? `${f(R.lph, 2)} litres an hour at ${rp(R.price)} a litre` : "the average over motorbike and car commuters"),
      stat("Together", `about ${rpM(R.total)} a year`, `about ${rp(month)} a month`, "total"));
    // the one sentence a screen reader hears when a control changes; the cards and the sums stay silent
    say(read, [`The average commuter who ${WHO[st.mode]} to another city or regency loses about `, [`${f(R.hours, 0)} hours`], ` a year to jams. Valued at ${valued}, that time comes to about ${rpM(R.time)} a year, and the fuel burned in queues to about ${rpM(R.fuel)}: `,
      [`about ${rpM(R.total)}`], ` together, about ${rp(month)} a month. An estimate from our time model.`]);
    legend(leg, [["k-n", "Time, valued"], [st.mode === "car" ? "k-3" : "k-2", "Fuel burned in queues"]]);
    paint();
    sums.replaceChildren(...[
      `Time: ${f(R.hours, 1)} hours × ${rp(R.rate)} an hour = ${rp(R.time)}`,
      R.own ? `An hour: ${rp(R.typed)} a month ÷ ${IN.hours_per_month} working hours = ${rp(R.rate)}` : null,
      R.exact ? `Fuel: ${f(R.hours, 1)} hours × ${f(R.lph, 2)} litres an hour × ${rp(R.price)} a litre = ${rp(R.fuel)}` : `Fuel: ${rp(R.fuel)}, the study's average over motorbike and car commuters`,
      `Together: ${rp(R.time)} + ${rp(R.fuel)} = ${rp(R.total)} a year; ÷ 12 = ${rp(R.total / 12)} a month`,
      D.byMode?.[st.mode] != null ? `The study's own average for a commuter by ${SAY[st.mode]}, over every home city: ${rp(D.byMode[st.mode])} a year` : null,
    ].filter(Boolean).map((t) => h("li", { text: t })));
  };
  const a = h("div"), b = h("div");
  tab.replaceChildren(a, b);
  table(a, "The delay of an average commuter who rides or drives to another city or regency, a year", ["By", "Hours a year", "Time and fuel, the study's average (Rp)"], Object.keys(D.hours).map((k) => [k, f(D.hours[k], 1), int(D.byMode?.[k])]));
  table(b, `What an hour is valued at: each city's${D.wageYear != null ? ` ${D.wageYear}` : ""} minimum wage, an hour (Rp)`, ["Home city or regency", "Rp an hour"], D.wage.map(([, sayIt, v]) => [sayIt, int(v)]));
  chips(root.querySelector("[data-mode]"), (v) => { st.mode = v; draw(); });
  home.addEventListener("change", draw);
  if (wage) wage.addEventListener("input", draw);
  draw();
}
