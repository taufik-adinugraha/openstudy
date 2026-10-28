# Q4 · Karhutla and forest loss: do fires clear the forest, or follow the clearing?

Research note for the forest case revamp. Scope: question 4 only. How much lost forest burned, which comes first (fire or clearing), what burned forest becomes a few years later, and whether it comes back. Researched 2026-10-28. Nothing here is a result of the forest case; every number is someone else's, or a calculation from a saved file, or a record of the fire-haze case.

## Summary

1. **Both happen, and the weather decides which dominates.**
   - In drought years, fire itself kills large areas of forest. In 2015–2016, fire-caused forest loss rose about tenfold in Asia's tropical rainforests (Tyukavina et al. 2022).
   - In other years, fire kills little standing forest. Most burning is on land that was already cleared, logged or drained (Gaveau et al. 2014; Vetrita & Cochrane 2020).
   - Fire almost never gets far into intact forest: in Sumatra and Kalimantan, fires did not go deeper than 2 km into undisturbed primary forest, whatever the drought (Nikonovas et al. 2020). 2026 may be an exception: TheTreeMap saw burned patches inside the forest of Gunung Palung National Park.
2. **How much forest loss is fire-driven depends on the definition.** Three published definitions give three different answers:
   - **Fire as the cause, nothing planted after** (the Global Forest Watch drivers map, Sims et al. 2025). Our calculation from its Indonesia series, which covers all of Indonesia including Papua:
     - 7.1% of tree-cover loss in 2001–2024;
     - 24.3% in the 2015 and 2016 loss years combined (1.01 million ha);
     - 7.5% in 2019–2020;
     - 4.8% in 2023–2024;
     - a median of 3.2% in quiet years.
   - **Fire detected the same year or the year before** (van Wees et al. 2021): 26 ± 11% of forest loss across Southeast Asia, probably an underestimate for Indonesia.
   - **On oil-palm plantations, by the same "fire in the same or previous year" rule** (Noojipady et al. 2017): one quarter of forest loss.
3. **Most land that burns is not forest, and recent seasons burned much less forest than 1997 or 2015.** The studies define forest differently, so compare them with care.
   - **1997/98:** forest made up about half of the 11.7 million ha affected (Tacconi 2003).
   - **2013 (Riau):** 7% of burned land was forest just before the fire, but 58% had been forest five years earlier (Gaveau et al. 2014).
   - **2015 (the fire-haze study area):** 11% of burned land was forest in 2014 on one map and 28% on another. These are the fire-haze case's records.
   - **2019–2024:** primary humid forest made up 2.2% of burned area (Gaveau, Descals & Salim 2026).
   - **January–September 2026:** natural forest made up about 4.5% of the 1.9 million ha affected (TheTreeMap).
4. **The order in time, where it has been measured.** Both dated studies are from Riau.
   - In 2016–2017, 64% of fires linked to natural-forest loss came before the radar saw the canopy go (on average 58 days before), and 23% came after (Reiche et al. 2018).
   - In 2001–2012, fire and forest loss fell in the same year, or one year apart, in 70% of 1-km cells. Fire was rarer both before and after (Adrianto et al. 2019).
   - A trap for any yearly count: satellite loss maps put much of late-2015's fire loss in 2016, because smoke and cloud hid it (Gaveau et al. 2019, 2022, for Kalimantan).
5. **What burned forest becomes varies a lot from study to study.**
   - Of peat forest that burned, 64% in Sumatra and 41% in Kalimantan was farmland or plantation by 2015 (Vetrita & Cochrane 2020).
   - In the former Mega Rice Project area, burned forest became mostly ferns, not crops (Hoscilo et al. 2011).
   - At 12 village areas in Bengkalis, Riau, 60% of the forest burned in 2015–16 had been converted to oil palm by the 2015–2017 fieldwork (Purnomo et al. 2019).
   - In Kalimantan, 1.40 million ha of the 5.70 million ha of industrial plantations stood on scrub made by fire (Gaveau et al. 2016).
   - In September 2019 the head of BNPB, the national disaster agency, said 80% of burned land becomes plantation. We found no dataset behind that figure.
6. **Does it come back?** The fire-haze case draws no conclusions of its own on recovery, because its data gate RE-G2 failed. The forest case should hold to the same line. The literature it can cite:
   - green returns in about 3 years, as ferns and shrubs;
   - woody biomass on peat is 10–15% back after 9 years, with 60 years or more to recover, and centuries after repeated fire;
   - burned dryland forest in East Kalimantan needs about 46 ± 17 years (Adinugroho et al. 2022).
