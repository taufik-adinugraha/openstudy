"""The Dadap et al. canal-and-road map, reduced to what the place track needs (data/place_work/):

- dadap_quads.npy: the Planet level-15 quads the map covers (key qx * 10,000 + qy). The map is the canal network the
  authors found in each quad; a quad present with no canal pixel is mapped land without canals, while land outside
  every quad was never mapped. Coverage is therefore "the pixel's quad is in this set".
- dadap_fine_keys.npy: every 1 arc-second pixel (place_common.fine_key) that holds at least one 4.78 m canal-or-road
  pixel; these feed the distance rasters of D-F11.
- dadap_cell05.parquet: canal-or-road pixel counts (4.78 m pixels) per PR-3 cell of 0.0045 degrees.

    python3 -I pipeline/place_dadap.py

The 1,664 quads are uncompressed 4096 x 4096 byte rasters (28 GB unpacked), so they are read one at a time from the
zip in memory and never unpacked to disk. Values: 1 = canal or road, 0 = neither (the map does not separate them).
"""
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_common as pc  # noqa: E402

ZIP = pc.RAW / "dadap" / "geotiffs.zip"


def cell05_key(lat, lon):
    i = np.floor((np.asarray(lat, float) - pc.LAT0) / pc.CELL05).astype(np.int64)
    j = np.floor((np.asarray(lon, float) - pc.LON0) / pc.CELL05).astype(np.int64)
    return i * 10_000 + j


def main() -> None:
    from rasterio.io import MemoryFile
    pc.WORK.mkdir(parents=True, exist_ok=True)
    z = zipfile.ZipFile(ZIP)
    names = sorted(n for n in z.namelist() if n.endswith(".tif"))
    quads, per_quad, fine, ck, cc = [], [], [], [], []
    for k, n in enumerate(names):
        stem = n.rsplit("/", 1)[1][:-4]                      # L15-1566E-1050N
        _, xe, yn = stem.split("-")
        qx, qy = int(xe[:-1]), int(yn[:-1])
        with MemoryFile(z.read(n)) as m, m.open() as s:
            a = s.read(1)
            tr = s.transform
            assert s.crs.to_epsg() == 3857, (n, s.crs)
        # the quad's own corner must match its name
        assert abs(tr.c - (qx * pc.QUAD_M - pc.WEBM_HALF)) < 1.0, (n, tr.c)
        assert abs((tr.f + tr.e * a.shape[0]) - (qy * pc.QUAD_M - pc.WEBM_HALF)) < 1.0, (n, tr.f)
        quads.append(qx * 10_000 + qy)
        r, c = np.nonzero(a)
        per_quad.append((qx, qy, int(len(r))))
        if len(r):
            x = tr.c + (c + 0.5) * tr.a
            y = tr.f + (r + 0.5) * tr.e
            lon = np.degrees(x / pc.WEBM_R)
            lat = np.degrees(2.0 * np.arctan(np.exp(y / pc.WEBM_R)) - np.pi / 2)
            fine.append(np.unique(pc.fine_key(lat, lon)))
            u, cnt = np.unique(cell05_key(lat, lon), return_counts=True)
            ck.append(u)
            cc.append(cnt)
        if k % 100 == 0:
            pc.log(f"  {k}/{len(names)} {stem}: {len(r):,} canal pixels")
    np.save(pc.WORK / "dadap_quads.npy", np.array(sorted(set(quads)), dtype=np.int64))
    fk = np.unique(np.concatenate(fine))
    np.save(pc.WORK / "dadap_fine_keys.npy", fk)
    cells = (pd.DataFrame({"cell": np.concatenate(ck), "n": np.concatenate(cc)})
             .groupby("cell", as_index=False)["n"].sum())
    cells.to_parquet(pc.WORK / "dadap_cell05.parquet", index=False)
    pq = pd.DataFrame(per_quad, columns=["qx", "qy", "canal_px"])
    pq.to_parquet(pc.WORK / "dadap_quads_stats.parquet", index=False)
    info = {"quads": len(quads), "quads_without_canals": int((pq["canal_px"] == 0).sum()),
            "canal_px_total": int(pq["canal_px"].sum()), "fine_pixels_with_canal": int(len(fk)),
            "cells05_with_canal": int(len(cells)), "source": str(ZIP), "computed_utc": pc.now_utc()}
    (pc.WORK / "dadap_audit.json").write_text(json.dumps(info, indent=1))
    pc.log(json.dumps(info))


if __name__ == "__main__":
    main()
