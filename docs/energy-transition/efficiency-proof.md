# Why does an electric car use so much less energy? The proof

Written 2026-11-04, before any result below was computed. Requested by the owner: the story says an engine is
wasteful and does not show it.

The story's claim being tested (Part two): "Engines are wasteful. Most of the energy in a litre of petrol leaves as
heat. To move one km, the Honda Brio uses 2.4 megajoules of energy and the Wuling 0.5." The second half is the ICCT's;
nothing on the page shows the first half, and a Brio and a Wuling are not the same car.

## Data

All free and republishable. US government records are public domain.

| Id | What | Where | Used for |
|---|---|---|---|
| fe | Every model's official figures, 1984 to 2027, with lab and label values for petrol and electric cars | fueleconomy.gov `vehicles.csv.zip` (fetched 2026-11-04) | E-1, E-2, naming hybrids |
| tcl | EPA Test Car List, model years 2024, 2025, 2026: each test's weight, road-load coefficients and measured result | epa.gov `2x-testcar-*.xlsx` | E-3 to E-6 |
| tcl12 | The same list for model year 2012 | epa.gov `12tstcar.csv` | Checking the code against the published method |
| cycles | The EPA's second-by-second speed traces: UDDS (city), HWFET (highway), SC03 (hot, air conditioning on) | epa.gov `*col.txt` | E-3 to E-6 |
| esdm | ESDM's Handbook, Annex 3: conversion factors for coal, petrol, gas, electricity | saved copy | E-7 |
| pln | PLN Statistics: fuel burned and electricity made, by fuel | saved copy | E-7 |

Argonne's second-by-second dynamometer database would measure braking recovery directly, but its site refuses automated
clients and its older terms restrict publication without consent. It is not used.

## Method

**Same units.** Everything becomes kWh per 100 km, using the EPA's own 33.705 kWh per gallon for petrol, which is how an
MPGe figure is defined. The electric figure is measured at the wall socket, so charging losses are inside it.

**Twins (E-1).** A twin is a make and base model the EPA lists in one model year as both battery-electric and plain
petrol (not hybrid, not plug-in hybrid, not diesel), from model year 2012 on, in the latest year both exist. The match is
EPA's own `baseModel` field, exact. Added by hand because the EPA's names differ only by the electric suffix: Fiat 500 /
500e, Ford F150 / F-150 Lightning. The rule is deliberately hard on the electric car: within each twin, its **thirstiest**
electric version is set against its **thriftiest** petrol version. Figures are the label combined figures a buyer sees.

**Energy at the wheels (E-3, E-4).** The method of Thomas (Oak Ridge National Laboratory, SAE 2014-01-2562). From each
test's equivalent test weight M and target coefficients A, B, C, drag force is Fd = A + BV + CV². Over the test's speed
trace the force at the wheels is Fd + Ma. Positive tractive energy is the integral of that force over distance where it is
positive. Share reaching the wheels = tractive energy / energy put in. The FTP's weighted bags work out to one UDDS trace.

Before any result here is used, the code must reproduce Thomas's published values from the 2012 list: Nissan Leaf 94% city
and 74% highway, within 5 points. If it does not, the code is wrong and nothing below stands.

A share above what the motor can really deliver is expected in the city, because energy recovered in braking goes round
twice. The page must say so.

**Tests used.** Measured tests only: analytically derived results and police vehicles are out, as are cold-CO tests and E85
or E10 fuels. Plain petrol means Tier 2 certification petrol on a car the `fe` list does not call a hybrid or plug-in hybrid.
A test whose name cannot be matched to `fe` is left out of both the petrol and hybrid groups, and the count is reported.
A configuration is make, model, weight and A, B, C; several tests of one configuration count once, at their median.

**Electric units.** The list labels every electric result "MPG", but some makers report kWh per 100 miles and others MPGe.
Rule: above 60 is MPGe, otherwise kWh per 100 miles. Tested against `fe` for every electric model that can be matched by
name: at least 90% must agree within 5%, or the electric rows of E-3 to E-6 are not used.

## Checks and pass marks

