**Verdict: major revision.** The satellite river and forest watch promises a weekly, risk-ranked view that free satellite data cannot deliver on rivers of the likely pilot size in the rainy season, and its checks would not reveal the shortfall.

*Remote-sensing review (radar and optical monitoring of rivers, floods and forests in the humid tropics) of `docs/flood-proposal/proposal.md`, draft of 6 October 2026. The watch is one of the two things the proposal says set it apart; the forecasting chain itself is plausible.*

**My three most important points**

1. **"Every week" cannot be delivered, and the watch is not tested in either trial season (critical).** In the rainy season, clear optical views come about once a month or less. ESA's Sentinel-1 plan gives most of Indonesia one radar look every 12 days. Radar at about 20 m resolution cannot separate dry sandbars from water or see single houses. The first watch reports are due in January 2028, after Viet Nam's trial season and halfway through Indonesia's.
2. **"Ranked by how much it could raise flood risk" has no working basis (critical).** A river's width in an image mostly reflects that day's water level, not its channel. Satellites cannot see the river bed, which decides how much water a channel carries, so "old channel versus new channel" runs rest on guessed depths. The ranking also counts "the people living downstream", but a narrowing or blockage raises water levels upstream of itself.
3. **Satellite accuracy is overstated, and the checks would not catch failure (major).** The flood-map score of 87.3% is one of the best of twelve test cases, and it measures agreement with an expert's reading of the same radar image. The same report rated the radar map of normal river water in that very case as poor. Changes are to be checked only where the watch flagged one, and against changes the team plants itself. Neither test measures what the watch misses.

---

## How I checked

- I read the whole proposal, then checked the remote-sensing claims against primary sources on 6 October 2026. I opened them myself:
  - ESA's Sentinel-1 mission and product pages, and ESA's observation-scenario map.
  - Wagner et al. (2026), from the open copy at TU Wien.
  - The GFM 2025 quality report (PDF).
  - Hagenbeek et al. (2026) and Feng et al. (2022), full text.
  - The Crossref abstracts of Tha et al. (2022), Gruel & Latrubesse (2021), Hackney et al. (2021), Li et al. (2024) and Hawker et al. (2022).
  - The FABDEM evaluation for the Philippines.
  - The Global Forest Watch metadata for RADD, the WUR RADD page and JAXA's JJ-FAST page.
  - The Hansen v1.13 download page, NASA's notes on SSMIS and IMERG, the ASF pages on NISAR, and BIG's DEMNAS page.
- Where I did not reopen a source, I cite the team's own checker notes in `research/checkers/` (by quote ID and the URL recorded there).
- **Blocked:** ScienceDirect returned HTTP 403 for an article on acacia plantations in Thừa Thiên Huế (doi:10.1016/j.tfp.2023.100405). I did not try to get round the block.
- **Not done:** I started counting the actual Sentinel-1 and Sentinel-2 acquisitions over three likely river sites (Thu Bon, Tamiang, Citarum) from the public catalogue. That query was stopped at the user's request and I did not rerun it. The revisit statements below therefore rest on ESA's published plan and the cited papers. The authors should make this count themselves (see "What validation would convince me").

## Direct answers to the questions in my brief

- **Is "every week" realistic in the rainy season?** No.
  - **Optical:** Sentinel-2 and Landsat are mostly blind under monsoon cloud. The proposal's own source counts five Sentinel-2 images in six months on the Chao Phraya.
  - **Radar:** Sentinel-1 is the only sensor that could look weekly. ESA's plan gives most of Indonesia a look about every 12 days, and only strips of the region get 6 days.
  - **What changes:** in the wet season, the week-to-week change in a channel is mainly the water level, not the channel.
- **Is anything promised that the data cannot deliver at the likely widths?** Yes:
  - width changes on reaches narrower than about 60 to 100 m;
  - sandbars in the rainy season (they are under water, and in radar dry sand looks like water);
  - single buildings on the banks (below the resolution of free imagery);
  - sand-mining barges on narrow rivers;
  - weekly radar forest alerts for the Viet Nam basin (RADD does not cover Viet Nam);
  - flood depths from a "corrected" elevation model that is still metres off;
  - flood arrival times checked by radar snapshots.
- **Are the limits stated honestly?** Partly.
  - **Candid:** Sections 11 and 12 admit cloud, the 90 m Landsat limit and the invisible river bed.
  - **Overstated:** the abstract and Sections 2, 6.7, 7 and 8 still promise a weekly, risk-ranked watch. Section 6.2 gives the most flattering accuracy figures.
  - **Missing:** the cadence limit of Sentinel-1, the water-level problem and the missing river bed are not stated anywhere.
  - **Dropped from the notes:** the team's own data notes are more candid than the proposal. They record:
    - "Mostly 12-day over Southeast Asia on the Jul 2025 map";
    - the GFM reference "came from the same scenes and masked pixels were not scored";
    - "Northern Thailand permanent water: CSI 38.9 %";
    - RADD is "validated only in Africa";
    - GLAD-L in Sumatra: "producer's accuracy 15.4 %";
    - FABDEM in the Philippines: "RMSE 4.74 m";
    - for buildings, "Trends yes, single houses no";
    - "Bars are seen only when exposed at low water";
    - "RivWidthCloud RMSE 99 m";
    - "No satellite study of narrowing on the Ciliwung or Citarum was found."

  None of these reached the proposal.
- **What validation would convince me?** See the last section.

---

## Issues

### 1. Critical: the weekly channel watch cannot run weekly in the rainy season

