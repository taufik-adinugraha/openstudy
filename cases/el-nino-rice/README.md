# Case K — El Niño and Indonesia's rice

**Question:** El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?

Proposal: [`docs/proposal-el-nino-rice.md`](../../docs/proposal-el-nino-rice.md). Analysis:
Taufik Adi Nugraha (openstudy.id).

## The idea in one paragraph

El Niño hurts Indonesian rice mainly by making the rains arrive late: planting waits, so the
January–April harvest comes later and partly smaller. The case measures that chain regency by
regency (ocean → onset → harvest timing and amount → price → farmers), separates it from
fertilizer rules, targeted programmes, cash transfers, aid and India's 2023 export ban, issues a
scored forecast of the January–April 2027 harvest on fixed dates, and in 2027–28 tests whether
pumps and reserves cushioned the 2026–27 event.

## Pre-registered checks

Committed in `pipeline/config.py` (`GATES`) before any was evaluated. `freeze.py` fingerprints
the checks, the code and the inputs; every published verdict carries that fingerprint.
Tests are one-sided at α = 0.05 where a direction is stated, with a Holm adjustment across
sub-clauses. BMKG's onset rule is primary. A failed check is published as failed.

| Check | Kind | Passes if |
|---|---|---|
| G-K0 Onset measure | replication | CHIRPS onset within one dasarian of BMKG's published onset in ≥ 60% of zone-seasons |
| G-K1 Mechanism | replication | Java onset anomaly 1981–2025 vs Jul–Sep Niño 3.4: ρ ≥ 0.5; leave-one-year-out beats climatology by ≥ 20% (MAE); regency ρ ≥ 0.3 in ≥ 60% of regencies |
| G-K2 Calendar | replication | 2023/24 harvest centre ≥ 2 weeks later than normal in ≥ 60% of regencies; shift vs onset anomaly ρ ≥ 0.3 (spatial permutation p < 0.05) |
| G-K3a Harvest amount | replication | panel effect of onset delay on crop-year output ≥ 0.5% per 10 days, one-sided p < 0.05, spatially robust; placebo < half the main effect |
| G-K3b Rain-fed vs irrigated | replication | steeper where rain-fed; minimum detectable effect published; "inconclusive" allowed |
| G-K4 Outlook | replication (+ 2027 preregistration) | backtest skill ≥ 0.2 vs climatology and no worse than an El Niño rule; else scenarios only. 2027: outcome inside the 80% range |
| G-K5 Prices | replication | border-price model fitted to ≤ 2022 tracks 2023–24 retail within ±10%; else "not identified" |
| G-K6 Farmers | replication | revenue measure rises in irrigated-dominant, falls in rain-fed-dominant provinces in 2023/24; either direction published |
| G-K7 Other forces | replication | with pre-determined controls, the G-K3a effect keeps its sign and ≥ half its size |
| G-K8 Pumps | preregistration | 2026 vs 2023 dry-season response ≥ 30% flatter where pumps were denser: helped / no meaningful effect / inconclusive |
| G-K9 Reserves and market operations | preregistration | price rise per 1% shortfall lower in 2026–27 than 2023–24: helped / no meaningful effect / inconclusive |

Reporting rule R-K1: world-price and domestic parts of a price change are always shown side by side.

**Already seen when the checks were written** (`config.DISCLOSED`): BPS's national 2023–24
figures; BPS national monthly production 2018–2026 (including the January–April falls of 2020
and 2024); the rice case's regency-month harvest panel; its six-regency onset table; NOAA's ONI
and weekly Niño 3.4 to September 2026.

## The outlook

Issued on 1 November, 1 December 2026 and 1 January 2027, as an 80% range for January–April 2027
national production, scored against BPS's first release of that figure. Published as ranges
beside current reserves, national and provincial only, never as "shortage".

## Run (on the server)

    make inputs     # copy/link what sibling cases already hold -> data/inputs.json
    make freeze     # fingerprint checks, code and inputs -> data/freeze.json
    make national   # descriptive: late, not only lost -> data/national.json

Later stages (5-day CHIRPS, onset, calendar, panel, outlook, validate, export, web) are added as
they are built.
