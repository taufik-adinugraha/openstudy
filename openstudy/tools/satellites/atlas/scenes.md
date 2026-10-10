# Demo scenes for /learn/satellites/

The six raw-data demos of the satellite atlas (plan: `docs/learn-satellites-plan.md`, section 3): which real
scene each one uses, where to get it, the crop, the bands, and the processing steps. Chosen and checked
on 2026-10-10; nothing has been processed yet. The assets are built on the research VM into
`openstudy/public/learn/atlas/`. The full record, with every archive query and its result, is
`scenes.json` in this folder.

All places are ordinary examples, none of them one of our cases. The lesson text should not frame them
around harvests, fires or haze, subsidence or ports.

## The six choices

| # | Demo | Satellite | Place | Scene time (UTC) | Archive |
|---|---|---|---|---|---|
| 1 | A picture is a grid of numbers | Sentinel-2C | Mount Batur and Lake Batur, Bali | 2026-09-13 02:15 | Planetary Computer, `sentinel-2-l2a` |
| 2 | What arrives is not a photograph | Sentinel-2C | the same crop | 2026-09-13 02:15 | Level-1C: Google Cloud `gcp-public-data-sentinel-2`; Level-2A: as demo 1 |
| 3 | Stitching | Sentinel-2A, 2B, 2C | west-central Bali, coast to coast | six scenes, 13-25 Sep 2026 | Planetary Computer, `sentinel-2-l2a` |
| 4 | Radar in decibels | Sentinel-1D | Manado city centre and bay | 2026-10-08 21:25 | Planetary Computer, `sentinel-1-rtc` |
| 5 | Swath to grid | NOAA-21 VIIRS | Lombok and Sumbawa at the swath edge | 2026-08-18 06:24 | NASA LAADS (Earthdata token) |
| 6 | Geostationary to map | Himawari-9 AHI | full disk; Indonesia; Papua and Sumatra close-ups | 2026-10-01 03:00 | NOAA on AWS, `noaa-himawari9` |

## Credit lines (for the page)

- Demos 1-3: "Contains modified Copernicus Sentinel data 2026."
- Demo 4: "Sentinel-1 terrain-corrected radar (RTC) from the Microsoft Planetary Computer, processed by
  Catalyst, licensed CC BY 4.0. Contains modified Copernicus Sentinel data 2026."
- Demo 5: "NOAA-21 VIIRS data from NASA's LAADS archive (VJ202MOD and VJ203MOD, version 2.1)."
  Citations: doi:10.5067/VIIRS/VJ202MOD.021 and doi:10.5067/VIIRS/VJ203MOD.021.
- Demo 6: "Himawari-9 data from the Japan Meteorological Agency, distributed by NOAA. Calibrated,
  averaged to 2 km and reprojected by openstudy.id; not the original data." The NOAA/JMA terms (quoted in
  `scenes.json`) ask for attribution, forbid implying endorsement, and forbid presenting modified data as
  original.

All four sources are free. Only LAADS needs a login (our Earthdata token). The Planetary Computer RTC
collection says it needs an account; anonymous tokens worked on 2026-10-10 (see "Uncertain").

## 1. A picture is a grid of numbers

- **Scene:** `S2C_MSIL2A_20260913T021531_R003_T50LLR_20260913T063216` (tile 50LLR, track 3, baseline 05.12).
  Cloud over the crop 0%; water 35%, vegetation 28%, bare ground 32%.
- **Crop:** EPSG:32750, x 320340-325460, y 9084740-9089860, 512 x 512 at 10 m
  (lon 115.36877-115.41543, lat -8.27692 to -8.23044). The summit crater and lava of Batur's cone,
  farm plots and villages on the western shore, forest, and half the lake.
- **Bands:** B02 blue 0.49 um, B03 green 0.56, B04 red 0.665, B08 near infrared 0.842, all native 10 m.
- **Steps:**
  1. Read the window from each band's COG (SAS-signed).
  2. Surface reflectance = (DN + BOA_ADD_OFFSET) / BOA_QUANTIFICATION_VALUE, both read from
     MTD_MSIL2A.xml (here -1000 and 10000). DN 0 = no data.
  3. Store as 8-bit, q = round((DN - 1000) / 25), so reflectance = q x 0.0025. B04/B03/B02 go in one
     lossless RGB image and B08 in one greyscale image. Never put a band in the alpha channel: canvas
     premultiplies alpha and corrupts the numbers.
  4. The browser builds true colour, false colour (B08, B04, B03) and NDVI, and shows the values on hover.
- **Size:** about 445 KB (lossless WebP) or 497 KB (PNG), measured. A 384 x 384 fallback inside the
  same crop is about 267 KB.
