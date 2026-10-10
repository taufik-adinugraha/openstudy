# 3D models for the satellite atlas: survey

Built 2026-10-10 from `openstudy/tools/satellites/source/inventory.json` (as of 2026-10-02, revised 2026-10-10). Full records, licence quotes, file hashes and sources: `models.json` (same folder). Originals (untrusted, unconverted) are in the session scratchpad, one folder per source: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/atlas_models`.

**66 of 195 satellites have a usable model; 40 have a model that needs the owner's permission; 89 have none.**

"Usable" means stated terms allow a non-commercial educational site to show it. It does not always mean a model of that exact satellite. Of the 66 usable: 31 exact, 12 twin, 10 host platform, 7 same series, 4 similar, 2 sister. A "host platform" model shows the satellite or station that carries the instrument (for example the ISS for ECOSTRESS); "similar" ones must be labelled with the satellite they really show.

Strictly the satellite itself or an identical twin/series design: 50.

## By agency

| Agency (owner) | Satellites | Usable | Needs permission | None found |
|---|---:|---:|---:|---:|
| NASA | 50 | 37 | 12 | 1 |
| ESA | 31 | 4 | 16 | 11 |
| China (CMA/CNSA/NSOAS) | 22 | 0 | 0 | 22 |
| EUMETSAT | 16 | 2 | 6 | 8 |
| NOAA | 11 | 10 | 1 | 0 |
| ISRO | 10 | 0 | 0 | 10 |
| JAXA | 8 | 1 | 0 | 7 |
| US Dept. of Defense | 8 | 1 | 0 | 7 |
| Canada (CSA) | 5 | 4 | 0 | 1 |
| Korea (KMA/KARI/MSIT) | 5 | 0 | 0 | 5 |
| Taiwan (TASA) with NOAA | 5 | 0 | 5 | 0 |
| CNES | 4 | 2 | 0 | 2 |
| Russia | 4 | 0 | 0 | 4 |
| USGS/NASA (Landsat) | 4 | 4 | 0 | 0 |
| Germany (DLR/GFZ) | 2 | 0 | 0 | 2 |
| JMA | 2 | 0 | 0 | 2 |
| Private | 2 | 0 | 0 | 2 |
| Argentina (CONAE) | 1 | 1 | 0 | 0 |
| Brazil (INPE) | 1 | 0 | 0 | 1 |
| Denmark | 1 | 0 | 0 | 1 |
| France (UVSQ-LATMOS) | 1 | 0 | 0 | 1 |
| Italy (ASI) | 1 | 0 | 0 | 1 |
| Sweden | 1 | 0 | 0 | 1 |
| **All** | **195** | **66** | **40** | **89** |

Agency = the first owner named in the inventory (joint missions count under the first-named agency).

## Usable models and the conversion each needs

Target: one compressed GLB of at most about 3 MB per model, lazy-loaded. Most NASA files are already Draco-compressed GLBs (the page's three.js loader needs the Draco decoder); many also carry PNG/JPEG copies beside their WebP textures (EXT_texture_webp fallbacks) that can be dropped. Nothing has been converted.

| Model (source) | Format, size | Triangles | Used for (fit) | Conversion to a compressed GLB ≤ 3 MB | Credit line |
|---|---|---:|---|---|---|
| [nasa-goes-r](https://science.nasa.gov/mission/goes-spacecraft-3d-model/) (NASA Science, GOES mission page) | GLB, 6.44 MB | 93,121 | goes-19 (same series), goes-18 (same series), goes-16 (same series), goes-17 (same series) | Re-encode textures to WebP or KTX2 at 1024–2048 px; Draco or meshopt geometry compression. Now 6.44 MB; target ≤ 3 MB. | 3D model: NASA (GOES spacecraft 3D model, science.nasa.gov) |
| [space-systems-loral-ssl-1300](https://science.nasa.gov/3d-resources/space-systems-loral-ssl-1300/) (NASA 3D Resources) | GLB, 510 KB | 182,319 | tempo (similar) | Usable as is: already a Draco-compressed GLB of 510 KB (182,319 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [geostationary-operational-environmental-satellites](https://science.nasa.gov/3d-resources/geostationary-operational-environmental-satellites/) (NASA 3D Resources) | GLB, 336 KB | 40,935 | ews-g2 (similar) | Usable as is: already a Draco-compressed GLB of 336 KB (40,935 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [suomi-national-polar-orbiting-partnership-suomi-npp](https://science.nasa.gov/3d-resources/suomi-national-polar-orbiting-partnership-suomi-npp/) (NASA 3D Resources) | GLB, 2.28 MB | 4,024 | suomi-npp (exact), noaa-20 (sister) | Usable as is: already a Draco-compressed GLB of 2.28 MB (4,024 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 2.1 MB). | 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources |
| [polar-operational-environmental-satellite-poes](https://science.nasa.gov/3d-resources/polar-operational-environmental-satellite-poes/) (NASA 3D Resources) | GLB, 1.16 MB | 122,917 | noaa-15 (same series), noaa-18 (same series), noaa-19 (same series) | Usable as is: already a Draco-compressed GLB of 1.16 MB (122,917 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [landsat-8](https://science.nasa.gov/3d-resources/landsat-8/) (NASA 3D Resources) | GLB, 780 KB | 85,364 | landsat-8 (exact) | Usable as is: already a Draco-compressed GLB of 780 KB (85,364 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [landsat-9-print](https://science.nasa.gov/3d-resources/landsat-9/) (NASA 3D Resources) | STL, 1.35 MB | 26,930 | landsat-9 (exact) | STL to GLB: import, merge the parts, weld vertices, add plain materials (the STL has no colours or textures), Draco or meshopt; 26,930 triangles, so well under 1 MB. | 3D model: NASA, NASA 3D Resources |
| [terra](https://science.nasa.gov/3d-resources/terra/) (NASA 3D Resources) | GLB, 2.15 MB | 117,120 | terra (exact) | Remove the two broken external .tga texture references (or take the textures from the Eyes Terra model if NASA confirms its use); re-encode textures to WebP or KTX2 at 1024–2048 px; Draco or meshopt geometry compression. Now 2.15 MB. | 3D model: NASA/Christian A. Lopez, NASA 3D Resources |
| [aqua-b](https://science.nasa.gov/3d-resources/aqua-b/) (NASA 3D Resources) | GLB, 1.10 MB | 49,401 | aqua (exact) | Usable as is: already a Draco-compressed GLB of 1.10 MB (49,401 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 0.8 MB). | 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources |
| [international-space-station-iss-b](https://science.nasa.gov/3d-resources/international-space-station-iss-b/) (NASA 3D Resources) | GLB, 477 KB | 174,440 | ecostress (host platform), emit (host platform), clarreo-pathfinder (host platform), oco-3 (host platform), sage-iii-iss (host platform), tsis-1 (host platform), lis-on-iss (host platform), gedi (host platform), cowvr (host platform) | Usable as is: already a Draco-compressed GLB of 477 KB (174,440 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Michael D. Carbajal, NASA 3D Resources |
| [landsat-4-and-5](https://science.nasa.gov/3d-resources/landsat-4-and-5/) (NASA 3D Resources) | GLB, 11.07 MB | 34,169 | landsat-4 (exact), landsat-5 (exact) | Drop the PNG/JPEG fallback copies beside the WebP textures (about 8.8 MB) or re-encode all textures to KTX2; Draco or meshopt geometry compression. Now 11.07 MB; target ≤ 3 MB. | 3D model: NASA/Ross K. Walter, NASA 3D Resources |
| [landsat-7](https://science.nasa.gov/3d-resources/landsat-7/) (NASA 3D Resources) | GLB, 160 KB | 40,592 | landsat-7 (exact) | Usable as is: already a Draco-compressed GLB of 160 KB (40,592 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher M. Garcia, NASA 3D Resources |
| [earth-observing-1-eo-1](https://science.nasa.gov/3d-resources/earth-observing-1-eo-1/) (NASA 3D Resources) | GLB, 225 KB | 37,775 | eo-1 (exact) | Usable as is: already a Draco-compressed GLB of 225 KB (37,775 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christian A. Lopez; NASA/Christopher M. Garcia, NASA 3D Resources |
| [aura-b](https://science.nasa.gov/3d-resources/aura-b/) (NASA 3D Resources) | GLB, 1.41 MB | 86,821 | aura (exact) | Usable as is: already a Draco-compressed GLB of 1.41 MB (86,821 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 0.8 MB). | 3D model: NASA/Brian E. Kumanchik; NASA/Christian A. Lopez, NASA 3D Resources |
| [orbiting-carbon-observatory-oco-2](https://science.nasa.gov/3d-resources/orbiting-carbon-observatory-oco-2/) (NASA 3D Resources) | GLB, 280 KB | 41,004 | oco-2 (exact) | Usable as is: already a Draco-compressed GLB of 280 KB (41,004 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [deep-space-climate-observatory-dscovr-triana](https://science.nasa.gov/3d-resources/deep-space-climate-observatory-dscovr-triana/) (NASA 3D Resources) | GLB, 112 KB | 8,786 | dscovr (exact) | Usable as is: already a Draco-compressed GLB of 112 KB (8,786 triangles); the page loader needs the Draco decoder. | 3D model: NASA, NASA 3D Resources |
| [cloud-aerosol-lidar-and-infrared-pathfinder-satellite-calipso](https://science.nasa.gov/3d-resources/cloud-aerosol-lidar-and-infrared-pathfinder-satellite-calipso/) (NASA 3D Resources) | GLB, 536 KB | 101,051 | calipso (exact) | Usable as is: already a Draco-compressed GLB of 536 KB (101,051 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher M. Garcia, NASA 3D Resources |
| [cloudsat-c](https://science.nasa.gov/3d-resources/cloudsat-c/) (NASA 3D Resources) | GLB, 705 KB | 11,204 | cloudsat (exact) | Usable as is: already a Draco-compressed GLB of 705 KB (11,204 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 0.5 MB). | 3D model: NASA/Kevin K. Lane, NASA 3D Resources |
| [solar-radiation-and-climate-experiment-sorce](https://science.nasa.gov/3d-resources/solar-radiation-and-climate-experiment-sorce/) (NASA 3D Resources) | GLB, 366 KB | 115,513 | sorce (exact) | Usable as is: already a Draco-compressed GLB of 366 KB (115,513 triangles); the page loader needs the Draco decoder. | 3D model: NASA, NASA 3D Resources |
| [printables_s1](https://www.printables.com/model/1100764-sentinel-1-model-164-scale) (Printables (uploader "ormstont"), model 1100764) | STL (multi-part), 9.89 MB | A/B assembly: 101,794, C/D assembly: 101,066 | sentinel-1c (exact), sentinel-1d (exact), sentinel-1a (exact), sentinel-1b (exact) | STL parts to one GLB per variant (A/B and C/D): import body + SAR structure, support and tiles + both solar wings, assign the colours named in the file names (gold foil, silver, white), weld, Draco or meshopt; about 101k triangles, so about 1–2 MB. Rescale from 1:64 print scale. | 3D model: "Sentinel-1 Model (1:64 Scale)" by ormstont (Printables), CC BY-NC; converted to GLB and coloured by openstudy.id |
| [global-precipitation-measurement](https://science.nasa.gov/3d-resources/global-precipitation-measurement/) (NASA 3D Resources) | GLB, 2.26 MB | 282,774 | gpm-core-observatory (exact) | Usable as is: already a Draco-compressed GLB of 2.26 MB (282,774 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [jason-continuity-of-service-sentinel-6](https://science.nasa.gov/3d-resources/jason-continuity-of-service-sentinel-6/) (NASA 3D Resources) | GLB, 2.11 MB | 22,866 | sentinel-6-michael-freilich (exact), sentinel-6b (twin) | Usable as is: already a Draco-compressed GLB of 2.11 MB (22,866 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 1.7 MB). | 3D model: NASA/Matthew J. Garcia, NASA 3D Resources |
| [ocean-surface-topography-mission-ostm-jason-2](https://science.nasa.gov/3d-resources/ocean-surface-topography-mission-ostm-jason-2/) (NASA 3D Resources) | GLB, 925 KB | 65,314 | jason-3 (sister), ostm-jason-2 (exact) | Usable as is: already a Draco-compressed GLB of 925 KB (65,314 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 0.6 MB). | 3D model: NASA/Kevin K. Lane, NASA 3D Resources |
| [ice-clouds-and-land-elevation-satellite-2-icesat-2-b](https://science.nasa.gov/3d-resources/ice-clouds-and-land-elevation-satellite-2-icesat-2-b/) (NASA 3D Resources) | GLB, 2.00 MB | 23,662 | icesat-2 (exact) | Usable as is: already a Draco-compressed GLB of 2.00 MB (23,662 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 1.8 MB). | 3D model: NASA/Brian E. Kumanchik, NASA 3D Resources |
| [cyclone-global-navigation-satellite-system-cygnss](https://science.nasa.gov/3d-resources/cyclone-global-navigation-satellite-system-cygnss/) (NASA 3D Resources) | GLB, 1.62 MB | 7,338 | cygnss-fm01 (twin), cygnss-fm02 (twin), cygnss-fm03 (twin), cygnss-fm04 (twin), cygnss-fm05 (twin), cygnss-fm07 (twin), cygnss-fm08 (twin) | Usable as is: already a Draco-compressed GLB of 1.62 MB (7,338 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 1.4 MB). | 3D model: NASA, NASA 3D Resources |
| [gravity-recovery-and-climate-experiment-grace-b](https://science.nasa.gov/3d-resources/gravity-recovery-and-climate-experiment-grace-b/) (NASA 3D Resources) | GLB, 1.78 MB | 3,961 | grace-fo-1 (similar), grace-fo-2 (similar), grace-1 (twin), grace-2 (twin) | Usable as is: already a Draco-compressed GLB of 1.78 MB (3,961 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 1.6 MB). | 3D model: NASA/Christopher M. Garcia, NASA 3D Resources |
| [tropical-rainfall-measuring-mission-trmm](https://science.nasa.gov/3d-resources/tropical-rainfall-measuring-mission-trmm/) (NASA 3D Resources) | GLB, 196 KB | 52,320 | trmm (exact) | Usable as is: already a Draco-compressed GLB of 196 KB (52,320 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christian A. Lopez, NASA 3D Resources |
| [ice-clouds-and-land-elevation-satellite-icesat-b](https://science.nasa.gov/3d-resources/ice-clouds-and-land-elevation-satellite-icesat-b/) (NASA 3D Resources) | GLB, 2.85 MB | 28,436 | icesat (exact) | Usable as is: already a Draco-compressed GLB of 2.85 MB (28,436 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 2.6 MB). | 3D model: NASA/Christopher M. Garcia, NASA 3D Resources |
| [radar-satellite-1-radarsat-1](https://science.nasa.gov/3d-resources/radar-satellite-1-radarsat-1/) (NASA 3D Resources) | GLB, 68 KB | 6,028 | radarsat-1 (exact) | Usable as is: already a Draco-compressed GLB of 68 KB (6,028 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [topex-poseidon](https://science.nasa.gov/3d-resources/topex-poseidon/) (NASA 3D Resources) | GLB, 214 KB | 20,926 | topex-poseidon (exact) | Usable as is: already a Draco-compressed GLB of 214 KB (20,926 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [jason-1](https://science.nasa.gov/3d-resources/jason-1/) (NASA 3D Resources) | GLB, 593 KB | 83,229 | jason-1 (exact) | Usable as is: already a Draco-compressed GLB of 593 KB (83,229 triangles); the page loader needs the Draco decoder; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about 0.3 MB). | 3D model: NASA/Christian A. Lopez, NASA 3D Resources |
| [quick-scatterometer-quikscat](https://science.nasa.gov/3d-resources/quick-scatterometer-quikscat/) (NASA 3D Resources) | GLB, 4.46 MB | 67,793 | quikscat (exact) | Drop the PNG/JPEG fallback copies beside the WebP textures (about 3.9 MB) or re-encode all textures to KTX2. Now 4.46 MB; target ≤ 3 MB. | 3D model: NASA/Kevin K. Lane, NASA 3D Resources |
| [aquarius-b](https://science.nasa.gov/3d-resources/aquarius-b/) (NASA 3D Resources) | GLB, 3.72 MB | 10,362 | aquarius-sac-d (exact) | Drop the PNG/JPEG fallback copies beside the WebP textures (about 3.5 MB) or re-encode all textures to KTX2. Now 3.72 MB; target ≤ 3 MB. | 3D model: NASA/JPL/Eyes on the Solar System, NASA 3D Resources |
| [aqua-c](https://science.nasa.gov/3d-resources/aqua-c/) (NASA 3D Resources) | GLB, 1.32 MB | 114,369 | amsr-e (host platform) | Usable as is: already a Draco-compressed GLB of 1.32 MB (114,369 triangles); the page loader needs the Draco decoder. | 3D model: NASA/Christopher R. Meaney, NASA 3D Resources |
| [csa_rcm](https://www.asc-csa.gc.ca/eng/multimedia/search/image/9790) (Canadian Space Agency (multimedia gallery, 3D printing)) | STL, 573 KB | 11,456 | rcm-1 (exact), rcm-2 (twin), rcm-3 (twin) | STL to GLB: import (1:50 print scale, 13.3 cm long; rescale), weld vertices, add plain materials (no colours in the file), Draco or meshopt; 11,456 triangles, well under 1 MB. | 3D model: Canadian Space Agency ("Credit: Canadian Space Agency") |

## Needs permission

| Satellites | Model | Format, size | Ask |
|---|---|---|---|
| aeolus | [esa_aeolus](https://visuals.earth.esa.int/satellites/aeolus) (ESA Earth Online Visuals (web asset)) | GLB, 1.02 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| biomass | [esa_biomass](https://visuals.earth.esa.int/satellites/biomass) (ESA Earth Online Visuals (web asset)) | GLB, 1.26 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| cryosat-2 | [esa_cryosat](https://visuals.earth.esa.int/satellites/cryosat) (ESA Earth Online Visuals (web asset)) | GLB, 819 KB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| earthcare | [esa_earthcare](https://visuals.earth.esa.int/satellites/earthcare) (ESA Earth Online Visuals (web asset)) | GLB, 2.19 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| envisat | [esa_envisat](https://visuals.earth.esa.int/satellites/envisat) (ESA Earth Online Visuals (web asset)) | GLB, 1.36 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| flex | [esa_flex](https://visuals.earth.esa.int/satellites/flex) (ESA Earth Online Visuals (web asset)) | GLB, 1.06 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| goce | [esa_goce](https://visuals.earth.esa.int/satellites/goce) (ESA Earth Online Visuals (web asset)) | GLB, 1.13 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| smos | [esa_smos](https://visuals.earth.esa.int/satellites/smos) (ESA Earth Online Visuals (web asset)) | GLB, 2.12 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| swarm-a, swarm-b, swarm-c | [esa_swarm](https://visuals.earth.esa.int/satellites/swarm) (ESA Earth Online Visuals (web asset)) | GLB, 1.35 MB | ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int. |
| meteosat-12, mtg-i2 | [eum_mtgi](https://www.eumetsat.int/meteosat-third-generation-imager-2-mtg-i2) (EUMETSAT website (Google model-viewer embed)) | GLB, 845 KB | EUMETSAT contact form, https://www.eumetsat.int/contact-us (query type "Enquiry"); post: Eumetsat Allee 1, D-64295 Darmstadt, Germany |
| mtg-s1, copernicus-sentinel-4 | [eum_mtgs](https://www.eumetsat.int/meteosat-third-generation-sounder-1-and-copernicus-sentinel-4) (EUMETSAT website (Google model-viewer embed)) | GLB, 1.12 MB | EUMETSAT contact form, https://www.eumetsat.int/contact-us (query type "Enquiry"); post: Eumetsat Allee 1, D-64295 Darmstadt, Germany |
| sentinel-3a, sentinel-3b, sentinel-3c | [eum_s3](https://www.eumetsat.int/launch-copernicus-sentinel-3c) (EUMETSAT website (Google model-viewer embed)) | GLB, 2.10 MB | EUMETSAT contact form, https://www.eumetsat.int/contact-us (query type "Enquiry"); post: Eumetsat Allee 1, D-64295 Darmstadt, Germany |
| metop-sga1, sentinel-5a, iasi-ng, 3mi | [eum_sga](https://www.eumetsat.int/metop-second-generation-a1-and-copernicus-sentinel-5) (EUMETSAT website (Google model-viewer embed)) | GLB, 1.18 MB | EUMETSAT contact form, https://www.eumetsat.int/contact-us (query type "Enquiry"); post: Eumetsat Allee 1, D-64295 Darmstadt, Germany |
| nisar | [eyes_nisar](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 2.13 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| noaa-21 | [eyes_noaa_21](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 8.62 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| pace | [eyes_pace](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 5.44 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| prefire-1, prefire-2 | [eyes_prefire](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 3.97 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| smap, smap-radar | [eyes_smap](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 3.25 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| swot | [eyes_swot_v2](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 8.42 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| tropics-03, tropics-05, tropics-06, tropics-07, tropics-pathfinder | [eyes_tropics](https://eyes.nasa.gov/apps/earth/) (NASA's Eyes on the Earth (web asset)) | glTF (+ .bin + textures), 7.86 MB | arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/ |
| cosmic-2-formosat-7-fm1, cosmic-2-formosat-7-fm2, cosmic-2-formosat-7-fm4, cosmic-2-formosat-7-fm5, cosmic-2-formosat-7-fm6 | [comet_cosmic2](https://sketchfab.com/3d-models/cosmic-2-satellite-66c3164d353640cfbf5bd6c938c082d1) (Sketchfab, uploader "COMET_Team" (The COMET Program, UCAR)) | Sketchfab viewer only (not downloadable), n/a | The COMET Program, UCAR Community Programs (https://www.comet.ucar.edu/); COMET/UCAR terms of use not checked (search budget ran out) |

Three requests would cover almost all of these: **ESA** (TellUS; nine Earth Online Visuals models), **EUMETSAT** (contact form; MTG-I, MTG-S, Metop-SG A1, Sentinel-3, Sentinel-6B), and **NASA** (arc-special-proj@lists.nasa.gov) to confirm that the NASA Eyes models may be reused like the 3D Resources ones, or to publish them there. NASA's media guidelines already name "polygon data in any format", so the NASA answer is likely yes; until it comes, they are listed here, not as usable.

If NASA confirms the Eyes models, these usable-but-approximate entries get an exact model: noaa-20, grace-fo-1, grace-fo-2.

## None found

- **China (CMA/CNSA/NSOAS)** (22): fy-4a, fy-4b, fy-2g, fy-2h, fy-4c, fy-3d, fy-3e, fy-3f, fy-3g, fy-3h, fy-3a, fy-3b, fy-3c, cbers-4, cbers-4a, sdgsat-1, cfosat, hy-2b, hy-2c, hy-2a, mss-1a, mss-1b
- **ESA** (11): arctic-weather-satellite, sentinel-2a, sentinel-2b, sentinel-2c, phisat-2, proba-v, sentinel-5p, ers-1, ers-2, hydrognss-1, hydrognss-2
- **ISRO** (10): insat-3dr, insat-3ds, insat-3d, resourcesat-2, resourcesat-2a, resourcesat-1, saral, eos-06, scatsat-1, oceansat-2
- **EUMETSAT** (8): meteosat-10, meteosat-11, meteosat-9, meteosat-8, meteosat-7, metop-b, metop-c, metop-a
- **JAXA** (7): gcom-w, gosat-gw, gcom-c, gosat, gosat-2, alos, alos-2
- **US Dept. of Defense** (7): dmsp-f16, dmsp-f17, dmsp-f18, wsf-m1, dmsp-f13, dmsp-f14, dmsp-f15
- **Korea (KMA/KARI/MSIT)** (5): geo-kompsat-2a, gems-on-geo-kompsat-2b, goci-ii-on-geo-kompsat-2b, coms-1, cas500-4
- **Russia** (4): elektro-l-no-2, elektro-l-no-4, arktika-m-no-1, arktika-m-no-2
- **CNES** (2): venus, microcarb
- **Germany (DLR/GFZ)** (2): enmap, champ
- **JMA** (2): himawari-9, himawari-8
- **Private** (2): tanager-1, methanesat
- **Brazil (INPE)** (1): amazonia-1
- **Canada (CSA)** (1): scisat
- **Denmark** (1): orsted
- **France (UVSQ-LATMOS)** (1): uvsq-sat-ng
- **Italy (ASI)** (1): prisma
- **NASA** (1): seasat
- **Sweden** (1): odin

For these the plan's fallback applies: the agency's official picture where its licence allows, or a labelled diagram.

## What a yes would add

- NASA confirming the Eyes models: 13 more usable, all exact (noaa-21, prefire-1, prefire-2, pace, tropics-03, tropics-05, tropics-06, tropics-07, tropics-pathfinder, nisar, swot, smap, smap-radar), plus exact models for noaa-20 and grace-fo-1/2 and textured ones for terra and landsat-9.
- ESA: 11 (envisat, flex, earthcare, aeolus, biomass, cryosat-2, smos, swarm-a, swarm-b, swarm-c, goce).
- EUMETSAT: 11 (meteosat-12, mtg-s1, mtg-i2, copernicus-sentinel-4, metop-sga1, sentinel-5a, iasi-ng, 3mi, sentinel-3a, sentinel-3b, sentinel-3c); 4 of them are instruments shown on their host satellite.
- COMET/UCAR: 5 (the COSMIC-2 satellites).

## Licences and credit lines

- **NASA** (3D Resources, GOES page): https://www.nasa.gov/nasa-brand-center/images-and-media/ — "NASA content – images, audio, video, and media files used in the rendition of 3-dimensional models, such as texture maps and polygon data in any format – generally are not subject to copyright in the United States. You may use this material for educational or informational purposes, including photo collections, textbooks, public exhibits, computer graphical simulations and Internet Web pages. This general permission extends to personal Web pages." and "News outlets, schools, and text-book authors may use NASA content without needing explicit permission, subject to compliance with these guidelines. NASA content used in a factual manner that does not imply endorsement may be used without needing explicit permission. NASA should be acknowledged as the source of the material." Also: "The NASA Insignia, Logotype, identifiers, and imagery are not in the public domain." Credit line used here: "3D model: NASA/<artist>, NASA 3D Resources"; the page must not imply NASA endorsement.
- **Canadian Space Agency** (RCM STL): https://www.asc-csa.gc.ca/eng/terms.asp — "materials" includes "3D model files"; "The CSA grants you permission to reproduce the materials on this site for personal, educational or informational non-commercial use ... You acknowledge the CSA as the source of the material (“© Canadian Space Agency”, “Credit: Canadian Space Agency” ...). You do not use the materials in such a way as to imply any association with or endorsement from the CSA."
- **Printables Sentinel-1** (ormstont): CC BY-NC (non-commercial is fine for openstudy.id); credit the author, link the licence, say it was converted and coloured.
- **ESA** (Earth Online Visuals): https://visuals.earth.esa.int/terms-and-conditions — "ESA does not grant the right to resell or redistribute ... or to compile or create derivative works"; "You may not modify, publish, ... display ... without obtaining prior written authorisation ... please make a request for authorisation through our TellUS service." Credit if granted: "European Space Agency - ESA".
- **EUMETSAT**: https://www.eumetsat.int/about-us/terms-use — "you may download and copy content ... for your own personal and non-commercial use. For any other use of the content, you must request authorisation from EUMETSAT." Credit if granted: "©EUMETSAT [year]".
- **NASA Eyes models**: no model-specific terms; see "Needs permission".

## Uncertain

- EWS-G2: NASA's older GOES model does not say which generation it shows. It looks like one solar wing and a long magnetometer boom; this survey reads it as GOES-N/O/P (GOES-15's series), a second pass as possibly GOES-I/M. Compare with photos before labelling; it is recorded as "similar".
- GOES-16 to 19: the GOES-R.glb on NASA's GOES page carries no model credit, and the labelled renderings beside it are credited "Rendering: Lockheed Martin". It is treated as NASA content (nothing marks it as third-party), but the source of the geometry is not stated. It lacks the CCOR coronagraph that GOES-19 carries.
- NASA 3D Resources licence wording: the hub and README say the assets are free to use and "without copyright", but the repository's meta.json says "license": "NASA Open Source Agreement Version 1.3" (a software licence). The NASA media guidelines, which name 3D model data, are the operative terms here.
- Sister and similar stand-ins: noaa-20 shows Suomi NPP (same bus and instruments); jason-3 shows OSTM/Jason-2 (same design; NASA Eyes does the same); grace-fo-1/2 show GRACE (predecessor); tempo shows a generic SS/L 1300 satellite (its host's platform family, not Intelsat 40E); noaa-15/18/19 share one generic POES model; the nine ISS-hosted instruments show the ISS only. Each must be labelled with what it really shows.
- Terra: NASA's Terra.glb (and Terra.fbx) refer to two .tga textures that are not in the repository, so it renders untextured until those references are removed. The Eyes Terra model is textured but needs NASA's confirmation.
- SORCE: the science.nasa.gov page returned 404 on 2026-10-10, so the artist credit was not read; the GitHub copy was used.
- The aqua-a page on science.nasa.gov links its download button to Aquarius (A).glb by mistake.
- Some NASA textures may carry the NASA insignia (not checked). NASA's guidelines say the insignia is not in the public domain; a faithful model is factual use, but do not reuse the logo elsewhere on the page.
- Printables Sentinel-1 (CC BY-NC): a hobbyist 3D-print design; the author does not name a source, so it is taken as the author's own work. It has two bodies (A/B and C/D, the latter with AIS antennas, per the ESA survey agent).
- Envisat: a CC BY Sketchfab model (tashtego) exists but states no source, and the same uploader posts unlicensed satellites; it is listed as an alternative, not counted as usable. Another CC BY Envisat (uperesito) was taken from the Celestia Motherlode.
- ESA and EUMETSAT do not say who owns the copyright in their models (ESA's were made with designdata.de). EUMETSAT may need ESA to agree. Both could be asked whether embedding their own viewer pages would be acceptable instead of self-hosting.
- The Sketchfab account named "NASA" is a Sketchfab community-generated profile ("This is a community-generated profile"), not an official NASA account; its CC BY-NC labels were ignored in favour of NASA's own files.
- Search gaps (the session's web-search budget ran out): ESA Multimedia "3D model" items, SentiWiki and sentinels.copernicus.eu (Sentinel-2, -5P, Metop, MSG may still have something); COMET/UCAR's terms; Thingiverse (API needs a token) and Cults3D (blocked); Smithsonian 3D (CC0; possible Seasat-1 display model).

