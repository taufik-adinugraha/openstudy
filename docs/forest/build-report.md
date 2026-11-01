# Forest page build — report (29 October 2026)

The revamped main page `/forest/` ("Is Indonesia's forest still disappearing?"), the forwarding `/forest/plain/`, and the retold technical article `/forest/article/`, built from the check records scored on 28 October 2026 (spec `cases/forest-watch/spec/revamp-2026-10.md`, 43bd4bd with Amendments 1–4). **Not published.** `openstudy/src/data/cases.js` not edited.

## 1. What was built, and how to rebuild it

| File | What |
|---|---|
| `cases/forest-watch/pipeline/revamp_context_facts.json` | 88 outside facts and their sources, each with the exact words of the saved copy |
| `cases/forest-watch/pipeline/revamp_context.py` | Checks every quote word for word against the saved copies; writes `web/src/data/revamp/context.json` (88 of 88 verified, 0 held back) |
| `cases/forest-watch/pipeline/revamp_export.py` | Records → `web/src/data/revamp/{checks,series,regencies,meta}.json`, `web/public/data/{hero,alerts2026}.json`; stops if any exported series disagrees with its record |
| `cases/forest-watch/web/src/pages/index.astro` | Main page: opening, glance, hero map, KPI strip, chapters 1–8, regency finder, B50 calculator, 2026 alert map, close, checks, sources |
| `cases/forest-watch/web/src/pages/plain.astro` | Forwards to `/forest/` keeping the hash |
| `cases/forest-watch/web/src/pages/article.astro` | Technical article in the questions' order, every rule stated with its marks read from the records |
| `cases/forest-watch/web/src/components/` | `LossMap.astro` (hero and 2026 maps), `RegencyFinder.astro`, `B50Calc.astro`, `FactList.astro` |
| `cases/forest-watch/web/src/lib/` | `claims.js` (claim table), `story-charts.js`, `asof.js`, `fmt-page.js`, `tips.js` |
| `cases/forest-watch/web/src/styles/` | `case.css` (forest tokens, both themes), `main.css` |
| `docs/forest/story.md` | Story draft (cold-read notes) |

Rebuild, from `cases/forest-watch/`:

```
python3 -I pipeline/revamp_context.py            # --check to verify only
env -u CONDA_PREFIX -u CONDA_DEFAULT_ENV -u CONDA_EXE -u CONDA_PYTHON_EXE \
  uv run --no-project --python 3.12 --with pandas --with pyarrow --with pillow python pipeline/revamp_export.py
cd web && ./node_modules/.bin/astro build        # web/ has no node_modules: link el-nino-rice's for the build, then remove the link
```

## 2. Result sentences (all from `web/src/lib/claims.js`, written from the spec's claim table)

| Check (record `data/checks/<id>.json`) | Outcome | Sentence | Claim-table row |
|---|---|---|---|
| L-3 | Its share rose because the west fell | "The east's share rose from 18.0% to 25.2%, because Sumatra and Kalimantan cleared less; the east's own clearing fell by 46%." | Moved east? (second branch) |
| C3-2 | No clear rise | "No clear rise in clearing for mines in nickel country." | Nickel (otherwise) |
| KF-3a | No clear difference | "Old-growth forest killed by the 2015–16 fires was planted with oil palm by 2021 no more often than similar forest that did not burn" | Does fire open the way? (no clear difference) |
| KF-3b | Most planting followed direct clearing | "… and only about a fifth as often as forest cleared without fire." | Does planting follow clearing? |
| KF-4 | Well below | "Of land under natural cover in 2018 that burned in 2019, 10.1% (8.8%–11.7%) was plantation or farmland by 2025: well below." | BNPB's 80% |
| P-1 (not blind, said so) | Needs new land or lower exports | "A full year of B50 in 2027 needs new land or lower exports: demand of 58.9 million tonnes … the output of about 0.40 to 0.72 million ha of mature palms." Every input and both yield cases shown | B50 |
| F-1 Merauke | Clearing rose | "In Merauke, tree cover loss in 2024–2025 was 4.9 times its 2019–2023 average; in the neighbouring regencies, 0.60 times. That is about 22,800 ha more than the neighbours' trend predicts." | Food estates: clearing |
| F-1 Gunung Mas; Kapuas and Pulang Pisau; Humbang Hasundutan | No measurable change | "[unit]: at regency scale, no change beyond the neighbours'." Honest explanations shown first; ratios beside | Food estates: clearing (otherwise) |
| F-3 Merauke | Rose | "Rice output in Merauke changed +97% against its neighbours' −45% (2025 against 2022–2023)." | Food estates: rice |
| F-3 Kapuas and Pulang Pisau | No measurable change | "… changed −26%, its neighbours' −28% (2021–2025 against 2018–2019): no measurable change." | Food estates: rice (otherwise) |
| C7-2 | No longer follows the price | "Since 2016, palm clearing no longer follows the palm oil price as it did in 2001–2015." | Price |
| L-4 | Misses more than a quarter | "Radar alerts flagged only 62.5% of 2025's old-growth loss." | Alerts (otherwise) |
| L-5 | More than 15% not confirmed | "Only 40.5% of high-confidence alert area in January–September 2025 shows as loss in the yearly map." Honest explanation first | Alert accuracy (otherwise) |