- **Alternates:** `S2A_MSIL2A_20260925T022131_R003_T50LLR_20260925T071014` (cloud 0%, baseline 05.13);
  `S2B_MSIL2A_20260630T021529_R003_T50LLR_20260630T055517` (cloud 0%, greener).

## 2. What arrives is not a photograph

- **Level-1C:** `S2C_MSIL1C_20260913T021531_N0512_R003_T50LLR_20260913T055132.SAFE`. This is the parent of
  the Level-2A above: same orbit A010555 and same datastrip. It comes from
  `https://storage.googleapis.com/gcp-public-data-sentinel-2/tiles/50/L/LR/<product>/GRANULE/L1C_T50LLR_A010555_20260913T023951/IMG_DATA/T50LLR_20260913T021531_B0{2,3,4,8}.jp2`.
  The four files total 421 MB; sizes and md5 are in `scenes.json`. The same product is in the
  Copernicus Data Space (free account needed).
- **Crop and grid:** identical to demo 1, so the pixels line up one to one.
- **Scale and offset, read from the metadata:**
  - Level-1C: QUANTIFICATION_VALUE 10000, RADIO_ADD_OFFSET -1000.
  - Level-2A: BOA_QUANTIFICATION_VALUE 10000, BOA_ADD_OFFSET -1000.
  - Both levels: reflectance = (DN - 1000) / 10000.
  - Level-1C is already top-of-atmosphere reflectance, with the sun angle and the Sun-Earth distance
    (U = 0.98605) applied.
- **Steps:**
  1. Download the JP2s and check their md5.
  2. Read the same window.
  3. Store B04/B03/B02 at the top of the atmosphere with demo 1's 8-bit rule. The surface layers come
     from demo 1.
  4. Write the exact DNs at both levels for six to eight sample pixels picked by class (lake, lava,
     forest, farm plot, roof, shaded slope). This is where the page shows the scale and offset exactly.
  5. Record the crop-mean difference between the two levels per band, and the mean aerosol optical
     thickness from the AOT asset (DN / 1000; 0.149 on this date).
- **Size:** about 330 KB on top of demo 1.
- **Alternates:** the 2026-09-25 pair (Level-1C `S2A_MSIL1C_20260925T022131_N0513_R003_T50LLR_20260925T055453`;
  more aerosol, 0.18, so the effect is easier to see) and the 2026-06-30 pair
  (Level-1C `S2B_MSIL1C_20260630T021529_N0512_R003_T50LLR_20260630T054847`).

## 3. Stitching

- **Place:** west-central Bali from the north coast near Seririt, over the forested mountains with
  Mount Batukaru and Lake Tamblingan near the east edge, to the south coast.
  - Two neighbouring Sentinel-2 tracks overlap here. Track 3 covers about 73% of the crop and track 46
    about 85%, and their edges cross it diagonally, so every date fills only part of it.
  - The dates are deliberately cloudy: cumulus sits over the mountains. The two nearly clear dates
    (3 and 26 September) are left out.
- **Scenes (tile 50LKR), in time order:**

  | time (UTC) | item | track | clear part of the crop |
  |---|---|---|---|
  | 2026-09-13 02:15 | `S2C_MSIL2A_20260913T021531_R003_T50LKR_20260913T063216` | 3 | 0.55 |
  | 2026-09-16 02:25 | `S2C_MSIL2A_20260916T022531_R046_T50LKR_20260916T061207` | 46 | 0.64 |
  | 2026-09-18 02:15 | `S2B_MSIL2A_20260918T021559_R003_T50LKR_20260918T055424` | 3 | 0.50 |
  | 2026-09-18 02:31 | `S2A_MSIL2A_20260918T023131_R046_T50LKR_20260918T074208` | 46 | 0.63 |
  | 2026-09-21 02:25 | `S2B_MSIL2A_20260921T022549_R046_T50LKR_20260921T052137` | 46 | 0.60 |
  | 2026-09-25 02:21 | `S2A_MSIL2A_20260925T022131_R003_T50LKR_20260925T071014` | 3 | 0.64 |

  - All six together leave about 2.4% never clear, from a 128 x 128 scene-classification sample.
  - Two scenes fall on 18 September, 15.5 minutes apart, so label them by time, not by date.
- **Crop:** EPSG:32750, x 253180-294140, y 9055360-9096320, 512 x 512 at 80 m
  (lon 114.75774-115.13146, lat -8.54131 to -8.16912).
