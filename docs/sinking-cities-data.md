# Sinking Cities and Deltas: what data exists

> **Correction, 2026-09-26 (after this report was written):** NASA Earthdata access already exists. `EARTHDATA_TOKEN` is in the repository's `.env` (issued 2026-08-29, expires 2026-10-28), and ASF HyP3 reports the account as APPROVED with 8,000 credits. Where this report says an Earthdata account must be registered (the Summary's decisions, section 3 and section 11), read "renew the token before 2026-10-28" instead. The report was written without using any credential, which is why anonymous requests returned HTTP 403.


*26 September 2026. Every source below was checked with a real request on this date, without
creating accounts. Where something could not be checked, the text says so. Rates are vertical and
negative means sinking, unless marked LOS (along the radar's line of sight). "mm/yr" and "cm/yr" are
kept as each source gives them.*

## Summary

An open, satellite-only subsidence monitor for these 12 sites is feasible. It is not ready-made.
Seven findings shape the proposal:

1. **No operational, open, regularly updated ground-motion product covers ASEAN.** Our claim holds.
   - Europe's EGMS and NASA's OPERA DISP-S1 do not reach the region. An ASF search returns 1,152
     OPERA DISP-S1 products at Los Angeles and 0 at Jakarta or Bangkok.
   - The nearest thing is the Philippines' **CopPhil** ground-motion service. It is national, covers
     "over 50%" of the country, and publishes no access terms.
   - A global Copernicus service is still being evaluated. NISAR's own displacement product is
     "coming soon", with no coverage stated.
   - What does exist is one-off research datasets. Section 1 lists them.
2. **Java is already mapped, openly.** Ohenhen et al. 2026 (*Science Advances*) covers the whole island
   for 2017–2023, including all five Indonesian sites. The data are CC BY 4.0.
   - For the mainland deltas, the same group's 2026 *Nature* paper gives 1 km grids, also CC BY 4.0.
   - Manila, Hanoi and Phnom Penh have no open velocity grid.
3. **The no-account path works, with holes.**
   - COMET LiCSAR interferograms are free under the Open Government Licence, need no login, and
     include tropospheric corrections. They reach all 12 sites, but only the northern edge of the
     Mekong Delta: Cần Thơ is covered, **Cà Mau is not**.
   - HCMC, the Mekong Delta and Phnom Penh have no ascending frame.
   - **Five frames stopped updating between March 2023 and May 2025:** HCMC/Mekong/Phnom Penh descending,
     both Bangkok frames, Yangon ascending and Hanoi ascending.
   - On our research VM, reading only the site window from each file took **1.7 MB per interferogram
     pair instead of about 10 MB**, using 87 MB of memory. This makes the Jakarta case's deferred
     LiCSBAS run (gate G-C3, "13 GB") a download of about 2.5 GB.
4. **One free account unlocks everything else: NASA Earthdata.** It gives:
   - ASF's on-demand InSAR processing (HyP3), with 8,000 free credits a month, where an 80 m
     interferogram of up to 4 bursts costs 1 credit;
   - Sentinel-1 downloads;
   - NISAR L-band interferograms, which now exist over all 12 sites since mid-June 2026.

   Without it, HCMC, the Mekong, Phnom Penh and Bangkok, and the ascending views of Hanoi and Yangon,
   cannot be kept current.
5. **GNSS is the weak link.**
   - There is no Nevada Geodetic Laboratory station within 30 km of Jakarta, Semarang or Pekalongan.
     There, only the Susilo et al. stations exist, and they end in 2021.
   - Phnom Penh and Yangon have no usable station.
   - Bandung's stations stopped in 2011.
   - Bangkok, Manila, Hanoi and Cần Thơ have good stations. Cần Thơ's CTHO sank **−53.0 ± 2.1 mm/yr**
     over 2017–2021.
6. **The radar record has holes.**
   - Sentinel-1B's last scene at our sites was on 22 December 2021. That left 12-day sampling until
     Sentinel-1C arrived in April 2025.
   - On some tracks the gaps are years long. The Manila ascending track has no acquisitions from 2022
     to 2024. The Jakarta descending track has 13 scenes across 2023–24.
   - Sentinel-1A's last scene at our sites was on 28 June 2026. Most tracks now get only Sentinel-1D,
     every 12 days. LiCSAR already joins 1A dates to 1D dates, for example with 7-day pairs on the
     Yangon descending frame.
7. **Licences are mixed.**
   - Tay et al. 2022 (five of our cities) and a 2026 Bandung deposit are CC BY-NC.
   - The best Mekong dataset (Dörr 2024) and FABDEM are CC BY-NC-SA.
   - openstudy.id is non-commercial, so all are usable with attribution. Share-alike terms would then
     apply to any derived layer we publish.

**Decisions needed:**
- whether to register a free NASA Earthdata account (recommended; see section 3);
- whether Phase 1 keeps two Vietnamese sites that both need our own processing;
- what the partners supply: GNSS and levelling (list at the end).

## 1. Existing InSAR products

### 1.1 Ohenhen et al. 2026: exactly what it covers

- **Paper:** *Science Advances* 12(15):eaec0172, 8 April 2026, doi:10.1126/sciadv.aec0172. The article
  itself is CC BY-NC 4.0.
- **Data:** Zenodo record 15786357 (concept doi:10.5281/zenodo.15786356), **CC BY 4.0**. It holds two files:
  - `Java_VLM_EW.csv`: 446,891,387 bytes, about 4 million rows. Columns are
    `Longitude,Latitude,VLM_cm_per_yr,VLM_sd_cm_per_yr,EW_cm_per_yr,EW_sd_cm_per_yr`.
  - `RSL_regional.zip`: 360 MB of sea-level projections on a 1 km grid for northern Java.
- **Coverage:** the **whole island**, from 105.21°E to 114.46°E. Supplementary Table S2 gives 122 districts.
- **Period:** 2017–2023.
- **Method:** Sentinel-1, ascending paths 171, 98, 25, 127 and 54, descending paths 47, 149, 76, 3 and 105.
  About 4,000 images at about 75 m spacing, processed with the authors' wavelet-based software
  (WabInSAR).
- **Reference:** vertical is tied to the IGS14 frame through 10 GNSS stations (Nevada + Susilo).
  Validated against 26 stations: r 0.83–0.96, mean difference 0.1 cm/yr.
  **Validation against those same networks is partly circular.**
- **Cautions:**
  - The same coordinates repeat with different values because overlapping frames were not merged.
    The Jakarta case already averages them.
  - Table S1 looks truncated.

**Table S2, our cities** (cm/yr: mean / median / fastest pixel / share of area faster than −1 cm/yr):

| District | Mean | Median | Fastest | Area < −1 |
|---|---|---|---|---|
| Jakarta Utara | −0.71 | −0.41 | −5.64 | 28% |
| Jakarta Barat | −1.07 | −0.89 | −4.77 | 46% |
| Kota Semarang | −1.98 | +0.01 | −12.99 | 29% |
| Demak | −4.32 | −3.71 | −12.56 | 87% |
| Kota Pekalongan | −7.47 | −7.65 | −12.84 | 99% |
| Kota Surabaya | −0.16 | −0.05 | −2.51 | 6% |
| Sidoarjo | −0.99 | −0.89 | −6.37 | 41% |
| Kota Bandung | −3.94 | −2.19 | −14.51 | 61% |
| Bandung regency | −1.45 | −0.14 | −17.12 | 24% |

The paper finds acceleration in Semarang and Pekalongan. It finds Jakarta, Demak, Surabaya and
Sidoarjo linear or slowing.

### 1.2 Multi-city and global studies

| Study | Our sites | Rates | Period | Downloadable data, licence |
|---|---|---|---|---|
| Tay et al. 2022, *Nat. Sustain.* 5:1049, doi:10.1038/s41893-022-00947-z | Jakarta (track 98A), Bangkok (62D), HCMC (18D), Manila (32D), Yangon (33D) | HCMC median −16.2 mm/yr, the fastest of 48 cities; Jakarta median −4.4 mm/yr; Manila median −1.7 mm/yr. **Relative to a local reference point, with the regional ramp removed.** | Sentinel-1, Oct 2014–Apr 2020, one track per city | DR-NTU doi:10.21979/N9/GPVX0F: velocity and standard-deviation GeoTIFFs per city. **CC BY-NC 4.0**, checked through the repository API. |
| Ohenhen et al. 2026, *Nature* 649:894, doi:10.1038/s41586-025-09928-6 | Mekong (grid 104.67–106.86°E, 8.51–11.73°N, so it includes HCMC, Cần Thơ, Cà Mau and probably Phnom Penh), Chao Phraya (Bangkok), Irrawaddy (Yangon), Ciliwung (Jakarta), Brantas (Surabaya). The Red River grid stops at 20.84°N and misses Hanoi. | Chao Phraya: 94% of the delta sinks faster than 5 mm/yr. Mekong: 51%. | Sentinel-1 2014–2023. Tied to IGS14 through Nevada GNSS for 17 deltas, including the Mekong and Chao Phraya; the Irrawaddy is not tied. | Zenodo 18092985: 40 grids at 1 km, including `mekong_vlm.tif`, `chaoPhraya_vlm.tif`, `irrawaddy_vlm.tif`, `ciliwung_vlm.tif` and `brantas_vlm.tif`. **CC BY 4.0**, checked. The 75 m points are only on request. |
| Shirzaei et al. 2024, dataset doi:10.7294/25864435 | Jakarta, Bangkok, HCMC, Yangon | IGS14 mean / 0.135th percentile, mm/yr: Jakarta +0.9 / −41.9; Bangkok −1.8 / −13.0; HCMC −0.3 / −33.2; Yangon −2.3 / −63.1 | not stated | Point CSVs, **CC0** |
| Oelsmann et al. 2026, *Nat. Commun.*, doi:10.1038/s41467-026-72293-z | Jakarta, Bangkok, HCMC, Yangon | Coastal-segment means: Jakarta −13.7, Bangkok −8.5, HCMC −1.7, Yangon −0.04 mm/yr | InSAR, GNSS and glacial-rebound models combined | Zenodo 19830370, CC BY 4.0 (segments, not maps) |
| Wu, Wei & D'Hondt 2022, *GRL*, doi:10.1029/2022GL098477 | Jakarta, Semarang, Surabaya, Bangkok, HCMC, Hanoi, Manila | Semarang and Jakarta faster than 3 cm/yr LOS | Sentinel-1, 2015–2020 | Zenodo 6300903, CC BY 4.0, but **JPG maps only, no numbers** |
| Herrera-García et al. 2021, *Science* 371:34, doi:10.1126/science.abb8549 | all | susceptibility classes, not rates | model | figshare doi:10.6084/m9.figshare.13312070, CC BY 4.0 |
| Davydzenka et al. 2024, *GRL*, doi:10.1029/2023GL104497 | all | machine-learning prediction at about 1 km | model | Zenodo 10223637, CC BY 4.0 |

**These rates cannot be compared directly.** HCMC's median is −16.2 mm/yr in Tay (relative), +1.3 mm/yr
in Shirzaei (IGS14) and −1.7 mm/yr in Oelsmann (coastal). The differences come from the reference frame,
LOS versus vertical, and the area averaged.

InSAR also misses shallow compaction under buildings on piles. In the Mekong the difference can be
several cm/yr (Minderhoud, Shirzaei & Teatini 2025, *Earth's Future*, doi:10.1029/2024EF005539).

### 1.3 Site-by-site studies

These are the key studies only. "Data: none" means no deposit was found.

- **Jakarta**
  - Abidin et al. (levelling and GPS, 1982–2011): up to 25–28 cm/yr in the 1990s and 2000s. FIG 2015 summary:
    http://www.fig.net/resources/proceedings/fig_proceedings/fig2015/papers/ts04i/TS04I_abidin_andreas_et_al_7568.pdf
    Key papers: doi:10.1007/s11069-011-9866-9 and doi:10.5194/piahs-370-15-2015. Data: none.
  - Chaussard et al. 2013, *RSE* 128:150, doi:10.1016/j.rse.2012.10.015. ALOS, 2007–2009, max 21.8 cm/yr.
    Data: none.
  - Also: Ohenhen 2026, Tay 2022, Shirzaei 2024, and a Jakarta raster for 2016–2024 (Zenodo 19456870,
    CC BY, method unclear).
- **Semarang–Demak**
  - Chaussard 2013: Semarang max 13.0 cm/yr.
  - Yastika et al. 2019, *Adv. Space Res.*, doi:10.1016/j.asr.2018.11.008. Envisat, ALOS and Sentinel-1,
    2003–2017, 4–15 cm/yr.
  - Aditiya & Ito 2023, *JAG*, doi:10.1016/j.jag.2023.103579. Sentinel-1, 2015–2022: Semarang 10–12 cm/yr,
    Demak 7–10 cm/yr.
  - None of these deposited data. The only open field is Ohenhen 2026.
- **Pekalongan**
  - Sidiq et al. 2023, doi:10.1088/1755-1315/1276/1/012014. Sentinel-1 persistent-scatterer InSAR with
    GACOS, 2016–2023, max 16 cm/yr.
  - Chaussard 2013: 10.5 cm/yr.
  - Susilo's CPKL station: **−107 mm/yr**.
  - Data: Ohenhen only.
- **Surabaya–Sidoarjo**
  - Chaussard 2013: Sidoarjo max 16.5 cm/yr (the Lusi mud volcano and gas extraction). **Surabaya showed
    no subsidence above 2 cm/yr.**
  - Anjasmara et al. 2020, doi:10.18517/ijaseit.10.1.6749: up to −4.5 cm/yr LOS.
  - Sidiq et al. 2025, doi:10.3390/app15073732, puts Surabaya at 6–14 cm/yr. **This conflicts with Ohenhen
    (fastest −2.5) and with Chaussard.**
- **Bandung**
  - Abidin et al. 2013, doi:10.1007/s12665-012-1848-z. GPS 2000–2011, average −8 cm/yr, up to −23.
  - Rygus et al. 2023, doi:10.3390/rs15153776. Sentinel-1, up to 18.7 cm/yr.
  - **Deposit:** Achmad et al. 2026, Zenodo doi:10.5281/zenodo.22275256. MintPy output for 2018–2024,
    **CC BY-NC 4.0**. The velocity file is 174 MB. No paper is linked.
- **Metro Manila and Bulacan–Pampanga**
  - Raucoules et al. 2013, *RSE* 139:386, doi:10.1016/j.rse.2013.08.021. ERS and Envisat, 1993–2010:
    about 15 cm/yr locally and 13 cm/yr in Valenzuela–Meycauayan.
  - Espiritu et al. 2022, doi:10.1007/s11069-022-05509-2. Sentinel-1, 2015–2019: Bulacan at least 4 cm/yr LOS.
  - Sulapas et al. 2024, *JAG*, doi:10.1016/j.jag.2024.104107. LiCSAR plus LiCSBAS, 2014–2020: Bulacan
    max 10.9 cm/yr. This shows **the no-account path has already been used here**.
  - Lagmay et al. 2026 report, Zenodo doi:10.5281/zenodo.21988022 (PDF only): Masantol max 5.3 cm/yr.
  - Tay 2022 (Manila only).
  - **No deposited velocity field for Bulacan–Pampanga.**
- **Ho Chi Minh City**
  - Erban, Gorelick & Zebker 2014, *ERL*, doi:10.1088/1748-9326/9/8/084010. ALOS, 2006–2010, about 4 cm/yr.
  - Duffy et al. 2020, doi:10.3390/rs12244130. Sentinel-1, 2017–2019, max 53 mm/yr.
  - **Deposit:** Ho Tong Minh / Dinh, Zenodo 5497723. Vertical and east-west GeoTIFFs at 50 m for 2014–2020,
    max 80 mm/yr, **CC BY 4.0**, checked.
- **Mekong Delta**
  - Erban 2014: 1–4 cm/yr.
  - Minderhoud et al. 2017, doi:10.1088/1748-9326/aa7146. Groundwater model: pumping gives 11 (7–18) mm/yr on
    average. The model is not deposited.
  - Copernicus Emergency Management Service activations EMSN057/062 (Minderhoud et al. 2020,
    doi:10.5194/piahs-382-327-2020). Sentinel-1, 2014–2019, 20–50 mm/yr in built-up areas.
  - **Deposit:** Dörr, Schenk & Hinz 2024, doi:10.1109/JSTARS.2024.3420130. Sentinel-1, 2017–2022, over
    70 mm/yr in cities. KIT RADAR4KIT doi:10.35097/YYpQiWnfZaqMVybS, 6.1 GB, **CC BY-NC-SA 4.0**,
    no account needed.
  - Also the Ohenhen 2026 Mekong grid.
- **Bangkok**
  - Phien-wej et al. 2006, doi:10.1016/j.enggeo.2005.10.004: 120 mm/yr in the early 1980s.
  - Aobpaet et al. 2013, doi:10.1080/01431161.2012.756596. RADARSAT-1, 2005–2010, up to about 30 mm/yr.
  - Soonthornrangsan et al. 2025, doi:10.1111/gwat.13443: Royal Thai Survey levelling 1978–2020, mean
    2.1 cm/yr. The repository (Apache-2.0) appears to include the levelling; the data licence is unclear.
  - Also Tay, Shirzaei, Ohenhen (Chao Phraya).
- **Hanoi**
  - Dang et al. 2014, doi:10.5194/nhess-14-657-2014. ALOS, 2007–2011, up to 68 mm/yr.
  - Nguyen et al. 2022, doi:10.1016/j.enggeo.2022.106555. Multi-sensor, 2007–2018, peak about 50 mm/yr,
    slowing in the centre.
  - Bui et al. 2021, doi:10.1080/15481603.2020.1868198. Sentinel-1, 2016–2020, about 5 mm/yr bowls, checked
    against GNSS station JNAV.
  - **No open velocity grid.**
- **Phnom Penh:** **no dedicated study found.** The Ohenhen Mekong grid's box includes the city; whether it
  has valid pixels there was not checked.
- **Yangon**
  - van der Horst et al. 2018, *RSE* 217:101, doi:10.1016/j.rse.2018.08.004. Sentinel-1, 2015–2017,
    locally over 110 mm/yr. Data: none.
  - Also Tay, Shirzaei, and the Ohenhen Irrawaddy grid, which is not tied to GNSS.

### 1.4 Operational products: the check

| Product | ASEAN coverage | Open? |
|---|---|---|
| EGMS (Copernicus, Europe) | none | free, with registration |
| OPERA DISP-S1 (NASA) | none. **ASF search: 0 products at Jakarta and Bangkok, 1,152 at Los Angeles.** | open |
| NISAR | Interferograms (GUNW) exist over all 12 sites from mid-June 2026. Level-3 displacement is made only for calibration and validation sites. OPERA DISP-NI is "coming soon" (https://nisar-docs.asf.alaska.edu/products-overview/). | Earthdata login |
| COMET LiCSAR | interferograms for all 12 sites, the Mekong only in part. Velocity maps only for the Alpine-Himalayan belt, Tibet and Anatolia (https://comet.nerc.ac.uk/comet-lics-portal-velocities/). | yes, no login |
| CopPhil (Philippines, PhilSA) | over 50% of the Philippines; north Manila Bay faster than 10 cm/yr. Line-of-sight, GNSS-calibrated and 3-D products (https://copphil.philsa.gov.ph/blog/how-copphil-tracks-ground-movement-across-the-philippines/, 30 June 2026) | **access terms and licence not published** |
| Earth Observatory of Singapore remote sensing lab | event products only; no subsidence velocities | yes |
| Sentinel Asia, UNESCO subsidence initiative, GISTDA, ASEAN space centre (ARTSA), BIG/BRIN | nothing operational found | — |
| Copernicus Global Ground Motion Service | under evaluation (Dehls et al. 2026, doi:10.5194/isprs-archives-XLIX-B3-2026-1457-2026) | — |
| Commercial (TRE Altamira, Sensar, Gisat) | project-based | no |

**Wording for the proposal:** "No operational, open, regularly updated ground-motion product covers
ASEAN cities. Research datasets exist for single periods, mostly before 2023, under mixed licences.
The Philippines' CopPhil service is national, and its terms are not public."

## 2. COMET LiCSAR and LiCSBAS: the no-account path

**The answer is yes, for the history of all 12 sites, the Mekong only in part.** It is not a 12-day
monitor everywhere.

**Access and licence:**
- **Where the files are.** The index is
  `https://gws-access.jasmin.ac.uk/public/nceo_geohazards/LiCSAR_products/<track>/<frame>/`.
  - Each interferogram entry is a small stub that links to the CEDA archive
    (`https://data.ceda.ac.uk/neodc/comet/data/licsar_products/...`, redirected to `dap.ceda.ac.uk`).
  - An anonymous request for one unwrapped interferogram returned HTTP 200 (7.7 MB).
- **Licence.** **Open Government Licence v3.0, no registration** (CEDA record
  https://catalogue.ceda.ac.uk/uuid/52cda2e0e6c04272ae15ac836c1e8493).
  - Cite Lazecký & Maghsoudi 2022 for the dataset, and Lazecký et al. 2020, *Remote Sensing* 12:2430,
    doi:10.3390/rs12152430 for the method.
  - The acknowledgement "contains modified Copernicus Sentinel data" is required.
- **Scope.** LiCSAR's stated purpose is "tectonic and volcanic areas". That explains the missing and stale
  frames.
- **What comes with each date.**
  - A GACOS tropospheric delay (`sltd.geo.tif`) was present in the sampled dates of every frame except
    the Phnom Penh frame `091D_07853`.
  - Some frames add an ERA5-based delay (`icams`), an ionosphere layer and a solid-earth tide layer.
  - **No GACOS request is needed.**
- **LiCSBAS** is GPL-3.0 (Morishita et al. 2020, *Remote Sensing* 12:424, doi:10.3390/rs12030424). It is
  already cloned at `cases/jakarta-sinking/tools/LiCSBAS`.

**Frames per site.** Each frame's footprint polygon was tested against the site points. Counts come from
each frame's `interferograms/` listing. "Stopped" means no interferograms after that date.

| Site | Descending frame | Ascending frame |
|---|---|---|
| Jakarta | 047D_09652_111009: 1,038 interferograms, Nov 2014–Aug 2026, **gap 2023–24** | 098A_09673_121312: 1,543, Oct 2014–Apr 2026 |
| Semarang–Demak | 076D_09725_121107: 1,376, to Apr 2026 | 127A_09749_121312: 2,016, to Jul 2026 |
| Ho Chi Minh City | 018D_07883_141413: 1,810, Jan 2017–**May 2025 (stopped)** | **none**: track 128A is not processed here |
| Mekong Delta | 018D_07883_141413, same frame; it reaches only 9.81°N, so **Cần Thơ is covered and Cà Mau is not** | **none** (track 26A) |
| Bangkok | 062D_07629_131313: 1,979, to **Dec 2024 (stopped)** | 172A_07686_131012: 1,299, to **May 2025 (stopped)** |
| Manila, Bulacan–Pampanga | 032D_07536_111313: 2,888, to Aug 2026. The best stack. | 142A_07606_131313: 2,018, and 142A_07411_111313 for north Pampanga. **None in 2022–23.** |
| Pekalongan | 076D_09725_121107 (as above) | 025A_09718_120810: 1,081, to Sep 2026; thin in 2022 |
| Surabaya | 003D_09757_111111: 1,036, to Jul 2026; thin in 2022–24 | 054A_09773_111213: 2,269, to Sep 2026 |
| Bandung | 149D_09700_081210: 1,203, to Apr 2026 | 098A_09673_121312 (as Jakarta) |
| Hanoi | 091D_06853_131313: 1,448, to Jun 2026 | 128A_06962_131311: 366, sparse, **stopped Mar 2023** |
| Phnom Penh | 018D_07883_141413 (stopped May 2025) and 091D_07853_131313 (2,021, to Jun 2026, no GACOS in the sampled dates) | **none** (track 26A) |
| Yangon | 033D_07310_141216: 2,694, to Aug 2026 | 143A_07274_171614: 1,620, **stopped Feb 2024** |

**Across the 1A-to-1D switch.** LiCSAR has kept going through the change of satellite:
- 033D links 18 June (1A) to 25 June (1D);
- 032D and 127A run through July;
- 054A bridges a 55-day gap on track 54.

**Test on the research VM** (26 September, `nice -n 19`, 87 MB peak, test directory deleted afterwards):
- **The files allow partial reads.** LiCSAR's GeoTIFFs are tiled (256 × 256, deflate), and the server
  accepts byte-range requests, so a program can read only the site window over HTTP.
- **Result.** Reading the Jakarta clip (106.6–107.1°E, 6.45–6.0°S, 500 × 450 pixels) from 10 pairs of the
  098A frame fetched **17.0 MB, or 1.7 MB per pair (unwrapped phase plus coherence), in 25.5 s**. The full
  files are about 10 MB per pair.
- **Jakarta estimate.** The Jakarta frame has 1,386 interferograms since 2017, so about 2.4 GB and about
  1 hour of sequential downloading. Tropospheric and geometry layers add little. The old estimate was
  13 GB.

**Can LiCSBAS itself run on the VM?** Probably yes on clipped areas. **It was not run.**
- **Memory.** Step 13, the time-series inversion, works in patches sized by `--mem_size`, and shrinks them
  itself when RAM is short.
  - A 500 × 450 clip with 300 dates holds a displacement cube of 270 MB.
  - With `--mem_size` of about 400, it should fit under the 800 MB limit while the air-quality model runs.
- **Disk.** About 3–5 GB per site if done one site at a time. The VM has 17 GB free.
- **Two blockers:**
  1. LiCSBAS needs the GDAL Python bindings, and the VM has none. That means installing the system package
     `python3-gdal` or a conda environment.
  2. Step 01 downloads whole files. A small script of our own would fetch the clipped windows into
     LiCSBAS's folder layout instead, then run steps 02, 03 (GACOS) and 11–16.
- **Too big as is.** The Mekong region (about 1.6° × 1.8°) is about 10 times the Jakarta area. It needs
  multilooking or tiling.

## 3. Sentinel-1 for our own processing

**Scenes per site and track** (ASF search API, anonymous, IW SLC, a point at each site). "Since Jul 2026"
counts scenes from 1 July to 25 September 2026 and which satellites took them.

| Site | Track: scenes Jan 2017–Sep 2026 | Since Jul 2026 | Holes |
|---|---|---|---|
| Jakarta | 98A: 288 · 47D: 198 | 1D only (7; 3) | 47D: 9 scenes in 2023, 4 in 2024 |
| Semarang–Demak | 127A: 417 · 76D: 258 | 127A 1C+1D (9) · 76D 1D (7) | 127A: 12 in 2022, 17 in 2023 |
| Ho Chi Minh City | 18D: 462 · 128A: 288 | 18D 1C+1D (14) · 128A 1D (7) | 128A starts Mar 2017 |
| Mekong (Cần Thơ, Cà Mau) | 18D: 445 · 26A: 311–317 | 1D only (7; 7) | 26A starts Mar 2017 |
| Bangkok | 62D: 392 · 172A: 278 | mostly 1D | — |
| Manila, Bulacan–Pampanga | 32D: 322 · 142A: 202 | 32D 1C+1D (11) · 142A 1C (7) | **142A: 0, 0 and 1–2 scenes in 2022–2024** |
| Pekalongan | 76D: 258 · 25A: 236 | 1D only | 25A: 6 in 2022 |
| Surabaya | 54A: 270 · 3D: 191 | 1D only | 3D: 9, 4 and 6 in 2022–24 |
| Bandung | 98A: 290 · 149D: 263 | 1D only | — |
| Hanoi | 91D: 290 · 128A: 280 | 1D only (4; 7) | — |
| Phnom Penh | 18D: 462 · 26A: 426 · 91D: 368 | 1C+1D on all three | — |
| Yangon | 143A: 422 · 33D: 311 | 1D only | 33D: 1 in 2017, 20 in 2018 |

**Fleet dates at our sites** (from the same search):
- Sentinel-1B's last scene: 22 December 2021.
- Sentinel-1C's first: 13 April 2025.
- Sentinel-1D's first: 21 April 2026.
- Sentinel-1A's last: **28 June 2026**.

After the switch, 1D dates fall about 7 days after the old 1A dates. The burst grid is unchanged, so the
stacks continue.

**Access:**
- **ASF search:** anonymous (used here).
- **ASF download:** needs a NASA Earthdata login. An anonymous request for an SLC returned HTTP 403.
- **Copernicus Data Space:** needs a free account. Not tested today.
- **Earth Observatory of Singapore archive on AWS**, `s3://sentinel1-slc-seasia-pds`
  (https://registry.opendata.aws/sentinel1-slc-seasia-pds/):
  - Region ap-southeast-1, the same region as our VM. **No account.** Licence: the Sentinel data policy.
  - It holds whole SLC scenes (4–8 GB each) **from 2014 to 4 April 2024 only**; its catalogue was last
    updated in December 2025.
  - Spot checks found 27 of 28 site scenes.
  - It is a no-account source of raw data up to April 2024. Whole-scene processing is too heavy for our VM.
- **Already-processed interferograms** at ASF (Earthdata login):
  - **NISAR GUNW**, L-band, 12-day, from mid-June 2026. It is at every site, on two or three tracks each:
    for example 15 at Jakarta and 28 at Cần Thơ. This is a second sensor that keeps coherence better over
    vegetation, which matters for the Mekong.
  - **ARIA Sentinel-1 GUNW** from JPL: **5,305 at Manila (2014–2025, tracks 32 and 142)**, 11 at Semarang,
    and none at most other sites.

**ASF HyP3 on-demand processing** (https://hyp3-docs.asf.alaska.edu/):
- **Account:** Earthdata login.
- **Free credits:** 8,000 a month on the free tier (HyP3 Basic). Extra credits cost US$0.05 each
  (HyP3+).
- **Burst interferogram costs** (single- and multi-burst jobs):

  | Pixel spacing | 1 credit | 5 credits | 10 credits |
  |---|---|---|---|
  | 80 m | 1–4 bursts | 5–12 bursts | 13–15 bursts |
  | 40 m | 1–3 bursts | 4–9 bursts | 10–15 bursts |

- **Output:** unwrapped phase (SNAPHU), coherence, look vectors and a DEM. It is ready for MintPy.
- **Caveats:** links expire after **14 days**, and **all jobs are publicly visible**.
- **Example:** a site the size of Jakarta covers about 1–4 bursts per track. So a 2017–2026 backfill with
  three connections per date costs about 900 credits per track at 80 m.

**What the owner would sign up for:** **one free NASA Earthdata account**
(https://urs.earthdata.nasa.gov/). It covers HyP3, Sentinel-1 downloads, NISAR and ARIA.
- Copernicus Data Space is optional; it is a second source of the same scenes.
- Google Earth Engine is needed only for Dynamic World, and a no-account alternative exists (section 6).

## 4. GNSS per site

- **Nevada Geodetic Laboratory (NGL):**
  - Station list: `DataHoldings.txt`, downloaded 26 September; the server copy was last changed 25 September.
  - Velocities: the IGS20 MIDAS file `gps_timeseries/IGS20/midas/midas.IGS.txt`, dated 25 September 2026.
  - Access: no account. Citation: Blewitt, Hammond & Kreemer 2018, *Eos* 99, doi:10.1029/2018EO104623.
  - MIDAS vertical rates are in IGS20, in mm/yr.
- **Susilo et al. 2023:** *Scientific Data* 10:421, doi:10.1038/s41597-023-02274-0; Zenodo 7775016,
  CC BY 4.0. The values below are the published Table 2 figures.

| Site | Stations within about 30 km (span, vertical mm/yr) | Verdict |
|---|---|---|
| Jakarta | **No NGL station.** Susilo: CJKT −6.4, CTGR −2.9 (Tangerang), CBTU −0.5 (Bekasi regency, about 25 km east). All three run 2010–2021. | GNSS until 2021 only |
| Semarang–Demak | **No NGL station.** Susilo CSEM −0.8, which sits outside the subsidence bowl. Nothing in Demak. | **weak** |
| Ho Chi Minh City | HCMC 2016–2019, +1.6 ± 2.3. Three others each run less than 1 year. | **weak** |
| Mekong Delta | **CTHO 2017–2021, −53.0 ± 2.1.** HGAN 2018–19, −21 ± 9. CMAU 2018–19 (1.3 years, no usable trend). | one good station |
| Bangkok | **CUSV 2008–2026, −4.1 ± 0.6.** CUUT 2015–22, −4.5 ± 1.1. SPK3 (Samut Prakan) 2017–21, −1.3 ± 1.1. KMIT 2024–26. | good |
| Manila, Bulacan–Pampanga | **PIMO 1999–2026, −0.7 ± 1.2.** PTAG 2011–2026, +2.3 ± 1.1. PTGG and PLU1 near 0. **PSRF (Bulacan) 2014–2025, −10.2 ± 3.7.** PFLO (Pampanga) 2008–2025, +0.9 ± 1.9. | good in Manila, one in Bulacan |
| Pekalongan | **No NGL station.** Susilo **CPKL 2010–2021, −107.0.** | one station, until 2021 |
| Surabaya | CSBY: NGL 2013–2026 −0.9 ± 3.5; Susilo −2.2. | adequate |
| Bandung | ITB1 2007–2011, −7.1 ± 2.7. CLBG 2008–10. **Nothing since 2011.** | **weak** |
| Hanoi | JNAV 2014–2026, +0.2 ± 0.9. **HN_0 2016–2019, −29.9 ± 2.0.** HNOI 2019–21, −7.5 ± 3.3. HUMG 2024–26, −2.3 ± 3.0. | good |
| Phnom Penh | PENH 1998–2009 (only 23 solutions), GR25 (3 months in 2017). No velocities. | **none** |
| Yangon | YANG 2024–25 (14 solutions), NGYA (7 solutions). No velocities. | **none** |

**Other networks:**
- **Indonesia, BIG's InaCORS:** a login on the SRGI portal, reportedly only the last 12 months. The portal
  could not be reached today.
- **Philippines, NAMRIA PAGeNet:** a registration fee of Php 1,000; 30-second data is free after that;
  older files by request
  (https://pagenet.namria.gov.ph/AGN/ServicesAndFees.aspx).
- **Philippines, PHIVOLCS:** no public download found.
- **Thailand:** about 222 CORS stations. No public data archive; there is a processing service and a
  licence for real-time use (HII).
- **Viet Nam, VNGEONET:** 65 CORS stations behind a login and fees.
- **Cambodia, Khmer GEONET:** 5 stations, registration needed.
- **Myanmar:** a tectonic network run with the Earth Observatory of Singapore; no data policy published.
- **Published vertical-rate tables:** Susilo 2023 (Java). Worashotsakdakorn et al. 2025,
  doi:10.4186/ej.2025.29.3.1, has 8 Gulf of Thailand stations but none in Bangkok. **No table was found for
  Manila or Bulacan.**
- **Levelling:** Bangkok's Royal Thai Survey series (via Soonthornrangsan 2025) and the Mekong pilot site
  (Dörr 2026, Zenodo doi:10.5281/zenodo.18800032, CC BY 4.0: wells, extensometer and levelling).

## 5. Exposure and elevation layers

| Layer | Licence | Access | Notes |
|---|---|---|---|
| WorldPop R2025A, 2015–2030 annual, 100 m (doi:10.5258/SOTON/WP00839) | CC BY 4.0 | anonymous | the Jakarta case uses constrained 2020 |
| GHSL GHS-POP and GHS-BUILT-S/V R2023A, 1975–2030 every 5 years | CC BY 4.0 | anonymous (JRC, `s3://jrc-ghsl`) | 2025 and 2030 are projections |
| Google Open Buildings v3 and **2.5D Temporal, 2016–2023** (height, 4 m) | CC BY 4.0 or ODbL | anonymous buckets | covers KH, ID, PH, TH, VN; Myanmar not confirmed |
| Microsoft building footprints | **CDLA-Permissive-2.0 since 11 Mar 2026** (was ODbL) | anonymous | |
| Copernicus GLO-30 DEM | Copernicus GLO-30 licence (free, no non-commercial clause; keep the © DLR/Airbus notice) | anonymous on AWS | a surface model: roofs and trees included |
| **DeltaDTM** v1.1 (Pronk et al. 2024, doi:10.1038/s41597-024-03091-9; data doi:10.4121/21997565) | **CC BY 4.0** | anonymous | a coastal terrain model below +10 m; mean absolute error 0.45 m. Its 2026 version referenced to mean sea level is CC BY-NC-SA. |
| **FABDEM** V1-2 (doi:10.5523/bris.s5hqmjcdj8yo2ibzi9b4ew3sn) | **CC BY-NC-SA 4.0** | open download (timed out today) | usable non-commercially; the share-alike terms pass on to any derived layer |
| GEDTM30 v1.2.0 (doi:10.5281/zenodo.18887460) | CC BY 4.0 | anonymous | a terrain model built with lidar |
| FathomDEM | CC BY-NC-SA 4.0 | **access request on Zenodo** | |
| Minderhoud 2019 Mekong DEM (doi:10.1594/PANGAEA.902136) | CC BY 4.0 | anonymous | a 500 m grid; mean delta elevation about 0.8 m |
| MERIT DEM | CC BY-NC 4.0 or ODbL | form, then an emailed password | |
| CoastalDEM v2.1 | proprietary | request | not needed |
| DEMNAS (Indonesia) | not verified | login | the Jakarta case's planned upgrade (decision D19) |
| Aqueduct Floods v2 (WRI), about 1 km | CC BY 4.0 | anonymous | coastal maps come "with subsidence" and "without subsidence" |
| COAST-RP storm-tide return periods (doi:10.4121/13392314) | CC BY 4.0 | anonymous | |
| Deltares global flood maps 2018/2050 (Planetary Computer) | CDLA-Permissive-1.0 | anonymous | |
| IPCC AR6 sea-level projections, **without the background term** (doi:10.5281/zenodo.5967269) | CC BY 4.0 | anonymous | the standard set's background term is mostly land motion. **Use this version, or subsidence is counted twice.** |
| UNOSAT Jakarta flood extent, 2 Jan 2020 (used by the Jakarta case) | CC BY-SA (HDX listing) | anonymous | preliminary |
| Sentinel Asia / EOS ARIA-SG flood proxy, 2 Jan 2020 (used by the Jakarta case) | **no licence stated** | anonymous | ask before republishing |
| Jakarta Satu BPBD flood history (used by the Jakarta case) | no explicit licence | anonymous | as the Jakarta README already notes |

**Industrial estates:**
- **Indonesia:** Kemenperin's 2026 shapefile of 153 existing estates
  (https://satudata.kemenperin.go.id/api/3/action/package_show?id=2025-peta-kawasan-industri-eksisting-skala-1-50-000).
  No licence is stated.
- **Thailand:** an IEAT table from 2015 on Open Development Mekong, CC BY.
- **Philippines:** a PEZA table from 2018 (XLS).
- **Viet Nam:** no open polygons.
- **Everywhere:** OpenStreetMap `landuse=industrial` (ODbL).

## 6. Drivers

**Groundwater rules.** Each rule has a date, so each gives a before/after test:

| Place | Rule and date | Open data |
|---|---|---|
| **Bangkok** | Critical zones in 1983, 1995 and 2003 (7 provinces). Pumping charge: 1 baht/m³ from Feb 1985; 3.5 by 1994 (sources differ); raised towards 8.5 from Aug 2000; preservation fee from 2004, total 17 baht/m³ from 2006; cut to 13 in 2012. Sources: World Bank GW-MATE case 20, https://documents1.worldbank.org/curated/en/750761468304831965/pdf/518250BRI0Box31GWMATE1CP1201Bangkok.pdf ; DGR https://www.dgr.go.th/th/newsAll/124/3737 | Pumping volumes only in PDFs: 2.4 million m³/day in 2000, 0.84 in 2015. IGRAC holds 511 Thai monitoring wells for 2004–2024 (open), but coverage of Bangkok's aquifers was not checked. DGR monitoring endpoints are undocumented. |
| **Jakarta** | Pergub DKI 93/2021 zones free of groundwater: **abstraction banned from 1 Aug 2023** for large buildings in 12 corridors and 9 districts (https://peraturan.bpk.go.id/Details/195633/pergub-prov-dki-jakarta-no-93-tahun-2021). An expansion is under review (Aug 2026). | Zone map is a scanned image only |
| **Indonesia, national** | Permen ESDM 14/2024 (replaces Kepmen 291.K/2023): no new permits in "damaged" basins. Jakarta, Bandung–Soreang, Pekalongan–Pemalang and Semarang are classed damaged. | Conservation zones as a queryable layer (https://geoportal.esdm.go.id/gis4/rest/services/BGE_AT/Zona_Konservasi_Air_Tanah/MapServer/0): 455 polygons, no year field, no licence stated. Permits and well data are not public. |
| **Viet Nam** | Law on Water Resources 28/2023 (from 1 Jul 2024). **Decree 53/2024 replaces Decree 167/2018** (confirmed only via a law-firm summary). HCMC: extraction reported down from 716,581 to 252,528 m³/day by end-2024 (Tuoi Tre; a 2025 paper gives a different figure). 80 restricted areas declared in July 2026. | No map data. The national monitoring agency's site was unreachable. Open well series: GFZ, 88 Mekong boreholes, weekly 1996–2017, CC BY 4.0, doi:10.5880/gfz.4.4.2020.006 |
| **Philippines** | NWRB 2004 moratorium on new deep wells in critical areas: Guiguinto, Bocaue, Marilao, Meycauayan and 11 Metro Manila cities. **Pampanga is not listed.** | The regulator's site is behind a bot challenge. No public permit data. |
| **Cambodia, Myanmar** | Cambodia: licences required under the 2007 law. Myanmar: no groundwater law. | Cambodian well locations for 2010 (CC BY); nothing for Myanmar |

**Broad-scale water data:** GRACE/GRACE-FO water storage (CSR and GFZ open; JPL needs Earthdata) and
WaterGAP 2.2e net abstraction (CC BY 4.0, 0.5°). Both are too coarse for cities. They serve only as
regional context.

**Land use:**
- **Impact Observatory 10 m annual land cover, 2017–2024:** CC BY 4.0, anonymous from
  `s3://io-10m-annual-lulc`. **This is the no-account choice.**
- **Dynamic World:** CC BY 4.0, but **only through Google Earth Engine, which needs an account.**
- **ESA WorldCover 2020/2021:** the two years use different algorithms, so change between them is not
  clean.
- **Mekong land use 2000–2020:** Mendeley, doi:10.17632/kpftzmsyyz.2, CC BY 4.0.

**Building load:**
- **Google Open Buildings 2.5D Temporal:** annual height and presence, 2016–2023. It is the best source for
  recent load change.
- **GHSL built-up volume:** every 5 years from 1975.
- **WSF Evolution:** extent only, 1985–2015.

## 7. Compute and cost

| Task | Where | Estimate |
|---|---|---|
| LiCSAR clipped download, one site, two frames | research VM | measured rate: 1.7 MB and 2.5 s per pair. For about 2,300–4,300 pairs (Jakarta to Manila): **4–7.5 GB, 1.5–3 h sequential**. |
| LiCSBAS inversion, one clipped frame | research VM | **not measured.** Fits in memory with `--mem_size` of about 400. CPU time is likely hours, not days. |
| HyP3 burst interferograms, 2017–2026 backfill | ASF cloud | about 900 interferograms per track, at 1–5 credits each at 80 m depending on burst count. **Phase 1 total: roughly 10,000–60,000 credits, or 2–8 months of the free allowance.** The Mekong is the largest. |
| HyP3 routine updates, all 12 sites | ASF cloud | about 5 new interferograms per track per month: **roughly 120–600 credits a month**, inside the free tier |
| MintPy time series on HyP3 output | research VM | similar in size to LiCSBAS on clipped areas |
| Processing raw scenes ourselves (ISCE2) | not the VM | each scene is 4–8 GB and a track has about 300 scenes. This needs a large cloud machine, e.g. r7i.2xlarge (8 vCPU, 64 GB) at **US$0.64/h** in Singapore, plus terabytes of disk. It is not needed if HyP3 is used. |
| Training AI models (atmosphere cleaning, unwrapping-error detection, change detection) | GPU | g4dn.xlarge (T4) at **US$0.74/h** in Singapore; runs of 5–20 h cost US$4–15. Inference runs on CPU. |
| Driver attribution (gradient boosting and similar) | research VM | CPU is enough |

**Prices** are on-demand Linux, Singapore, from AWS's public price file on 26 September. The t3.medium
costs US$0.053/h.
- **A caveat about the VM:** the t3.medium is a burstable instance, with a baseline of 20% of each vCPU.
  Runs above that baseline are billed per vCPU-hour in the default "unlimited" mode (AWS burstable docs).
  For a few hours of LiCSBAS the extra cost is small. For all-day jobs it adds up.

## 8. Per-site verdict

"Ready" means an open velocity field exists and LiCSAR covers both geometries up to 2026. "Own processing"
means HyP3 (Earthdata) is needed for at least one geometry or for current updates. "Weak validation" means
no usable GNSS overlaps 2017 onwards.

| Site (phase) | Open velocity data and rates | LiCSAR | Sentinel-1 2017–2026 | GNSS | Verdict |
|---|---|---|---|---|---|
| Jakarta (1) | Ohenhen 2026 (fastest −5.6 cm/yr, 2017–23); Tay, Shirzaei; historic 25–28 cm/yr | 098A to Apr 2026; 047D to Aug 2026 (gap 2023–24) | 98A 288, 47D 198 | CJKT, CTGR, CBTU to 2021; no NGL | **Ready.** No GNSS after 2021. |
| Semarang–Demak (1) | Ohenhen (Semarang fastest −13.0, Demak mean −4.3 cm/yr) | 127A to Jul 2026; 076D to Apr 2026 | 127A 417, 76D 258 | CSEM only, outside the bowl | **Ready, weak validation** |
| Ho Chi Minh City (1) | Dinh/Ho Tong Minh 2014–20 (max 80 mm/yr, CC BY); Tay (median −16.2 relative); Ohenhen Mekong 1 km | descending only, stopped May 2025 | 18D 462, 128A 288 | HCMC 2016–19 only | **Own processing, weak validation** |
| Mekong Delta (1) | Ohenhen Mekong 1 km; Dörr 2017–22 (over 70 mm/yr in cities, CC BY-NC-SA); EMS 2014–19 | Cần Thơ only (descending, stopped May 2025); **Cà Mau none** | 18D 445, 26A ~314 | **CTHO −53.0** (2017–21) | **Own processing** |
| Bangkok (1) | Tay; Shirzaei (mean −1.8); Ohenhen Chao Phraya; Aobpaet 2005–10 (up to 30 mm/yr) | both, but stopped Dec 2024 and May 2025 | 62D 392, 172A 278 | **CUSV −4.1** (2008–2026) and three others | **Ready for history; own processing for updates** |
| Manila, Bulacan–Pampanga (1) | Tay (Manila only); Raucoules 1993–2010 (about 15 cm/yr); Sulapas 2014–20 (Bulacan 10.9 cm/yr). **No open grid for Bulacan.** ARIA's 5,305 interferograms. | 032D to Aug 2026; 142A with **no data 2022–23** | 32D 322, 142A 202 | PIMO, PTAG, PTGG, PLU1; **PSRF −10.2** | **Ready** (processing needed to make the first open grid for Bulacan) |
| Pekalongan (2) | Ohenhen (mean −7.5, fastest −12.8 cm/yr); Sidiq up to 16 cm/yr | 076D to Apr 2026; 025A to Sep 2026 | 76D 258, 25A 236 | **CPKL −107** (to 2021) | **Ready**, single station |
| Surabaya (2) | Ohenhen (Surabaya fastest −2.5, Sidoarjo −6.4 cm/yr); **the literature conflicts** | 054A to Sep 2026; 003D thin 2022–24 | 54A 270, 3D 191 | CSBY to 2026 | **Ready** |
| Bandung (2) | Ohenhen (Kota Bandung fastest −14.5, regency −17.1 cm/yr); Achmad 2018–24 (CC BY-NC) | 098A to Apr 2026; 149D to Apr 2026 | 98A 290, 149D 263 | none since 2011 | **Ready, weak validation** |
| Hanoi (2) | Dang, Nguyen, Bui (up to 50–68 mm/yr in 2007–18). **No open grid.** | 091D to Jun 2026; 128A sparse, stopped 2023 | 91D 290, 128A 280 | JNAV; **HN_0 −29.9**; HNOI, HUMG | **Own processing (ascending)** |
| Phnom Penh (2) | **none dedicated**; maybe the Ohenhen Mekong grid | two descending frames (one stopped); no ascending | 18D 462, 26A 426, 91D 368 | none | **Own processing, weak validation** |
| Yangon (2) | van der Horst 2015–17 (locally over 110 mm/yr); Tay; Shirzaei; Ohenhen Irrawaddy | 033D to Aug 2026; 143A stopped Feb 2024 | 143A 422, 33D 311 | none | **Own processing (ascending), weak validation** |

**Totals:**
- Ready on open data: 6 sites (Jakarta, Semarang–Demak, Manila, Pekalongan, Surabaya, Bandung), plus
  Bangkok's history.
- Need our own processing: HCMC, the Mekong, Hanoi, Phnom Penh and Yangon, plus current updates for
  Bangkok.
- Weak validation: Semarang–Demak, HCMC, Bandung, Phnom Penh and Yangon.

**Both Vietnamese Phase 1 sites fall in the hardest group.**

## 9. Checks to fix in advance (shapes only; the numbers come later)

1. **Replication.** Over each deposit's own period, our velocities reproduce the published statistics
   within a set tolerance:
   - Ohenhen Table S2 by district, and the Ohenhen delta grids;
   - Dinh's HCMC grid;
   - Tay's per-city percentiles, after matching the reference point.
2. **GNSS agreement.** At stations named in advance, with at least a set number of years overlapping,
   |InSAR − GNSS| stays within a tolerance for at least a set share of stations, on matched time windows.
   Stations that the depositors used to tie their data are reported separately, because of circularity.
3. **Geometry consistency.** Where both geometries exist, vertical rates from the ascending and
   descending tracks agree to a set correlation.
4. **Second sensor.** After a set number of months, Sentinel-1 and NISAR velocities agree within a
   tolerance. NISAR's coverage gain over farmland and vegetation is reported.
5. **Coverage.** At least a set share of built-up cells in each site has valid pixels. The Mekong's paddy
   and built-up land are reported separately.
6. **Reference robustness.** Moving the reference among candidate stable points listed in advance
   changes each site's median rate by no more than a set amount.
7. **Acceleration detection.**
   - On synthetic accelerations injected into real noise, the detection rate is above a set level at a
     false-alarm rate below a set level.
   - On real data, the sign of the change matches the documented cases: Jakarta slowing (CJKT), Semarang
     and Pekalongan speeding up (Ohenhen).
8. **AI must beat the plain method.**
   - The learned atmosphere correction must beat GACOS alone on held-out frames, measured against GNSS
     misfit and residual noise.
   - The unwrapping-error detector must beat LiCSBAS's loop-closure check on injected errors.
   - If either loses, the plain method is used and the loss is published.
9. **Attribution transfers.**
   - A driver model trained with one city held out predicts that city better than a null model
     (elevation and soil only, or spatial smoothing).
   - The effects of the groundwater rules are tested as declared before/after contrasts: Bangkok's
     charges from 2000 and 2006, Jakarta's ban from August 2023, HCMC's cuts from 2018.
10. **Exposure sanity.** Population totals fall within a set margin of each census. Building counts fall
    within a set margin of Open Buildings.
11. **Update honesty.** Each 12-day update is published on a fixed schedule. Its revision against the
    later full re-inversion stays within a set tolerance.

## 10. Risks

- **Coherence in the Mekong.**
  - Flooded paddies, orchards and aquaculture lose C-band coherence within weeks.
  - The EMS work found 0–20 mm/yr on farmland and 20–50 mm/yr on built-up land, which shows the signal
    concentrates on hard surfaces.
  - Remedies: persistent- and distributed-scatterer methods, seasonal pair selection, and NISAR's L-band.
    Coverage (check 5) must be reported honestly.
- **Holes left by Sentinel-1B.**
  - The network breaks where a track goes quiet: Manila ascending 2022–24, Jakarta descending 2023–24,
    Surabaya descending 2022–24, Semarang ascending 2022–23.
  - Across a break, velocities depend on long pairs and on the inversion's constraints. Mark the breaks
    and use the other geometry there.
- **One satellite.**
  - Since July 2026 most tracks depend on Sentinel-1D alone. If it fails, NISAR is the only open backup.
  - The date shift at the switch was bridged without trouble on the frames checked.
- **Reference point.**
  - Tay's rates are relative; Ohenhen's are tied to IGS14. Jakarta, Semarang, Pekalongan, Phnom Penh and
    Yangon have little or no GNSS to tie to.
  - The reference choice can move a city's median by several mm/yr. The candidate points must be named
    before seeing results (check 6).
- **Dependence on LiCSAR.** COMET processes "tectonic and volcanic areas" with no service commitment, and
  5 of the 19 frames covering our sites have stopped. HyP3 is the fallback, and it needs Earthdata.
- **GNSS monuments.** CTHO's −53 mm/yr and CPKL's −107 mm/yr may include compaction of the monument
  itself. InSAR on piled buildings also misses shallow compaction. Say what each measures.
- **Licences.** CC BY-NC-SA inputs (Dörr, FABDEM) would pass their share-alike terms to any layer we
  derive from them. Keep them as comparators, not as inputs to published layers.
- **Access points that can change:**
  - LiCSAR's JASMIN index serves small stubs that point to CEDA, not the files themselves. The layout is
    undocumented and could change.
  - Several agency sites block scripts: NWRB, Thailand's data portal, Viet Nam's national monitoring
    agency and SRGI.

## 11. Actions

**Sign up (free), if agreed:** NASA Earthdata (https://urs.earthdata.nasa.gov/). It is the only account
the full plan needs.

**Can start now with no account:**
1. Run the Jakarta case's deferred gate G-C3 through clipped LiCSAR reads (about 2.5 GB). First install
   the GDAL Python bindings on the research VM.
2. Download the Ohenhen delta grids, Dinh's HCMC grid, Tay's city files, Shirzaei's points and
   Achmad's Bandung deposit as comparators.
3. Save NGL's station and velocity files with a date stamp. Both were changed on 25 September, so they
   are revised often.

**Ask the partners for:**
1. **Viet Nam:**
   - vertical rates from VNGEONET CORS stations and any levelling for HCMC and the Mekong;
   - HCMC's groundwater extraction by year and district;
   - the July 2026 map of restricted areas.
2. **Indonesia (through BRIN):**
   - InaCORS archives for Jakarta, Semarang, Demak, Pekalongan and Bandung after 2021;
   - the UDIP CORS in Semarang;
   - Geological Agency monitoring-well levels.
3. **Thailand, if a partner joins:** Royal Thai Survey levelling and DGR piezometer series for Bangkok.
4. **Philippines:**
   - PAGeNet or PHIVOLCS series for Bulacan and Pampanga;
   - CopPhil's access terms. Their product would be a direct comparator.
5. **Cambodia and Myanmar:** any GNSS or levelling at all. Without it, Phnom Penh and Yangon stay "weak
   validation".
