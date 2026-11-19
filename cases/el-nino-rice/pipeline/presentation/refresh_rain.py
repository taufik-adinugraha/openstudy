"""Refresh the season's rain record from the laptop, lightly, and carry it to the pages' records.

The research server's address is blocked by CHC; the laptop's is not. This fetches only what is new
(operation O-3: one request at a time, only new files, no bulk download):

  1. the PRELIMINARY CHIRPS v3 pentads after the last final one that are not on disk yet, into
     data/chirps_prelim/2026.npz (pentads already on disk are reused, never fetched again), and the
     FINAL pentads of the year if CHC has published new ones (into data/chirps_pentad/2026.npz);
  2. the regency dasarian series on the preliminary cube (onset.py's own functions);
  3. the season so far, exactly as export_web.py computes it (season_rain, copied here with its
     docstring) and the regencies whose rains have begun, exactly as onset_outlook.py computes them
     (begun_so_far, copied here), WITHOUT issuing a new outlook: the issue of 25 September 2026 is
     the one G-K10 scores, and the issue log is never touched;
  4. the observed fields of web/src/data/summary.json and map.json: rain_through, final_through,
     begun, prelim_pentads, the wettest dasarian, each regency's rain so far and its begun date.

Nothing here is a check or a result. The final cube is part of the freeze fingerprint, so when
new FINAL pentads are added this prints a reminder to re-freeze deliberately (freeze.py, a new
dated record) before validate/export run on the research server; preliminary pentads are not in
the fingerprint. Lives in pipeline/presentation/ (outside the fingerprint, like hero.py).

    uv run --with rasterio --with numpy --with pandas --with pyarrow --with requests \
        python3 pipeline/presentation/refresh_rain.py [--dry]
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
PIPELINE = HERE.parent
sys.path.insert(0, str(PIPELINE))

from chirps_pentad import BOX, GDAL, OUT as FINAL, URL as FINAL_URL      # noqa: E402
from chirps_prelim import OUT as PRELIM, PRELIM as PRELIM_URL, listing    # noqa: E402
from config import CLIMATE_NORMAL, DATA, ONSET_RULE                       # noqa: E402
from onset import dasarian, regency_series                                # noqa: E402

ROOT = PIPELINE.parent
SRC = ROOT / "web" / "src" / "data"
SEASON = 2026
UA = "openstudy-research (non-commercial; https://openstudy.id)"
DRY = "--dry" in sys.argv


def r(x, nd=4):
    if x is None:
        return None
    f = float(x)
    return None if not np.isfinite(f) else round(f, nd)


def pentad_index(m: int, p: int) -> int:
    return (m - 1) * 6 + (p - 1)


def read_window(url: str, meta: dict) -> np.ndarray:
    """One pentad's Java-Bali window, by HTTP byte ranges (the same read as chirps_pentad.read_year)."""
    import rasterio
    from rasterio.windows import from_bounds

    with rasterio.open(f"/vsicurl/{url}") as ds:
        win = from_bounds(*BOX, transform=ds.transform).round_offsets().round_lengths()
        a = ds.read(1, window=win).astype("float32")
        a[a < 0] = np.nan
    if a.shape != (meta["rows"], meta["cols"]):
        raise SystemExit(f"grid {a.shape} differs from the final record's {meta['rows']}x{meta['cols']}")
    return a


def refresh_final(record: dict, year: int) -> list[str]:
    """New FINAL pentads CHC has published for the year: read one at a time into the year's cube."""
    html = requests.get(FINAL_URL.rsplit("/", 1)[0] + "/", headers={"User-Agent": UA}, timeout=120).text
    on_server = {(int(y), int(m), int(p)) for y, m, p in re.findall(r"chirps-v3\.0\.(\d{4})\.(\d{2})\.(\d)\.cog", html)}
    rec = record[str(year)]
    missing = {m.split(":")[0] for m in rec["missing"]}
    want = sorted(t for t in on_server if t[0] == year and f"{t[0]}.{t[1]:02d}.{t[2]}" in missing)
    if not want:
        print(f"  final: nothing new on CHC for {year} (final record unchanged, fingerprint unchanged)")
        return []
    f = FINAL / f"{year}.npz"
    cube = np.load(f)["rain"]
    added = []
    for y, m, p in want:
        key = f"{y}.{m:02d}.{p}"
        print(f"  final: reading {key} ...", flush=True)
        if DRY:
            continue
        a = read_window(FINAL_URL.format(y=y, m=m, p=p), rec["meta"])
        cube[pentad_index(m, p)] = a
        rec["exact_zero_pixels"][f"{m:02d}.{p}"] = int(np.sum(a == 0))
        added.append(key)
        time.sleep(1)
    if added and not DRY:
        np.savez_compressed(f, rain=cube)
        rec["missing"] = [x for x in rec["missing"] if x.split(":")[0] not in set(added)]
        rec.setdefault("refreshed", {})
        rec["refreshed"] = {"added": sorted(set(rec["refreshed"].get("added", [])) | set(added)),
                            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            "how": "laptop, byte-range reads one at a time (operation O-3); earlier pentads kept as fetched"}
        (FINAL / "log.json").write_text(json.dumps(record, indent=1))
        print(f"  final: {len(added)} pentad(s) added to {year}.npz -> RE-FREEZE deliberately before validate/export "
              f"(the final cube is in the fingerprint)")
    return added


