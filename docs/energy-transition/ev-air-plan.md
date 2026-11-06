# Will electric cars clean the air on your street? The plan

Draft 1, written 2026-11-06, before any number below was computed. The owner asked for it after reading the electric-car
video's air chapter ("in electric car video, about the air, logically electric car has no exhaust, can we do study when EV
not popular yet vs now, and do some interpolation with number of vehicles sold?").

**What the video says now** (chapter "The air on your street"): on Sundays, with fewer engines, the satellite sees about 26
percent less nitrogen dioxide over Jakarta (the transport study's check T-11, passed). Then: "What electric cars alone do,
we can't say yet."

**Why a plain before-and-after won't answer it.** Between 2019 and 2026, Jakarta's NO2 was moved by the 2020 lockdowns, by
more vehicles of every kind, by weather and by fuel-standard changes. Electric cars are still a small share of the cars on the
road, and cars share the road with motorbikes, buses and trucks. So the plan first works out how big the effect could be,
then asks whether the satellite record could see an effect that size, and only then looks for it.

**The answer this can give, in plain words** (the numbers come from the results): either "yes, it already shows", or "too
few yet to see: electric cars are about X percent of the cars on Jakarta's roads; even if each one removed its whole
exhaust, the air would change by about Y percent, less than it changes anyway from year to year. It would take about W
percent of cars being electric before the satellite could tell."

## Data

All free. Each source is confirmed, and a copy saved, before the plan is frozen; a source that can't be found is replaced by
amendment, or the part that needs it is dropped.

| Id | What | Where (to confirm) | Used for |
|---|---|---|---|
| sales | Battery-electric car sales in Indonesia by year (and month where published), 2019–2026; plug-in and ordinary hybrids apart | Gaikindo's published wholesale and retail data; the press reports already used in the electric-car study (Jawa Pos, from Gaikindo) | A-1 |
| moto | Electric motorbike sales or registrations by year, 2020–2026 | AISI; the Ministry of Industry's subsidy counts | A-3 |
| fleet | Registered vehicles by type (cars, motorbikes, buses, trucks), Indonesia and DKI Jakarta, 2019–2025 | BPS (Korlantas figures), Statistik Transportasi | A-2 |
| evreg | Electric vehicles registered by province, if Korlantas publishes them | Korlantas press figures | A-2, as a check on A-1 |
| inv | Jakarta's emission inventory: NOx by source and by vehicle type | DKI Jakarta's environment agency with Vital Strategies and ITB (the 2020 inventory) | B-1 |
| no2 | Daily TROPOMI NO2 over Jakarta and the control box, Dec 2018–Oct 2026, with ERA5 weather | Already in the transport case (`cases/transport/data/work/air/`), from its frozen method D-T11 | C-1, EA-2 |
| nonex | What electric cars still put into the air: brake, tyre and road dust | A published review (for example the OECD's 2020 report on non-exhaust particles) | A sourced sentence only |

## Method

**Part A. How many electric vehicles are on the road** (the "interpolation" from sales).
- **A-1.** Electric cars on the road at each year's end = all electric cars sold up to then. The oldest were sold around
  2020, so none is assumed scrapped. Monthly sales give a monthly line where they exist.
- **A-2.** Their share of the cars on the road = A-1 against registered cars, for Indonesia and, if the registrations
  allow, for Jakarta. Registered counts include cars no longer driven, so this share is a floor; the sum also gives it doubled.
- **A-3.** The same for electric motorbikes, against registered motorbikes.

**Part B. How much NO2 they could be removing** (a sum, not a test).
- **B-1.** From the inventory: the share of Jakarta's NOx that comes from cars, and from motorbikes.
- **B-2.** The largest plausible effect in 2026 = the electric share of cars (A-2, doubled) × cars' share of NOx, plus the same
  for motorbikes. This assumes all of Jakarta's NO2 is its own, which overstates the effect, and that an electric car is
  driven as much as any other; both make it an upper bound.

**Part C. Could the satellite see an effect that size?**
- **C-1.** Jakarta's NO2 for each year, adjusted for weather with the transport study's model (D-T11: wind speed and
  sector, boundary-layer height, sunlight, rain, day of the week), 2019–2026.
- **C-2.** The smallest change that would stand out: twice the spread (standard deviation) of the year-to-year changes in C-1.
  It includes everything else that moves the air, which is the point: an effect smaller than that can't be told apart.
- **C-3.** The share of cars that would need to be electric for B-2's effect to reach C-2.

## Checks (pass marks fixed here, before any result)

| Id | Claim | Passes if |
|---|---|---|
| EA-1 | Electric vehicles are now enough to show in Jakarta's air | B-2's upper bound for 2026 is at least C-2 |
| EA-2 | Jakarta's NO2 has fallen in step with electric vehicles | Across 2019–2026, the yearly weather-adjusted NO2 (C-1), as a ratio to the control box, falls as the electric share (A-2) rises: slope below zero with its 95% interval below zero. Not run if fewer than 6 years have 100 valid days |

Expected, written down now: EA-1 fails (too few yet), and EA-2 fails or can't tell. Neither result would mean electric cars
don't help: the Sunday check (T-11) already shows that fewer exhausts mean less NO2.

**Wording rules.**
- "Electric cars are already making Jakarta's air cleaner, as seen from space": only if EA-1 and EA-2 both pass.
- If EA-1 fails: "too few yet to see", with X, Y and W from A-2, B-2 and C-3, and the Sunday result as the evidence that
  fewer exhausts mean less NO2.
- Charging moves some emissions to power stations; the video's power-station chapter already covers that, and this plan
  doesn't add to it.
- Fine dust: no new test. One sourced sentence on what electric cars still give off (brakes, tyres, road dust).

## Limits, said on the page

- The sales sum assumes no electric car has been scrapped, and registrations include cars off the road.
- The inventory is for one year and may not match 2026's traffic.
- Satellite processor versions changed after July 2022. Any shift they cause is part of the year-to-year spread in C-2.
- NO2 over Jakarta also comes from outside it (power stations, industry, ships), so B-2 is an upper bound.

## What changes if it runs

- The air chapter's last two lines (re-recorded, after the owner approves the wording) and a picture: the fleet filling up
  year by year from sales, against the line where the satellite could start to tell.
- The electric-car page's air section, with the same numbers and limits.

## Steps

1. The owner approves this approach.
2. Research confirms and saves the sources in the table; any change is written in as an amendment.
3. This plan is committed (frozen) before any of A, B or C is computed.
4. Compute on the laptop: no research VM is needed, since the NO2 record is already extracted.
5. Report the results; the owner approves the new lines; re-record, rebuild, check and re-render.

## Amendment 1 (2026-11-06, after the source search, before any number of A, B or C was computed)

The search is written up in `research/ev-air-sources.md`. Three inputs are not what the table above expected; this fixes how
each is used. The pass marks of EA-1 and EA-2 do not change.

1. **`sales`.** Gaikindo publishes wholesales (factory to dealer) only; there is no retail figure for electric cars. A-1 uses
   the yearly battery-electric wholesales for 2019 to 2025 and January to September 2026 (sum to date as 2026's level). It
   stays yearly. Plug-in and ordinary hybrids are left out: they have exhausts.
2. **`fleet`.** The NO2 area is DKI Jakarta's own boundary (geoBoundaries ID-JK, as in the transport study), so Jakarta's
   share uses DKI's own registered cars and motorbikes: Korlantas figures in BPS DKI's table 786 and Statistik Transportasi
   DKI 2025, for 2022 to 2025 (2025 provisional). DKI's figures for 2019 to 2021 cover the whole Polda Metro Jaya area and are
   not used. The national share uses BPS table 57, 2019 to 2024; 2025 by type is not published, so 2025 and 2026 use 2024's
   cars (this overstates those two shares a little, the safe side for an upper bound).
3. **`evreg`.** No official count of electric cars in Jakarta exists. Jakarta's share in A-2 is therefore built as an upper
   bound from two spoken figures, the larger taken: (a) Bapenda DKI's 109,172 tax-exempt vehicles to June 2026, all counted as
   cars; (b) 63 percent (Bapenda's share of Indonesia's electric cars that are in Jakarta) of A-1's national stock. Each is
   set against DKI's 2025 registered cars, then doubled as the plan already says.
4. **`moto`.** AISI has no electric split. A-3 uses the Transport Ministry's type-registration (SRUT) counts quoted by
   AISMOLI for 2021 to 2025 and to August 2026; nothing exists for 2020, so A-3 starts in 2021. Nationally they are set
   against BPS's registered motorbikes. For Jakarta, the upper bound is Korlantas's 327,439 electric vehicles "in Jakarta"
   (all types, area undefined), all counted as motorbikes and set against DKI's 2025 motorbikes, then doubled.
5. **`inv`.** The inventory is DKI's environment agency with Vital Strategies (no ITB partner), base year 2018. B-1 takes road
   transport's share of all NOx (68,694 of 106,068 tonnes), motorbikes' 14.11 percent of road NOx, and passenger cars by
   subtraction: 100 − 66.7 (trucks) − 14.11 − 12.76 (buses) = 6.43 percent of road NOx. That last figure is not printed; it is
   shown as our subtraction. The inventory's trucks (66.7 percent) are far above ITB's 47.48 percent for heavy diesel
   vehicles, which the report itself cites, so B-2 is also worked out with that whole gap (19.22 points) given to cars: 25.65
   percent of road NOx, the most generous reading. **EA-1 is judged on the most generous reading**, so a fail holds even then;
   the inventory's own reading is reported beside it.
6. **C-1, made exact.** The transport study's daily model for log NO2 (its weather terms, wind sector and day of the week, the
   same valid days), with one term for each year and one for each calendar month (so 2026's missing November and December do
   not tilt it), fitted on 1 January 2019 to 12 October 2026, separately for DKI and for the control box. C-1 is each year's
   term, as a percentage of 2019. Years with fewer than 100 valid days are left out of C-2 and EA-2. C-2 is in percent of the
   level.
7. **EA-2's x.** Jakarta has no year-by-year electric share, so EA-2 uses the national share (A-2) for each year. Its y is
   DKI's C-1 minus the control box's, in logs.
8. **C-3, when it can't be reached.** W = C-2 ÷ (cars' share of road NOx × road's share of all NOx), on the most generous
   reading. If W is above 100 percent, the result says that electric cars alone could not make a change the satellite could
   see, and gives W for cars and motorbikes together.
9. **What electric cars still give off** (the `nonex` sentence): OECD (2020), p. 9: electric vehicles emit an estimated 5 to 19
   percent less PM10 from brakes, tyres and road dust than petrol and diesel ones; lighter ones 11 to 13 percent less PM2.5,
   heavier ones 3 to 8 percent more.
10. **Wording, added.** Say the inventory's year (2018), that cars' share of road NOx is our subtraction, and that every
    electric share for Jakarta is an upper bound built from spoken figures.