7. **Candidate hopeful facts** (the owner picks one, and only if the case's own check confirms it):
   - recent drought seasons burned far less forest than 2015. In the drivers series, fire-driven loss in 2015–16 was 6.3 times that of 2019–20 and 8.4 times that of 2023–24;
   - severe fires became 19–27% less common at the same rainfall over 2002–2019 (Sloan et al. 2022).
8. **The key new dataset is GLAD "forest loss due to fire"** (University of Maryland), CC BY 4.0, covering 2001–2025 at 30 m.
   - Its Southeast Asia files are 1.0 GB and 0.64 GB, so it needs the research VM.
   - The drivers map (Sims et al. 2025, 1 km, CC BY 4.0) and the fire-haze case's own layers cover the rest.
   - The Suomi NPP satellite stops delivering data on 2 November 2026, and MODIS winds down in late 2026 or early 2027.
9. **Four candidate checks:**
   - KF-1: how much forest loss is fire-caused, and did recent drought seasons lose less to fire?
   - KF-2: in dated pairs of radar clearing alerts and fire detections, which comes first?
   - KF-3: what forest killed by fire in 2015 became by 2021 and 2025, against matched forest.
   - KF-4: how close is BNPB's "80% of burned land becomes plantation"?
   - None of them repeats a check the fire-haze case has already scored.
10. **Not obtained:**
    - GLAD fire-loss totals for Indonesia. The Global Forest Watch query service needs a key, which we did not use, and the maps are raster files.
    - The source of WRI's "450,000 ha of forest burned in 2015/16", which Gaveau et al. 2026 cite.
    - The full texts of Dennis et al. 2005, Prasetyo et al. 2016 and Sims et al. 2025. We have only the abstracts, or nothing in Dennis's case.
    - Whether Permen LHK P.77/2015, the regulation on burned concession land, is still in force.

---

## How to read this note

**Terms, defined once**
- **Tree-cover loss**: a 30 m pixel losing at least half its tree cover (University of Maryland, "Hansen" map). It includes plantations being harvested. It is not the same as deforestation.
- **Forest loss due to fire / fire-caused loss**: tree-cover loss whose direct cause was fire (GLAD map, Tyukavina et al. 2022). Burning trees that were already felled does not count.
- **Wildfire-driven loss**: in the drivers map (Sims et al. 2025), fire-caused loss with no planting or farming visible afterwards.
- **Fire-related loss**: loss with a satellite fire detection in the same or the previous year (van Wees et al. 2021; Noojipady et al. 2017).
- **Burned area**: land mapped as scorched. **Active-fire detection (hotspot)**: a satellite pixel with a fire in it at the moment of the overpass. Neither one is an ignition.
- **Loss year**: the year a loss map records the loss. It can fall a year after the fire.
- **Peat**: waterlogged soil made of dead plants. **Degraded forest**: forest that has been logged or burned but still has tree cover.
- **El Niño years named in this note**: 1997/98, 2015, 2019 (driven by the Indian Ocean Dipole, not El Niño), 2023 and 2026.

**Labels**
- **[saved]**: copied word for word from a saved copy. The quote line ends with the saved folder's name.
- **[record]**: taken from the fire-haze case's own files. The quote line ends with the file's full path.
- **[calc]**: calculated by us from a saved file. The script is named.
- **(web)**: read only through a fetch tool. None are used here.
- **(snippet)**: a search-engine summary. Not checked against the source.

**Saved copies and checks**
- All saved copies are under `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/fire/`. Each folder holds:
  - `URL.txt`: the address, the UTC fetch time and the HTTP code;
  - `raw.*`: the downloaded file;
  - `text.txt`: plain text, made with `pdftotext -layout` for PDFs and `html2txt.py` for HTML;
  - `flow.txt` for some PDFs: unformatted text, which keeps sentences in one piece.
- The scripts are in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/forest-research/fire-scripts/`.
- `check_quotes.py` looks for each [saved] and [record] quote in its source. Before comparing it:
  - applies Unicode NFKC, which splits ligatures such as "ﬁ";
  - unescapes HTML;
  - removes tags;
  - makes curly quotes straight and all dash characters "-";
  - collapses whitespace;
  - on a second pass, joins words split by a hyphen at a line break;
  - on a third pass, keeps such a hyphen but closes the gap ("large- scale" becomes "large-scale").
- For Tyukavina et al. 2022 the folder also holds `raw.txt` (`pdftotext -raw`), which keeps hyphens at line breaks.
- The folder is session scratch space: 64 folders, 61 MB in all. Copy it to the backup bucket if the quotes need checking later.
- Each quote is written between « and ».
- Result of the check on 2026-10-28: 158 of 158 [saved] quotes and 52 of 52 [record] quotes found. The output is in `check_quotes.out.txt` in the scripts folder.

---

## 1. What the fire-haze case already establishes

### 1.1 Its scope and its rules

The fire-haze case is rebuilt and pre-registered, but not publishable until BPGMN, the new national peat and mangrove agency, replies.
- **Study area.** Indonesian land from 95°E to 119°E, in 1,539 cells of 0.25°, 471 of them with peat. Papua is out. The forest case covers all of Indonesia, so every shared number must say which area it is for.
  - Quote [record] «Papua and anything east of 119°E are out.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
  - Quote [record] «The study's cells are the case's land cells whose country is Indonesia, 95–119°E: 1,539 land cells.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
- **Fire record.** Suomi NPP VIIRS detections at 375 m, through NASA FIRMS.
  - Quote [record] «detections, not burned area and not ignitions.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
- **Publication hold.**
  - Quote [record] «nothing is published before BPGMN has replied.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
- **Wording rules.** These bind any forest page that talks about fire and land.
  - Quote [record] «Use: "Satellites show where land burned, not who lit the fire"» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
  - Quote [record] «Never: "company fires", "farmer fires", "culprit", "illegal", "arson", "burned by".» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
  - Quote [record] «Totals by island and province only, never per permit or per village.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`

### 1.2 Where fires fall by kind of land (measurements TN-1 to TN-3)

These are measurements, not pass/fail checks, as of 16 October 2026.

**TN-1: share of fire detections against share of land, 2012–2026 pooled.** A ratio above 1 means more fire than the land's share would suggest.

| Land type (no permit maps available) | Ratio |
|---|---|
| Production forest | 1.34 |
| Conservation and protection forest | 0.65 |
| Large-plantation-pattern oil palm | 0.53 |
| Small-farm-pattern oil palm | 0.62 |

Planted oil palm burns *less* than its share of land.
- Quote [record] «"production_forest": 1.338» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/measurements/TN-1.json`
- Quote [record] «"oil_palm_large_plantation_pattern": 0.528» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/measurements/TN-1.json`

**TN-2: peat.**
- About 46–49% of pooled detections fell on peat, depending on the peat map. Peat is 12–16% of the land.
- Quote [record] «"detections_on_peat_pooled": 0.4876» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/measurements/TN-2.json`

**TN-1p: permit classes.** Not run: the permit files never arrived.
- Quote [record] «"status": "not_run"» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/measurements/TN-1p.json`

### 1.3 Recovery track: computed, then set aside

**The gates**
- **RE-G1 passed.** The case reproduced Gaveau, Descals & Salim's 2019–2024 totals, for example 1.14 against 1.12 million ha burned more than once.
  - Quote [record] «"burned_more_than_once_mha": 1.1398» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-G1.json`
- **RE-G2 failed.** The peat fire-return interval came out at 37.6 years in Kalimantan against the published 28, and 53.2 years in Sumatra against 45. The probable cause is the peat map: the case's map holds 9.85 and 9.09 million ha of peat in Sumatra and Kalimantan, against the paper's 7.2 and 5.8.
  - Quote [record] «"kalimantan_fri_years": 37.6» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-G2.json`
  - Quote [record] «"sumatra_fri_years": 53.23» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-G2.json`
  - Quote [record] «"peat_mha": 9.8531» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-G2.json`
- **RE-G3 failed.** MapBiomas Fire found only 37% of the Sentinel-2 burned area for 2019, so it became a sensitivity check only.

**What follows from RE-G2 failing**
- Under the spec, no recovery claim may be made.
  - Quote [record] «Only after the gates RE-G1 and RE-G2 pass; each of RE-P1 to RE-P9 as it falls, Holm-corrected» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/spec/revamp-2026-10.md`
  - Quote [record] «"claim_allowed": false» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P1.json`
- The page's sentence is fixed:
  - Quote [record] «So this page draws no conclusions of its own about recovery; what it says about recovery is other researchers' work.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/lib/claims.js`
- RE-P1 to RE-P6 were computed but are set aside. RE-P7 to RE-P9 (burn index and canopy height) were not run.
  - Quote [record] «"status": "not_run"» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P7.json`

**What these records hold that touches Q4** (descriptive and set aside; not for the page)

Land burned in 2015 inside the fire-haze study area (MODIS MCD64A1, counted on MapBiomas's land pixels): 1,502 thousand ha, of which 690 thousand ha on peat and 812 thousand ha on mineral soil.
- Quote [record] «"burned_2015_peat_kha": 690.1» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P4.json`
- Quote [record] «"burned_2015_mineral_kha": 812.3» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P4.json`

[calc] What that land was in 2014, from the same files. Script: `firehaze_2015_forest_share.py`; output in `firehaze_2015_forest_share.out.txt`, both in the scripts folder.

| Land class in 2014 (MapBiomas) | Share of the 2015 burned land |
|---|---|
| Shrub or fern | 49.3% |
| Farm | 26.9% |
| Forest | 10.7% |
| Other | 7.0% |
| Oil palm | 5.9% |
| Pulpwood | 0.2% |

- On the JRC TMF map instead, which counts degraded and regrowing forest as forest, 28.2% of the 2015 burned land was forest in 2014. **The choice of forest map moves the answer by a factor of 2.6.**
- The share of that forest which was forest again in 2025 also depends on the map:
  - MapBiomas: 42% on peat and 60% on mineral soil;
  - JRC TMF: 83% and 81%.
  - Quote [record] «"share_back_to_forest_peat_pct": 41.83» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P1.json`
  - Quote [record] «"share_back_to_forest_peat_pct": 83.1» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P1.json`

What 2015-burned land that was MapBiomas forest in 2014 was in 2025 (from RE-P1's "classes_2025" table, MCD64A1 version):

| Soil and later history | Forest | Shrub or fern | Oil palm | Farm |
|---|---|---|---|---|
| Peat, not burned again | 49% | 32% | 6% | 9% |
| Mineral soil, not burned again | 61% | 4% | 9% | 20% |

Re-burn within five years (2016–2020) of land burned in 2015: 32% on peat and 21% on mineral soil.
- Quote [record] «"reburn_5y_peat_pct": 32.46» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/RE-P4.json`

**For the forest case**
- These tables are the closest thing to "what burned forest becomes" in the site's records.
- They are descriptive, and they sit under a failed gate.
- The forest case may mention that they exist. It should not publish them as findings, and it must not contradict "no conclusions of its own about recovery".

### 1.4 Context facts the forest case can cite as they stand

They are in `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`. The case's own fact check passed all 48 on 2026-10-28 (`~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/checks/context_check.json`).

**Burned area and recovery**
- Re-burning, 2019–2024.
  - Quote [record] «From 2019 to 2024, 4.04 million hectares burned in Indonesia; 1.12 million of them burned more than once, about 28% (Gaveau, Descals & Salim 2026).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- The 2015 burned area of 2.6 million ha.
  - Quote [record] «This puts 2026 on the same trajectory as 2015 , when fires burned 2.6m hectares of land across the country and generated a total of 333MtC.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Peat fire-return intervals.
  - Quote [record] «In 2001–2018 peat in Kalimantan burned on average every 28 years and in Sumatra every 45; burned areas burned again nearly as often as others (Vetrita & Cochrane 2020).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Green returns, but as ferns.
  - Quote [record] «After 2019's fires on degraded Central Kalimantan peat, about 20 cm of surface burned; regrowth should replace the lost carbon in about three years (Volkova et al. 2021).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Woody regrowth is slow.
  - Quote [record] «Nine years after a single fire, regrowing peat-swamp forest held only 10–15% of the original woody biomass; recovery needs at least 60 years, and centuries after repeated fire (Hoscilo 2009).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Peat burned away per fire.
  - Quote [record] «In drained Central Kalimantan peat, the first three fires burned away about 17, 10 and 6 cm of peat; nearly half of 220,000 ha burned up to eight times, 1990–2011.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`

**Peat**
- Quote [record] «Once lit, peat can smoulder underground for weeks or even months; peatlands cover 11% of the region yet produce most smoke in extreme fire episodes (Nikonovas et al. 2020).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Quote [record] «In 2012–2015, 52.3% of fire detections in Sumatra and Kalimantan fell on peatland, which covers about 13.7% of the land (Cattau, Marlier & DeFries 2016).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`

**Where fires start**
- Mostly outside forest.
  - Quote [record] «On Central Kalimantan peat in 2000–2010, 68–71% of fires started in non-forest land and 17–19% in oil-palm concessions; the authors warn against using this to assign blame.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Inside concessions, and spreading beyond them.
  - Quote [record] «Of 107,334 fires that started in Indonesia's forest estate in 2000–2016, 44,454 began inside concessions; where multi-day concession fires spread, 28% of that land lay outside the concession.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Overlapping land claims.
  - Quote [record] «In a Riau study of 2013–2014 fires, independent farmers occupied a third of concession land; nearly half the burned area lay inside concessions, half of that on farmers' land.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`

**Law**
- Quote [record] «PP 57/2016, signed 2 December 2016, bans opening new land on peat until it is zoned, digging drains that dry peat, and burning peat.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Quote [record] «Under the Forestry Law as amended in 2023, holders of rights or business permits must prevent forest fires in their work area and are responsible for fires there.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Quote [record] «PP 4/2001 makes every business responsible for forest and land fires on its site and obliges it to put them out at once; it notes fire can come from outside.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Quote [record] «The ban on clearing land by burning exempts communities following local custom, defined as burning at most 2 hectares per household for local crops, ringed by firebreaks (UU 6/2023).» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`
- Quote [record] «Inpres 11/2026 (31 August 2026) limits the local-custom burning exemption to two hectares per household with maintained firebreaks, and bars it on peat and within 500 metres.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/web/src/data/context.json`

**Official burned area** (the Forestry Ministry's SiPongi; the tenure report's table). The columns are year, national hectares and study-area hectares.
- Quote [record] «| 2015 | 2,611,411.44 | 2,020,308 |» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/tenure/REPORT.md`
- Quote [record] «| 2019 | 1,649,258 | 1,258,780 |» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/tenure/REPORT.md`
- Quote [record] «| 2023 | 1,161,192.90 | 748,436 |» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/tenure/REPORT.md`

### 1.5 What the forest case must not restate differently

1. **"Worst season since 2015" applies to the fire-haze study area,** counted in detections (1 August–16 October). Papua is not in it. In 2026, South Papua had the largest burned area of any province (section 3.3).
   - Quote [record] «2026 was the worst season since 2015 in the study area: about 304,000 fire detections from 1 August to» `~/Documents/MyWork/Demo/demo-lab/docs/fire-haze/story.md`
2. **The El Niño wording.** "+3.3 °C" is only on the traditional weekly Niño 3.4 index. On NOAA's official relative index, 2026 is strong but behind 1997: +1.69 against +1.84 for July–September (fire-haze's fact list, `cases/fire-haze/web/src/data/context.json`, fact `noaa_roni_jas_2026_behind_1997`).
3. **The 2015 burned area is 2.6 million ha,** the official figure (2,611,411 ha). Use Lohberger's 4.6 million ha only when labelled as a radar estimate.
4. **The 2019–2024 burned extent is 4.04 million ha,** of which 1.12 million ha (28%) burned more than once.
5. **Peat fire-return intervals.** The published figures are 28 and 45 years. Never use the case's own 37.6 and 53.2: that gate failed.
6. **Recovery.** No own claims; literature only. Fire-haze's set-aside descriptive tables are not findings.
7. **The Vetrita & Cochrane figure.** Quote it word for word (section 4.1). The fire-haze recovery report summarised it as forest "that burned in 2001–2007". On our reading, the paper's sentence speaks of forest standing in 2007 that burned *afterwards* (section 2.1).
   - Quote [record] «Of peat forest that burned in 2001–2007, 64% in Sumatra and 41% in Kalimantan was agriculture by 2015.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/recovery/REPORT.md`
8. **Oil palm and fire.** Planted oil palm burns *less* than its share of land in the case's record (TN-1). The forest page must not suggest the reverse.
9. **Wording and aggregation rules** (section 1.1), the ministry's map-service rule (report any use by 22 April 2027), and no concession polygons.
10. **Burned-area maps miss a lot.**
    - Quote [record] «In Indonesia it detects only 38–48% of burned area» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/recovery/REPORT.md`
    - Quote [record] «Accuracy: 98.7% of mapped burns are real, but 34.7% of burned area is missed.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/recovery/REPORT.md`

### 1.6 What is genuinely new for Q4

- **Fire as a share of forest loss**, nationally and in the fire-haze study area, from forest-loss data (GLAD, the drivers map), which fire-haze does not use.
- **The order in time** of clearing and fire, dated with radar alerts. The old forest-watch case already holds the RADD alerts.
- **The land use of forest killed by fire, against matched forest.** This is a different question from fire-haze's "back to forest, peat against mineral soil" (RE-P1).
- **A test of the BNPB "80%" statement.**
- **The 1997/98, 2015, 2019, 2023 and 2026 forest-burned figures** from the literature, side by side.
- Fire-haze's research also noted a gap no study fills:
  - Quote [record] «I found no peer-reviewed study that follows the whole 2015 burn scar to today. Analysis A1 below would fill that gap.» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/recovery/REPORT.md`

---

## 2. Do fires clear the forest, or follow the clearing? Published evidence

### 2.1 Fire burns where forest has been cleared, logged or drained

**Nikonovas et al. 2020** (Communications Earth & Environment, CC BY), Sumatra and Kalimantan, 2001–2019. Undisturbed forest barely burns; deforested land burns about ten times as often.
- Quote [saved] «We find that fires did not penetrate undisturbed primary forest areas deeper than two kilometres from the forest edge irrespective of drought conditions.» `nikonovas2020`
- Quote [saved] «In the region's peatlands, fire affected on average only 0.9% of grid cells in the undisturbed primary forest category, but 6.2% of partially deforested, 11% of mostly deforested and 8.3% of completely deforested grid cells each year.» `nikonovas2020`
- Quote [saved] «Of the peatlands in Sumatra and Kalimantan, 97% have now transitioned from being fire-resilient to flammable» `nikonovas2020`
- 2026 may be an exception. TheTreeMap reported burned patches inside the forest of Gunung Palung National Park:
  - Quote [saved] «However, observations from Gunung Palung National Park in West Kalimantan also reveal burning within the forest interior.» `tta_2026_fires`
  - Quote [saved] «Forest ecologist Prof Douglas Sheil from Wageningen University describes burning in the forest interiors as very rare under natural conditions.» `tta_2026_fires`

**Miettinen et al. 2017** (Environmental Management; abstract via Europe PMC), the 2015 fires.
- Quote [saved] «Pristine peat swamp forests (PSF) experienced only marginal fire activity (30 fire detections per 1000 km2) compared to deforested undeveloped peatlands (831-915 fire detections per 1000 km2).» `miettinen2017_epmc`

**Siegert et al. 2001** (Nature; abstract), East Kalimantan, 1997–98. Logged forest burned more than primary forest.
- Quote [saved] «A total of 5.2 ± 0.3 million hectares including 2.6 million hectares of forest was burned with varying degrees of damage. Forest fires primarily affected recently logged forests; primary forests or those logged long ago were less affected.» `siegert2001`

**Langner, Miettinen & Siegert 2007** (Global Change Biology; abstract via Europe PMC), Borneo, 2002–2005.
- Quote [saved] «Fire is highly correlated with land cover changes. Most fires were detected in degraded forests. Ninety-eight per cent of all forest fires were detected in the 5 km buffer zone, underlining that fire is the major driver for forest degradation and deforestation.» `langner2007_epmc`

**Hoscilo et al. 2011** (International Journal of Wildland Fire; abstract via OpenAlex), the former Mega Rice Project area.
- Quote [saved] «repeated, extensive fires, following drainage and selective logging, played an important role in land-cover dynamics and forest loss in the peatlands of Central Kalimantan, Indonesia» `hoscilo2011_oa`

**Vetrita & Cochrane 2020** (Remote Sensing, CC BY; Wayback copy).
- Most burning was on land that had been forest in 1990, but much less of it was still forest by the time it burned (this is our reading of the two figures).
- Quote [saved] «At least 70.5% and 63.8% of all fires occurred in peat swamp forests (pristine or degraded) of Sumatra and Kalimantan, respectively.» `vetrita2020_wb`
- Quote [saved] «Based on the LULC as of 2007, subsequent burning of standing forests was more prevalent in Sumatra (13.7%) than Kalimantan (6.9%).» `vetrita2020_wb`

**Gaveau et al. 2014** (Scientific Reports, CC BY), the June 2013 fires in Riau.
- Quote [saved] «Most burning was confined to deforested lands (82%; 133,216 ha).» `gaveau2014`
- Quote [saved] «Only 7% (12,037 ha) of burned lands were classified as 'forest' before the fires» `gaveau2014`
- Quote [saved] «However, over half of burned areas (58%; 94,308 ha) were» `gaveau2014`
- Quote [saved] «forested five years previously (Fig. 2b, c)» `gaveau2014`
- Note: the abstract says 82% and the results say 81% for the same 133,216 ha.

**Sloan et al. 2017** (Global Environmental Change; abstract via Semantic Scholar), Borneo, 1982–2010.
- Quote [saved] «Oil-palm extent increased fire frequency until covering 20% of a grid cell, signalling the significant influence of early stages of plantation establishment.» `sloan2017_s2`
- Quote [saved] «Fire frequency increased abruptly and dramatically when rainfall fell below 200 mm month−1, especially as landscape perturbation increased» `sloan2017_s2`
- Quote [saved] «Logging intensity had a negligible influence on fire frequency, including on peatlands, suggesting a more complex response of logged forest to burning than appreciated.» `sloan2017_s2`
- Quote [saved] «Over time, the epicentres of high-frequency fires expanded from East Kalimantan (1980's) to Central and West Kalimantan (1990's), coincidentally but apparently slightly preceding oil-palm expansion» `sloan2017_s2`
- Note: Sloan 2017 and Siegert 2001 disagree about logging. Siegert found logged forest burned more in 1997–98; Sloan found logging intensity made little difference over 1982–2010.

**Tacconi 2003** (CIFOR Occasional Paper 38), the 1997/98 fires.
- Quote [saved] «most of the fire-affected lowland forest had been logged» `tacconi2003`
- Quote [saved] «The causes of fire ignition are not yet well understood, but ignition zones were distributed independently of land use allocation (Steenis and Fogarty 2001). This would indicate that all land uses were affected to a similar extent and that escaped fires related to a range of commercial and livelihood activities were predominant.» `tacconi2003`

**Sloan et al. 2022** (Communications Earth & Environment, CC BY), Indonesia, 2002–2019. Fires became less severe at the same rainfall; this is a candidate hopeful fact.
- Quote [saved] «we report that rates of fire events deemed severe (≥75th severity percentile of 2002-2019) and very severe (≥90th percentile) for Indonesia declined 19-27% and 23-34% over 2002-2019, respectively, controlling for precipitation» `sloan2022`
- Quote [saved] «burning did shift from tall vegetation to low/ degraded mosaic vegetation and occurred in areas extensively deforested since 1990» `sloan2022`

**Edwards et al. 2020** (World Development; abstract via Semantic Scholar). Weather drives the year-to-year swings.
- Quote [saved] «We find that El Nino events explain most of the year-on-year variation in fire.» `edwards2020_s2`

### 2.2 Fire as a tool for clearing, and how the main datasets define it

**Tyukavina et al. 2022** (Frontiers in Remote Sensing, CC BY). The GLAD map excludes the burning of trees that were already cut. It names Indonesia as a place where that burning is common, and where the map is least sure.
- Quote [saved] «Burning of previously felled trees is excluded from our definition of forest loss due to fire because the initial driver of forest loss in this case is mechanical removal.» `tyukavina2022`
- Quote [saved] «Burning of felled trees is common in large-scale deforestation in Brazil and Indonesia» `tyukavina2022`
- Quote [saved] «where large-scale industrial forest clearing is often followed by burning of the felled trees (Gaveau et al., 2014) to clear the area for agricultural use or land grabbing (e.g., Sumatra, Indonesia, Figure 4B)» `tyukavina2022`
  - Not for the page: the words "land grabbing" are the paper's.

**Global Forest Watch metadata for the same map** (data API, public metadata endpoint).
- Quote [saved] «Fires within recent forest loss due to other drivers are also excluded. Therefore, this data does not include the burning of felled logs following mechanical canopy removal, which is common in slash and burn agriculture and large-scale deforestation.» `gfw_meta_fire_loss`

**van Wees et al. 2021** (Global Change Biology, CC BY; full text via Europe PMC). They count all three orders, including fire *after* felling, and look one year back.
- Quote [saved] «fire followed by forest loss (e.g. tree mortality after fire damage) and forest loss followed by fire (e.g. burning of slash after felling, which mostly happens in the same year as the felling)» `vanwees2021_epmc`
- Quote [saved] «we included forest loss pixels overlapping with fire detections from the current year (t=0) and the first preceding year (t=‐1)» `vanwees2021_epmc`

**Noojipady et al. 2017** (Earth System Dynamics, CC BY 3.0), Indonesian oil-palm plantations, 2002–2014.
- Quote [saved] «In Indonesia, fire-driven deforestation accounted for one-quarter of total forest losses on both certified and noncertified plantations.» `noojipady2017`
- Quote [saved] «Co-located forest loss and active fire detections were considered fire-driven deforestation.» `noojipady2017`
- Quote [saved] «our study only confirms the coincident timing and locations of fires and forest losses, not the combustion completeness of fires for forest conversion» `noojipady2017`

**Adrianto et al. 2020** (Remote Sensing, CC BY; Wayback copy), Riau, 1990–2017.
- Quote [saved] «The dominant land use transitions were secondary peat swamp forest converting directly to plantation, or first to shrub and then to plantation.» `adrianto2020_wb`
- Quote [saved] «Our analysis demonstrates that in Riau, fire is closely connected to land-cover change, and that the majority of fire is associated with the transition of secondary forest to shrub and plantation.» `adrianto2020_wb`
- Quote [saved] «with shrub (0.06 km-2 yr-1) exhibiting a frequency of fire >60 times the frequency of fire in primary forest» `adrianto2020_wb`

**Gaveau et al. 2016** (Scientific Reports, CC BY), Borneo, 1973–2015. Burning can come long before planting.
- Quote [saved] «Once the forest has burned, the increased risk of subsequent fires leads many forests to cycles of repeated burns» `gaveau2016`
- Quote [saved] «We can imagine scenarios in which permission is granted to convert forest to plantations after which it may first be logged, and perhaps burned and degraded long in advance of any planting due to various planned or unplanned delays.» `gaveau2016`

**Gaveau et al. 2019** (Conservation Letters, CC BY), Borneo, 2001–2017. Direct clearing for plantations usually involves no wait.
- Quote [saved] «Most forests converted to plantations were cleared and planted in the same year (92%; 2.83 Mha).» `gaveau2019_borneo`

**General statements** (organisations, not studies; context only)
- WRI's Global Forest Watch blog, 2017:
  - Quote [saved] «Nearly all fires in Indonesia are human-caused.» `gfw_blog_idn_fire_history`
- WRI, "The Latest Data Confirms: Forest Fires Are Getting Worse", updated in 2026 (global):
  - Quote [saved] «Almost all fires that occur in the tropics are started by people, rather than by natural causes like lightning strikes.» `wri_fires_getting_worse`

### 2.3 Which comes first, in time

**Reiche et al. 2018** (Remote Sensing, CC BY; Wayback copy). This is the only dated sequence study we found for Indonesia. It covers Riau from January 2016 to June 2017, a wet period, using Sentinel-1 radar for canopy loss and VIIRS detections for fire.
- Quote [saved] «For the 18-month period between 1 January 2016 and 30 June 2017» `reiche2018_wb`
- Quote [saved] «natural forest-cover loss accounted for 14,372 ha (0.86% of the natural forest area), of which 33.6% (4823 ha) was fire-related» `reiche2018_wb`
- Quote [saved] «In natural forest, active fires that predated, coincided with, and postdated forest cover loss accounted for 64.1%, 12.5%, and 23.4% of the total forest-cover-loss-related fires.» `reiche2018_wb`
- Quote [saved] «Active fires were found to occur an average of 57.9 ± 10.3 days (95%) and 67.4 ± 6.3 days (95%) before forest-cover loss in natural and plantation forest, respectively.» `reiche2018_wb`

**Adrianto et al. 2019** (Forests, CC BY; Wayback copy), Riau, 2001–2012, in 1 km cells.
- Quote [saved] «Regions with forest loss experienced six times as many fire hotspots compared to regions with no forest loss. Forest loss and maximum fire frequency occurred within the same year, or one year apart, in 70% of the 1 km2 cells experiencing both forest loss and fire. Frequency of fire was lower both before and after forest loss, suggesting that most fire is associated with the forest loss process.» `adrianto2019_wb`
- Quote [saved] «Since fire frequency is lower after forest loss and similar to the rate before forest loss occurred (Figure 9), we suggest that the loss of forest canopy is not the main cause of increased fire during the period of forest loss. Instead, it appears that the fires contribute to loss of canopy cover.» `adrianto2019_wb`

**Austin et al. 2019** (Environmental Research Letters, CC BY 3.0), all of Indonesia, 2001–2016. Forest turned to grass and scrub after fire years.
- Quote [saved] «Conversion of forests to grassland/shrubland was the second largest single driver, contributing 20% (90% CI 16%–24%) of nationwide deforestation. We observed substantial peaks in this type of deforestation in the years 2003, 2007, 2014 and 2016, corresponding to the years following dry season with observed spikes in fire activity (Van der Werf 2015).» `austin2019`
- Quote [saved] «The visual interpreters anecdotally reported evidence of burn scars in many cases of forest conversion to grasslands, further suggesting that fire may play an important role in this type of deforestation.» `austin2019`
- Gaveau et al. 2022 add a caution:
  - Quote [saved] «though we note that such complete conversion typically results from a series of fires over several years, not from a single event as recorded by these authors» `gaveau2022plos`

**The loss-year lag.** Fire loss in late 2015 is recorded as 2016 loss.
- Quote [saved] «We note that the 2016 peak in forest loss includes large losses of late 2015, when fire burned large areas of forest in Kalimantan. Much of these losses were recorded only the following year by the Tree Loss dataset used to calculate forest loss because of cloud cover.» `gaveau2022plos`
- Quote [saved] «Some of these losses have been recorded only the following year (2016) because of poor imagery due to smoke and cloud in late 2015.» `gaveau2019_borneo`

**Degradation often comes before clearing.** Vancutsem et al. 2021 (Science Advances; the JRC TMF paper), pan-tropical.
- Quote [saved] «The remaining 15.5% (16.5 million ha) is mainly the result of intense fires, with a disturbance duration (period in which the disturbance effect is visible on Landsat imagery) of 1 to 2.5 years.» `vancutsem2021_epmc`
- Quote [saved] «As much as 45.4% of the degradation (88.6 million ha) is a precursor of deforestation events occurring, on average, after 7.5 years» `vancutsem2021_epmc`
- Quote [saved] «and 53% (with 59% for Cambodia) of degraded forests becoming deforested after a recovery period» `vancutsem2021_epmc`
  - This figure is for Southeast Asia, which Vancutsem et al. split into continental and insular parts.

### 2.4 A government statement (quoted and attributed, not judged)

The head of BNPB, Doni Monardo, in a written statement on 18 September 2019, as reported by Kompas:
- Quote [saved] «"Sebesar 99 persen karhutla akibat ulah manusia, 80 persen lahan terbakar berubah menjadi lahan perkebunan," ujar Doni dalam keterangan tertulis yang diterima, Rabu (18/9/2019).» `kompas_bnpb_80pct_2019`
  - English: "99 percent of forest and land fires are caused by people, and 80 percent of burned land turns into plantation land," Doni said in a written statement received on Wednesday (18 September 2019).
- Quote [saved] «kebakaran hutan dan lahan (karhutla) disebabkan oleh manusia dengan motif land clearing. Motif pembakaran tersebut diterapkan karena lebih murah.» `kompas_bnpb_80pct_2019`
  - English: "forest and land fires are caused by people with a land-clearing motive. Burning is used because it is cheaper."
- We found no published dataset behind the 80%. Reports say it came from field data, and that officials in Riau and South Sumatra disputed it (snippet; not checked). KF-4 proposes a test.

---

## 3. How much lost forest burned, by year

### 3.1 Three definitions, three answers

| Definition | Source | What it counts | Answer for Indonesia or the region |
|---|---|---|---|
| Fire as the direct cause | GLAD, Tyukavina et al. 2022 | Stand-replacing fire; not burning of felled trees | Indonesian totals not obtained. Asia's rainforests: about tenfold in 2015–2016 |
| Fire as the dominant driver, nothing planted after | Sims et al. 2025 drivers map | 1 km cells whose loss was mainly fire, with no conversion afterwards | 7.1% of 2001–2024 loss; 24.3% in 2015–16 [calc] |
| Fire nearby in the same or the previous year | van Wees et al. 2021; Noojipady et al. 2017 | Any detected fire, including burning of felled trees | Southeast Asia 26 ± 11%, likely an underestimate; oil-palm plantations about 25% |

**Tyukavina et al. 2022**
- Quote [saved] «the severe El Niño event of 2015–2016 (Rifai et al., 2019; Wigneron et al., 2020) increased fire-related forest loss in the tropical rainforests of Latin America and Asia tenfold» `tyukavina2022`
- Quote [saved] «Fire-related forest loss remained higher than pre-2015 rates in tropical rainforests of both Africa and Latin America but returned to pre-2015 rates in South and Southeast Asia» `tyukavina2022`
- Quote [saved] «Indonesia and the countries of northern South America (Colombia, Ecuador, and Venezuela) are the only places with extensive primary tropical forest cover not exhibiting increased trends in forest loss from stand-replacement fires.» `tyukavina2022`

**van Wees et al. 2021**
- Quote [saved] «we found that 38 ± 9% of the global forest loss during 2003–2018 was fire-related» `vanwees2021_epmc`
- Quote [saved] «In Southeast Asia, fire‐related forest loss was 26 ± 11% (Figure S1c).» `vanwees2021_epmc`
- Quote [saved] «Fire‐related forest loss in Southeast Asia, and Indonesia in particular, is likely to be underestimated for similar reasons as for Africa.» `vanwees2021_epmc`
- Quote [saved] «However, when compared to the other main deforestation region, that is, the Amazon, non‐fire‐related forest loss is more prominent in Indonesia.» `vanwees2021_epmc`
- Quote [saved] «After a decline from historic deforestation rates, a peak in the fraction of fire‐related forest loss was visible for 2015–2016 that might be related to peat fires during the exceptional 2015–2016 El Niño» `vanwees2021_epmc`
- Quote [saved] «Additionally, fire‐related forest loss rapidly declined after 2016 in this region.» `vanwees2021_epmc`

### 3.2 The national series: wildfire-driven loss, 2001–2024

**The data.** Global Forest Watch, "Tree Cover Loss by Dominant Driver" (Sims et al. 2025), as processed and published by Our World in Data (CSV, downloaded 2026-10-28). The definition:
- Quote [saved] «Tree cover loss due to fire with no visible human conversion or agricultural activity afterward.» `owid_wildfire_loss`
- Quote [saved] «Years correspond to the loss year of the annual tree cover loss data (Hansen et al. 2013).» `owid_wildfire_loss`

**The raw rows for the fire years**
- Quote [saved] «Indonesia,IDN,2015,286901.9» `owid_wildfire_loss`
- Quote [saved] «Indonesia,IDN,2016,725432.56» `owid_wildfire_loss`
- Quote [saved] «Indonesia,IDN,2019,82901.94» `owid_wildfire_loss`
- Quote [saved] «Indonesia,IDN,2023,67934.6» `owid_wildfire_loss`

**Our calculation [calc].**
- Share = wildfire ÷ the sum of all seven drivers, per loss year.
- Script: `drivers_share.py`. Output: `owid_tcl_by_driver/shares_calc.txt`.

| Loss year | All tree-cover loss (ha) | Wildfire-driven (ha) | Share |
|---|---|---|---|
| 2014 | 1,890,666 | 152,203 | 8.1% |
| 2015 | 1,743,679 | 286,902 | 16.5% |
| 2016 | 2,419,011 | 725,433 | 30.0% |
| 2017 | 1,297,627 | 43,657 | 3.4% |
| 2019 | 1,175,420 | 82,902 | 7.1% |
| 2020 | 960,276 | 76,856 | 8.0% |
| 2023 | 1,394,606 | 67,935 | 4.9% |
| 2024 | 1,119,481 | 51,985 | 4.6% |

**Pairs of a fire season and the following loss year [calc]**
- 2015+2016: 1,012,334 ha, 24.3% of loss.
- 2019+2020: 159,757 ha, 7.5%.
- 2023+2024: 119,919 ha, 4.8%.
- 2002+2003: 9.3%; 2006+2007: 6.3%.
- 2015+2016 was 6.3 times 2019+2020 and 8.4 times 2023+2024.
- Median of the 11 quiet loss years: 3.2% (range 1.7–4.0%).
- 2001–2024 pooled: 2.25 million ha of 31.9 million ha, 7.1%.

**Caveats**
- National, including Papua.
- 1 km dominant-driver cells. The map cannot tell the order of events:
  - Quote [saved] «nor does it detail the sequence of drivers if multiple occurred at different times within the period» `gfw_meta_drivers`
- Fire followed by planting counts as "permanent agriculture", so this is a lower bound for fire involvement.
- Tree cover includes plantations.

### 3.3 The big fire years

**1997/98**
- 9.75 million ha affected (BAPPENAS-ADB), revised to 11.7 million ha by Tacconi 2003.
- In the revised table, forest is about 6.0 million ha: lowland forest 3.60, peat and swamp forest 2.12, montane forest 0.31.
- Quote [saved] «The most comprehensive national assessment of fire-affected areas during the 1997/98 ENSO event estimates a total fire-affected land area of about 9.75 million ha» `tacconi2003`
- Quote [saved] «Lowland forest 383000 25000 2690880 200000 300000 3598880» `tacconi2003`
- Quote [saved] «Peat and swamp forest 624000 1100000 400000 2124000» `tacconi2003`
- Quote [saved] «Montane forest 213194 100000 313194» `tacconi2003`
- Quote [saved] «Total 2071000 100000 8127379 400000 1000000 11698379» `tacconi2003`
- Page et al. 2002 (Nature; abstract), a 2.5 million ha study area in Central Kalimantan:
  - Quote [saved] «we calculate that 32% (0.79 Mha) of the area had burned, of which peatland accounted for 91.5% (0.73 Mha)» `page2002`
- Siegert et al. 2001, East Kalimantan: 2.6 million ha of the 5.2 million ha burned was forest (quoted in 2.1).
- Gaveau et al. 2026 cite "5 million hectares of forest" for 1997/98 to Page et al. 2002. That figure is not in Page's abstract, so it is unverified.

**2013 (Riau)**
- 7% forest at the time of the fire; 58% forest five years before (Gaveau et al. 2014; section 2.1).

**2015**
- Radar estimate, Sumatra, Kalimantan and Papua (Lohberger et al. 2018; abstract via Europe PMC):
  - Quote [saved] «we show that 4,604,569 hectares (ha) were burned during the 2015 fire season (overall accuracy 84%)» `lohberger2018_epmc`
- WRI's 2017 blog repeats the official 2.6 million ha:
  - Quote [saved] «approximately 2.6 millions hectares of land were burned between June and October» `gfw_blog_idn_fire_history`
- Wildfire-driven tree-cover loss in 2015+2016: 1.01 million ha [calc].
- Indonesian Borneo, provisional and unpublished:
  - Quote [saved] «Our provisional assessments suggest that >40% of total forest loss recorded in 2015 and in 2016 was caused by Indonesian forest fires (unpublished results).» `gaveau2019_borneo`
- In the fire-haze study area, 2015 burned land that was forest in 2014 [record, calc]: 160 thousand ha (MapBiomas) to 424 thousand ha (JRC TMF). See 1.3.

**2019 and 2023**
- Sentinel-2 burned area for 2019 (Gaveau et al. 2021, ESSD):
  - Quote [saved] «We show that > 3.11 million hectares (Mha) burned in 2019. This burned-area extent is double the Landsat-derived official estimate of 1.64 Mha» `gaveau2021essd`
- Primary humid forest burned (Gaveau, Descals & Salim 2026, PLOS ONE, CC BY):
  - Quote [saved] «In total, 122,164 hectares of primary humid forest burned, representing 2.2% of the burned area.» `gaveau2026plos`
  - Quote [saved] «Despite the extreme dry conditions, we found that in both 2019 and 2023, 122,164 hectares of primary humid forest burned, equivalent to 2.2% of the total burned area. This contrasts sharply with previous extreme fire years: in 1997/98, an estimated 5 million hectares of forest burned [12], while in 2015/16, the figure was 450,000 hectares [46].» `gaveau2026plos`
  - Quote [saved] «MODIS reported a higher burned forest area (180,928 ha), which represents 5.0% of its total burned area.» `gaveau2026plos`
- **An ambiguity to resolve before citing:** the abstract gives 122,164 ha for 2019–2024, but the discussion says "in both 2019 and 2023". Their reference [46] is WRI's Forest Pulse of May 2025. The 450,000 ha is not in the text of the Wayback copy we saved (`wri_gfr_2024data_wb`); it may sit in a chart.
- Gaveau et al. 2022:
  - Quote [saved] «In contrast, 2019 was again a dry fire-prone year, though less forest was burned than in 2015» `gaveau2022plos`
- Wildfire-driven loss [calc]: 2019 83 thousand ha (7.1%); 2023 68 thousand ha (4.9%).

**2024 and 2025** (WRI Forest Pulse, two editions)
- Quote [saved] «Indonesia experienced an 11% decrease in primary forest loss from 2023 to 2024. Fires were mild and loss remained well below its mid-2010s peak.» `wri_gfr_2024data_wb`
- Quote [saved] «Primary forest loss increased by 14% in Indonesia from 2024 to 2025, but rates remained well below the highs of the mid-2010s.» `wri_gfr_2025`
- Quote [saved] «Much of UMD’s primary forest loss in Indonesia is within areas that Indonesia classifies as secondary forest and other land cover.» `wri_gfr_2024data_wb`
- TheTreeMap's own 2024 breakdown, which counts only primary forest:
  - Quote [saved] «Forest Fires Share of deforestation: 2.3% (5,587 ha)» `tta_2024_loss`

**2026, January to September** (TheTreeMap, Nusantara Atlas, 21 October 2026). Sentinel-2, all of Indonesia.
- Quote [saved] «Around 1.9 million hectares (Mha) of land were affected by fire across Indonesia between January and September 2026» `tta_2026_fires`
- Quote [saved] «Natural forest represented a smaller share, around 4.5%.» `tta_2026_fires`
- Quote [saved] «About 88,000 hectares of natural forest were affected by fire based on the Indonesian Ministry of Forestry’s forest classification. Nusantara Atlas’s own forest baseline identified 85,000 hectares.» `tta_2026_fires`
- Quote [saved] «approximately 91% of the affected natural forest was secondary swamp or secondary dryland forest» `tta_2026_fires`
- Quote [saved] «Papua Selatan ranked first among provinces, with approximately 319,000 hectares» `tta_2026_fires`
- Quote [saved] «Therefore the numbers presented here describe land affected by fire, rather than an equivalent area of vegetation destroyed.» `tta_2026_fires`
- Licence: Nusantara Atlas material is under a subscription end-user licence, with no open licence. Quote and attribute only (section 7).

---

## 4. What burned forest becomes

### 4.1 Studies

| Place, years | What became of burned forest or land | Source |
|---|---|---|
| Sumatra and Kalimantan peat; forest standing in 2007 that burned later | By 2015: 64% (Sumatra) and 41% (Kalimantan) agriculture; the rest mostly shrubs | Vetrita & Cochrane 2020 |
| Former Mega Rice Project, 1997–2005 | 72% of peat swamp forest lost to fire; mostly ferns, not crops | Hoscilo et al. 2011 |
| Kalimantan, 1973–2015 | 1.40 million ha of fire-made scrub planted, of 5.70 million ha of industrial plantations in 2015 | Gaveau et al. 2016 |
| Bengkalis regency, Riau: 12 village areas, burned 2015–16 | 60% converted to oil palm (fieldwork 2015–2017); 40% unplanted | Purnomo et al. 2019 |
| Jambi, 2001–2015 hotspot areas | 20.7% forest plantation, 27.1% oil palm, 52.3% community land | Prasetyo et al. 2016 (abstract) |
| Indonesia, 2001–2016 | Forest turned to grass or scrub: 20% of deforestation, peaking after fire years | Austin et al. 2019 |
| Riau, 1990–2017 | Secondary peat forest to plantation, directly or by way of shrub | Adrianto et al. 2020 |

**Vetrita & Cochrane 2020**
- Quote [saved] «By 2015, 64% of these burned forests were converted to agriculture in Sumatra, while only 41% of such areas became agriculture in Kalimantan. Remaining burned forest areas transitioned to other native-vegetation (mostly shrubs).» `vetrita2020_wb`
- Quote [saved] «While the majority of burning from 2001 to 2018 has occurred in areas that were forest in 1990, almost none of those areas are forests today, with progressively more being converted to either agriculture or non-forest vegetation.» `vetrita2020_wb`

**Hoscilo et al. 2011**
- Quote [saved] «During the 9-year post-Mega Rice Project period (1997–2005), there was a 72% fire-related loss in area of peat swamp forest, with most converted to non-woody vegetation, dominated by ferns or mosaics of trees and non-woody vegetation, rather than cultivated land.» `hoscilo2011_oa`

**Gaveau et al. 2016.** The table columns are Borneo, Kalimantan, Sabah, Sarawak and Brunei.
- Quote [saved] «In Indonesia, a higher proportion of oil-palm plantations was developed on already cleared degraded lands (a legacy of recurrent forest fires).» `gaveau2016`
- Quote [saved] «Total scrub area (i.e. forests severely degraded by fire) converted to plantations (1973–2015) 1,469,717 1,402,115 48,310 19,292 0» `gaveau2016`
- Quote [saved] «Total Area of plantations in 2015 9,246,324 5,698,699 1,778,508 1,766,492 2,625» `gaveau2016`

**Purnomo et al. 2019** (Journal of Land Use Science; Wayback copy). A small field study.
- Quote [saved] «During fieldwork conducted between 2015 and 2017, it was confirmed that 60% of the burnt forest between the years 2015 and 2016 were converted to palm oil plantations both of smallholders and industries; while the remaining 40% of the burnt areas were unplanted.» `purnomo2019_wb`
- Quote [saved] «The scope of analysis contains the four districts and 12 village areas coded for analysis.» `purnomo2019_wb`
- Quote [saved] «This study was conducted in Bengkalis regency, Riau Province in Sumatera Island, Indonesia.» `purnomo2019_wb`

**Prasetyo et al. 2016** (Procedia Environmental Sciences, CC BY-NC-ND; abstract via OpenAlex; the full text returned 403). The burned land was mostly not forest to begin with.
- Quote [saved] «Land covers before fire occurrence mostly were bush and disturbed secondary forest.» `prasetyo2016_oa`
- Quote [saved] «During period of analysis, on average, 20.67% was converted into forest plantation and 27.06% was converted into palm oil plantation, meanwhile the rest areas (52.27%) were community land area.» `prasetyo2016_oa`
- The abstract also makes statements about companies using fire. They are not used here, under the no-accusation rule.

### 4.2 What the site's own records hold

- Fire-haze's set-aside descriptive tables (section 1.3) show 2015-burned 2014-forest in 2025 as mostly forest or shrub on MapBiomas, with 6–9% oil palm and 9–21% farm: 15–30% oil palm, pulpwood or farm in all.
- They are far below BNPB's 80%. They are also far from Vetrita's 41–64% "agriculture", which counts smallholder land and uses a different forest map and a different burn map.
- These differences in definition are the reason KF-3 and KF-4 are worth running.

### 4.3 The rule on burned land inside forestry concessions

Permen LHK P.77/MENLHK-SETJEN/2015 (State Gazette 2016 No. 86). Whether it is still in force today is unverified.
- Quote [saved] «Pemerintah mengambilalih areal yang terbakar dalam areal izin usaha pemanfaatan hasil hutan dari pemegang izin usaha pemanfaatan hasil hutan.» `permenlhk_p77_2015`
  - English: "The Government takes over burned areas within forest-product business permit areas from the permit holders."
- Quote [saved] «Pemegang Izin Usaha Pemanfaatan Hasil Hutan dilarang melakukan kegiatan pemanfaatan hutan di areal kerja yang terbakar.» `permenlhk_p77_2015`
  - English: "Holders of forest-product business permits are forbidden to use the forest in the burned part of their work area."
- Quote [saved] «b. Areal terbakar tidak dapat dimanfaatkan selama periode evaluasi;» `permenlhk_p77_2015`
  - English: "b. The burned area may not be used during the evaluation period;"
- It covers forest-product permits in production forest, such as logging and pulpwood (IUPHHK-HA, -HTI and -RE). It does not cover oil-palm land titles.

---

## 5. Does it come back? Regrowth after fire

### 5.1 What the fire-haze case already says

Cite these; do not recompute them.
- **Green is not forest.** Ferns and shrubs come back within about 3 years (Volkova et al. 2021). Woody biomass on peat is 10–15% back after 9 years, 60 years or more to recover, and centuries after a second fire (Hoscilo 2009). Each fire burns off peat (Konecny et al. 2016). All three are quoted in 1.4.
- **The case's story wording.** Draft, not yet approved:
  - Quote [record] «Green returns within about three years, but as ferns and shrubs.» `~/Documents/MyWork/Demo/demo-lab/docs/fire-haze/story.md`
- **No conclusions of its own** (section 1.3). Its canopy-height and burn-index checks (RE-P7 to RE-P9) were not run.

### 5.2 More sources, saved here

**Burned dryland forest, East Kalimantan, 23 years after the 1998 fire** (Adinugroho et al. 2022, Sustainability, CC BY; Wayback copy).
- Quote [saved] «The carbon held in the live biomass of the recovering forest (79 Mg C ha−1) was just over half the 146 Mg C ha−1 of the reference forest.» `adinugroho2022_wb`
- Quote [saved] «about 46 ± 17 years would be required for the aboveground live biomass to recover to equivalence with the reference forest.» `adinugroho2022_wb`

**Peat swamp forest, Sebangau, Central Kalimantan** (Harrison et al. 2024, PNAS; full text via Europe PMC).
- Quote [saved] «Compared to unburned forest, habitat structure, tree density, and canopy cover deteriorated by 58 to 98%» `harrison2024_epmc`
- Quote [saved] «Some recovery was evident in burned areas within 12 y, but repeated fire risks reversing this trend.» `harrison2024_epmc`

**How the JRC TMF map defines regrowth** (Vancutsem et al. 2021). Regrowth counts only after 3 years of tree cover.
- Quote [saved] «These secondary forests are defined here as tree cover regrowth (visible for at least 3 years) after a full removal of tree cover that has remained without regrowing trees for at least 2.5 years.» `vancutsem2021_epmc`
- Quote [saved] «The drought conditions that occurred during strong and very strong El Niño–Southern Oscillation (ENSO) events of 1997–1998 and 2015–2016 were optimal for forest fires (28–30) and resulted in a significant increase in forest degradation (29).» `vancutsem2021_epmc`

### 5.3 "Recovered" has several meanings

Say which one is meant every time:
- **Green again:** about 3 years, mostly ferns.
- **Tree cover again:** the TMF map counts regrowth only after 3 years of tree cover.
- **Biomass back:** about 46 ± 17 years on dryland (Adinugroho); 60 years or more on peat (Hoscilo).
- **Species back:** decades, or centuries after repeated fire. These figures are cited in fire-haze's recovery report.

---

## 6. The legal frame (context only)

**Burning to clear land is banned, with a household exception.** UU 32/2009 on the environment, as enacted:
- Quote [saved] «h. melakukan pembukaan lahan dengan cara membakar;» `uu32_2009`
  - English: "h. clearing land by burning;" (in the list of things everyone is forbidden to do, Art. 69(1)).
- Quote [saved] «Kearifan lokal yang dimaksud dalam ketentuan ini adalah melakukan pembakaran lahan dengan luas lahan maksimal 2 hektare per kepala keluarga untuk ditanami tanaman jenis varietas lokal dan dikelilingi oleh sekat bakar sebagai pencegah penjalaran api ke wilayah sekelilingnya.» `uu32_2009`
  - English: "Local wisdom in this provision means burning land of at most 2 hectares per household, to be planted with local crop varieties and ringed by a firebreak to stop fire spreading to the surrounding area."
- Quote [saved] «Setiap orang yang melakukan pembakaran lahan sebagaimana dimaksud dalam Pasal 69 ayat (1) huruf h, dipidana dengan pidana penjara paling singkat 3 (tiga) tahun dan paling lama 10 (sepuluh) tahun» `uu32_2009`
  - English: "Anyone who burns land as in Art. 69(1)(h) faces 3 to 10 years in prison" (the article continues with fines of Rp3–10 billion).
  - Whether UU 6/2023 changed Art. 108 was not checked.
- The exception was kept in UU 6/2023, and Inpres 11/2026 narrowed it (section 1.4).

**Plantation businesses.** UU 39/2014 on plantations. The scan's text layer is poor: in Art. 56(1), "dengan cara membakar" (by burning) is unreadable.
- Quote [saved] «Setiap Pelaku Usaha perkebunan dilarang membuka dan/atau mengolah lahan dengan» `uu39_2014`
  - English: "Every plantation business is forbidden to open and/or work land by [burning]."
- Quote [saved] «(2) Setiap Pelaku Usaha perkebunan berkewajiban memiliki sistem, sarana, dan prasarana pengendalian kebakaran lahan dan kebun.» `uu39_2014`
  - English: "(2) Every plantation business must have systems, equipment and facilities to control land and plantation fires."
- Art. 108 sets up to 10 years and Rp10 billion. The scan reads "mengoiah lahan densan cara membakar", so it is not quoted.

**Liability.**
- Strict liability, UU 32/2009 Art. 88 as enacted:
  - Quote [saved] «bertanggung jawab mutlak atas kerugian yang terjadi tanpa perlu pembuktian unsur kesalahan» `uu32_2009`
  - English: "is absolutely liable for the loss caused, without the element of fault having to be proven."
- UU 6/2023 rewrote Art. 88 without the phrase "without the element of fault having to be proven". Its explanation still defines strict liability as not needing proof of fault. This is from the fire-haze saved copy (OCR text, so "danlatau" means "dan/atau"):
  - Quote [record] «bertanggung jawab mutlak atas kerugian yang terjadi dari usaha danlatau kegiatannya» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/prevention/src/uu6-2023/text.txt`
  - The explanation of Art. 88 in UU 6/2023 (OCR: "nrgi" means "rugi"):
  - Quote [record] «adalah unsur kesalahan tidak perlu dibuktikan oleh pihak penggugat sebagai dasar pembayaran ganti nrgi» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/prevention/src/uu6-2023/text.txt`
    - English: "means the element of fault need not be proven by the claimant as the basis for paying compensation."
- Permit holders are responsible for fire on their land, wherever it starts (PP 4/2001 Art. 18; Forestry Law Art. 49; both quoted in 1.4).

**Burned concession land.** Permen LHK P.77/2015 (section 4.3).

**What this means for the pages.**
- The law makes holders responsible for fire on their land, and that is a legal fact.
- Satellites cannot tell who lit a fire.
- The forest case reports where and what, never who.

---

## 7. Datasets

| Dataset | Provider, version | Years | Resolution | Licence (quoted) | Access and size | Used by fire-haze? |
|---|---|---|---|---|---|---|
| **Forest loss due to fire (GLAD)** | University of Maryland GLAD, 2001–25 release (Tyukavina et al. 2022) | 2001–2025 | 30 m (0.00025°) | «CC by 4.0» (GFW metadata) | GeoTIFF continental mosaics; SEA-AUS: 1.0 GB (certainty) + 640 MB (year); also in Earth Engine | No (named in its recovery research only) |
| **Tree-cover loss (Hansen GFC)** | UMD/Google, v1.13 | 2001–2025 | 30 m | «Creative Commons Attribution 4.0» | 10° tiles (loss year about 381 MB for the study tiles, per fire-haze's research) | Named in D-F8; not used in checks |
| **Drivers of tree-cover loss** | WRI and Google DeepMind (Sims et al. 2025) | 2001–2024 (GFW now says 2001–2025) | 1 km | «CC by 4.0» | GFW map layer; country totals via Our World in Data CSV (saved) | No |
| **JRC Tropical Moist Forest** | EC JRC, v1_2025 | 1990–2025 | 30 m | «All data are provided free of charge, without restriction of use.» | Annual change about 327 MB per year for the study tiles (fire-haze research); Earth Engine | Yes (sensitivity in RE-P1 to RE-P3) |
| **MODIS burned area MCD64A1** | NASA LP DAAC, v061 | Nov 2000 to present (Aug 2026) | 500 m, monthly | NASA: «licensed as Creative Commons Zero (CC0)» | About 4.6 GB for the study tiles (fire-haze research) | Yes (RE-G2, RE-P1 to RE-P6, TN-1) |
| **VIIRS burned area VNP64A1** | NASA LP DAAC, v002 | Mar 2012 to present | 500 m, monthly | CC0 (same policy) | Suomi NPP delivery ends 2 Nov 2026 | Named in D-F8 |
| **Active fires (FIRMS)** | NASA LANCE: VIIRS (Suomi NPP from 2012; NOAA-20 from 2020; NOAA-21 from 2024) and MODIS | 2000/2012 to now | 375 m (VIIRS), 1 km (MODIS) | «NASA promotes full and open sharing of data» | FIRMS archive download | Yes (the case's fire record) |
| **Fire_cci MODIS burned area** | ESA CCI, FireCCI51 | 2001–2022 | 250 m | «may be used by any user for any purpose» | CEDA, 57 GB global (all tiles); Asia tile smaller | No |
| **Fire_cci Sentinel-3 burned area** | ESA CCI, FireCCIS311 | 2019–2024 | 300 m | same terms | CEDA | No |
| **Sentinel-2 burned area 2019–2024** | Gaveau, Descals & Salim 2026, Zenodo v2 | 2019–2024 | 20 m, months burned per year | «cc-by-4.0» (Zenodo) | 104 MB | Yes (RE-G1, TN-1, TN-2) |
| **Sentinel-2 burned area 2019** | Gaveau et al. 2021, Zenodo | 2019 | 20 m polygons | «cc-by-4.0» | 73 MB | Yes (RE-G3, PP-4a) |
| **MapBiomas Indonesia** (land cover C5, Fire C2) | MapBiomas Indonesia | Land cover 1990–2025; fire 2000–2024 | 30 m | «openly accessible, under the Creative Commons CC-BY-SA license» | Public bucket | Yes (statistics only, share-alike) |
| **Oil palm extent and planting year** | Descals et al. 2024, Zenodo v1.2 | Extent 2021; planting year 1990–2021 | 10 m (extent), 30 m (year) | «cc-by-4.0» | 304 MB | Yes (extent, TN-1); planting year not used |
| **Global Fire Atlas** | Andela et al., update v20260408 | 2002 to Feb 2026 | 500 m; ignition points and perimeters | «cc-by-4.0» | 8.0 GB | Yes (PP-3, PP-4b) |
| **GFED5 burned area** | Chen et al., Zenodo v0.1 | 2001–2020 (1997–2000 coarse) | 0.25°; includes a "Defo" (deforestation burning) layer | «cc-by-4.0» | 266 MB | Yes (AN-4b, reported separately) |
| **RADD forest-disturbance alerts** | Wageningen University (on GFW) | 2020 onwards in Indonesia (forest-watch holds v20260823) | 10 m, with dates | CC BY 4.0 (forest-watch README) | In the forest-watch backup bucket; a fresh pull uses the owner's existing GFW key | No (forest-watch case) |
| **Official burned area (SiPongi)** | Forestry Ministry | 2015 to Jul 2026, by province | Table | "wajib mencantumkan sumber: SIPONGI KEMENHUT" ("the source must be cited", fire-haze tenure report) | Web tables | Context only |
| **Nusantara Atlas burn scars** | TheTreeMap | 2019–2026, monthly | 20 m | No open licence: subscription end-user licence | Viewing only | No |

**Quotes behind the table**
- Quote [saved] «Global 30m forest cover loss map (Hansen et al 2013) for 2001-2019 (updated to include 2020-2025) is disaggregated into forest loss due to fire vs. other disturbance drivers.» `glad_fire_gfl`
- Quote [saved] «Pixel size is 0.00025 x 0.00025 degree.» `glad_fire_gfl`
- Quote [saved] «SEA-AUS_fire_forest_loss_2001-25.tif 2026-02-27 21:57 1.0G» `glad_fire_gfl_listing`
- Quote [saved] «SEA-AUS_fire_forest_loss_2001-25_annual.tif 2026-02-27 21:57 640M» `glad_fire_gfl_listing`
- Quote [saved] «[CC by 4.0](https://creativecommons.org/licenses/by/4.0/)» `gfw_meta_fire_loss`
- Quote [saved] «The data were generated using global Landsat-based annual change detection metrics for 2001-2025» `gfw_meta_fire_loss`
- Quote [saved] «this data only maps the first stand replacing forest disturbance for each pixel between 2001 and 2025» `gfw_meta_fire_loss`
- Quote [saved] «Global Forest Change 2000-2025» `hansen_gfc_v113`
- Quote [saved] «This work is licensed under a Creative Commons Attribution 4.0 International License.» `hansen_gfc_v113`
- Quote [saved] «0.01 x 0.01 degree (approximately 1 km at the equator)» `gfw_meta_drivers`
- Quote [saved] «we developed a 1 km resolution, global map of the dominant drivers of forest loss from 2001 to 2022 with seven classes» `sims2025_s2`
- Quote [saved] «Sims et al. 2025 classifies the dominant driver at 1 km resolution from 2001-2024.» `owid_wildfire_loss`
- Quote [saved] «All data are provided free of charge, without restriction of use.» `jrc_tmf_data`
- Quote [saved] «Annual change collection (1990-2025)» `jrc_tmf_data`
- Quote [saved] «derived from Landsat images at 30m» `jrc_tmf_data`
- Quote [saved] «Spatial Resolution 500 Meters x 500 Meters» `lpdaac_mcd64a1`
- Quote [saved] «Temporal Extent 2000-11-01 to Present» `lpdaac_mcd64a1`
- Quote [saved] «Unless the content is marked with a use restriction or license, data provided from a NASA-led mission are licensed as Creative Commons Zero (CC0).» `lpdaac_policy`
- Quote [saved] «Temporal Extent 2012-03-01 to Present» `lpdaac_vnp64a1`
- Quote [saved] «will cease on November 2, 2026» `lpdaac_vnp64a1`
- Quote [saved] «NASA promotes full and open sharing of data and and we encourage publication of imagery from FIRMS» `firms_faq`
- Quote [saved] «For MODIS the pixel is approximately 1 km and for VIIRS the pixel is approximately 375 m.» `firms_faq`
- Quote [saved] «It is not recommended to use active fire locations to estimate burned area» `firms_faq`
- Quote [saved] «at 250m resolution for the period 2001-2020» `ceda_firecci51`
- Quote [saved] «has later been periodically extended to include 2018 to 2022» `ceda_firecci51`
- Quote [saved] «Dataset Size: 1.68K Files | 57GB» `ceda_firecci51`
- Quote [saved] «is available for the years 2019 to 2024» `ceda_firecciS311`
- Quote [saved] «The CCI datasets held on the CCI Open Data Portal may be used by any user for any purpose, with the following terms and conditions» `esacci_fire_terms`
- Quote [saved] «a value of 1 indicates the pixel was detected as burned once (i.e. in one month)» `zenodo_gaveau2026`
- Quote [saved] «cc-by-4.0» `zenodo_gaveau2026`
- Quote [saved] «2019 burned area map for Indonesia using Sentinel-2 data» `zenodo_gaveau2021`
- Quote [saved] «a 30-m oil palm planting year layer from 1990 to 2021» `zenodo_descals2024`
- Quote [saved] «The timeseries is extended to cover the period 2002 to February 2026.» `zenodo_gfa`
- Quote [saved] «Defo: deforestation burning» `zenodo_gfed5`
- Quote [saved] «MapBiomas Indonesia products are openly accessible, under the Creative Commons CC-BY-SA license.» `mapbiomas_id_terms`
- MODIS end of life, from the fire-haze research:
  - Quote [record] «In late 2026/early 2027, the Terra and Aqua platforms ... will begin shutting down operations» `~/Documents/MyWork/Demo/demo-lab/cases/fire-haze/data/research-2026-10-18/pinpoint/REPORT.md`

**Not obtained**
- **GLAD fire-loss totals for Indonesia.** The Global Forest Watch query service needs an API key. The owner has one in `.env` for the forest-watch case, but it was not used, per this task's rules. The rasters are too large to download here.
- **The GFW drivers dataset itself.** We used its country totals as published by Our World in Data.

---

## 8. Candidate checks for Q4

The owner sets the marks. The figures below are proposals.
- Statistics follow fire-haze's D-F12: a block bootstrap over the 0.25° cells, 2,000 resamples, a fixed seed, and Holm correction across KF-1 to KF-4.
- Run on the research VM.
- Area: the fire-haze study area (1,539 cells) as the primary scope, so the numbers reconcile with fire-haze. National as a second scope, since the forest case is national.

**Seen before this note** (no check can claim to be blind to these):
- the national drivers series in 3.2;
- fire-haze's RE-P1 and RE-P4 descriptive tables (1.3);
- the literature values above.

### KF-1. How much forest loss is fire-caused, and did recent drought seasons lose less forest to fire?

**What it tests**
- The share of forest loss that fire caused, per loss year.
- Whether 2019 and 2023 lost far less forest to fire than 2015. This is the candidate hopeful fact.

**Data**
- GLAD fire-loss, codes 3+4. Code 2 (low certainty) as a sensitivity.
- Hansen v1.13 loss year.
- Natural forest at the start of each season: JRC TMF undisturbed or degraded at the end of the year before. This leaves out plantations.
- PEATGRIDS for peat or mineral soil.

**Design**
- Fire-caused natural-forest loss F, per season. Pool loss year s with s+1, because of the loss-year lag.
- Seasons: 2015, 2019, 2023, plus 2026 when 2026 loss data exist.

**Pass-mark idea**
- (a) F(2015+2016) is at least 2 times F(2019+2020) **and** at least 2 times F(2023+2024), with the lower bounds of both ratios above 1.5.
- (b) Report the share F ÷ all natural-forest loss for every year, as a measurement.

**Why**
- The drivers series (6.3 and 8.4 times) and Gaveau 2026 say "yes".
- GLAD counts fire-caused loss that was later planted, which the drivers map does not. So the drop could be smaller on GLAD.

**What could mislead**
- GLAD is calibrated to a sample estimate for all of South and Southeast Asia plus Australia, not to Indonesia.
- Only a pixel's first loss in 2001–2025 is counted: forest that regrew and burned again is missed.
- Smoke and cloud gaps.
- The drivers result was already seen, so (a) is not blind. The owner may prefer to make KF-1 a measurement.

### KF-2. Which comes first: canopy loss or fire? (dated pairs, 2020–2026)

**What it tests**
- For forest-loss events with fire nearby, whether the fire came before the canopy loss (fire as the clearing agent, or as the killer) or after (burning cleared land or debris).
- Whether that balance differs between drought seasons and other years.

**Data**
- RADD radar alerts (10 m, dated, CC BY 4.0). The forest-watch case already clusters them into disturbance events (v20260823, 2020-01-01 to 2026-08-19). Covering the 2026 season needs a fresh pull with the owner's key, which is the owner's call.
- The fire-haze VIIRS record: Suomi NPP to 31 October 2026, and NOAA-20 after gate C-1.
- Gaveau 2026 Sentinel-2 burned area (2019–2024) to confirm burning.

**Design**
- Take each RADD event of at least 1 ha in the study area.
- Find the first VIIRS detection within 375 m of the event, from 180 days before to 180 days after its first alert.
- Classify the event:
  - fire first: the detection comes 14 days or more before the alert;
  - together: within 14 days either way;
  - clearing first: the detection comes 14 days or more after the alert;
  - no fire.
- Drought seasons as fire-haze defines them (2019, 2023, 2026). RADD starts in 2020, so here that means 2023 and 2026, against 2020–2022. Report 2024 and 2025 separately.

**Pass-mark idea**
- "Fire follows clearing in ordinary years" if, in 2020–2022, clearing-first is at least fire-first.
- "Fire comes first in drought" if, in 2023 and 2026 pooled, fire-first is greater than clearing-first, and the difference in share between the two periods is at least 15 points with its interval above 0.

**Why**
- Radar sees through smoke and dates canopy loss within weeks. That avoids the loss-year lag.
- Reiche 2018 found fire-first dominant even in a wet period (64%), so the "ordinary years" half may well fail. Either result is informative.

**What could mislead**
- RADD covers only primary humid forest, so degraded land and scrub are left out.
- Alert dates lag the event.
- VIIRS misses small, smouldering and smoke-covered fires.
- A 375 m detection set against a 10 m event.
- Trees killed by peat fire can die months later.
- None of this says who lit a fire.

### KF-3. What did forest killed by fire in 2015 become, compared with matched forest?

**What it tests**
- Whether fire-killed forest is planted more often than comparable forest that did not burn ("fire opens the way").
- Whether it is planted less often than forest cleared without fire ("most planting follows direct clearing").

**Data**
- Exposure: GLAD fire-loss in loss years 2015–2016 on TMF natural forest at the end of 2014.
- Comparison A: matched forest still standing at the end of 2016, in the same 0.25° cell, the same soil (PEATGRIDS) and the same 1-km band of distance from the forest edge.
- Comparison B: non-fire Hansen loss in 2015–2016.
- Outcomes:
  - oil palm planted in 2016–2021 (Descals planting year, plus the 2021 extent);
  - oil palm, pulpwood or farm in 2025 (MapBiomas C5; statistics only);
  - TMF regrowth in 2025 (description only).

**Pass-mark idea**
- (a) Planted by 2021: burned against A, risk ratio at least 3 (lower bound above 2).
- (b) Planted by 2021: burned against B, ratio at most 0.5 (upper bound below 0.75).
- Report the full fate table for 2025.

**Why**
- It answers "what burned forest becomes" with a comparison, not a bare share.
- It does not repeat RE-P1, which compares *peat with mineral soil* for "back to forest" and is set aside.

**What could mislead**
- GLAD's least certain area is exactly Sumatra, where cleared-then-burned land may be mapped as fire-caused. That would inflate (a) and deflate (b).
- Planting-year error is about 2.65 years. Young palms are hard to see. Smallholder palms are under-mapped.
- Only 5 years have passed by 2021. Use 2025 for the longer view.
- Association, not cause. Ownership is never inferred.

### KF-4. "80% of burned land becomes plantation" (BNPB, 18 September 2019): how close is it?

**What it tests:** the share of land burned in 2019 that was plantation or farm a few years later.

**Data**
- 2019 Sentinel-2 burned area (the 2019 layer of Gaveau 2026, to match fire-haze RE-G1 and TN-1).
- MapBiomas C5 for 2018 (before) and 2024–2025 (after).
- Descals oil palm (2021 extent; planting year 2020–2021).

**Design**
- Population: land burned in 2019 that was neither plantation nor farm in 2018.
- Outcomes:
  - narrow: oil palm or pulpwood by 2025;
  - broad: any plantation or farm by 2025.
- Report nationally and by island. Report the forest-in-2018 subset separately.

**Reading rule, fixed now**
- "Consistent with the statement" if the 95% interval of the broad share includes 80%.
- "Well below" if its upper bound is under 60%.
- Otherwise "below, but not far".

**Why**
- It is a widely repeated official figure, and it can be tested with open data without naming anyone.
- The literature suggests the true share is lower: 41–64% agriculture for burned peat forest (Vetrita), 48% plantation in Jambi (Prasetyo), and 15–30% oil palm, pulpwood or farm in fire-haze's descriptive tables.

**What could mislead**
- The statement may have meant particular places, or "plantation" in a broad sense.
- Shrub and young plantation are confused, and MapBiomas class accuracy is about 75–77%, per fire-haze's research.
- The Sentinel-2 map misses about a third of burned area.
- 2019–2025 is six years.

---

## 9. How the two cases divide question 4

| Part of the question | Fire-haze case | Forest case |
|---|---|---|
| Where fires fall by land type and tenure | Answers it (TN-1 to TN-3) | Links to it; does not redo it |
| Does burned land recover, and how soon does it burn again? | Answers it (RE; no own claims since RE-G2 failed) | Cites the literature and fire-haze's sentence; no own recovery claim unless a new gate passes |
| Where fires start (canals, roads) | PP-3, PP-4 | Not covered |
| How much forest loss is fire-caused | Not covered | KF-1 |
| Fire before or after clearing | Not covered | KF-2 |
| What fire-killed forest becomes (land use) | Description only, set aside | KF-3, KF-4 |

**Shared inputs.** These should be the same files and conventions, so the numbers reconcile:
- the VIIRS record, MCD64A1, Sentinel-2 burned area, MapBiomas, TMF, Descals and PEATGRIDS;
- the 1,539 cells, the block bootstrap, the seed and the D-F13 wording.

**Publication**
- While fire-haze waits for BPGMN, the forest page can show its own KF results and the literature.
- It must not show fire-haze's results.

**Coordination inside the forest case**
- The causes note (Q3) also uses Austin 2019, Gaveau 2022 and the drivers map. The fire share must be one number across Q3 and Q4.
- Q8, on catching clearing as it happens, uses RADD. KF-2 should use the same event clusters.

---

## 10. Risks and sensitivities

1. **Definition.**
   - "Fire-driven loss" means three different things (3.1), from 7% to about 25% in the same years.
   - Every figure on the page must carry its definition.
2. **Loss-year lag.** Late-season fire loss lands in the next year. Pair years, or the 2015 story becomes a 2016 story.
3. **Forest map.**
   - On the same 2015 burns, MapBiomas says 10.7% was forest and TMF says 28.2%. Recovery shares also flip with the map (1.3).
   - Choose one map before computing, and report the other as a sensitivity.
4. **Burned-area omission.** MODIS finds 38–48% of Indonesian burned area. Sentinel-2 misses about 35%. Hotspots are not burned area.
5. **Plantations count as tree cover.** Pulpwood harvest and plantation fires inflate "loss". Mask to natural forest.
6. **Attribution.**
   - "Planted after a fire" does not mean "burned in order to plant".
   - The no-accusation rule and fire-haze's D-F13 wording apply.
   - Never name a company or village. Some sources make claims about actors or name companies, for example Prasetyo's abstract and TheTreeMap's company case posts (seen in the causes note's saved copies). None of that goes on the page.
7. **Licences.**
   - MapBiomas is share-alike: publish statistics only.
   - Nusantara Atlas is not open: short quotes only.
   - GFW's concession layers are view-only.
   - The ministry's map service must be reported by 22 April 2027 if used.
8. **The publication hold** on fire-haze results (BPGMN).
9. **Satellite endings.**
   - Suomi NPP stops on 2 November 2026: KF-2 needs the NOAA-20/21 switch (fire-haze gate C-1).
   - MCD64A1 and the Global Fire Atlas end with MODIS in late 2026 or early 2027.
10. **Scope.**
    - Papua matters in 2026: South Papua had the largest burned area. Much of it is savanna, where fire is recurrent.
    - Do not mix savanna burning into "forest fire" figures.
11. **Sensitive statements.**
    - BNPB's 80% is a government statement: quote it, test it, do not judge the person.
    - WRI's 2017 blog line about fires set to drive people away in land conflicts is not used.
12. **Recovery.** If the forest case wants its own recovery claim, it needs its own gate. Without one it must stay with "other researchers' work", as fire-haze does.

---

## 11. Open questions

1. **GLAD fire-loss for Indonesia.** Run it on the VM (about 1.6 GB of Southeast Asia rasters). Alternatively the owner may allow the GFW query service with the existing key.
2. **WRI's "450,000 ha in 2015/16"** (cited by Gaveau et al. 2026). Find the WRI chart or data behind it.
3. **Gaveau et al. 2026's 122,164 ha.** Is it 2019–2024 (abstract and results) or "in both 2019 and 2023" (discussion)? Ask the authors, or read their spreadsheet (`NRT_Monthly_BA_2019-2024.xlsx` on Zenodo).
4. **Vetrita & Cochrane's period.** Is it forest standing in 2007 that burned in 2008–2015? Fire-haze's report says 2001–2007. Settle it, and correct the fire-haze report if needed.
5. **The basis of BNPB's 80%.** Is there a BNPB or KLHK document?
6. **Permen LHK P.77/2015.** Is it still in force, or replaced (for example by the 2021 forestry regulations)? What happened to burned concession areas taken over in 2015–2016?
7. **UU 32/2009 Art. 108.** Did UU 6/2023 change it? Fire-haze's copy of UU 6/2023 can settle this.
8. **A shared forest definition** for the whole forest case (TMF, Hansen at 30% canopy, MapBiomas or the ministry's map). Q1 to Q3 must agree on it.
9. **RADD for 2026.** It needs a fresh pull with the owner's GFW key. If the owner prefers not, KF-2 stops at August 2026.
10. **Sources not obtained:**
    - Dennis et al. 2005, "Fire, people and pixels": abstract withheld by the publisher.
    - Prasetyo et al. 2016: full text returned 403.
    - Sims et al. 2025: the full text is behind IOP's captcha.
    - Page et al. 2002: only the abstract, which does not hold the "5 million ha of forest" figure.
11. **The 1997/98 split** of forest and non-forest rests on 1999 estimates (ADB, revised by Tacconi). There is no satellite map of the same quality as today's.
12. **Keeping the saved copies.** Copy the scratch folder to `gs://raw-data-open-study` if the quote check must run again.

---

## 12. Sources

| Source | Address | Saved folder | Label |
|---|---|---|---|
| Tyukavina et al. 2022, Frontiers in Remote Sensing 3:825190 | https://www.frontiersin.org/articles/10.3389/frsen.2022.825190/pdf | `tyukavina2022` | [saved] |
| GLAD, Global forest loss due to fire, dataset page | https://glad.umd.edu/dataset/Fire_GFL/ | `glad_fire_gfl` | [saved] |
| GLAD fire-loss file listing | https://glad.umd.edu/users/Alexandra/Fire_GFL_data/2001-25/ | `glad_fire_gfl_listing` | [saved] |
| GFW metadata, umd_tree_cover_loss_from_fires | https://data-api.globalforestwatch.org/dataset/umd_tree_cover_loss_from_fires | `gfw_meta_fire_loss` | [saved] |
| GFW metadata, wri_google_tree_cover_loss_drivers | https://data-api.globalforestwatch.org/dataset/wri_google_tree_cover_loss_drivers | `gfw_meta_drivers` | [saved] |
| Our World in Data, tree cover loss from wildfires (CSV and metadata) | https://ourworldindata.org/grapher/tree-cover-loss-from-wildfires | `owid_wildfire_loss` | [saved] |
| Our World in Data, tree cover loss by dominant driver (CSV) | https://ourworldindata.org/grapher/tree-cover-loss-by-dominant-driver | `owid_tcl_by_driver` | [saved], [calc] |
| Sims et al. 2025, Environmental Research Letters, doi:10.1088/1748-9326/add606 (abstract) | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1088/1748-9326/add606 | `sims2025_s2` | [saved] |
| van Wees et al. 2021, Global Change Biology 27:2377 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8251961/fullTextXML | `vanwees2021_epmc` | [saved] |
| Noojipady et al. 2017, Earth System Dynamics 8:749 | https://esd.copernicus.org/articles/8/749/2017/esd-8-749-2017.pdf | `noojipady2017` | [saved] |
| Reiche et al. 2018, Remote Sensing 10:777 (Wayback) | http://web.archive.org/web/20200818222209id_/https://www.mdpi.com/2072-4292/10/5/777/htm | `reiche2018_wb` | [saved] |
| Adrianto et al. 2019, Forests 10:889 (Wayback) | http://web.archive.org/web/20200215063647id_/https://www.mdpi.com/1999-4907/10/10/889/htm | `adrianto2019_wb` | [saved] |
| Adrianto et al. 2020, Remote Sensing 12:3 (Wayback) | http://web.archive.org/web/20201129014105id_/https://www.mdpi.com/2072-4292/12/1/3/htm | `adrianto2020_wb` | [saved] |
| Austin et al. 2019, ERL 14:024007 | https://iopscience.iop.org/article/10.1088/1748-9326/aaf6db/pdf | `austin2019` | [saved] |
| Gaveau et al. 2014, Scientific Reports 4:6112 | https://www.nature.com/articles/srep06112.pdf | `gaveau2014` | [saved] |
| Gaveau et al. 2016, Scientific Reports 6:32017 | https://www.nature.com/articles/srep32017.pdf | `gaveau2016` | [saved] |
| Gaveau et al. 2019, Conservation Letters, doi:10.1111/conl.12622 | https://www.cifor-icraf.org/publications/pdf_files/articles/AGaveau1901.pdf | `gaveau2019_borneo` | [saved] |
| Gaveau et al. 2021, ESSD 13:5353 | https://essd.copernicus.org/articles/13/5353/2021/essd-13-5353-2021.pdf | `gaveau2021essd` | [saved] |
| Gaveau et al. 2022, PLOS ONE 17:e0266178 | https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0266178&type=printable | `gaveau2022plos` | [saved] |
| Gaveau, Descals & Salim 2026, PLOS ONE 21:e0331831 | https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0331831&type=printable | `gaveau2026plos` | [saved] |
| Nikonovas et al. 2020, Communications Earth & Environment 1:65 | https://www.nature.com/articles/s43247-020-00069-4.pdf | `nikonovas2020` | [saved] |
| Miettinen et al. 2017, Environmental Management 60:747 (abstract) | Europe PMC search, DOI:10.1007/s00267-017-0911-7 | `miettinen2017_epmc` | [saved] |
| Langner et al. 2007, Global Change Biology (abstract) | Europe PMC search, DOI:10.1111/j.1365-2486.2007.01442.x | `langner2007_epmc` | [saved] |
| Lohberger et al. 2018, Global Change Biology (abstract) | Europe PMC search, DOI:10.1111/gcb.13841 | `lohberger2018_epmc` | [saved] |
| Siegert et al. 2001, Nature, doi:10.1038/35106547 (abstract) | https://www.nature.com/articles/35106547 | `siegert2001` | [saved] |
| Page et al. 2002, Nature 420:61 (abstract) | https://www.nature.com/articles/nature01131 | `page2002` | [saved] |
| Tacconi 2003, CIFOR Occasional Paper 38 | https://www.cifor-icraf.org/publications/pdf_files/OccPapers/OP-038.pdf | `tacconi2003` | [saved] |
| Hoscilo et al. 2011, Int. J. Wildland Fire 20:578 (abstract) | https://api.openalex.org/works/doi:10.1071/WF10029 | `hoscilo2011_oa` | [saved] |
| Vetrita & Cochrane 2020, Remote Sensing 12:5 (Wayback) | http://web.archive.org/web/20210223041801id_/https://www.mdpi.com/2072-4292/12/1/5/htm | `vetrita2020_wb` | [saved] |
| Purnomo et al. 2019, Journal of Land Use Science 14(1), doi:10.1080/1747423X.2019.1614686 (Wayback) | http://web.archive.org/web/20231208034526id_/https://www.tandfonline.com/doi/full/10.1080/1747423X.2019.1614686 | `purnomo2019_wb` | [saved] |
| Prasetyo et al. 2016, Procedia Environmental Sciences 33:450 (abstract) | https://api.openalex.org/works/doi:10.1016/j.proenv.2016.03.096 | `prasetyo2016_oa` | [saved] |
| Sloan et al. 2017, Global Environmental Change 47:95 (abstract) | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.gloenvcha.2017.10.001 | `sloan2017_s2` | [saved] |
| Sloan et al. 2022, Communications Earth & Environment 3:207 | https://www.nature.com/articles/s43247-022-00522-6.pdf | `sloan2022` | [saved] |
| Edwards et al. 2020, World Development 127:104717 (abstract) | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.worlddev.2019.104717 | `edwards2020_s2` | [saved] |
| Vancutsem et al. 2021, Science Advances 7:eabe1603 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7935368/fullTextXML | `vancutsem2021_epmc` | [saved] |
| Adinugroho et al. 2022, Sustainability 14:6964 (Wayback) | http://web.archive.org/web/20220615074214id_/https://www.mdpi.com/2071-1050/14/12/6964/htm | `adinugroho2022_wb` | [saved] |
| Harrison et al. 2024, PNAS 121:e2307216121 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11047076/fullTextXML | `harrison2024_epmc` | [saved] |
| Kompas, "BNPB: 80 Persen Lahan Terbakar Berubah Jadi Lahan Perkebunan", 18 Sep 2019 | https://nasional.kompas.com/read/2019/09/18/09532771/bnpb-80-persen-lahan-terbakar-berubah-jadi-lahan-perkebunan | `kompas_bnpb_80pct_2019` | [saved] |
| GFW blog, "Exploring Indonesia's Long and Complicated History of Forest Fires", 2 Feb 2017 | https://www.globalforestwatch.org/blog/forest-insights/indonesias-fire-history-provides-insights-to-prevent-future-fires/ | `gfw_blog_idn_fire_history` | [saved] |
| WRI, "The Latest Data Confirms: Forest Fires Are Getting Worse" | https://www.wri.org/insights/global-trends-forest-fires | `wri_fires_getting_worse` | [saved] |
| WRI Forest Pulse, 2025 data (updated 29 Apr 2026) | https://gfr.wri.org/latest-analysis-deforestation-trends | `wri_gfr_2025` | [saved] |
| WRI Forest Pulse, 2024 data (Wayback, 5 Aug 2025) | http://web.archive.org/web/20250805002406id_/https://gfr.wri.org/latest-analysis-deforestation-trends | `wri_gfr_2024data_wb` | [saved] |
| TheTreeMap, "Indonesia's 2026 fires", 21 Oct 2026 | https://nusantara-atlas.org/indonesias-2026-fires-1-9-million-hectares-affected-by-fire-through-september/ | `tta_2026_fires` | [saved] |
| TheTreeMap, "Indonesia's Primary Forest Loss slows in 2024", 30 Jun 2025 | https://nusantara-atlas.org/indonesias-primary-forest-loss-slows-in-2024/ | `tta_2024_loss` | [saved] |
| TheTreeMap, terms pages | https://nusantara-atlas.org/terms-of-use/ ; https://nusantara-atlas.org/privacy-policy-and-terms-of-use/ | `tta_terms`, `tta_terms_main` | [saved] |
| UU 32/2009 (BPK) | https://peraturan.bpk.go.id/Download/28100/UU%20Nomor%2032%20Tahun%202009.pdf | `uu32_2009` | [saved] |
| UU 39/2014 (BPK) | https://peraturan.bpk.go.id/Download/28143/UU%20Nomor%2039%20Tahun%202014.pdf | `uu39_2014` | [saved] |
| Permen LHK P.77/MENLHK-SETJEN/2015 (BN 2016 No. 86) | https://peraturan.go.id/files/bn86-2016.pdf | `permenlhk_p77_2015` | [saved] |
| LP DAAC MCD64A1 v061 | https://lpdaac.usgs.gov/products/mcd64a1v061/ | `lpdaac_mcd64a1` | [saved] |
| LP DAAC VNP64A1 v002 | https://lpdaac.usgs.gov/products/vnp64a1v002/ | `lpdaac_vnp64a1` | [saved] |
| LP DAAC data citation and policies | https://lpdaac.usgs.gov/data/data-citation-and-policies/ | `lpdaac_policy` | [saved] |
| NASA FIRMS FAQ | https://www.earthdata.nasa.gov/data/tools/firms/faq | `firms_faq` | [saved] |
| CEDA, Fire_cci MODIS v5.1 | https://catalogue.ceda.ac.uk/uuid/58f00d8814064b79a0c49662ad3af537 | `ceda_firecci51` | [saved] |
| CEDA, Fire_cci Sentinel-3 v1.1 | https://catalogue.ceda.ac.uk/uuid/d441079fc77f49fabeb41330612b252f | `ceda_firecciS311` | [saved] |
| ESA CCI Fire terms and conditions | https://artefacts.ceda.ac.uk/licences/specific_licences/esacci_fire_terms_and_conditions.pdf | `esacci_fire_terms` | [saved] |
| JRC TMF data page | https://forobs.jrc.ec.europa.eu/TMF/data | `jrc_tmf_data` | [saved] |
| Hansen GFC v1.13 download page | https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/download.html | `hansen_gfc_v113` | [saved] |
| Zenodo 19104282 (Gaveau, Descals & Salim burned area) | https://zenodo.org/api/records/19104282 | `zenodo_gaveau2026` | [saved] |
| Zenodo 4551243 (Gaveau et al. 2021 burned area) | https://zenodo.org/api/records/4551243 | `zenodo_gaveau2021` | [saved] |
| Zenodo 13379129 (Descals et al. 2024 oil palm) | https://zenodo.org/api/records/13379129 | `zenodo_descals2024` | [saved] |
| Zenodo 17669692 (Global Fire Atlas v20260408) | https://zenodo.org/api/records/17669692 | `zenodo_gfa` | [saved] |
| Zenodo 7668424 (GFED5 burned area) | https://zenodo.org/api/records/7668424 | `zenodo_gfed5` | [saved] |
| MapBiomas Indonesia terms of use | https://landy.mapbiomas.id/en/termsofuse | `mapbiomas_id_terms` | [saved] |
| Fire-haze spec, checks, measurements, context facts, research reports, story, claims.js | `cases/fire-haze/...`, `docs/fire-haze/story.md` | (repo) | [record] |
