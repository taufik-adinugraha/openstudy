"""elnino-states: the sea's warmth laid on the globe in the El Niño year, the El Niño video's own picture (its texture t-sst26r):
NOAA OISST v2.1 (NCEI) daily sea-surface temperature, 25 to 31 October 2026 (preliminary), against that week's mean over the
tropical sea (20°S to 20°N), the idea behind NOAA's relative index. Made by video/cases/elnino/prep_sst.py into
assets-src/oisst-2026-10-25-to-31/sst-rel.png (its SOURCE.txt says where the data came from) and checked against the weekly index
by that video's visuals.py.

For the web loop it is kept to the tropics, the band its baseline is taken over: full strength within 18° of the equator, fading
out by 26°. The video shows the whole globe; on a page about El Niño, warm patches off Japan and Tasmania would read as El Niño's.
Made into the page's assets at every build from the El Niño video's own file, so no copy is kept here.
Runs at vk build (in vk's Python, which has numpy and pillow): def build(video_dir, assets_dir, F, cfg) -> dict, merged into V.D."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

LAT_FULL, LAT_ZERO = 18.0, 26.0                                      # degrees: full strength within, nothing beyond


def build(video_dir, assets_dir, F, cfg):
    src = Path(video_dir).resolve().parents[1] / "cases" / "elnino" / "assets-src" / "oisst-2026-10-25-to-31"   # demo-lab/video/...
    meta = json.loads((src / "sst-anom.json").read_text())
    im = np.array(Image.open(src / "sst-rel.png").convert("RGBA"))
    h = im.shape[0]
    lat = 90.0 - (np.arange(h) + 0.5) * 180.0 / h                     # equirectangular: north at the top
    x = np.clip((np.abs(lat) - LAT_FULL) / (LAT_ZERO - LAT_FULL), 0.0, 1.0)
    keep = 1.0 - x * x * (3.0 - 2.0 * x)                              # smoothstep down to 0
    a = im[:, :, 3].astype(np.float32) * keep[:, None]
    im[:, :, 3] = np.round(a).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(Path(assets_dir) / "sst-rel-2026-tropics.png", optimize=True)
    return {"sst": {"from": meta["days"][0], "to": meta["days"][-1], "centre": meta["centre"], "source": meta["source"],
                    "against": meta["rel_base"], "kept": f"within {LAT_FULL:g} degrees of the equator, fading out by {LAT_ZERO:g}"}}