**What the proposal says**
- §6.7: "Each week, water and land along each pilot river are mapped from Sentinel-1 radar, which sees through cloud, and from clear Sentinel-2 and Landsat images."
- §6, Figure 4: "Channel watch (every week; Sentinel-1 radar, Sentinel-2 and Landsat images) feeds channel shape to the flood-reach model."
- §6.2, Table 1: "Each place every 6 to 12 days, with the two Sentinel-1 satellites now in orbit [51, 97]" and "Sentinel-2 (10 m, every 5 days) and Landsat (30 m, since the 1980s); Sentinel-1 radar".
- §10: "Floods and river channels are mapped mainly with radar satellites, which see through cloud; optical images are used when the sky is clear".

**Why it is a problem**
- **Optical images are rare in the wet season.** On the Chao Phraya, which is 191 to 390 m wide, there were five Sentinel-2 images in July to December 2024. That is about one every five weeks. "Every 5 days" is the nominal revisit, not what reaches the ground through cloud.
- **Radar is the only weekly candidate, and ESA's plan does not give a weekly look over most of the region.**
  - One satellite repeats every 12 days. The 6-day repeat exists only where ESA schedules both satellites on the same track.
  - The "6 to 12 days" in [51] is an average from the Sentinel-1A/B years (2016–2021). It counts images from any orbit and describes "most other land areas" worldwide, not a pilot reach.
  - To detect change, images must be compared within the same orbit geometry (see Issue 2). In a 12-day area, that means one comparable image every 12 days, so roughly half the weeks have nothing new.
- **Most week-to-week change is water level.** In the rainy season, what changes between radar images is mainly the water level (Issue 3). The watch would report the hydrograph, not the channel.