| Check | Question | Pass |
|---|---|---|
| E-1 | Does the electric twin use far less energy? | Median petrol-to-electric ratio at least 3, and every twin at least 2 |
| E-2 | Is the hungriest electric car on sale still below the thriftiest plain petrol car? | In model year 2026, the highest-use electric car uses less per km than the lowest-use plain petrol car |
| E-3 | Does most of the energy in petrol fail to reach the wheels? | On both city and highway, at least 95% of plain petrol configurations deliver under half. Replication: city median within 14–25%, highway median within 22–35% (Oak Ridge's published ranges, widened for newer cars). A miss on replication is investigated before anything is written |
| E-4 | Does an electric car deliver most of what it takes from the wall? | City median at least 77% (the US government's "over 77%") and highway median at least 65% |
| E-5 | Does traffic hurt petrol and not electric? | At least 90% of plain petrol configurations use more per km in the city than on the highway; at least 80% of electric ones use less |
| E-6 | Does the gap survive heat with the air conditioning on? | On the SC03 test (35°C, 40% humidity, sun lamps, AC on), the median plain petrol car uses at least 2.5 times the median electric car per km, with both groups limited to the same weight band, and at least 10 electric configurations |
| E-7 | Traced back to the fuel burned in Indonesia, does the electric car still use less? | Fuel burned per 100 km on an all-coal grid at least 10% below the petrol car's own fuel, for (a) the ICCT's Brio and Wuling, and (b) a same-size electric car, meaning the Brio's energy divided by the E-1 median ratio. Reported for today's grid as well |

E-7 uses PLN's coal burned per kWh, ESDM's average coal factor, ESDM's factor for petrol, and ESDM's electricity
factor, so fuel and petrol are on one basis. Losses in the wires are the 8.3% ESDM states. It counts fuel burned in the
car or plant only: not mining, drilling, refining or shipping. Clean power counts as no fuel burned.

## What each result would mean

- E-1 or E-2 fail: the story's "far less energy" is too strong and is rewritten.
- E-3 fails: "most of the energy leaves as heat" comes off the page.
- E-7(b) fail: the story cannot say coal power beats petrol on energy for a same-size car. It must say the gap comes from
  what isn't coal, and from small cars, and the all-coal row in Part two must be read with that in mind. This is the check
  most likely to change the story, and it is published either way.

A failed check is published as failed, on the page and in the article.

## Limits, known now

US market, US test fuel, US speed traces. Almost none of these cars is sold in Indonesia, though some are (Hyundai Kona,
Ioniq 5, BMW models). The UDDS averages about 31 km/h, faster than a Jakarta jam, so the city result probably understates
the stop-and-go effect, but no Indonesian lab data exists to check that. The twin rule compares names, not identical
bodies: an Equinox EV and a petrol Equinox are different platforms. Electric twins carry a heavy battery, which counts
against them.

## Amendments, 2026-11-04, before any check result was seen

The run stopped at the two gates, so no check from E-1 to E-7 had been computed when these were written.

**A1. The Leaf gate named the wrong record.** The plan said the code must reproduce Thomas's 94% and 74% "from the 2012
list". Reading the paper properly: those two values use Argonne's own measured energy, paired with the EPA's coefficients,
not the EPA list's result. On the EPA list the same car gives 97% and 82%, because the list's figures for that car are
lower than Argonne's. What the code can be held to is the part that is its own work, the energy at the wheels. New gate:
(a) the 2012 Leaf's wheel energy on the city test within 2% of the paper's 5,762 kJ over the 11.99 km test; (b) on the 2012
and 2013 lists, the median plain petrol share within Thomas's published ranges for model year 2013, 15.4–20.4% city and
23.8–30.8% highway.

**A2. Electric results come from the EPA's lab figures, not the test list's result column.** The unit gate failed: 307 of
365 within 5%, against the 90% required. The list's electric results are not only in two units. For GM's cars they sit about
1.43 times the lab figure, which is one over the 0.7 the EPA uses to adjust labels, and other makers differ in other ways. As
the plan says, those rows are not used. Instead, an electric car's energy is the `UCity` and `UHighway` figures in `fe`, which
the EPA publishes unadjusted for every model in MPGe, and the test list supplies only its weight and A, B, C. Where several
`fe` versions fit one test name their lab figures must agree within 10%, or the test is left out.

**A3. Wider name matching for petrol.** Exact names lost 35% of city tests and nearly every Mercedes, Nissan, Mazda,
Genesis and Infiniti. A test now also matches on make, model family and engine size. If `fe` shows both a plain and a hybrid
version at that engine size, the test is left out as ambiguous. Words in the test's own name (hybrid, HEV, MHEV, PHEV) settle
it first. Leftovers are counted and reported. Rivian lists its displacement as 99.999, so that value also counts as electric.

**A4. The heat test (E-6).** Many electric SC03 rows have no result. They, too, can only be read where the same car's city
row agrees with the EPA's lab figure within 5%, which shows that maker reports the lab value. If fewer than 10 configurations
qualify, E-6 is recorded as not testable on these records: not passed, not failed.

## After the results, 2026-11-04

Results as first run: E-1, E-2, E-3, E-4, E-7a passed; E-5 failed (electric 79.9% against a mark of 80%); E-6 not testable (one
electric configuration); E-7b failed (1.3% above the Brio). An independent audit of the story against the saved sources then
found the following. None changed an outcome.

- **Losses in the wires.** The plan's 8.3% is ESDM's figure for its 2025 review. Table 6.4.8 gives 8.58% for 2024, the year of
  every other input here. Corrected: E-7b moved from 1.3% to 1.6% above the Brio.
- **The coal table.** The story called the coal figure PLN's own plants only. A note on PLN's Table 24 says it covers PLN's,
  leased, IPP and project plants, while the kWh are PLN's own. Stated on the page, with a reading on the Java rows alone (31.6%).
- **ESDM's own figure.** Table 6.4.8 also gives PLN's plants an average thermal efficiency of 23.93% in 2024, method unstated,
  below the 28.2% (coal) and 33.0% (gas and oil) used here. Reported as the other end of the range. Neither end is a check.
- **The basis of the size-of-a-Brio car.** The plan's "the Brio's energy" doesn't say on whose factor. The code uses the EPA's
  8.90 kWh a litre, the basis of the ratio. Now stated on the page, with the fuel count on ESDM's factors for both cars.

Readings added after the results, each labelled as such and deciding nothing: typical versions against typical versions (ratio
3.98); the Java and thermal-efficiency ends; ESDM's emission caps for coal plants; close names the rule leaves out (BMW i4 and
4 Series, 2.83 times); making the car scaled with its energy.
