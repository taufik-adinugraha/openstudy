# Indonesia's energy transition: a planned study

**Paused on 8 October 2026, after the first research step.** No plan is written yet, no data has been
pulled for analysis, and no pass marks are set.

The idea: compile the existing studies of Indonesia's energy transition, then find what satellite
data and other open data can add.

## What is here

- `research/existing-studies.md`: the indices and studies that already score Indonesia, CELIOS's
  above all, with the data each one uses (open, paid or proprietary) and the gaps each leaves.
- `research/satellite-data.md`: what can be measured from space, at what resolution, under what
  licence, how well it works in Indonesia, and a ranked shortlist.
- `research/open-data.md`: free statistics and trackers, by source, unit, licence and access, with
  a ranked list and the gaps.
- `research/sources/` (on this laptop only, not in git):
  - `dl/`: 108 pages and files the research downloaded. They include RUPTL 2025–2034, HEESI 2025,
    Statistik Ketenagalistrikan 2024, Statistik PLN 2024 (the 2025 copy is probably incomplete),
    ESDM's renewables performance report 2025 and GEM tracker extracts.
  - `webfetch/`: 18 PDFs cached while reading, listed in `webfetch/INDEX.md`. They include the WEF
    Energy Transition Index 2026, CREA's NOx hotspot method and the World Bank flaring tracker.

The three reports are the research agents' own words, saved unreviewed. Items marked unverified
were not confirmed. The search budget ran out near the end of each track.

## What the research found

1. **CELIOS's three indices rest on BPS Podes village records**, which BPS sells and which cannot be
   republished. The indices are ETRI 2024, Village ETRI 2026 and the Energy Vulnerability Index 2026.
   They measure readiness proxies, such as solar street lights and village programmes, rather than
   energy outcomes, and no data or code is released. CELIOS's input-output studies use free BPS tables.
2. **Every other index that scores Indonesia is national only.** These include WEF, BNEF
   Climatescope, World Bank RISE, Climate Action Tracker, CCPI and IESR. Several rely on licensed
   data or expert surveys.
3. **The gap: measured outcomes by province or regency, open and reproducible.** That means where
   clean power is built, how hard coal plants and captive coal at industrial parks run, who has
   electricity, and which regions depend on coal revenue. Official renewable shares also conflict
   by definition: 16.3% in electricity in 2025 (ESDM), 11.5% of on-grid generation in 2024 (IESR)
   and 18.1% of generation in 2024 (Ember).
4. **Satellite NO2 at large sources is already published** by CREA (August 2026), with 29 sources,
   six of them nickel hubs on captive coal. An addition has to go further: yearly trends per source,
   links to the captive-coal register, combination with other layers, and open code.
5. **Reusable in-house work:** the night-lights case (monthly Black Marble for 514 regencies, with a
   flare mask), the poverty-map case (features for all districts) and the GDP case (BPS tables,
   including electricity by province).

## Next, when resumed

1. Review the three reports, and confirm the unverified items the plan will rest on.
2. Write the plan, `docs/proposal-energy-transition.md`, in the format of the GDP and El Niño plans.
3. Decide with the user:
   - whether to work with CELIOS;
   - a composite index or a tracker of separate indicators;
   - province or regency as the unit;
   - the study's name.