**Evidence**
- **ESA, Sentinel-1 mission page** (https://sentiwiki.copernicus.eu/web/s1-mission):
  - "A single Sentinel-1 satellite is potentially able to map the entire world in the Interferometric Wide swath mode once every 12 days"
  - "The two-satellite constellation offers a 6 day exact repeat cycle."
  - Sentinel-1D "will be fully operational starting mid April 2026, replicating the Sentinel-1C scenario"
  - "Updated observation scenario maps will follow, once available."
- **ESA observation-scenario map, "validity start: 07/2025"** (https://sentiwiki.copernicus.eu/__attachments/a_5eefc9f455b9803136b256ca86709d7ecc1b34ede5900405341bdca7bb39d4ec/Sentinel-1-Repeat-Coverage-Frequency-Geometry-2025_1.2.jpg). This is my reading of the image.
  - Most of Indonesia carries the "12 days" frequency hatching. The legend defines that frequency as "coverage considering passes from all (asc & desc) orbits".
  - The 6-day repeat appears only in strips, mainly over parts of Thailand, Cambodia and the lower Mekong, and the Philippines.
  - At the map's resolution I could not reliably resolve central Viet Nam.
  - The team's notes read it the same way: "Mostly 12-day over Southeast Asia on the Jul 2025 map" (`research/data.md`).
- **Wagner et al. (2026), Fig. 1 caption:** the revisit map was made from "all Interferometric Wide (IW) swath data acquired by Sentinel-1A and Sentinel-1B in the years from 2016 to 2021". The revisit is "the time between two subsequent images of the same area, which may be observed from different orbits". "Most other land areas are observed every 6 to 12 days".
- **Hagenbeek et al. (2026)** (https://pmc.ncbi.nlm.nih.gov/articles/PMC13266208/): "In the Chao Phraya, only five images are available between July and December 2024." The study's sites are 191 to 390 m wide.

**Fix**
- **Before submission:** count, for each candidate basin and the last two wet and dry seasons:
  - the actual Sentinel-1 acquisitions per relative orbit (Copernicus catalogue);
  - the Sentinel-2 and Landsat scenes in which the river reach itself is cloud-free, using a pixel-level mask such as Cloud Score+ or s2cloudless rather than scene cloud percentage.

  Set the cadence from those counts.
- **New wording for §6.7:** "At each Sentinel-1 pass (about every 12 days over most of Indonesia, 6 days where ESA's plan allows), and whenever a clear optical image exists, which in the rainy season may be once a month or less, ..."
- **Add NISAR** (L-band, public since 20 July 2026) as a second radar to shorten gaps (Issue 10).
- **Split the watch in two:**
  - a dry-season survey at matched water level for slow changes (channel shifts, bars, encroachment);
  - an in-season radar check for fast, large changes (landslide dams, debris and log jams at bridges, large floating mats, unusual water extent).
- **Remove "every week"** from Figure 4, Table 1 and §5.1.

### 2. Critical: most of the listed features are below what free sensors resolve on rivers of the likely size

**What the proposal says**
- Abstract: "Satellites watch the rivers and forests that shape floods: channels that narrow, sandbars, floating plants, buildings on the banks and forest loss upstream, each ranked by how much it could raise flood risk."
- §6.7: "and map sandbars [54], floating plants [55], buildings on the banks and sand-mining barges [57]".
- §6.1: "**Size:** catchments under about 10,000 km², where GloFAS is weakest [45];" and "**Visibility:** river stretches wide enough to be watched from space (Section 6.7)".
- §11: "Sentinel-2's 10 m images do better [53]".

**Why it is a problem**
- **No width threshold.** §6.1 sends the reader to §6.7 for what "wide enough" means, but §6.7 sets no width. Choosing catchments under 10,000 km² pushes towards narrow channels.
- **Sentinel-1 resolution.** Sentinel-1's "10 m" is pixel spacing. The true resolution of the standard product is about 20 × 22.5 m, with heavy speckle (about 4.4 looks). A 60 m river is three resolution cells wide.
- **Layover.** Trees and buildings on the far bank "lay over" onto the water in radar images, shifting the apparent bank towards the sensor by roughly height ÷ tan(incidence angle). For a 20 m tree line at Sentinel-1's incidence angles of about 30° to 46°, that is about 20 to 35 m (my calculation from standard radar geometry). The shift reverses between ascending and descending passes. So geometry alone can change a narrow river's apparent width by a third or more.
- **Sentinel-2 resolution.** Sentinel-2's 10 m bands are visible and near-infrared only. The more robust water indices need the shortwave-infrared bands, which are 20 m.
- **Sandbars.** In radar, dry sand returns as little signal as water. The GFM authors list the "difficulties in distinguishing sand from water in SAR images", and GFM masks "sandy surfaces" as unmappable. In the rainy season, bars are under water anyway.
  - Sandbars are therefore a dry-season optical target. The Mekong sandbar study [54] needed "water levels at nearby hydrological stations" to interpret bar outlines, on a river several hundred metres wide.
- **Buildings on the banks.** A riverside house is about one Sentinel-2 pixel or less. Google's Open Buildings 2.5D Temporal (about 4 m effective, derived from Sentinel-2) covers only 2016–2023, per the team's notes (ED-4). Weekly detection of new buildings from free data is not possible, and not needed: encroachment builds up over years.
- **Sand-mining barges.** The cited demonstrations are on very large rivers.
  - [57] used Sentinel-1 on the Ayeyarwady, "the second largest river in SE Asia", reporting only "satisfactory accuracy", with no number.
  - [56] used commercial PlanetScope imagery (5 m, monthly composites) on the Mekong, which contradicts §6.2's "All data are free and open, except the agencies' own gauge records".
  - On a 100 to 200 m river, a barge near the bank merges with the bank's radar clutter.
- **Narrow-river evidence.** The evidence offered for narrow rivers is from a river hundreds of metres to kilometres wide. [53] measured bank lines on the Mekong in Cambodia and validated them "using Google Earth images" (RMSE 4.12–6.00 m). That says little about detecting a 10 to 20 m width change on a 50 m river. The team's notes found no satellite study of narrowing on rivers like the Ciliwung or Citarum. The common open width tool, RivWidthCloud, reports RMSE 99 m against field widths.

**Evidence**
- **ESA, Sentinel-1 products page** (https://sentiwiki.copernicus.eu/web/s1-products), IW GRD High Resolution: spatial resolution "20.4x22.5" m (IW1), pixel spacing "10x10", ENL "4.4".
- **Wagner et al. (2026)** (open copy: https://repositum.tuwien.at/bitstream/20.500.12708/221230/1/Wagner%20Wolfgang%20-%202026-01-15%20-%20The%20fully-automatic%20Sentinel-1%20Global%20Flood...pdf): lower accuracies in some regions are "in line with expectations given the difficulties in distinguishing sand from water in SAR images".
- **Gruel & Latrubesse (2021)**, abstract (https://api.crossref.org/works/10.3390/w13172331): "We used Sentinel-1 mission" ... "tested in the Ayeyarwady, the second largest river in SE Asia, detects sand mining by barges almost in real-time with a satisfactory accuracy level."
- **Hackney et al. (2021)**, abstract (https://api.crossref.org/works/10.5194/esurf-9-1323-2021): "We use monthly composite images from PlanetScope imagery (5 m resolution) to estimate sand extraction volumes ... through tracking sand barges."
- **Tha et al. (2022)**, abstract (https://api.crossref.org/works/10.3390/w14131981): "The riverbank lines were validated using Google Earth images." "In the data used in January 2019, the RMSE of Sentinel-2 was 4.12 m".
- **Li et al. (2024)**, abstract (https://api.crossref.org/works/10.1002/esp.5918): "We then generate contour datasets for each sandbar based on the spatial relationship between contours and water levels at nearby hydrological stations."
- **Team notes** (`research/checkers/channel.md`, RWC-2, from https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/LGRS.2019.2920225): RivWidthCloud "root mean square error: 99 m; mean absolute error: 43 m".

**Fix**
- **Publish a "what we can see" table** at set-up, by feature, sensor, minimum width and season. This is my suggestion, to be replaced by measured values:
  - water extent and width: Sentinel-1 on reaches of at least about 100 m, same orbit only; Sentinel-2 in the dry season on reaches of at least about 50 m;
  - width change: reported only above about two pixels (20 m for Sentinel-2, 40 m for Sentinel-1) at matched water level;
  - sandbars: dry-season optical only;
  - floating mats: large mats on reaches of at least about 100 m (Issue 8);
  - buildings: yearly, from very-high-resolution aerial, drone or purchased imagery, not from Sentinel;
  - barges: only on reaches several hundred metres wide, or drop them.
- **Map detectability reach by reach** and make it a basin-selection criterion with a number in §6.1.
- **Abstract, new wording:** "Satellites map changes along the wider stretches of each pilot river, such as shifting channels, growing sandbars and large mats of floating plants, and forest loss upstream; field and drone checks cover what satellites cannot see."
- **§11:** replace "Sentinel-2's 10 m images do better [53]" with "On the Mekong, Sentinel-2 bank lines were within 4 to 6 m of Google Earth images [53]; we found no test on rivers as narrow as many pilot reaches, and the project will measure this."

### 3. Critical: "ranked by how much it could raise flood risk" rests on the wrong signal, a missing river bed and the wrong direction

**What the proposal says**
- §6.7: "The watch models measure the channel's width at regular intervals and compare it with the record back to the 1980s [52]" and "Each change is ranked by how much it could raise flood levels: the hydraulic model is run with the old channel and with the new one, and the rise in water level, together with the people living downstream, sets the rank."
- §12: "satellite images show channels that narrow, sandbars that grow".

**Why it is a problem**
- **Width mostly tracks water level.** A river's width in an image follows its flow. The proposal's own source on width trends says widths are a proxy for discharge. So a "narrowing" between two images is mostly a lower water level, unless the images are compared at the same stage. In the rainy season, that effect dwarfs any change in the channel. Bars appear and vanish with stage for the same reason.
- **Satellites see the outline, not the bed.** How much water a channel carries depends mainly on its depth and bed level. That is exactly what silt build-up and sand-mining pits change, and what free optical and C-band radar cannot measure in turbid rivers.
  - The Copernicus DEM includes "flattening of water bodies", and FABDEM inherits it.
  - A run with "the old channel and ... the new one" therefore depends mostly on assumed depths.
  - Channel assumptions are not a detail. In the team's notes (EA-9), Hawker et al. (2026) found that assumed bankfull capacity changed modelled flood extent by 9–152%.
- **The ranking looks at the wrong side of the river.**
  - A narrowing, a bar, an encroachment or a mat jammed at a bridge raises water levels upstream of itself (backwater) and locally.
  - Lost floodplain storage can raise peaks downstream, but that is a separate effect, and the ranking counts only downstream people.
  - Sand mining deepens the bed and usually lowers flood levels nearby, even as it destabilises banks [58]. Putting barges in a ranking "by how much each could raise flood levels" is incoherent.
- **The model cannot represent some of the listed features.** A hydraulic model on a 30 m elevation grid cannot represent a single house on a bank or a mat at a bridge pier. For those features the computed rise will be zero or noise.
- **The ranking is never tested.** No research question or target asks whether high-ranked changes actually raised water levels.

**Evidence**
- **Feng et al. (2022)**, the proposal's [52] (https://pmc.ncbi.nlm.nih.gov/articles/PMC9541693/):
  - "multitemporal river widths are commonly used as a proxy for river discharge based on a power law usually existing between these two variables"
  - "the acceleration of precipitation and discharge facilitates the increasing trend in river width".
- **Li et al. (2024)**, as in Issue 2: sandbar contours were tied to "water levels at nearby hydrological stations".
- **Copernicus DEM description**, quoted in the team's notes (`research/checkers/terrain_soil.md`, GLO30-6): "flattening of water bodies and consistent flow of rivers has been included."
- **Hawker et al. (2026)**, quoted in the team's notes (`channel.md`, EA-9, https://pmc.ncbi.nlm.nih.gov/articles/PMC13349851/): "systematic underestimation of flood extent (9-152%) and exposure (15-472%)".
- **Upstream backwater** from a constriction is standard open-channel hydraulics, and I give it as such.

**Fix**
- **Compare at the same water level.** Compare widths and bars only between images taken at matched gauge stage (for example within ±0.2 m, or the same flow percentile). Alternatively, fit a width–stage curve per reach and report width at a reference stage.
- **Get the river bed from the agencies.** Obtain surveyed cross-sections at set-up; most gauged rivers have them. Use the satellite outline to update them, and where no survey exists, flag the change for inspection instead of ranking it.
- **Rank by the right exposure.** Rank by the modelled rise upstream of each change and the people and assets within that backwater reach. Add downstream effects only where floodplain storage is lost. Treat sand mining as a bank-stability and bed-lowering issue, not a flood-level one.
- **Test the ranking on the ground.** Use shifts in the agencies' rating curves (the water level for a given flow) at gauges near flagged reaches, and before-and-after cross-section surveys at a sample of ranked and unranked reaches.
- **Deliver "candidates for inspection, with uncertainty"**, not an ordered list for dredging budgets.
- **§12, new wording:** "Satellites can show where a wide river's low-water channel has shifted or narrowed, where sandbars have grown and where large mats of floating plants gather. They cannot see the river bed, so they cannot tell how much water a channel can now carry; that needs the agencies' cross-section surveys and gauges."

### 4. Major: the watch is not tested in either trial season, so the prevention claim cannot be tested in phase 1

**What the proposal says**
- §9: "**River and forest watch, May to December 2027.** Built on archived satellite images and checked against field visits, so that its first reports are ready by January 2028." and "**Trial seasons: Viet Nam, September to December 2027; Indonesia, November 2027 to March 2028.**"
- §8: "channel and forest changes are found and ranked before the season, so maintenance and land-use decisions can come first."
- §6.9: "At the checkpoint (Section 9), each forecast and each agent passes or fails its targets."

**Why it is a problem**
- **No pre-season report is possible.** The first watch reports arrive after Viet Nam's season and halfway through Indonesia's. No "before the season" report can be issued, let alone acted on, so the main benefit claimed for the watch ("From response to prevention") cannot be observed.
- **The watcher is judged on the worst months.** At the March 2028 checkpoint, the river and forest watcher will have run live for about ten weeks, all in the cloudiest, highest-water months, when channel features are least visible.

**Fix**
- **Bring a pre-season baseline forward:** a dry-season survey at matched water level and field check for the Viet Nam basin by August 2027, and for Indonesia by October 2027. Deliver each to the agencies as the first pre-season report.
- **Set the watch's checkpoint target on that baseline's accuracy**, not on in-season weekly reports. Otherwise, state plainly in §11 that prevention benefits are not tested in phase 1.

### 5. Major: the accuracy of radar flood maps is overstated, and the RQ4 check is fragile

**What the proposal says**
- §6.2, Table 1: "Accurate where it looks: a critical success index of 87.3% in northern Thailand in July 2025 [98]. But it excludes 71.1% of Asia's land, and cities by design".
- §6.6: "The maps are checked against Sentinel-1 radar maps of past floods [51] and against reported impacts, by the critical success index (how much of the flooded area they caught, net of false alarms) and by the error in arrival time. Where radar cannot see, under forest and in towns, the check relies on reports, and the map says so."

**Why it is a problem**
- **87.3% is one of the best cases, measured against itself.** It is the second-highest of the twelve test cases in the 2025 quality report (ten from 2025, one each from 2017 and 2020), which ranged from 63.4% to 89.1%.
  - The reference maps were made from "the same Sentinel-1 SAR image scenes used by the GFM product", and pixels in the exclusion mask "were not considered". The score measures agreement with an expert's reading of the same radar picture, not with the true flood.
  - In the global check of GFM's archive, the flood class scored 43.7%, and the authors say "the accuracy target had not yet been reached". Earlier event tests ranged from 11.0% to 81.1%.
- **GFM's map of normal water was poor in that very case.** In the same northern Thailand case, it scored a CSI of 38.9%, with "the Ing River being almost entirely missing from the GFM permanent water class".
  - GFM's flood layer is observed water minus normal water. A river channel missing from the normal-water mask becomes "flood", and the reverse.
  - Wagner et al. add that rice fields are "sometimes included in the reference water maps and sometimes in the flood maps", and that long reference periods "may blur dynamic hydrological features, such as braided rivers". Both describe sandy braided rivers and rice floodplains like those in central Viet Nam and Sumatra.
- **Small basins have short floods.** Wagner et al.: "all undetected events and cases of unavailable Sentinel-1 observations corresponded to small- or medium-scale floods", and for these "additional satellite observations or improved revisit strategies are needed".
  - With a look every 12 days and peaks that last a day or three, one trial season may give zero or one radar image near a peak. The proposal never estimates this number.
  - The Global Flood Database (MODIS, 250 m) is little help for small basins. Per the team's notes (GFD-9), it could not map 495 floods for cloud, 300 that were too small or quick, and 44 in forest or towns.
- **Radar snapshots cannot measure "the error in arrival time".**
- **"Excludes 71.1% of Asia's land" misleads.** Most of that area is the height-above-drainage mask: land more than 15 m above the nearest drainage, which rarely floods. The figure that matters is the share of each pilot floodplain that is masked: towns, dense forest, steep valleys ("this choice inevitably reduces potential coverage in hilly regions").

**Evidence**
- **GFM 2025 quality report** (doi:10.2760/9393706; PDF at https://op.europa.eu/o/opportal-service/download-handler?identifier=fba5e43a-8009-11f1-bf5e-01aa75ed71a1&format=pdf&language=en&productionSystem=cellar&part=):
  - Table 11 critical success index by case: 78.1, 72.7, 63.4, 72.7, 82.4, 89.1, 74.2, 77.3, 87.3, 67.0, 72.7, 78.6.
  - "independent reference flood maps were created by applying a semi-automated procedure to the same Sentinel-1 SAR image scenes used by the GFM product"
  - "All pixels included in the Exclusion Mask (see Table 2) were not considered."
  - "The CSI for the permanent water class is 38.9%" ... "Omission Errors (18.6%) come primarily from the Ing River being almost entirely missing from the GFM permanent water class."
- **Wagner et al. (2026)**, open copy as above:
  - Table 6, flood class: OA "72.0 ± 0.4", CSI "43.7 ± 0.8".
  - "CSI values varied strongly, from 11.0% to 81.1%"
  - "the largest contribution to the global GFM exclusion mask comes from the HAND index"
  - also the passages on small floods, rice fields and braided rivers quoted above.

**Fix**
- **Rewrite the Table 1 entry:** "Where radar can see, GFM's maps agreed with expert readings of the same images with a critical success index of 63% to 89% in the twelve test cases of its 2025 quality report [98], and 44% in a global check of its archive [51]; its map of normal water was poor in northern Thailand (38.9%) [98]. It excludes towns by design, dense forest and steep ground, and misses most small, short floods [51]."
- **At set-up, report for each basin:**
  - the share of the floodplain inside GFM's exclusion mask;
  - the number of Sentinel-1 images since 2015 taken within 48 h of a flood peak.
- **Build the basin's own normal-water mask** from dry-season radar and optical composites and the agencies' river outlines.
- **Score flood maps against independent references:** aerial or drone imagery, high-water marks surveyed after events, and very-high-resolution images obtained through Sentinel Asia or the International Charter. Use radar maps only outside the exclusion mask.
- **Score arrival times against gauges and timed reports.**
- **Fix in advance the minimum number of usable events** below which RQ4 is reported as untested.

### 6. Major: the forest layers do not support "weekly" or "each part of a catchment" as written

**What the proposal says**
- §6.7: "Forest loss in each part of a catchment comes from yearly maps [37, 100] and weekly radar alerts [101]."
- §6, Figure 4: "Forest watch (weekly to yearly; forest-loss maps, radar alerts, land cover)".
- §6.2, Table 1: "The JRC maps are 89.0% accurate in Asia [103]. Radar alerts caught 63% of forest disturbance in Sumatra [104]".

**Why it is a problem**
- **No weekly radar alerts for the Viet Nam basin.**
  - RADD covers "insular Southeast Asia (5 countries)".
  - JAXA's L-band alerts (JJ-FAST) no longer cover the region.
  - Optical alerts miss most disturbance under tropical cloud: GLAD-L's producer's accuracy in Sumatra was 15.4%.
- **RADD covers only primary forest and is not meant for areas or trends.** It looks only inside a primary humid-forest mask with 2001–2018 loss removed, so secondary forest and plantations, much of many upstream catchments, are not watched.
  - Its own documentation advises against "area estimates", which is what "forest loss in each part of a catchment" needs.
  - An older Indonesia–Malaysia version detected changes only on slopes under 5° and below 1,500 m. The current record does not say whether that still applies, and it matters for steep headwaters.
- **Hansen pixel counts mislead in plantation country.** Hansen's own page warns against area estimates from pixel counts, notes inconsistencies before 2011, and says the clearing of short-cycle plantations is mapped differently over time.
  - In central Viet Nam's hills, where acacia hybrid plantations are cut and replanted on short rotations, that can create a false upward trend in "forest loss".
  - GLAD alerts do not distinguish acacia harvests from clearing, per the team's notes (GLAD-12).
- **"89.0% accurate" flatters the change classes.** It is overall accuracy, dominated by unchanged forest. The disturbance classes are what matter.
  - The JRC record is also revised between versions: Asian deforestation for 1990–2022 rose 39% from version 2022 to version 2023, per the team's notes (TMF-15). "Past land cover" will change with the version used.
- **"Radar alerts caught 63%" mislabels the figure.** It is the producer's accuracy of the study's own Sentinel-1 detections (the RADD method), not the operational alert stream. The same study reached 78.9% by adding L-band.
- **The process model needs land use, which no cited layer provides.** Running it "with past and present land cover" requires what replaced the forest (plantation, cropland, settlement). None of the cited layers gives that consistently over time.

**Evidence**
- **WUR, RADD** (https://www.wur.nl/en/research/products-services/radd-forest-disturbance-alert): "Primary humid tropical forest of South America (13 countries), Central America (6 countries), Africa (25 countries), insular Southeast Asia (5 countries) and Pacific (1 country)."
- **GFW metadata, RADD** (https://data-api.globalforestwatch.org/dataset/wur_radd_alerts):
  - "We do not recommend using deforestation alerts for global or regional trend assessment, nor for area estimates."
  - "Alerts are detected within areas of primary humid tropical forest, defined by Turubanova et al (2018) and with 2001-2018 forest loss ... removed."
- **GFW legacy coverage record** (https://data-api.globalforestwatch.org/dataset/wur_africa_radd_coverage): "the alerts only detect changes in areas with slope less than 5 degrees and less than 1500 meters of elevation".
- **JAXA JJ-FAST** (https://www.eorc.jaxa.jp/jjfast/note.html): "Since April 2024, JJ-FAST updates have been limited to Brazil."
- **Hansen GFC v1.13** (https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/download.html):
  - "definitive area estimation should not be made using pixels counts from the forest loss layers"
  - "the years preceding 2011 have not yet been reprocessed in this manner, and users will notice inconsistencies as a result"
  - "Improved detection of the clearing of short cycle plantations in sub-tropical and tropical ecozones. These are examples of dynamics that may be differentially mapped over the 2001-2025 period".
- **Balling et al. (2024)**, as quoted in the team's notes (`forest.md`, RADD-11 and GLAD-10, https://edepot.wur.nl/662576): Sentinel-1 "63.3 ± 9.6 %", combined with ALOS-2 "78.9 ± 11.9 %"; "GLAD-L exhibited severe omission errors (PA: 15.4 ± 2.7 %)".
- **Acacia in central Viet Nam:** Forests 11:1335 (https://doi.org/10.3390/f11121335), "Forming a backbone of the wood supply in Vietnam" ... "the Acacia ... hybrid is one of the most preferred by timber growers" (study area in Thừa Thiên Huế).

**Fix**
- **Viet Nam:** drop "weekly" for the Viet Nam basin, or build basin-specific Sentinel-1 and NISAR change detection and test it.
- **Areas and trends:** take them from yearly maps through a sample-based estimate per sub-catchment, with confidence intervals. That means a stratified random sample interpreted on Landsat and Sentinel-2 time series and very-high-resolution images, following good practice (Olofsson et al., 2014). Separate natural-forest loss from plantation harvest.
- **Alerts:** use RADD (Indonesia only), DIST-ALERT and radar alerts only as prompts for inspection.
- **Versions:** fix one dataset version for the trial, and rerun when versions change.
- **Table 1:** report the disturbance-class accuracy, not overall accuracy. Restate the 63% as "Sentinel-1 detections, using RADD's method, found 63% of disturbances in a Sumatra test; adding L-band raised this to 79% [104]".
- **Land cover:** build a consistent land-use history for each basin, from national maps and the reference sample, and pass its error into the runoff model.

### 7. Major: the "corrected" elevation model is still metres off and has no river bed

**What the proposal says**
- §6.2, Table 1: "Open elevation models show the tops of trees and buildings unless corrected [105], so flood depths use the corrected model".
- §6.6: "with a hydraulic model on the corrected elevation model".
- §6.2: "Some sources carry non-commercial licences, such as FABDEM [107] and the Global Flood Database [108]; they are used only as those licences allow."

**Why it is a problem**
- **"Corrected" means bias-reduced, and the remaining error is as large as the flood.** FABDEM's own paper reports a mean absolute error of 2.88 m in forests. The nearest tropical independent test, in the Philippines, found an RMSE of 4.74 m, a 90% error bound of 7.80 m, and a systematic overestimate of 1.74 m, with best accuracy only below 100 m elevation and on slopes under 2°. Flood depths are commonly 0.5 to 3 m, so the error is the size of the thing being mapped.
- **The surface is old and too coarse for embankments.** It dates from the 2011–2015 TanDEM-X acquisitions, so embankments, roads and land filled since then are missing. A 30 m grid cannot hold a dyke a few metres wide.
- **There is no river bed** (Issue 3).
- **The licence may block a live service.** FABDEM's licence is non-commercial and share-alike. Flood maps derived from it and handed to agencies for a live service in phase 2 would carry those terms, which partners need to accept.

**Evidence**
- **Hawker et al. (2022)**, abstract (https://api.crossref.org/works/10.1088/1748-9326/ac4d4f): "Our method reduces mean absolute vertical error in built-up areas from 1.61 to 1.12 m, and in forests from 5.15 to 2.88 m."
- **Santillan (2023)** (https://isprs-archives.copernicus.org/articles/XLVIII-4-W6-2022/311/2023/isprs-archives-XLVIII-4-W6-2022-311-2023.pdf):
  - "the DEM has an average Root Mean Square Error (RMSE) of 4.74 m and average linear errors of 7.80 m and 9.80 m at 90% and 95% confidence levels"
  - "a positive mean error of 1.74 m"
  - "most accurate at elevations less than 100 m and slopes less than 2 degrees".
- **FABDEM readme**, as quoted in the team's notes (`terrain_soil.md`, FAB-6): "if it is remixed, transformed or built upon you must redistribute your contributions under the same license."
- **Copernicus DEM**, as quoted in the team's notes (GLO30-2): "Data were acquired by the TanDEM-X mission between 2011 and 2015."

**Fix**
- **Wording:** call it "the bias-reduced FABDEM".
- **Measure its error in each floodplain before use:** against agency benchmarks or GNSS points and ICESat-2 ground returns.
- **Prefer national data where they exist.** Indonesia's DEMNAS has 0.27 arc-second spacing and is built from IFSAR, TerraSAR-X and ALOS PALSAR data with stereo mass points (https://www.big.go.id/content/produk/demnas). Use agency LiDAR or photogrammetric models in Viet Nam where available.
- **Burn in** surveyed dykes, roads and channel cross-sections.
- **Show the uncertainty:** publish flood maps as extent bands with depth uncertainty.
- **Clear the licence** for operational use before phase 2.

### 8. Major: the watch's tests would not reveal its errors, and an AI agent is asked to do image screening

**What the proposal says**
- §3, RQ5: "Check detected changes against field visits and records".
- §6.7: "The river and forest watcher checks every flag before it is reported, and a sample is checked in the field."
- §5.1, river and forest watcher: "It removes false alarms such as cloud shadows" and, under tests, "Changes planted in past images; field checks".
- §6.8: "on past images with planted changes (river and forest watcher)".

**Why it is a problem**
- **Checking flags measures only false alarms.** Checking only what was flagged gives no measure of missed changes.
- **"A sample" has no design.** It has no size, design or target.
- **Planted changes are too easy.** They test whether a pipeline finds what was planted. The real errors come from water level, cloud edges and thin cloud, speckle, layover, seasonal vegetation and misregistration.
- **Cloud and shadow screening is an algorithmic task with known error rates.** Even then, thin cloud and shadow are "difficult to be identified by the cloud classification algorithm", which is why the global width record [52] used only images with less than 25% cloud. A language-model agent looking at 10 to 20 m imagery is not a validated detector. Its decisions cannot be scored without a reference sample.

**Evidence**
- **Feng et al. (2022)**, as quoted in the team's notes (`channel.md`, GL-5): "we only used almost clear sky images (cloud coverage <25%) to reduce errors caused by clouds, especially the thin clouds (e.g., cirrus cloud) and cloud shadows, which are difficult to be identified by the cloud classification algorithm".

**Fix**
- **Pre-register an accuracy assessment:**
  - Stratify reaches by width class and by flagged or unflagged.
  - Draw a random sample that includes unflagged reaches.
  - Interpret the reference from same-date very-high-resolution or drone images, plus dry-season field visits.
  - Report user's and producer's accuracy (false alarms and misses) with 95% confidence intervals, per feature and width class.
  - Report the smallest detectable width change, measured from repeat images of stable reaches at matched water level.
- **Mask first, then let the agent collate.** Apply standard cloud and shadow masks (Cloud Score+, s2cloudless or Fmask) and radar quality flags before any agent sees a result. Limit the agent to collating and wording, and measure whether it raises or lowers precision and recall on the same sample.
- **Replace "Changes planted in past images"** with "real past changes documented by the agencies (dredging, bank works, permitted construction, known mining sites) and stable control reaches".

### 9. Major: floating plants are mapped with large, uneven bias and matter mostly at structures

**What the proposal says**
- §2, table: "plants block the flow"; §7, table: "plants blocking the flow".
- §2: "water hyacinth on the Saigon River with 91% accuracy [55]".

**Why it is a problem**
- **The cover estimate is biased, and the bias flips direction.** The 91% is a classification accuracy from one river. On the Chao Phraya, which is wider than most likely pilot reaches, Sentinel-2 cover differed from camera and drone counts by large factors in both directions. It was too low upstream and too high downstream.
- **Hyacinth peaks in the dry season,** when the weekly in-season watch is not running. On the Saigon, the maximum was in February.
- **Floating mats raise floods mainly where they jam at bridges, weirs, gates and pump intakes.** A run of the hydraulic model with a wider or narrower channel (Issue 3) does not represent that.

**Evidence**
- **Hagenbeek et al. (2026)**, as above: "Compared to Sentinel-2, object detection revealed a higher WH coverage upstream by a factor of 1.3 (UAV1) to 7 (UAV3), and lower coverage downstream by a factor of 0.1 (B1) to 0.4 (B3)." The paper also says "the use of Sentinel-1 Synthetic Aperture Radar (SAR) data should be considered".
- **Janssens et al. (2022)**, abstract as quoted in the team's notes (`channel.md`, EC-1): "the dry season (December-May) corresponds to highest water hyacinth abundance, with maximum coverage in February."

**Fix**
- **New wording:** "mats of floating plants that can collect at bridges and gates".
- **Report cover with its known bias**, only on reaches wider than about 100 m.
- **Watch the structures that matter** (bridges, gates, pump intakes) with agency cameras or drone checks, and use Sentinel-1 for large mats.

### 10. Minor: sensors and services that would reduce the gaps are missing

**What the proposal says.** Table 1 lists Sentinel-1, Sentinel-2, Landsat, SWOT and the forest-loss layers, with no L-band radar and no event-tasking service.

**Why it is a problem.** The proposal relies on one C-band radar and cloud-blocked optical images, and omits free or regional sources that address exactly those gaps:
- **NISAR (L-band radar):** public since 20 July 2026. It sees flooding under vegetation better than C-band, and L-band raised forest-disturbance detection from 63% to 79% in the Sumatra test.
- **Sentinel-1 at both passes:** using ascending and descending passes where acquired, with each orbit treated as a separate time series.
- **Sentinel Asia emergency observations:** already used this season for central Viet Nam (13 September 2026) and Bangkok (26 September 2026), per the team's notes (SA-1).
- **Long-term baselines for wider rivers:** JRC Global Surface Water (monthly water history to 2024) and GLOW (river widths 1984–2020).

**Evidence**
- **ASF** (https://nisar-docs.asf.alaska.edu/availability-overview/):
  - "Global L-band NISAR Provisional products were released on July 20, 2026"
  - "NISAR has continually collected L-band data over nearly all global landmasses since August 2025"
  - higher-level products have "a nominal latency of 36-72 hours".

**Fix.** Add NISAR, Sentinel Asia (and the International Charter) and JRC Global Surface Water to Table 1, each with its known limits.

### 11. Minor: "the record back to the 1980s" exists only for wide rivers and in patches

**What the proposal says.** §6.7: "compare it with the record back to the 1980s [52]"; Table 1: "Landsat (30 m, since the 1980s)".

**Why it is a problem**
- **The cited record covers only rivers wider than 90 m,** and its water classifier was validated outside the humid tropics.
- **Early Landsat coverage of the region is patchy.** The JRC user guide shows a Myanmar site with "no observations in 1984-'86, '93, '97 or '98", per the team's notes (GSW-12).
- **Landsat 7 images lose about 22% after 2003.**
- **For narrower reaches there is no 1980s width record at all.**

**Evidence**
- **Feng et al. (2022)** (PMC): "with a resolution of 30 m, Landsat imagery cannot reliably measure changing widths on rivers narrower than 90 m". The classifier "was only validated for sites across the US and Canada ... outside the humid tropics."

**Fix.** "Where the river is wider than about 90 m, compare with Landsat records since the late 1980s where cloud-free dry-season images exist; for narrower reaches the baseline starts with Sentinel-2 in 2015–16."

### 12. Minor: the satellite rain constellation is thinning during the trial year

**What the proposal says.** §6.2, Table 1, for satellite rain: "Every 30 minutes to an hour, available hours to months later".

**Why it is a problem.** Half-hourly IMERG is built from microwave overpasses, with infrared filling the gaps.
- **SSMIS is ending.** SSMIS supplies about a quarter of IMERG's microwave data, and its data sharing was planned to end in September 2026.
- **Infrared would fill more of the gaps.** Without it, NASA found the weight of low-quality infrared in the Early Run rises from 22.2% to 39.6%.
- **The models would be trained on better data than they run on.** The trial year may run on a thinner constellation than the training years.

**Evidence**
- **NASA** (https://gpm.nasa.gov/sites/default/files/2025-08/SSMIS-MWI_transition.pdf): "SSMIS provides roughly 25% of the available PMW data in IMERG" ... "the GEO-IR data's average weight for a (representative) sample map increases from 22.2% to 39.6% for IMERG Early Run".
- **NASA** (https://gpm.nasa.gov/data/news/ssmis-data-collection-continue-2026): SSMIS data shared "until the sensor fails, or until the program formally ends (currently planned for September 2026)".

**Fix.** Add this to §6.2 beside the IMERG Final note. Score the rain correction separately on data from after the change, and keep gauges and gauge-adjusted products central.

### 13. Minor: SWOT and the citations around barges

**SWOT**
- **What the proposal says.** §6.2, Table 1: "SWOT measures rivers wider than about 100 m [95]".
- **Why it is a problem.** This is true, but most pilot reaches are likely narrower.
- **Fix.** Say where SWOT applies, or drop it.

**Barge citations**
- **What the proposal says.** §2 cites "sand mining from barges on the Mekong and the Ayeyarwady [56, 57]" as satellite evidence. §11 cites the same [56] for "these need field checks and boat surveys".
- **Why it is a problem.** [56] is a commercial-imagery study (PlanetScope), so the two uses are inconsistent. It also conflicts with "All data are free and open".
- **Fix.** Cite [56] accurately in both places. If barges stay in scope, budget for commercial imagery; otherwise drop the claim.

---

## What validation would convince me

1. **Before submission:** acquisition counts for each candidate basin over the last two wet and dry seasons.
   - Sentinel-1 images per relative orbit.
   - Sentinel-2 and Landsat scenes with the river reach cloud-free by a pixel-level mask.

   The cadence promised should be set from these counts.
2. **At set-up:** a reach-by-reach detectability map. For each reach, show its width at low flow, which features each sensor can see there, and the noise floor measured from repeat images of stable reaches at matched water level.
3. **For width and bars:** comparisons only at matched gauge stage, or widths reported at a reference stage from width–stage curves.
4. **For each watched feature, a pre-registered accuracy assessment:**
   - a stratified random sample of flagged and unflagged reaches;
   - reference data from same-date very-high-resolution or drone imagery, plus dry-season field visits;
   - user's and producer's accuracy with 95% confidence intervals, per width class;
   - targets fixed before the trial. As an example, I would accept at least 80% user's accuracy and 70% producer's accuracy for width changes of at least two pixels at matched stage.
5. **For the ranking:** evidence on past cases that high-ranked changes match observed hydraulic change. Use rating-curve shifts at nearby gauges, or before-and-after surveyed cross-sections, at several documented sites per basin.
6. **For forests:** sample-based area estimates per sub-catchment with confidence intervals, separating plantation harvest from natural-forest loss, on one fixed dataset version.
7. **For flood maps:** independent references (aerial, drone or very-high-resolution images, and high-water marks).
   - Use radar maps only outside the exclusion mask.
   - Fix in advance the number of usable events needed.
   - Score arrival times against gauges.
8. **For the elevation model:** its vertical error in each pilot floodplain, measured against benchmarks or ICESat-2 and published with the flood maps.

If these were in the plan, and the abstract, §2, §6.7, §7 and §8 promised only what the counts and the detectability map support, I would move to minor revision.
