"""The Forestry Ministry's public map service (SIGAP WMS): the layers it draws as filled areas, saved as map tiles over the
study area for turning into land classes (data/raw/sigap/, never in git).

    python3 pipeline/fetch_sigap.py

Rules (Permenhut 2/2026): the public receives map images (Art. 28(1)); GIS files go only to ministries, agencies and
universities (Art. 28(2)); users may publish analysis results if they cite the source and report the use to the ministry
within 6 months (Art. 31). So: map images only, never the layers' feature information (it can name companies), never a
rebuilt vector file; only totals are published.

What the service can and cannot give (checked 2026-10-22 from its legends): forest estate, peat units, customary forest
and the moratorium map are drawn filled, in one colour per class. Forest-use permits (PBPH) and the social-forestry
permits (HD, HKm, HTR, Kemitraan, IPHPS) are drawn as outlines with a transparent fill, and the service ignores
user-supplied styles, so their areas cannot be read from it.

Tiles: 2,048 x 2,048 pixels at 3 arc-seconds (1/1200 degree, about 93 m), drawn without anti-aliasing so every pixel
is one legend colour or transparent. The forest estate is fetched first over the whole box; the other layers only on
tiles where it shows land.

Peat units (KHG): the layer to use is khg_ar_250k, the ministry's national map at 1:250,000. Over the study area's land it
draws about 16.6 million ha (data/measurements/TN-2.json, khg_layers). The first download (22 October 2026) took
khg_ar_50k instead: a partial 1:50,000 remapping whose extent stops at 95.97-117.01 E, 2.72 S-4.36 N; it draws about 1.6
million ha, and test requests over Jambi, South Sumatra and Central and South Kalimantan drew nothing. It is still
fetched, only so the land-type code that reads its tiles for the record keeps working; never use it as a peat map.
"""
import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "sigap"
WMS = "https://sigap.kehutanan.go.id/sigap-forge-geoserver-2026/sigap/wms"
UA = "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"
CREDIT = "Kementerian Kehutanan, SIGAP (sigap.kehutanan.go.id)"

PX = 2048
RES = 1 / 1200                       # degrees per pixel
SPAN = PX * RES                      # 1.70667 degrees per tile
WEST, SOUTH, NX, NY = 94.8, -9.1, 15, 10   # Sumatra, Java, Bali, Kalimantan (the case's study area) with a margin

FIRST = "kwshutan_ar_250k_jun2026"   # forest estate, June 2026: conservation, protection, production (3 kinds), other use
LAYERS = {
    FIRST: "forest estate by function, June 2026 (1:250,000)",
    "khg_ar_250k": "peat hydrological units (KHG), the national map (1:250,000): the peat-unit layer to use",
    "khg_ar_50k": "peat hydrological units (KHG), a partial 1:50,000 remapping: kept for the record, not a peat map",
    "hutan_adat_50k_092025": "customary forest, September 2025 (1:50,000)",
    "pippib_2026_i_250k": "moratorium map 2026-I: peat and primary forest (1:250,000)",
}


def tile_bbox(i: int, j: int) -> tuple[float, float, float, float]:
    w, s = WEST + i * SPAN, SOUTH + j * SPAN
    return round(w, 6), round(s, 6), round(w + SPAN, 6), round(s + SPAN, 6)


def get(layer: str, bbox: tuple, dest: Path) -> str:
    url = (f"{WMS}?service=WMS&version=1.1.1&request=GetMap&layers=sigap:{layer}&styles=&srs=EPSG:4326"
           f"&bbox={','.join(map(str, bbox))}&width={PX}&height={PX}&format=image/png&transparent=true"
           f"&format_options=antialias:none")
    for attempt in range(3):
        r = subprocess.run(["curl", "-sS", "--max-time", "300", "-A", UA, "-o", str(dest), "-w", "%{http_code} %{content_type}",
                            url], capture_output=True, text=True)
        if r.stdout.startswith("200 image/png"):
            return "ok"
        time.sleep(5 * (attempt + 1))
    dest.unlink(missing_ok=True)
    return r.stdout or r.stderr[:80]


def has_land(path: Path) -> bool:
    """True when the tile holds any drawn pixel (the forest-estate map covers all of Indonesia's land)."""
    from PIL import Image
    im = Image.open(path)
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    return im.getchannel("A").getextrema()[1] > 0


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {
        "service": WMS, "credit": CREDIT, "rules": "Permenhut 2/2026 Art. 28 and 31", "pixel_deg": RES, "tile_px": PX,
        "origin": [WEST, SOUTH], "tiles": {}, "layers": LAYERS}
    man["layers"] = {**man.get("layers", {}), **LAYERS}   # a manifest from an earlier run lists the layers fetched since
    land = []
    for layer in LAYERS:
        (OUT / layer).mkdir(exist_ok=True)
        cells = [(i, j) for i in range(NX) for j in range(NY)] if layer == FIRST else land
        n_ok = 0
        for i, j in cells:
            key = f"{layer}/{i:02d}_{j:02d}.png"
            dest = OUT / key
            if not (dest.exists() and key in man["tiles"]):
                status = get(layer, tile_bbox(i, j), dest)
                if status != "ok":
                    print(f"  {key}: {status}")
                    continue
                man["tiles"][key] = {"bbox": tile_bbox(i, j), "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
                                     "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
                time.sleep(1.0)
            n_ok += 1
            if layer == FIRST and has_land(dest):
                land.append((i, j))
        man_path.write_text(json.dumps(man, indent=1))
        print(f"{layer:28s} {n_ok} tiles" + (f"; {len(land)} hold land" if layer == FIRST else ""))


if __name__ == "__main__":
    main()
