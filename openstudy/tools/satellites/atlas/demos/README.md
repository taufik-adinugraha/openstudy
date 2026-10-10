# Demo data for /learn/satellites/

The six raw-data demos of the satellite atlas ("From signal to picture", plan section 3) each read one real
scene from an open archive and turn it into a few small files the page loads. The scenes, crops, bands and
steps are those of `../scenes.json` (chosen and checked on 10 October 2026); these scripts carry them out.

| script | demo | source | page files |
|---|---|---|---|
| `demo1_grid.py` | 1. A picture is a grid of numbers | Sentinel-2C Level-2A, Planetary Computer (windowed reads) | `grid/` |
| `demo2_levels.py` | 2. What arrives is not a photograph | Sentinel-2C Level-1C, Google Cloud (four JPEG 2000 files, about 100 MB each, one at a time) and Level-2A | `levels/` |
| `demo3_mosaic.py` | 3. Stitching | six Sentinel-2 Level-2A scenes, Planetary Computer (windowed reads) | `mosaic/` |
| `demo4_radar.py` | 4. Radar in decibels | Sentinel-1D terrain-corrected (RTC), Planetary Computer (windowed reads) | `radar/` |
| `demo5_swath.py` | 5. Swath to grid | NOAA-21 VIIRS VJ202MOD + VJ203MOD, NASA LAADS (Earthdata token; about 470 MB for both granule pairs) | `swath/` |
| `demo6_geostationary.py` | 6. Geostationary to map | Himawari-9 band 3 full disk, NOAA on AWS (ten segments, about 340 MB, one at a time) | `geostationary/` |
| `check_slots.py` | 6, slot choice | segments 5 and 6 of any Himawari-9 slot | previews in `check/` |
| `make_manifest.py` | all | the six `out/meta/<slug>.json` entries | `atlas-demos.json` |
| `common.py` | shared | folders, the disk guard, downloads with size and md5 checks, Planetary Computer signing, the Earthdata token, image writers | |

Every script writes its page files to `$ATLAS_HOME/out/<slug>/` (emptied first) and its manifest entry,
with every figure the page quotes, to `$ATLAS_HOME/out/meta/<slug>.json`. `make_manifest.py` joins the six
entries into `out/atlas-demos.json`. Nothing on the page is typed by hand: scene ids, times, crops, offsets,
scales and statistics all come from these files.

## Rerun

On the research machine (never the web server), from a folder holding these scripts:

    ~/.local/bin/uv venv .venv
    ~/.local/bin/uv pip install --python .venv/bin/python numpy pillow rasterio pyproj scipy h5py requests \
        pystac-client planetary-computer pyresample
    .venv/bin/python demo1_grid.py
    .venv/bin/python demo2_levels.py
    .venv/bin/python demo3_mosaic.py
    .venv/bin/python demo4_radar.py
    .venv/bin/python demo5_swath.py
    .venv/bin/python demo6_geostationary.py --slot <the slot in the manifest>
    .venv/bin/python make_manifest.py

Then copy `out/<slug>/` to `openstudy/public/learn/atlas/<slug>/` and `out/atlas-demos.json` to
`openstudy/src/data/atlas-demos.json`.

- `ATLAS_HOME` (default `~/atlas-demos`) holds `raw/`, `out/` and `check/`. `ATLAS_ENV_FILE` (default
  `~/demo-lab/.env`) holds `EARTHDATA_TOKEN`; it is read, never printed or written anywhere.
- Before every download a script checks the free disk and stops if less than 300 MB would remain. Raw
  files are deleted as soon as they are read (demos 2 and 6 hold one file at a time); demos 2 and 5 delete
  their `raw/` folder at the end unless run with `--keep` (for quick reruns while adjusting a picture).
- Planetary Computer reads use anonymous SAS tokens. The RTC collection (demo 4) says an account is
  needed; anonymous tokens worked on 10 October 2026. If they stop, `scenes.json` gives the GRD route.

## Choices made in the build (10 October 2026)

- **Demo 6 slot: 2026-09-28 03:00 UTC, not the 2026-10-01 03:00 of `scenes.json`.** Lake Toba was under
  cumulus at 2026-10-01 03:00 and in both listed alternates (2026-09-13 03:00, 2026-10-01 03:10).
  `check_slots.py` then scanned the 03:00 slots of 1 September to 9 October (and a few 02:00 ones): on
  2026-09-28 03:00 the lake and Samosir island are clear and Cenderawasih Bay is mostly clear, so the disk,
  the Indonesia map and both close-ups all come from that one slot.
- **Demo 2 sample pixels** are picked by rule from the scene classification and the 5 x 5 uniformity of
  the surface values (each rule is stored with its pixel); the farm plot is searched only inside the
  patchwork of fields north-west of the lake (columns 230-470, rows 0-220).
- **Demo 3** leaves 7.7% of the crop never clear, against 2.4% in the 128 x 128 classification sample of
  `scenes.json`: the 80 m blocks, the 40 m buffer and the rule "clear only if none of the 16 cells is
  masked" are stricter. A thin line along both coasts is never clear because the classification marks the
  surf as cloud on every date.
- **Demo 4** also builds the optional Mount Klabat crop (same acquisition, same stretch).
- **Demo 5** divides the stored reflective-band values by the cosine of the solar zenith angle: NASA's
  VIIRS Level-1B Product User Guide (August 2021, version 3.0, section 5.1) says the stored value is the
  reflectance times that cosine. The pixel-size curve is the median over all 201 scans, so terrain under a
  single line does not add noise. The optional nadir layer D is built.
- Colour ramps for the index and difference pictures are single-hue sequential ramps (lightness falls
  steadily), checked with the dataviz palette validator.

## What the files hold

- Value grids (exact numbers the page shows on hover) are lossless 8-bit images: PNG or lossless WebP.
  Read them with a canvas; never put a value in the alpha channel (browsers premultiply it). A grey WebP
  decodes as R = G = B. The rule from value to physical number is in each entry's `encoding`.
- Pictures are lossy WebP, with the stretch recorded in `encoding`.
- `numbers` holds every figure the lesson text may quote, each with its unit and what it measures.