- **Bands:** B02, B03, B04 (10 m) and SCL (20 m).
- **Steps:**
  1. Compute reflectance with each scene's own offset. One scene is baseline 05.13; read the value
     rather than assuming it.
  2. Build the cloud mask from SCL classes 1, 3, 8, 9 and 10, grown by 40 m.
  3. Aggregate the bands to 80 m with an 8 x 8 mean. A cell is valid only if all 64 pixels have data,
     and clear only if none of its SCL cells is masked.
  4. Write one true-colour image per scene with a single fixed stretch, plus two bit-mask PNGs (valid,
     clear).
  5. On the VM, also compute the latest-clear composite with its source map, the per-pixel median of
     clear observations, and a count of clear observations.
  6. In the browser, the slider adds scenes in time order (latest clear pixel). A toggle shows the
     median and the source map, which marks the seams and each pixel's date.
- **Size:** about 400 KB (estimate).
- **Alternates:**
  - The same crop on 12-22 August 2026: six scenes, 1.8% never clear (ids in `scenes.json`).
  - Lake Maninjau with Mount Singgalang and Bukittinggi, West Sumatra: tile 47MPV, one track, six
    scenes from 4 September to 6 October 2026, 8.6% never clear. It is cloudier, and its seams are
    between dates only. Crop: EPSG:32747, x 613600-654560, y 9944720-9985680 at 80 m.

## 4. Radar in decibels

- **Scene:** `S1D_IW_GRDH_1SDV_20261008T212500_20261008T212525_004929_00949E_rtc`, from collection
  `sentinel-1-rtc` (terrain-corrected gamma nought, linear power, 10 m, float32, no-data -32768).
  - Descending pass on track 163. The radar looks right, which here means towards the west.
  - The local time was 05:25 WITA on 9 October.
- **Crop:** EPSG:32651, x 701990-707110, y 162220-167340, 512 x 512 at 10 m
  (lon 124.81552-124.86156, lat 1.46687-1.51321). It shows the calm bay, the city along the shore and
  the Tondano river. Frame it as a coastal city; the harbour is not the subject.
- **Measured on this crop:**
  - dB from 1st percentile -25.5, median -9.1, 99th percentile +8.1, up to a maximum of +26.8
    (linear 483, a single very bright point).
  - 99.8% of pixels are below 5% of the maximum, which is why the linear picture is nearly black.
  - The sea's median is -21.5 dB and the city's median is -4.2 dB.
- **Steps:**
  1. Compute dB = 10 log10(gamma0).
  2. Store it as 8-bit, q = round((dB + 35) x 4): 0.25 dB steps from -35 to +28.5, with 255 meaning no
     data.
  3. In the browser, convert back to linear. Filter speckle by averaging in linear power (a k x k mean
     or a Lee filter), then show the result as linear or as dB.
- **Size:** about 170 KB for VV, measured.
- **Optional extra:** a Mount Klabat crop from the same item for "where it fails": steep slopes,
  terrain shadow, and the displacement visible in the GRD. EPSG:32651, x 723860-728980,
  y 160020-165140.
- **Alternates:**
  - The same track on 2026-09-26: `..._20260926T212500_20260926T212525_004754_008E75_rtc`.
  - The same acquisition by the GRD route, which needs no account: item
    `S1D_IW_GRDH_1SDV_20261008T212500_20261008T212525_004929_00949E` in `sentinel-1-grd`.
    1. Calibrate with sigma0 = DN^2 / A_sigma^2, using asset `schema-calibration-vv`.
    2. Geocode with the product's ground control points or with SNAP's terrain correction.

## 5. Swath to grid

- **Granules:** NOAA-21, 2026-08-18 06:24 UTC (14:24 WITA), both from LAADS with the bearer token.
  - Data: `VJ202MOD.A2026230.0624.021.2026230122103.nc` (192 MB).
  - Geolocation: `VJ203MOD.A2026230.0624.021.2026230121225.nc` (42 MB).
- **Where the islands sit:**
  - In the granule they are at the swath's east edge: lines 2632-2952, samples 0-328, sensor zenith
    60-70 degrees.
  - They are nearly cloud-free: 0.5% of the sampled M05 pixels are brighter than 0.3.
- **File layout:**
  - M03, M04 and M05 are 3216 x 3200 uint16 arrays. Reflectance = DN x 1.9991757653770037e-05.
  - Values of 65532 and above are flags: 65532 missing, 65533 bow-tie deleted, 65534 calibration
    failed, 65535 fill.
- **Layers:**
  - A, the whole granule as recorded: block mean to 512 x 515, rotated 180 degrees so north is up.
    Rotating is not resampling.
  - B, the edge as recorded: native lines 2528-3039 and samples 0-511, with bow-tie-deleted pixels
    flagged.
  - C, on a map: nearest-neighbour resampling to EPSG:32750 at 750 m, x 372000-756000,
    y 8971000-9163000 (512 x 256; lon 115.83-119.33, lat -9.31 to -7.57).
  - D (optional), the same islands near nadir eight days later:
    `VJ202MOD.A2026238.0536.021.2026238100506.nc` with `VJ203MOD.A2026238.0536.021.2026238095110.nc`.
  - E, the pixel size along the scan and along the track for every sample of one line, computed from
    the geolocation. Measured: 0.771 km at nadir, 1.24 km at sample 100, 1.56 km at sample 10.
