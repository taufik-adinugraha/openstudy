// "What the jams take from a year": the delay of an average commuter who rides or drives to another city or regency,
// in hours, then valued. The reader picks motorbike or car and what an hour is worth (a city's minimum wage, or a
// monthly wage typed in), and sees the hours, the time's value, the fuel and the total, with the arithmetic. The hours
// are the record's regional averages; no reader's own trip is computed.
import { data, h, s, f, int, r1, rp, rpM, chips, frame, svg, table, legend } from "./explore-dom.js";

export function initJam(root) {
  const D = data().jam;
  if (!D || !root) return;
  const stats = root.querySelector("[data-stats]"), plot = root.querySelector("[data-plot]"), leg = root.querySelector("[data-legend]"), sums = root.querySelector("[data-sums]"), tab = root.querySelector('[data-table="jam"]');
  const home = root.querySelector("[data-home]"), wage = root.querySelector("[data-wage]");
  const st = { mode: "motorbike" };
  const IN = D.inputs, SAY = { motorbike: "motorbike", car: "car" };

  const calc = () => {
    const hours = D.hours[st.mode], city = D.wage.find((w) => w[0] === home.value) ?? D.wage[0];
    const typed = wage && IN?.hours_per_month ? Number(wage.value) : NaN, own = isFinite(typed) && typed > 0;
    const rate = own ? Math.min(typed, 1e9) / IN.hours_per_month : city[2];
    const lph = IN?.queue_l_per_h?.[st.mode] ?? null, price = IN?.fuel_rp_per_l ?? null;
    const time = hours * rate, fuel = lph != null && price != null ? hours * lph * price : D.mean.fuel;
    return { hours, city, own, typed, rate, lph, price, time, fuel, total: time + fuel, exact: lph != null && price != null };
  };
  let R = calc();
  const paint = frame(plot, (W) => {
    const H = 46, wT = (W * R.time) / R.total, cls = st.mode === "car" ? "k-3" : "k-2";
    const el = svg(W, H, "xd-jam", `Of ${rpM(R.total)} a year, ${rpM(R.time)} is time and ${rpM(R.fuel)} is fuel.`);
    el.append(s("rect", { class: "bar k-n", x: 0, y: 4, width: r1(Math.max(0, wT - 1)), height: 18, rx: 3, "data-tip": `Time, valued\n${rp(R.time)} a year\n${f((100 * R.time) / R.total, 0)}% of the total` }));
    el.append(s("rect", { class: `bar ${cls}`, x: r1(wT + 1), y: 4, width: r1(Math.max(2, W - wT - 1)), height: 18, rx: 3, "data-tip": `Fuel burned in queues\n${rp(R.fuel)} a year\n${f((100 * R.fuel) / R.total, 0)}% of the total` }));
    el.append(s("text", { class: "tick", x: 0, y: 40 }, `time ${f((100 * R.time) / R.total, 0)}%`));
    el.append(s("text", { class: "tick", x: W, y: 40, "text-anchor": "end" }, `fuel ${f((100 * R.fuel) / R.total, 0)}%`));
    return el;
  });
  const stat = (k, big, small, cls = "") => h("div", { class: `xd-stat ${cls}` }, [h("span", { text: k }), h("b", { text: big }), h("small", { text: small })]);
  const draw = () => {
    R = calc();
    const month = Math.round(R.total / 12 / 10000) * 10000, valued = R.own ? `a monthly wage of ${rp(R.typed)}` : `${R.city[1]}'s minimum wage`;
    stats.replaceChildren(
      stat("Hours a year", `${f(R.hours, 0)} hours`, D.days ? `about ${f((R.hours * 60) / D.days, 0)} minutes every working day, by ${SAY[st.mode]}` : `by ${SAY[st.mode]}`),
      stat("The time, valued", rpM(R.time), `at ${rp(R.rate)} an hour: ${valued}`),
      stat("Fuel burned in queues", rpM(R.fuel), R.exact ? `${f(R.lph, 2)} litres an hour at ${rp(R.price)} a litre` : "the average over motorbike and car commuters"),
      stat("Together", `${rpM(R.total)} a year`, `about ${rp(month)} a month`, "total"));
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
  table(b, "What an hour is valued at: each city's 2026 minimum wage, an hour (Rp)", ["Home city or regency", "Rp an hour"], D.wage.map(([, sayIt, v]) => [sayIt, int(v)]));
  chips(root.querySelector("[data-mode]"), (v) => { st.mode = v; draw(); });
  home.addEventListener("change", draw);
  if (wage) wage.addEventListener("input", draw);
  draw();
}
