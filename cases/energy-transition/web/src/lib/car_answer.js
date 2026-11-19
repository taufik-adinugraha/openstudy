// The short answer on an electric car's climate gas, built once for the two technical pages that give it (the car study's
// article and the power-plant paper), so they cannot drift apart. The ICCT's range holds only for the two grids its scenarios
// assume will get cleaner; on the grid held as it was, our sums run from the car the Brio's size, with making the car and
// battery scaled up with its energy, to the small Wuling; and the share of cars with no nickel is a floor, since the other
// models were not checked. Every figure is read from the records.
import { pc } from "./fmt.js";

export function carClimateAnswer(CX, CR, EF) {
  const IC = CX.icct, EV = CX.ev;
  const a = Math.round(EF.chain.scaled_making.frozen), b = Math.round(CR.stress.frozen.pct_less);
  return `Cleaner than petrol for the climate, on the ICCT's factors: ${IC.lo_pct}–${IC.hi_pct}% less climate-warming gas over its life if the grid improves as its two scenarios assume, and ${Math.min(a, b)}–${Math.max(a, b)}% less by our sums if it stays as it was in ${CR.grid.year}. At least ${pc(EV.lfp_known.share)} of those sold in ${EV.year} have no nickel in their batteries.`;
}
