# /learn/orbits/: findings for the next revision (from the 2026-10-02 reviews)

Live as of 878e627. Already fixed: the five false case links (Terra, Aqua, S5P, S2→forest, S2C→poverty); ESA "but only for".

## Facts (facts reviewer + batch A helper)
- HydroGNSS-1/2: data public since 31 Jul 2026 (ESA). Move to operating; access via hydrognss.org (institutional email, ESA terms, no sharing outside your organisation); operator SSTL for ESA.
- Biomass looks LEFT (ESA: "standard stripmap left-looking"); one sub-swath ~55 km, not the 140 km span of all three. Set `look` for every imaging radar with a source: Sentinel-1 right (SentiWiki s1-products), NISAR left (ASF nisar-intro).
- "every / all 105 with free public data" overstates (33 conditions, 9 partial). One inclusion rule, and decide on ALOS-2 ScanSAR L2.2, RCM coarse products, ICEYE/Umbra/Capella open sets.
- "every pass at the same local time": true for only ~46 of 105. Limit it to the chart. "Radar looks sideways": only imaging radar does (altimeters and rain radars look down).
- MSS-1A/1B have current orbits at CelesTrak; re-embed orbits.json (they're not "without an orbit"). Arktika-M really has none.
- GOES-19 height shown twice (35,794 vs 35,797) and both are too high: one height function with the equatorial radius (NOAA 35,786 km).
- VIIRS swath 3,000 km confirmed (NOAA JPSS VIIRS fact sheet, Sept 2026).
- Crossing times that are nominal, not current: Suomi NPP ~13:38 (not 13:25; inclination 98.8), FY-3H 13:32, FY-3E 05:46, S5P 13:43, GOSAT-GW 13:19. Use "planned X, now about Y".
- Himawari-9 end: JMA schedules observations to FY2030 (jma.go.jp satellite page), so "No end date announced" is wrong.
- Elektro-L No.4: full-resolution 11136 px JPEG originals are in its public FTP archive (login printed on the page; never republish it), so "only 1080 px" is wrong.
- Meteosat-10/-11 "fixed over the equator" overstates: tilted ~4.9° and 3.5°; use one rule for mentioning tilt.
- Typed numbers in the lesson: Terra 08:35 / Aqua 15:40 (data say 08:38 / 15:43), 140.7° E, "7,000 times", "144 times a day".
- The Borneo smoke "3 to 5" sentence overstates the grid (median 0.2, max 3.9). Compute it from the grid.
- Labels: COWVR "Ended" → "data stopped 27 Jul 2025"; standby units under "Retired" → section "No longer sending data"; FY-4A filed as operating but a backup with no data since Jan 2025.
- Reader lines citing where we looked: WMO, "Listed as", "presumably".
- Pass counts treat tasked or pointable instruments (PRISMA, EnMAP, Tanager-1, Φsat-2) as always recording; Sentinel-3 OLCI is drawn at night.
- MicroCarb is operating (CNES "In operation"), not commissioning.
- Inventory bookkeeping: by_family counts stale; excluded list has stale WSF-M1/Arktika entries and a duplicate HISUI.
- check_reader does not test owner/operator/uses, compares dates to the month only, allows ±1.5% on numbers.

## Plain language (see the review in the conversation; main points)
- Lines repeat each other (label + status + end, retired triple dates). One job per line.
- type_line, for_line and uses are not shown; search can't find "fire", "methane", "flood". Show them and match whole words.
- Status lines read like a research log, ~20 freshness wordings. One wording plus a visible "Status as of 2 October 2026".
- Access: one opening per portal; refile Jason-3, SARAL and CFOSAT as conditions; badges "Free, no account / Free, with an account / Free, with conditions / Only some data free"; link labels (S3 host names, doi.org); GRACE-FO link should be isdc.gfz.de.
- Glossary wiring; name "sun-synchronous" and "geostationary" where the lesson explains them.
- HOUSE RULE: remove the Jakarta-port ships study paragraph and "our rice case reads radar" from the lesson body (#fails / raw-data section).

## Design and accessibility (design reviewer)
- The selected card hides its live readout under reader text: readout, buttons and next pass first; reader text in a collapsed "About this satellite".
- The owners table is ~80% of the page (116 open rows): collapse or page it; move "Where this leads" above it.
- Row headers (`<th>`) hold 155–577 characters, which screen readers repeat: keep only the name in `<th>`.
- Pass computation is ~10 s of main-thread work (85 low satellites, no cache): move to a Web Worker, cache per satellite, compute the unnamed ones lazily.
- No colour legend on the globe screen (colour-only dots); ISS header wraps word by word; unstyled card elements (scoped CSS vs innerHTML: use :global).
- Caption ignores the filter; How often tangles with 22 strips; Far out shows Himawari after GOES-19 is picked (setMode trusts a stale snapshot).
- Focus lost after "only" or a city press; "only" targets 20 px (< 24); tour too fast under reduced motion; 390 layout issues (caption off-centre, pill, bar scroll, Tour under the panel at 1001–1200 px).
- Empty states; the hub card's globe draws the case satellites only, unstated; retired list runs on.

## Facts, batch B (land and air helpers, 2026-10-02)
- landsat-9 status: normal operations resumed 24 Oct 2025 (USGS), after a safehold 17–22 Oct 2025. 19 Nov was only the article date.
- sentinel-5p orbit: crosses about 13:43 now (Copernicus footprints, orbits 46470/46477); 13:30 is the design value.
- enmap status: newest L2A scene 1 Oct 2026 (DLR STAC), not September. Its access line overstates: sharing with affiliated users is allowed; it may not be sold, passed outside affiliated users, or posted online in a usable form. planning.enmap.org is down 30 Sep–9 Oct 2026.
- emit status: newest granule 30 Sep 2026 (not 29 Sep). The "JPL as operator" claim is unsupported.
- tanager-1: newest plume detections dated 2 Sep 2026 (published 30 days later). Access: non-commercial and only "in furtherance of the Purpose" (reducing greenhouse-gas emissions; forest-carbon flux estimates excluded). Crossing about 11:50. "Carbon Mapper Coalition" as owner is unsupported (OSCAR: Planet).
- cbers-4a: height about 629 km (INPE 628.6); status label should be extended mission (5-year design life ended Dec 2024).
- terra height 693 km (NASA team chart), not "about 690".
- Unsupported: "European Union" as owner of Sentinel-2A and Sentinel-5P (CEOS: ESA and the European Commission); SDGSAT-1 "orbit is drifting".

## Facts, batch C (radar, altimetry, microwave helpers, 2026-10-02)
- Look sides confirmed with sources. Set them explicitly in the inventory:
  - Sentinel-1 right: SentiWiki s1-products, "illuminates the ground to the right side of the satellite".
  - NISAR left: NASA mission overview, "Look Direction Left (south)"; ASF nisar-intro.
- nisar offset should be [440, 680]: NASA NISAR Science Users' Handbook 2nd ed., Table 4-4, incidence 34–47° at 747 km. [425, 680] used OSCAR's older 33–47°.
- sentinel-1c/1d offset: [350, 600] matches ESA's high-altitude case. [365, 615] fits 693 km better (optional).
- hy-2b (and hy-2c?) access: Copernicus Marine also gives free along-track sea-surface heights (cmems_obs-sl_glo_phy-ssh_nrt_h2b-l3-duacs; licence "granted free of charge"). Not only OSI SAF winds. Level stays partial.
- gcom-w status overstates: JAXA notice 1497 changed timing only for AMSR2 L1 products and the L2 snow-depth and soil-moisture products. Other L2 and all L3 are unchanged. "No longer near real time" is unsupported.
- smap: only the STANDARD products for 14 May–28 Jul 2026 are being reprocessed (NSIDC); near-real-time products will not be replaced.
- gpm swath 278 km confirmed (JAXA boost table, 442 km altitude).
- wsf-m1: NOAA's FNMOC outage from 29 Aug 2026 has no end notice yet.
- swot data link (PO.DAAC) could not be checked from here.

## Facts, batch D (lidar, gravity, GNSS, others; 2026-10-02)
- PRIORITY aura status: "NASA's 2027 budget request proposes ending it" is NOT in the request. That is the Planetary Society's inference from a missing line (planetary.org FY2027 analysis), and NASA has not confirmed it. Write: "...the 2027 request has no line for Aura, which the Planetary Society reads as a proposed cancellation; NASA has not confirmed."
- PRIORITY dscovr data link: doi.org/10.5067/EPIC/DSCOVR/L1B.004 redirects to a 404. Use https://www.earthdata.nasa.gov/data/catalog/larc-cloud-dscovr-epic-l1b-4 (200).
- dscovr NISTAR: newest public data 2 Jul 2025 (L1A v3); calibrated L1B ends 23 Apr 2025.
- mss-1a end: CEOS's "May 2035" rests on a wrong launch year (2025). Write "No end date announced; designed to last more than five years (MUST)".
- earthcare end: ESA says its fuel could last to 2034+, but the instruments may not (CPR to at least 2030). Say both.
- icesat-2 end: NASA approved operations through FY2026; the FY2027 request supports continuing; OSCAR ≥2034. Make it consistent with gedi and grace-fo.
- aura orbit numbers are design values: period 98.53 min and inclination 98.35° from the 1 Oct 2026 TLE; ascending node ~14:47 (NASA "approximately 1:45 PM" is out of date).
- gedi swath 4.2 km overstates: eight tracks 600 m apart with ~25 m footprints. Give no swath, as for ICESat-2.
- "Free" is unsupported for TRITON and MSS-1A (no source says free, though none mentions a fee). cygnss-fm01's own newest L1 file is 28 Sep 2026.
- triton crossing ~10:59 descending (OSCAR's 10:00 is out of date).

## APPLIED 2026-10-02 (simple one-line fixes, owner approved; post_review.py, 30 corrections)
aura (budget wording, orbit numbers), dscovr (data link, NISTAR dates), himawari-9 (JMA schedule to FY2030),
elektro-l-no-4 (full-resolution archive), landsat-9 (24 Oct 2025), suomi-npp (crossing 13:38, inc 98.8),
sentinel-5p (13:43), enmap (1 Oct 2026; licence wording), emit (30 Sep 2026), tanager-1 (2 Sep; purpose limit;
11:50), gcom-w (notice 1497 scope), smap (standard products), hy-2b (Copernicus Marine heights), mss-1a/1b
(design life), earthcare (fuel vs instruments), icesat-2 (FY2026 approval), meteosat-10/11 (tilt), nisar
(offset 440-680, look left), biomass (look left; strip WIDTH still pending), sentinel-1c/1d (look right),
sentinel-1b (end of mission, not lost), cloudsat (operator), radarsat-1 (570,000 images on AWS), methanesat
(status, access, early-afternoon crossing), noaa-18 (crossing drift), odin (orbit sank 610 to 450 km), aeolus
(assisted re-entry wording). Page text: "whose data anyone can get free, at least in part" (no "every/all"),
"imaging radar", "many ... sun-synchronous", the Jakarta port worked example without the study framing, the
rice-case sentence generalised, typed Terra/Aqua times removed, the smoke caption computed from the grid.

## Still open from batch E (retired)
- The retired list's "Ended <date>" label: GOES-16 is a working backup ("On-Orbit Storage"). Relabel the section
  "No longer sending data" and show "Data stopped <date>" where end.date is the data stop (not for DMSP F13, whose
  end.date is its 2015 break-up).
- cloudsat access: the data centre's 27 Sep 2026 cutoff has passed, but there is no Earthdata Cloud collection yet.
  Re-check and switch the link.
- dmsp-f13 fragments: GCAT 120 in orbit vs CelesTrak 122 (relayed); fine as is.

## APPLIED 2026-10-10 (content and data; revise_2026_10_10.py, logged in revision_2026-10-10.md)
Facts re-checked against primary sources: HydroGNSS-1/2 operating (data public 31 Jul 2026; hydrognss.org registration,
ESA terms, no sharing outside your organisation; SSTL flies them for ESA); Biomass one sub-swath (swath 2, about 304 to
359 km, 55 km wide); look side set for every radar and lidar with a source (left, right, both, down); GOES-19 and GOES-18
35,786 km (NOAA's 22,236 miles); crossing times "planned X, now about Y" where they differ by 10 minutes or more (Suomi NPP,
S5P, FY-3H, FY-3E, FY-3D, GOSAT-GW, Resourcesat-2, CBERS-4, CBERS-4A, Terra, Aqua, Aura); COWVR data stopped 27 Jul 2025, no
label; FY-4A to "no longer sending data" as a backup (public data end 19 Jan 2025; NSMC still lists it as operational);
MicroCarb operating per CNES, still not public (products from Q1 2027); CBERS-4A 628.6 km and past its 5-year design life
(INPE gives no "extended mission"); Terra 693 km; Sentinel owners per CEOS (ESA and the European Commission, with EUMETSAT
or the Netherlands Space Agency where CEOS lists them; Sentinel-6 led by EUMETSAT); SDGSAT-1 "drifting" removed; GEDI no
swath; TRITON no badge (TACC neither says free nor mentions a fee); MSS-1A/1B "freely accessible" per MUST's data policy;
Jason-3 refiled as no account (NOAA NCEI), SARAL and CFOSAT as conditions (AVISO+ licence 3.2; NASA's SARAL route ended);
CYGNSS, WSF-M1 and Suomi NPP statuses confirmed; CloudSat link kept (no NASA collection yet); SWOT link fine; GRACE-FO link
to isdc.gfz.de; EnMAP, PRISMA, PREFIRE, SAGE III and WSF-M1 links replaced (redirect, loop, 404, DOI, 401).
Retired list: data_stopped from the data stop (DMSP F13's 2009 tape-recorder failure, Meteosat-7's last images of 4 Apr
2017, GOES-16 a working backup in on-orbit storage).
Inclusion rule written in README.md and applied (see the log); access badges and access lines; plain-language pass (one job
per line, one freshness wording, AS_OF 2026-10-02); exports type_line, for_line, uses, access_badge, tasked, daylight_only,
look, data_stopped, AS_OF; Arktika-M No.2 (58584 is right) listed, not drawn, as CelesTrak publishes no elements;
bookkeeping (counts, by_family, by_access, excluded); check_reader.py stricter (owner/operator/uses, full dates, exact
numbers with one stated rounding rule).

Still for the page (orbits.astro and its scripts, not this folder): show AS_OF once; section "No longer sending data" with
"Data stopped <date>" from data_stopped; show type_line, for_line and uses and match search on whole words; show
access_badge beside the data link and accessLine; tasked and daylight_only in pass counts; heights from TLEs with the
equatorial radius 6378.137 km (orbits.astro uses 6371 at its `R` and in its apogee/perigee helper), or altKm where given;
re-embed orbits.json (MSS-1A/1B, HydroGNSS-1/2 and Arktika-M No.1 now have CelesTrak elements); the design and
accessibility findings above.

## APPLIED 2026-10-10, second revision (revise_2026_10_10b.py, logged in revision_2026-10-10b.md)
The instrument research's inventory contradictions, each re-read at its source: IASI-NG to operating (Level 1c public
since 7 Oct 2026; drawn as a part of Metop-SGA1); Elektro-L No.3 (images stopped 10 Sep 2026) and COSMIC-2 FM3 (profiles
stopped 27 May 2025) added to the no-longer-sending list and taken off the excluded list; GOES-17 no longer called the
backup (label dropped); 3MI's missed 7 Oct release; DMSP F16-F18 newest public SSMIS data 30 Sep 2026; stop dates of FY-3A,
FY-4A, Aquarius, TROPICS-03/-05, CALIPSO, Aeolus, Jason-1/-2, ERS-2 and Ørsted kept, each with the event it is; FY-3F/FY-3H
2,800 km, EMIT 75 km, HY-2B/HY-2C 1,350 km, Swarm C's magnetometer stop dated; Tanager-1 and PREFIRE freshness re-read;
AS_OF 2026-10-10.

Still open from it:
- DMSP F16, F17, F18: if no public SSMIS file newer than 30 Sep 2026 appears, move them to "No longer sending data" with
  data stopped 2026-09-30 (GPM 1C at GES DISC, RSS daily at GHRC).
- Elektro-L No.3: back to operating if its images resume at a new slot; Elektro-L No.1 (archive folders 2014-2016) and
  No.5 (no page yet) to be judged under the rule; NTs OMZ shows no terms, which the rule asks for.
- The instrument table has no records for elektro-l-no-3 and cosmic-2-formosat-7-fm3.