Measurements, stated as measurements (never "passed"): L-1 (2023–2025 +20.5% on 2020–2022), L-2 (five of nine steps the same way), C3-1 (about 40% in 2008–2012, 20% in 2020–2024; Kalimantan 56% and 34%), KF-1 (43% in 2016; 4–5% a year since 2021). Not run, with what each waits for, by 31 December 2026: P-2, C3-3, C7-1.

## 3. Wording added after the results (exact text; every outcome-dependent one is gated in code on the record's status)

- Short-answer leads: "far below the 2016 peak, and rising again"; "Still mostly Kalimantan and Sumatra."; "No single cause."; "Both."; "well below the 80% an official said"; "On our arithmetic, a full year of B50 needs new land or lower exports: a gap of 1.5 to 2.7 million tonnes of palm oil."; "In Merauke, clearing rose against the neighbours, and so did rice output. In Central Kalimantan (Gunung Mas; Kapuas and Pulang Pisau) and North Sumatra (Humbang Hasundutan), no change beyond the neighbours' could be measured at regency scale."; "That is a change, not proof that the pledges worked."; "Partly."
- Chapter leads: "Still mostly in Kalimantan and Sumatra: 538,000 and 412,000 ha of the 1.28 million ha of old-growth forest lost in 2021–2025."; "About half the time."; "Forest killed by fire was rarely turned into oil palm." (0.7% of the burned group); C7-2: "In 2001–2015, a price 1% higher went with about 1.8% more clearing the next year; in 2016–2025 the fitted link was −0.68, so a higher price no longer went with more clearing."; "9.1% of it lay under an alert from before 1 October 2024, and an earlier alert blocks a new one."
- Figure titles: "The loss peaked in 2016; since 2021 it has risen again"; "Sumatra and Kalimantan cleared far less; the east less too"; "Each of these island groups lost less in 2021–2025 than in 2011–2015"; "Big plantations take a smaller part of the clearing"; "Fire killed old-growth forest on a large scale in 2015–2016, and little since"; "Fire-killed forest was planted about as often as forest that did not burn"; "About a tenth, not 80%"; "Demand runs ahead of supply in both cases"; "Yields have fallen since 2018"; "Clearing followed the price until 2015, and not since"; "Alerts caught under two-thirds of the loss, less on peat"; "Most alert area does not show as loss in the yearly map".
- Hand-offs: "The national total hides where the clearing happens."; "Where tells part of the story; what the cleared land became tells more."; "One cause is easy to see from a satellite, and easy to misread: fire."; "Oil palm was rarely planted on forest that fire had killed. Will the new demand for palm oil need new land?"; "Palm is one flagship program; food is the other."; "Beyond the programs, did the promises to stop clearing work?"; "Promises need someone watching. Can satellites watch clearing as it happens?"
- Close: "The clearing has spread east mostly because Sumatra and Kalimantan cleared less; the east's own clearing fell. Big plantations take a smaller part of it than a decade ago, and much cleared land waits years for any use. Fire killed far less old-growth forest in the fire seasons of 2019 and 2023 than in 2015, and forest killed by fire was rarely turned into oil palm. On our arithmetic, a full year of B50 on today's planted area needs new land or lower exports. In Merauke clearing rose against the neighbours; elsewhere the regency records show no change beyond theirs. And the radar alerts catch only part of the clearing as it happens."
- Article: "Yes, still disappearing, and rising again since 2021; what is said about it depends on which record is read."

