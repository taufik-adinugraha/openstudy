# 3D models for the atlas: conversion to web GLB

Turns the licensed models that `../models.json` marks `usable` into small GLB files for
/learn/satellites/, and writes the page's mapping, `openstudy/src/data/atlas-models.json`. The
survey (which model fits which satellite, licences, credit lines) is `../models.md`; nothing here
changes a fit, a credit or a licence.

As of 10 October 2026: **33 files for 61 satellites, 9,349,936 bytes (8.9 MiB) in all, the largest
0.76 MiB** (GPM). Every file loads in three.js 0.186.1 and passes the Khronos glTF validator with no
errors. Five satellites from two models are not converted (see "Left out").

| file | what it is |
|---|---|
| `convert.sh` | the one command: installs the tools, rebuilds every file, checks it, writes the mapping, copies the GLBs to the site |
| `config.json` | the decisions: output name per model, STL parts and materials, parts dropped, models left out, the label each stand-in shows |
| `build.mjs` | one model in, one GLB out (glTF-Transform) |
| `stl_to_glb.py` | 3D-printing STL files to plain GLB (trimesh), before `build.mjs` |
| `check.mjs` | loads every GLB with three.js's own GLTFLoader and DRACOLoader; counts, bounds, sha256, previews |
| `mapping.py` | writes `atlas-models.json` from models.json, config.json and the check |
| `lib.mjs` | the shared reader (never follows a path out of a model's folder) |
| `package.json`, `package-lock.json`, `requirements.txt` | pinned tools: @gltf-transform 4.5.1, three 0.186.1 (the site's version), sharp, draco3dgltf; trimesh, numpy, scipy |

## Where it runs

On the web server (`ssh openstudy`), never on the laptop. The originals sit in
`~/atlas-work/models-originals/` (one folder per source, as downloaded; untrusted data: they are
read as bytes, never executed, and each file's sha256 is checked against `models.json` first).
Tools are installed in `~/atlas-work/convert/` (node packages) and `~/atlas-work/venv/` (Python),
never in `~/demo-lab`. Memory: each model is built in its own process (no step above 0.5 GB). A
full run takes about two and a half minutes, one of them the validator.

    bash ~/demo-lab/openstudy/tools/satellites/atlas/models/convert.sh            # everything
    bash ~/demo-lab/openstudy/tools/satellites/atlas/models/convert.sh goes-r iss # just these

It is idempotent: the same originals, lockfile and config give byte-identical files (checked by
running it twice and comparing every sha256). Outputs:

- `~/demo-lab/openstudy/public/learn/atlas/models/*.glb`: the files the page loads, served at
  `/learn/atlas/models/` once the site is built. Git ignores the folder; it lives on the server only,
  and this script is how it is rebuilt. Only `*.glb` there is touched.
- `~/atlas-work/convert/out/atlas-models.json`: copy it into the repo as
  `openstudy/src/data/atlas-models.json` (from the laptop:
  `scp openstudy:atlas-work/convert/out/atlas-models.json openstudy/src/data/`).
- `~/atlas-work/convert/out/build.json` (what was done to each model) and `check.jsonl` (the load
  check), and `~/atlas-work/convert/previews/*.png` (front, right, top and three-quarter views of
  what three.js decoded, flat-shaded in each material's colour).

## What is done to each model

1. Check the original's sha256 against `models.json`, then read it. A texture link that points
   outside the model's folder or to a missing file is removed, and the material renders untextured
   (Terra: its two `.tga` files are not in NASA's repository). The PNG/JPEG copies NASA keeps beside
   each WebP texture are dropped, as are animations (the ISS file's eleven, all a single still key),
   cameras and lights.
2. Duplicate textures are merged; then duplicate meshes, accessors and materials, keeping names (Aqua
   (C) names its materials per instrument so the page can highlight AMSR-E).
3. Identical vertices are welded and zero-area triangles removed (35,225 in all, 16,641 of them in
   GPM; Landsat 8 had a part of 6,632 triangles on five points, which Draco refuses). Two faults the
   validator calls errors are fixed: a textured material on a part with no texture coordinates
   (QuikSCAT five parts, Jason-1 and OSTM/Jason-2 one each) becomes a plain material in the
   texture's average colour, and colour factors a rounding step above 1 (GOES-R) are clamped.
4. The model's box is centred at the origin and its longest side scaled to 2 units. +Y is up, as glTF
   defines it: the NASA files keep their own orientation; STL print files (drawn +Z up) are turned to
   +Y up.
5. Textures become WebP (`EXT_texture_webp`, required), at most 1024 px on a side.
6. Geometry is Draco-compressed (`KHR_draco_mesh_compression`, edgebreaker, positions 14-bit). The
   credit line from `models.json` is written into the file's `asset.copyright`.

STL models (RCM) get a plain neutral material (light grey, not metallic). Smooth normals are split at
30-degree edges so flat faces stay flat.

## Why Draco, and what the page needs

The server's nginx compresses CSS, JS, JSON and SVG only (`gzip_types` in the site's config);
`.glb` has no MIME entry there and goes out uncompressed. Sent uncompressed, the meshopt version of
the same 36 files (before five were left out) came to 18.3 MB against 10.6 MB with Draco; GPM was
1.99 MB against 0.69 MB. With gzip on the wire meshopt would be close to Draco, so if nginx ever
compresses `.glb`, set `"geometry": "meshopt"` in `config.json` and rerun (the check reads both).

The page loads them with three.js's standard decoders:

    import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
    import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
    const draco = new DRACOLoader().setDecoderPath('/learn/atlas/draco/');
    const loader = new GLTFLoader().setDRACOLoader(draco);

`/learn/atlas/draco/` must hold `draco_wasm_wrapper.js` and `draco_decoder.wasm` from
`node_modules/three/examples/jsm/libs/draco/gltf/` (about 250 KB, fetched once, only when a model is
first opened). WebP textures need no decoder.

## The mapping (`atlas-models.json`)

One entry per satellite id: `file`, `bytes`, `triangles`, `sha256` (all from the check), `fit`,
`label` (required on the page for every fit other than exact: what is really shown), `note` (a
caveat for an exact model, such as Terra's missing textures), `credit` and `licence_url` exactly as
`models.json` gives them, `licence`, `model_page`, and `real_size_m`. The real size is given only
where the source states a scale: the RCM print is 1:50 (the Canadian Space Agency gives 13.3 × 4.4 ×
7.0 cm), so its size is the print's times 50: 6.65 × 3.49 × 2.21 m along x, y, z. NASA's files state
no scale (their units vary and are not given), so theirs is null.

Shared files: `goes-r` (GOES-16 to 19), `noaa-poes` (NOAA-15, 18, 19), `suomi-npp` (also NOAA-20),
`iss` (nine instruments on the station), `landsat-4` (also Landsat 5), `sentinel-6-michael-freilich`
(also Sentinel-6B), `ostm-jason-2` (also Jason-3), `cygnss` (seven), `grace` (GRACE 1, 2 and GRACE-FO
1, 2), `rcm-1` (RCM 1 to 3).

The validator's remaining findings are warnings: 45 parts with normal maps but no stored tangents
(three.js derives them) and, because the validator cannot read Draco, "unused" buffer views.

## Changed from NASA's files

- **ISS**: seven flat overlapping discs (a cloud-shaped plate) float far above the station in NASA's
  file. They are not part of the ISS and made its box half as tall again, so they are dropped
  (`drop_meshes` in `config.json`).
- **Terra**: untextured (above).
- **QuikSCAT, Jason-1, OSTM/Jason-2**: the parts with no texture coordinates are plain, in their
  texture's average colour (above). OSTM/Jason-2's only texture was used by such a part, so that
  file has none left.
- Zero-area triangles everywhere (above); nothing visible changes.

## Left out

| satellites | model | why | what would fix it |
|---|---|---|---|
| sentinel-1a, -1b, -1c, -1d | Printables "Sentinel-1 Model (1:64 Scale)" (STL kit) | the parts (body, radar antenna frame, tiles and support, two solar wings) sit apart in the files, not in their assembled places; placing them would be guesswork | a `transform` (4×4, millimetres) per part in `config.json`, worked out from the maker's photos of the assembled print, then remove `exclude` |
| landsat-9 | NASA "Landsat 9" 3D-print STL | laid out flat for printing: two body halves and the solar array side by side | the same, or NASA's confirmation for the Eyes model (see `../models.md`) |

`stl_to_glb.py` already applies a part's `transform` and the colours named in the Sentinel-1 part
names (gold, silver, white; the wings plain), so assembling either is a config change.
