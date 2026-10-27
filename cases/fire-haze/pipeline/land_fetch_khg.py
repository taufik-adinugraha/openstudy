"""The ministry's national peat-unit map (KHG, 1:250,000, layer khg_ar_250k) as map images, on the same 96 land tiles and
the same grid as data/raw/sigap/ (data/raw/land/sigap_khg_250k/, never in git).

    python3 -I pipeline/land_fetch_khg.py

Why: the layer fetched first, khg_ar_50k, is a partial 1:50,000 remapping. The service's capabilities give it an extent
of 95.97-117.01 E and 2.72 S-4.36 N only, and small test requests drew nothing over Jambi, South Sumatra, Central and
South Kalimantan, where large peat units exist; 76 of its 96 land tiles came back blank. khg_ar_250k is the national
map (extent 95.41-140.97 E, 8.29 S-4.89 N) with the same style (grey fill, black outline).

Same rules as fetch_sigap.py (Permenhut 2/2026): map images only, through fetch_sigap.get with its exact request
parameters; never the layers' feature information, never a rebuilt vector file, never republished; only totals leave.
"""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_sigap as FS  # noqa: E402

CASE = Path(__file__).resolve().parents[1]
OUT = CASE / "data" / "raw" / "land" / "sigap_khg_250k"
LAYER = "khg_ar_250k"


def main() -> None:
    (OUT / LAYER).mkdir(parents=True, exist_ok=True)
    tiles = sorted((int(p.stem[:2]), int(p.stem[3:5])) for p in (FS.OUT / "khg_ar_50k").glob("*.png"))   # the 96 land tiles
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {
        "service": FS.WMS, "credit": FS.CREDIT, "layer": LAYER, "what": "peat hydrological units (KHG), national, 1:250,000",
        "rules": "Permenhut 2/2026 Art. 28 and 31", "pixel_deg": FS.RES, "tile_px": FS.PX, "origin": [FS.WEST, FS.SOUTH],
        "tiles": {}}
    fails = []
    for i, j in tiles:
        key = f"{LAYER}/{i:02d}_{j:02d}.png"
        dest = OUT / key
        if dest.exists() and key in man["tiles"]:
            continue
        status = FS.get(LAYER, FS.tile_bbox(i, j), dest)
        if status != "ok":
            fails.append((key, status))
            continue
        man["tiles"][key] = {"bbox": FS.tile_bbox(i, j), "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
                             "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        man_path.write_text(json.dumps(man, indent=1))
        time.sleep(1.0)
    (OUT / "README.md").write_text(README)
    print(f"{LAYER}: {len(man['tiles'])} of {len(tiles)} tiles; failed {fails or 'none'}")


README = """# The ministry's national peat-unit map (KHG, 1:250,000), map images

- Layer `khg_ar_250k` of https://sigap.kehutanan.go.id (SIGAP WMS), on the 96 land tiles of `data/raw/sigap/` (same
  grid: 2,048-pixel tiles at 1/1200 degree from 94.8 E, 9.1 S; `<col>_<row>.png`, row 0 in the south), fetched by
  `pipeline/land_fetch_khg.py` with the case's own request (`fetch_sigap.get`). Grey fill, black outline.
- Fetched because `khg_ar_50k` (in `data/raw/sigap/`) is a partial 1:50,000 remapping covering only part of the study area.
- Rules (Permenhut 2/2026): map images only; never republish these tiles, rebuild vector files from them, or query the
  layers' feature information. Publish totals only, citing "Kementerian Kehutanan, SIGAP (sigap.kehutanan.go.id)";
  report the use to the ministry by 22 April 2027.
"""

if __name__ == "__main__":
    main()