## 4. Hopeful fact

"One hopeful fact: in 2025 Indonesia lost 68% less old-growth forest than at the 2016 peak." Landed in the close with "Even with the rise since 2021, 2025's loss was just under a third of 2016's: 296,000 ha against 929,000 ha." Record: the old-growth series of the 30 m pass (2016 928,890 ha; 2025 295,703 ha), exported to `series.json` and checked against the records. Set up in the standfirst ("68% less than at the 2016 peak") and the KPI strip. The owner's decision 10 default.

## 5. Gates, screenshots, open items, licences

Gates (29 October, final build): notes 0; typed 0 for forest-watch; theme 0; shape 0; glossary 0; labels 0.

Screenshots in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/page-build/forest/shots/final/`: `main-1400-top.png`, `main-520-top.png`, `article-1400-top.png`, `article-520-top.png`, `main-1400-hero.png`, `main-1400-hero-reduced-motion.png`, `main-1400-light.png`, `article-1400-light.png`, and full-page segments `main-{1400,520}-seg*.png`, `article-{1400,520}-seg*.png` (shot from scratch copies shifted by CSS, because an #anchor shoots blank; the article copies pin its vh spacing to a 900 px window).

Open items, not finished:
1. Register (`cases.js`, not edited). Proposed: question "Is Indonesia's forest still disappearing?"; answer "Yes: about 296,000 hectares of old-growth forest in 2025, rising again since 2021, though 68% less than at the 2016 peak."; the operational fields still describe the old alert service ("deployable with limits"; "RADD alerts already arrive weekly") and should say there is no live service; then `ops/readiness` regenerates `web/src/data/operational.json` (not rendered by the new pages beyond the corrections link). Add "forest" to SHOWN and MERGED when published.
2. 2026 alert map: the alerts pass counted alerts in every tile, including land outside Indonesia (Malaysia and Papua New Guinea among it). The export now keeps only 0.05° cells whose centre lies in an Indonesian province (41,484 of 65,842 cells); the deck says so.
3. F-3 Merauke: six neighbours were left out of the control for a missing BPS year (Biak Numfor, Boven Digoel, Kepulauan Yapen, Mappi, Mimika, Supiori). The spec says a unit is not run when its own figure is missing; it says nothing on neighbours. Shown on both pages; worth a line in the spec.
4. The 2026 pull's RADD version string is not on disk ("the latest version", processed 28 October).
5. Old files still shipped from `web/public/data/` (clusters, ignition, ledger, linkage, mills, plain-mills, review; about 6.9 MB) and unused `web/src/data/plain.json`, `benchmark.json`. Left in place: `web/src/data/article.json` and `web/public/data/stats.json` feed the typed gate and `adm1.json` feeds the export; the rest can go before publishing (owner's call).
6. The shared glossary's RADD entry says alerts are published weekly (true of RADD, not of this page).
7. Video: not started (decision 12, after the page).

Licences: UMD 2001 primary-forest map (no licence stated) used for sums only, credited as asked, never drawn; maps are 0.05° sums. MapBiomas (CC BY-SA 4.0) statistics only. GFW concession layers not used; forest-estate map never drawn. geoBoundaries corrected: provinces come from OpenStreetMap (ODbL 1.0, "© OpenStreetMap contributors" on both maps), regencies CC BY 3.0 IGO (BPS, WFP, OCHA ROAP); the forest pages had said CC BY 4.0, and other cases still credit geoBoundaries that way. TheTreeMap figures quoted only; RADD CC BY 4.0, never summed.