- **Size:** about 270 KB (estimate).
- **Alternates:**
  - NOAA-21 on 2026-09-03 06:24 (`VJ202MOD.A2026246.0624...`), which is cloudier.
  - NOAA-20 on 2026-09-27 06:30 (`VJ102MOD.A2026270.0630.021.2026270121058.nc` +
    `VJ103MOD.A2026270.0630.021.2026270112756.nc`). Its nadir companion is NOAA-21 at 05:36 the
    same day.

## 6. Geostationary to map

- **Slot:** Himawari-9 full disk, 2026-10-01 03:00 UTC, band 3 (0.64 um, 0.5 km under the satellite):
  `s3://noaa-himawari9/AHI-L1b-FLDK/2026/10/01/0300/HS_H09_20261001_0300_B03_FLDK_R05_S{01..10}10.DAT.bz2`.
  That is 10 segments, 339,862,414 bytes, anonymous.
- **Read from the headers:**
  - Each segment is 22000 x 2200 uint16.
  - Projection constants: sub-point 140.7E; CFAC = LFAC = 81865099 and COFF = LOFF = 11000.5 at 0.5 km.
  - Calibration: slope 0.30901666 and intercept -6.1803331 (the updated pair); c' = 0.00192798475658132.
  - Count codes: 65535 is an error, 65534 is outside the scan, and only 11 bits are valid.
- **Steps:**
  1. Process one segment at a time: bunzip2, then calibrate (radiance = slope x count + intercept;
     albedo = c' x radiance).
  2. Average 4 x 4 blocks to 2 km and stack the segments into the 5500 x 5500 disk. The 2 km grid's
     constants are CFAC 20466275 and COFF 2750.5, as in band 13's header.
  3. Map with `+proj=geos +lon_0=140.7 +h=35785863 +a=6378137 +b=6356752.3 +sweep=y`, or use satpy's
     `ahi_hsd` reader.
- **Layers:**
  - A, the disk at 512 x 512.
  - B, Indonesia in equirectangular projection: lon 94-142, lat -11.5 to 6.5 at 0.09375 degrees
    (512 x 192).
  - C, two close-ups at 0.018 degrees, nearest neighbour, each 512 x 256:
    - Cenderawasih Bay and the Bird's Head (lon 131.0-140.216, lat -4.608 to 0), near the point under
      the satellite.
    - Northern Sumatra and Lake Toba (lon 94.8-104.016, lat 0.9-5.508), where a pixel is about
      3.2 km long.
  - D, the footprint of one 2 km pixel, from geometry only: 2.0 km under the satellite, 3.17 km at
    Lake Toba, 3.50 km at Weh, 5.98 km at Sri Lanka, and growing without limit towards the edge.
- **Size:** about 200 KB (estimate).
- **Alternates:**
  - 2026-09-13 03:00 UTC (337,701,471 bytes).
  - 2026-10-01 03:10 UTC (338,940,619 bytes).
  - Band 13 (10.4 um, native 2 km, 24 MB per slot), if band 3 is too heavy for the VM.

## Uncertain

- **Planetary Computer account for RTC.** The RTC collection says an account is needed. Anonymous
  tokens and reads worked on 2026-10-10 but may stop. The GRD alternate needs no account.
- **VIIRS reflectance definition.** Check the NASA L1B guide on whether the stored value is already
  divided by cos(solar zenith) before the page calls it reflectance.
- **VJ202MOD DOI.** CMR's collection record lists the DOI ending .002; the granules and doi.org give
  .021. Cite .021.
- **Himawari close-ups.** Northern Sumatra had scattered cumulus at 03:00 UTC on every date checked.
  Confirm Lake Toba is visible on the VM, or switch slot.
- **How much Himawari stretches Indonesia.** Indonesia lies within 46 degrees of Himawari's sub-point,
  so the stretch inside Indonesia is at most about 1.75 times. The strong stretch at the edge of the
  disk is over the Indian Ocean; show it there, not as a property of Indonesia.
- **Faint haze in demo 2.** Aerosol was low on 13 September, so the haze removed is mostly the blue of
  clean air. Use 25 September if it looks too faint.
- **Measured versus estimated sizes.** Sizes were measured for demos 1 and 4 only; the rest are
  estimates.
- **Google Cloud access.** The Sentinel-2 bucket was anonymous and not Requester Pays on 2026-10-10.
  The Copernicus Data Space fallback needs a free account that is not yet in `.env`.
- **VM disk space.** The research VM had 2.7 GB free on 2026-10-09. Build one demo at a time and
  delete the raw files afterwards.
