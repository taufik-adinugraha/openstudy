# Will electric cars clean the air on your street? The results

Computed 2026-11-06 on the laptop by `cases/energy-transition/pipeline/ev_air.py`, after the plan (Draft 1 with Amendment 1)
was frozen in commit 0cbef0b5. Inputs: `cases/energy-transition/pipeline/ev_air_inputs.json` (each figure quoted in
`research/ev-air-sources.md`) and the transport case's daily NO2 and weather. Full output: `ev-air-results.json`, beside this note.

**The answer, in plain words.** Not yet, and not from cars alone. Counted generously, electric cars are at most about 16
percent of the cars registered in Jakarta in 2026. In Jakarta's own emission inventory (2018), cars make about 6 percent of
road traffic's NOx (our subtraction; trucks make 67 percent). So even if every car in Jakarta were electric, the gas over the
city would fall by about 4 percent, or 17 percent on the most generous reading: less than Jakarta's NO2 moves from one year
to the next anyway. The satellite could not tell. The Sunday result (T-11) still shows that fewer exhausts mean less of the gas.

## Part A: electric vehicles on the road

- A-1, battery-electric cars sold to date (wholesales, none assumed scrapped): 0 (2019), 125, 812, 11,139, 28,190, 71,378,
  175,309 (2025), 292,527 (to September 2026).
- A-2, national share of registered cars: 0.36 percent (2024), 0.86 percent (2025), 1.43 percent (2026, against 2024's cars).
- A-2, Jakarta 2026, upper bound: 7.9 percent (63 percent of the national stock, against DKI's 2,336,960 cars; larger than
  Bapenda's 109,172 as cars, 4.7 percent), doubled: **15.8 percent**.
- A-3, electric motorbikes (type registrations from 2021): 241,190 to August 2026, 0.17 percent of the nation's motorbikes.
  Jakarta upper bound: Korlantas's 327,439 against DKI's 9,376,276 motorbikes, 3.5 percent, doubled: 7.0 percent.

## Part B: the most they could be removing (2026)

- B-1: road traffic makes 64.8 percent of Jakarta's NOx (68,694 of 106,068 tonnes, 2018). Of road NOx: cars 6.43 percent by
  subtraction (25.65 percent on the most generous reading), motorbikes 14.11 percent.
- B-2: **1.3 percent** of Jakarta's NOx on the inventory's shares; **3.3 percent** on the most generous reading.

## Part C: could the satellite see it?

- C-1, Jakarta's weather-adjusted NO2 as a percentage of 2019: 2020 70, 2021 84, 2022 76, 2023 86, 2024 81, 2025 79,
  2026 97. 2022 (97 valid days) and 2025 (71) have fewer than 100 valid days and are left out of C-2 and EA-2.
- C-2, the smallest change that would stand out (twice the spread of the year-to-year changes 2019–20, 2020–21, 2023–24):
  **72 percent**. Not the plan's figure, shown as a check on it: 56 percent across the left-out years, 27 percent without the
  2020 lockdown year.
- Every car in Jakarta electric: 4.2 percent of NOx (inventory), 16.6 percent (most generous). Below C-2 on every reading.
- C-3: electric cars alone could not reach C-2: it would take 435 percent of the cars on the most generous reading (1,734
  percent on the inventory's). Cars and motorbikes together: 280 percent.

## Checks

| Id | Claim | Result | Verdict |
|---|---|---|---|
| EA-1 | Electric vehicles are now enough to show in Jakarta's air | B-2 at most 3.3 percent, against C-2's 72 | **Failed** (as expected in the plan) |
| EA-2 | Jakarta's NO2 has fallen in step with electric vehicles | Slope −0.040 per point of electric share, 95% interval −0.32 to +0.24, six years | **Failed: can't tell** (as expected) |

Neither result means electric cars don't help: the Sunday check (T-11, passed) shows that fewer exhausts mean less NO2.

## Limits (to say wherever this is used)

- Jakarta's electric shares are upper bounds built from spoken figures (Bapenda DKI, Korlantas); no official count exists.
- Sales are wholesales, none assumed scrapped; registrations include cars no longer driven.
- The inventory is for 2018, from fuel sold in DKI; cars' share of road NOx is our subtraction, not printed.
- NO2 over Jakarta also comes from outside it; the satellite processor changed after July 2022; few clear days in 2022 and 2025.
- The year-to-year spread rests on three changes, one of them the 2020 lockdown.
- What electric cars still give off: OECD (2020), p. 9: an estimated 5 to 19 percent less PM10 from brakes, tyres and road
  dust than petrol and diesel cars; lighter ones 11 to 13 percent less PM2.5, heavier ones 3 to 8 percent more.
