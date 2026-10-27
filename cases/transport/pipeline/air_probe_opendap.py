"""Probe: can Cloud OPeNDAP subset one TROPOMI granule to the small box, and how fast?
Prints sizes and timings only (never the token)."""

from __future__ import annotations

import io
import os
import sys
import time
from urllib.parse import quote

import h5py
import numpy as np
import requests

import air_common as C

C.load_env()
TOK = os.environ["EARTHDATA_TOKEN"]
S = requests.Session()
S.headers["Authorization"] = f"Bearer {TOK}"


def url_for(fname: str) -> str:
    return C.OPENDAP + quote(f"{C.NO2_SHORT}:{fname}", safe="")


def get_nc4(fname: str, ce: str) -> h5py.File:
    u = url_for(fname) + ".dap.nc4"
    t0 = time.time()
    r = S.get(u, params={"dap4.ce": ce}, timeout=300)
    dt = time.time() - t0
    print(f"  GET {len(r.content)/1024:.1f} KB in {dt:.1f}s status {r.status_code}", flush=True)
    r.raise_for_status()
    return h5py.File(io.BytesIO(r.content), "r")


def main(fname: str) -> None:
    t0 = time.time()
    r = S.get(url_for(fname) + ".dmr.xml", timeout=120)
    print(f"DMR {r.status_code} {len(r.content)} bytes in {time.time()-t0:.1f}s")
    txt = r.text
    import re
    dims = re.findall(r'<Dimension name="([^"]+)" size="(\d+)"', txt)
    print("dims:", dims[:12])
    nscan = int(dict(dims).get("scanline", 0))
    npix = int(dict(dims).get("ground_pixel", 0))
    st = 8
    ce = (f"/PRODUCT/latitude[0][0:{st}:{nscan-1}][0:{st}:{npix-1}];"
          f"/PRODUCT/longitude[0][0:{st}:{nscan-1}][0:{st}:{npix-1}]")
    f = get_nc4(fname, ce)
    lat = f["PRODUCT/latitude"][0]
    lon = f["PRODUCT/longitude"][0]
    w, s, e, n = C.SUBSET_BOX
    m = (lat >= s - 0.3) & (lat <= n + 0.3) & (lon >= w - 0.3) & (lon <= e + 0.3)
    ii, jj = np.nonzero(m)
    print("coarse hits:", m.sum(), "scan", ii.min() * st if len(ii) else None, ii.max() * st if len(ii) else None,
          "pix", jj.min() * st if len(jj) else None, jj.max() * st if len(jj) else None)
    if not len(ii):
        return
    s0, s1 = max(0, ii.min() * st - st), min(nscan - 1, ii.max() * st + st)
    p0, p1 = max(0, jj.min() * st - st), min(npix - 1, jj.max() * st + st)
    sl = f"[0][{s0}:{s1}][{p0}:{p1}]"
    ce2 = ";".join([
        f"/PRODUCT/nitrogendioxide_tropospheric_column{sl}",
        f"/PRODUCT/qa_value{sl}",
        f"/PRODUCT/latitude{sl}",
        f"/PRODUCT/longitude{sl}",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/latitude_bounds{sl}[0:3]",
        f"/PRODUCT/SUPPORT_DATA/GEOLOCATIONS/longitude_bounds{sl}[0:3]",
        f"/PRODUCT/delta_time[0][{s0}:{s1}]",
        "/PRODUCT/time",
    ])
    g = get_nc4(fname, ce2)

    def walk(name, obj):
        if isinstance(obj, h5py.Dataset):
            print("   ", name, obj.shape, obj.dtype, dict((k, obj.attrs[k]) for k in list(obj.attrs)[:0]))
    g.visititems(walk)
    no2 = g["PRODUCT/nitrogendioxide_tropospheric_column"]
    qa = g["PRODUCT/qa_value"]
    print("no2 attrs:", {k: no2.attrs[k] for k in no2.attrs if k in ("units", "_FillValue", "multiplication_factor_to_convert_to_molecules_percm2")})
    print("qa attrs:", {k: qa.attrs[k] for k in qa.attrs if k in ("scale_factor", "add_offset", "_FillValue")})
    q = qa[0]
    print("qa raw range", q.min(), q.max(), "no2 sample", np.nanmax(no2[0]))


if __name__ == "__main__":
    main(sys.argv[1])