def refresh_prelim(record: dict, year: int) -> list[str]:
    """Preliminary pentads after the last final one: reuse those on disk, read only the new ones."""
    rec = record[str(year)]
    still_missing = {m.split(":")[0] for m in rec["missing"]}
    on_server = [t for t in listing() if t[0] == year and f"{t[0]}.{t[1]:02d}.{t[2]}" in still_missing]
    log_f = PRELIM / "log.json"
    log = json.loads(log_f.read_text()) if log_f.exists() else {"year": year, "preliminary": []}
    have = set(log.get("preliminary", [])) if log.get("year") == year else set()
    f = PRELIM / f"{year}.npz"
    cube = np.load(f)["rain"] if f.exists() and have else np.full((72, rec["meta"]["rows"], rec["meta"]["cols"]), np.nan, "float32")
    got, new = [], []
    for y, m, p in on_server:
        key = f"{y}.{m:02d}.{p}"
        if key in have:
            got.append(key)
            continue
        print(f"  preliminary: reading {key} ...", flush=True)
        if DRY:
            continue
        cube[pentad_index(m, p)] = read_window(f"{PRELIM_URL}chirps-v3.0.{y}.{m:02d}.{p}.tif", rec["meta"])
        got.append(key)
        new.append(key)
        time.sleep(1)
    # A pentad that is now final leaves this cube (2026-11-19). Like chirps_prelim.py, the cube holds only the
    # preliminary pentads after the last final one; a superseded preliminary value left in it would be read by
    # onset.py's provisional series and, last in the merge, would stand in for the final value on the pages.
    now_final = sorted(k for k in have if k not in still_missing)
    kept = {pentad_index(int(k.split(".")[1]), int(k.split(".")[2])) for k in got}
    for i in range(cube.shape[0]):
        if i not in kept:
            cube[i] = np.nan
    if now_final:
        print(f"  preliminary: {len(now_final)} pentad(s) now final, removed from the preliminary cube: {now_final}")
    if not DRY:
        np.savez_compressed(f, rain=cube)
        log_f.write_text(json.dumps({"year": year, "preliminary": sorted(got),
                                     "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                     "reused_from_disk": sorted(have & set(got)), "added": new,
                                     "now_final": now_final,
                                     "how": "laptop, byte-range reads one at a time (operation O-3); reused pentads as fetched before"},
                                    indent=1))
    print(f"  preliminary: {len(got)} pentad(s) for {year} ({len(new)} new): {got[:1]} .. {got[-1:]}")
    return got


def season_rain(codes: list[str], d: pd.DataFrame, pre: pd.DataFrame) -> tuple[dict, str, str | None]:
    """Rain on each regency's paddy from 1 August 2026 to the last dasarian on record (final
    pentads, then preliminary ones), beside the 1991-2020 mean over the same dasarian.
    (export_web.season_rain, unchanged.)"""
    now = d[(d["year"] == SEASON) & (d["month"] >= 8)].dropna(subset=["mm"]).assign(prelim=False)
    now = pd.concat([now, pre[(pre["year"] == SEASON) & (pre["month"] >= 8)].assign(prelim=True)])
    now = now.drop_duplicates(["bps_code", "year", "month", "das"], keep="last")
    keys = now[["month", "das"]].drop_duplicates().sort_values(["month", "das"])
    final_keys = now.loc[~now["prelim"], ["month", "das"]].drop_duplicates().sort_values(["month", "das"])
    last = keys.iloc[-1]
    last_final = final_keys.iloc[-1] if len(final_keys) else None
    ends = {1: 10, 2: 20}

    def end_day(m, das):
        return ends.get(int(das)) or (dt.date(SEASON, int(m) % 12 + 1, 1) - dt.timedelta(days=1)).day
    through = str(dt.date(SEASON, int(last["month"]), end_day(last["month"], last["das"])))
    final_through = (str(dt.date(SEASON, int(last_final["month"]), end_day(last_final["month"], last_final["das"])))
                     if last_final is not None else None)
    kk = set(map(tuple, keys.to_numpy()))
    hist = d[d["year"].between(*CLIMATE_NORMAL)]
    hist = hist[[(m, s) in kk for m, s in zip(hist["month"], hist["das"])]]
    normal = hist.groupby(["bps_code", "year"])["mm"].sum().groupby("bps_code").mean()
    so_far = now.groupby("bps_code")["mm"].sum()
    out = {c: {"mm": r(so_far.get(c), 0), "normal_mm": r(normal.get(c), 0)} for c in codes}
    return out, through, final_through


