# /learn/satellites/: the satellite atlas (plan, 10 October 2026)

The owner's request (2 October 2026): a detailed page with a selector; for each satellite its type, orbit, launch
and retirement, owner, sensors and data, and what can be inferred from it; a real 3D model where one is licensed;
and raw-data demos (raster basics, a raw image, stitching and mosaics, radar decibels, swath gridding,
geostationary reprojection). It follows the Learn rules: concept-only lessons with real instruments and ordinary
places, our cases named only in a "used in" list, every lesson ending in where the method fails, figures computed
or imported, never typed.

## The page
1. **The atlas (first screen).** Every satellite in the verified inventory (`openstudy/src/data/satellites.js`:
   operating, no longer sending data, upcoming) as a browsable wall: filter by what it measures (the six families),
   by orbit (low, sun-synchronous, geostationary, other), by owner, by access badge; whole-word search (reusing
   `src/scripts/learn/sat-fields.js`). Picking one opens its profile; the URL carries it (`?sat=sentinel-2c`).
2. **The profile.**
   - A 3D model where a licensed one exists (lazy-loaded glTF, orbit-controls, credit line); otherwise the agency's
     official picture where its licence allows, or a labelled diagram that says it is not the real design.
   - Facts from the inventory: what it is, what it is for, status as of, owner and operator, launched and
     data-stopped dates, the orbit (height, inclination, period, crossing time, drawn as a small orbit diagram from
     its element set), the strip it records, the access badge and link.
   - Its instruments: each with what it measures (wavelengths or frequencies), detail on the ground, swath and how
     often it sees a place; a new verified table.
   - What can be inferred from its data, in plain words; "used in" (our cases) as links only.
   - A link to its live position on /learn/orbits/ (`?sat=`).
3. **From signal to picture: six demos**, each on one real scene from an open archive, a small precomputed file,
   and one control the reader moves:
   1. *A picture is a grid of numbers*: a Sentinel-2 crop of an ordinary place; hover shows each pixel's value per
      band; switch bands (true colour, false colour, a vegetation index).
   2. *What arrives is not a photograph*: the same crop at top of atmosphere and at the surface (Level-1C and
      Level-2A), the numbers' scale and offset, and the haze the correction removes.
   3. *Stitching*: adjacent tiles from different dates with cloud; a slider builds a cloud-free mosaic (latest
      clear pixel, median), showing the seams and the dates each pixel came from.
   4. *Radar in decibels*: a Sentinel-1 crop in linear power and in dB; speckle and a filter slider; water dark,
      towns bright, and why dB.
   5. *Swath to grid*: a VIIRS granule in its own scan geometry (the bow-tie at the edges) and resampled to a map
      grid, with the pixel growth from nadir to edge.
   6. *Geostationary to map*: a Himawari full disk and the same region reprojected to a map, with the stretch near
      the limb.
4. **Where it fails**: what each demo's step cannot fix (cloud, terrain shadow in radar, edge pixels, the limb),
   and a closing "used in" list.

## Data and rules
- Instruments: one verified record per instrument (agency pages, CEOS EO Handbook, WMO OSCAR as a pointer only),
  every number with its source, the same checker discipline as `tools/satellites/source/check_reader.py`.
- 3D models: NASA (3D Resources, science.nasa.gov), NOAA, JAXA where open; each with its licence and credit, no
  implied endorsement; ESA's need its written permission (not requested yet: the owner may ask). Converted to
  compressed glTF, a few MB at most, lazy-loaded.
- Demo scenes: open archives only (Copernicus via Planetary Computer or CDSE, NASA LAADS with our Earthdata token,
  NOAA's Himawari on AWS), ordinary places, credits on the page; processed on the research VM into small files
  (`openstudy/public/learn/atlas/`), with a script that rebuilds them and records each scene id.
- No case is discussed in the lesson body; cases appear only in "used in".

## Phases
1. Research, in parallel, no VM: the instrument table; the 3D-model survey and licences; the demo scenes (exact
   scene ids, places, licences, sizes).
2. Demo assets on the research VM.
3. The page (sharing the orbit page's engine where it can), trial-built on the server.
4. Reviews (facts, plain language, design), the owner's look at screenshots, deploy, hub card.