def begun_so_far(codes: list[str], d: pd.DataFrame, pre: pd.DataFrame) -> tuple[dict, float]:
    """Regencies whose rains began from 1 August 2026 on the final + preliminary record, and the
    wettest dasarian any of them has had so far. (onset_outlook.begun_so_far, unchanged.)"""
    d = pd.concat([d, pre]).drop_duplicates(["bps_code", "year", "month", "das"], keep="last")
    d = d[(d["year"] == SEASON) & (d["month"] >= 8)].sort_values(["bps_code", "month", "das"])
    out = {}
    thr, follow = ONSET_RULE["dasarian_mm"], ONSET_RULE["following_dasarian"]
    for code, g in d.groupby("bps_code"):
        if code not in codes:
            continue
        v = g["mm"].to_numpy()
        hit = next((k for k in range(len(v) - follow) if np.isfinite(v[k:k + follow + 1]).all()
                    and (v[k:k + follow + 1] >= thr).all()), None)
        if hit is not None:
            rr = g.iloc[hit]
            out[code] = str(dt.date(SEASON, int(rr["month"]), (1, 11, 21)[int(rr["das"]) - 1]))
    wettest = float(d[d["bps_code"].isin(codes)]["mm"].max())
    return out, wettest


def main() -> None:
    os.environ.update({**GDAL, "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".cog,.tif", "GDAL_HTTP_USERAGENT": UA})
    record = json.loads((FINAL / "log.json").read_text())
    year = max(int(y) for y in record)
    added_final = refresh_final(record, year)
    got = refresh_prelim(record, year)
    if DRY:
        print("  dry run: nothing written")
        return
    if added_final:
        # the final cube moved: the regency series on it must be rebuilt by onset.py on the research server
        print("  NOTE: data/regency_dasarian.parquet still describes the previous final cube; rebuild it with "
              "onset.py after the re-freeze (the page's season so far below uses the preliminary cube for the new days)")
    # 2. the regency dasarian series on the preliminary cube (onset.py's own functions)
    sp, _, _ = regency_series(False, PRELIM)
    dp = dasarian(sp).dropna(subset=["mm"])
    dp.to_parquet(PRELIM / "regency_dasarian_prelim.parquet", index=False)
    # 3. the season so far and the regencies begun, on the records' own definitions
    d = pd.read_parquet(DATA / "regency_dasarian.parquet")
    summary = json.loads((SRC / "summary.json").read_text())
    mp = json.loads((SRC / "map.json").read_text())
    codes = [x["c"] for x in mp["regencies"]]
    rain, through, final_through = season_rain(codes, d, dp)
    outlook_codes = [x["c"] for x in mp["regencies"] if x.get("o")]
    begun, wettest = begun_so_far(outlook_codes, d, dp)
    # 4. the observed fields only
    o = summary["outlook"]
    before = {"rain_through": o["rain_through"], "final_through": o["final_through"], "begun": o["begun"],
              "wettest": o["beyond"]["wettest_dasarian_mm"]}
    o["rain_through"], o["final_through"], o["begun"] = through, final_through, len(begun)
    o["prelim_pentads"] = got
    o["beyond"]["wettest_dasarian_mm"] = r(wettest, 1)
    for x in mp["regencies"]:
        if x["c"] in rain:
            x["rain"] = rain[x["c"]]
        if x.get("o"):
            x["o"]["begun"] = begun.get(x["c"])
    for p, obj in ((SRC / "summary.json", summary), (SRC / "map.json", mp)):
        text = json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False)
        p.write_text(text + "\n")
    print(f"  season so far: rain through {through} (final through {final_through}); begun {len(begun)} of "
          f"{len(outlook_codes)} outlook regencies {sorted(begun.items())[:5]}; wettest dasarian {r(wettest, 1)} mm "
          f"(before: {before})")
    print("  wrote web/src/data/summary.json, map.json (observed fields only); now run pipeline/revamp_export.py")


if __name__ == "__main__":
    main()
