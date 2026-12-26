"""The December VM run, step by step (spec "Operations: data, once", "On the VM, in order"). Driven by
run_vm_december.sh; each step logs to ~/logs/haze-health/<step>.log, takes ~/locks/heavy.lock for heavy work, keeps
under about 5 GB of raw files and resumes where it stopped.

    python -I hh_vm.py preflight | timing | fires | places | worldpop | pull <product> | skdr | archive

Steps, in the spec's order:
1. timing   one month of each product: variable names, units and versions (CAMS cycles, GEOS-CF v2's PM2.5 name,
            TROPOMI's processors), grids, coverage ends and throughput, written to data/derived/timing.json. A
            product whose fields differ from the spec's definitions is not pulled until an amendment (exit 3).
2. fires    FIRMS's MODIS country files, the yearly counts and every product's quiet years, written to
            data/checks/quiet-years.json before any PM2.5 is read; the pull plan is fixed from them.
3. pull     month by month: download, reduce to the regency x day table, Singapore and the receptors, keep the daily
            cell fields (offsets 7, 8, 9), delete the raw files.
4. skdr     the weekly reports: download, read, OCR, G-5 (prints pass or fail only); counts to data/unread/skdr/.
5. archive  the kept tables to gs://raw-data-open-study/cases/haze-health/data/ and a command for the laptop.
'places' (Natural Earth admin-0 polygons: Singapore, Malaysia, Brunei and the countries of Crippa's and Kiely's
domains) and 'worldpop' (the fixed 2026 weights, each season's ages, the countries' people) prepare the reduction.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402

DER = c.DERIVED
TIMING = DER / "timing.json"
PLAN = DER / "pull_plan.json"
QUIET = c.CHECKS / "quiet-years.json"
ADS_LEDGER = DER / "ads_jobs.json"
TMP = c.RAW / "vm_tmp"
REVIEW = 5                                         # exit code: the timing run is done; the lead and owner review
NATURAL_EARTH_URL = "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries.zip"
CRIPPA_COUNTRIES = ("IDN", "MYS", "SGP", "BRN", "PHL", "THA", "VNM", "KHM", "LAO", "MMR", "TLS", "PLW", "AUS",
                    "IND")                         # countries with land inside Crippa's domain (checked at 'places')
M5_COUNTRIES = ("MYS", "BRN", "SGP")
PM_PRODUCTS = ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF v1", "GEOS-CF v2")
OTHER_PRODUCTS = ("TROPOMI", "VIIRS-DB", "OMI", "TOMS")
TROPOMI_SITES = ("Singapore", "Palangkaraya")      # the receptors TROPOMI CO is read at (Q6-3)
TROPOMI_AT_ONCE = 4                                # orbits read at the same time (small windows; the wait is network)
ADS_AT_ONCE = 3        # CAMS requests at the Atmosphere Data Store at once: the one collected and the next two, which
                       # wait in its queue meanwhile (the owner, 2 Dec 2026); collected and reduced in plan order
ADS_WAIT_S = 24 * 3600  # one request may sit in the ADS queue for hours (4.6 h seen on 1 Dec); a stop only idles the VM


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Day spans
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def pre_season_span(year: int) -> tuple[date, date]:
    """Data weeks 17-25: the pre-season test's days as first planned (Amendment 5 adds weeks 1-16, pull_pre)."""
    return c.epi_week_start(year, 17), c.epi_week_start(year, 25) + timedelta(6)


def needed_days(product: str, year: int) -> list[date]:
    """29 June-31 October (local days), plus the pre-season weeks in 2025 and 2026 for PM2.5 products; once the
    pending amendment 'week-26 days' is written, the days of data week 26 before 29 June in 2025 and 2026 too."""
    ds = set(c.pull_days(year))
    wk26 = c.PENDING["week-26 days"]["value"]
    if wk26 and year in (2025, 2026):
        ds |= set(c.days(c.epi_week_start(year, 26), date(year, 6, 28)))
    if product in PM_PRODUCTS and year in (2025, 2026):
        a, b = pre_season_span(year)
        ds |= set(c.days(a, b))
    return sorted(ds)


def utc_span(days: list[date]) -> tuple[datetime, datetime]:
    """UTC steps covering complete local days at offsets 7 to 9: from 15:00 UTC the day before the first day to
    16:59 UTC on the last."""
    return (datetime.combine(days[0], datetime.min.time()) - timedelta(hours=9),
            datetime.combine(days[-1], datetime.min.time()) + timedelta(hours=16, minutes=59))


def months_of(days: list[date]) -> dict[str, list[date]]:
    out: dict = {}
    for d in days:
        out.setdefault(f"{d:%Y-%m}", []).append(d)
    return out


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 0. preflight
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def preflight() -> int:
    c.setup_log("preflight", "vm")
    today = datetime.now(timezone.utc).date()
    if today < c.VM_RUN_EARLIEST:
        c.log(f"refused: today {today} is before {c.VM_RUN_EARLIEST} (decision 13: on or after 1 December 2026, when "
              f"MERRA-2 covers October)")
        return c.NOT_YET
    cron = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    tools = {t: bool(shutil.which(t)) for t in ("pdftotext", "pdftoppm", "pdfinfo", "tesseract", "rclone")}
    langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout if tools[
        "tesseract"] else ""
    rec = {"utc": c.utc_now(), "crontab": cron.stdout if cron.returncode == 0 else f"(none: {cron.stderr.strip()})",
           "free_gb": c.free_gb(), "tools": tools, "tesseract_ind": "ind" in langs.split(),
           "note": "nothing is scheduled by this run (spec: no live service and no scheduled refresh)"}
    c.write_json(DER / "preflight.json", rec)
    c.log(f"preflight: free {rec['free_gb']:.1f} GB; tools {tools}; tesseract ind {rec['tesseract_ind']}; "
          f"crontab recorded")
    missing = [t for t, ok in tools.items() if not ok] + ([] if rec["tesseract_ind"] else ["tesseract-ind"])
    if missing:
        c.log(f"install first: {missing} (apt: poppler-utils tesseract-ocr tesseract-ocr-ind rclone)")
        return c.ERROR
    return c.OK


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. timing run
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def timing() -> int:
    """One month of each product; records names, units, versions, grids, coverage ends and throughput."""
    import hh_vm_sources as src
    c.setup_log("timing", "vm")
    out = c.read_json(TIMING, {"products": {}})
    TMP.mkdir(parents=True, exist_ok=True)
    month = c.days(date(2019, 9, 1), date(2019, 9, 30))
    issues = []

    def timed(name, fn, redo_without=None):
        """A product timed before is skipped, unless its record lacks redo_without (a field the estimate needs)."""
        old = out["products"].get(name) or {}
        if old.get("ok") and (redo_without is None or redo_without in old):
            c.log(f"  {name}: done before")
            return
        t0, rx0 = time.time(), rx_bytes()
        try:
            rec = fn()
            rec.update(ok=True, seconds=round(time.time() - t0, 1), rx_bytes=rx_since(rx0))
        except Exception as e:  # noqa: BLE001 - recorded, the run stops for review
            rec = {"ok": False, "error": c.redact(f"{type(e).__name__}: {e}", *src._secrets())}
            issues.append(name)
        out["products"][name] = rec
        c.write_json(TIMING, out)
        c.log(f"  {name}: {'ok' if rec['ok'] else 'FAILED ' + rec['error']}")

    def merra2():
        nb, recs = 0, []
        for d in month:
            t, f, lat, lon, prov = src.merra2_day(d)
            nb += prov["bytes"]
            recs.append(prov)
        return {"bytes_month": nb, "days": len(month), "units": recs[0]["units"],
                "streams": sorted({r["stream"] for r in recs}), "lat": lat.tolist(), "lon": lon.tolist(),
                "steps_per_day": len(t), "fields_match_spec": recs[0]["units"].lower().startswith("kg")}

    def cams(name, req, dataset, ndays):
        ads = src.Ads(ADS_LEDGER)
        p = ads.get(f"timing:{name}", dataset, req, TMP / f"timing_{name}.nc", max_wait_s=3 * 3600)
        t, f, lat, lon, prov = src.read_cams(p)
        rec = {"bytes_month": p.stat().st_size, "days": ndays, **prov, "lat": np.asarray(lat).tolist(),
               "lon": np.asarray(lon).tolist(), "fields_match_spec": prov["variable"].startswith("pm2p5")}
        p.unlink(missing_ok=True)
        return rec

    def geoscf(version, start):
        ds = src.geoscf_open(version)
        names = [v for v in ds.data_vars if "pm25" in v]
        var = c.GEOSCF_V1_VAR if version == "v1" else ("pm25_rh35" if "pm25_rh35" in names else None)
        if var is None:
            raise ValueError(f"no total PM2.5 at 35% humidity among {names}")
        t0, rx0 = time.time(), rx_bytes()
        t, f, lat, lon, prov = src.geoscf_slice(ds, var, start, start + timedelta(days=30))
        slice_s, slice_rx = round(time.time() - t0, 1), rx_since(rx0)
        last = src.geoscf_last_time(ds, var)
        return {"variable": var, "pm25_variables": names, "units": prov["units"], "lat": lat.tolist(),
                "lon": lon.tolist(), "last_time_with_values": last.isoformat() if last else None,
                "hours": prov["hours"], "positions_read": prov["positions_read"],
                "hours_with_values": int(np.isfinite(f).any(axis=(1, 2)).sum()),
                "slice_seconds": slice_s, "slice_rx_bytes": slice_rx, "fields_match_spec": prov["units"] == "ug m-3"}

    def tropomi():
        """Three days as the pull reads them: every orbit's two files opened once, both sites read from them."""
        sites = {s: c.RECEPTORS[s] for s in TROPOMI_SITES}
        vers, n, n_orb = set(), 0, 0
        t0, rx0 = time.time(), rx_bytes()
        for d in month[:3]:
            stream, orbits = src.tropomi_orbits(d)
            vers |= {f"{stream}:{src.processor_version(k)}" for k, _ in orbits}
            for kc, kq in orbits:
                n += src.window_means(kc, kq, sites, c.Q63["radius_km"])["Singapore"] is not None
                n_orb += 1
        sample = {"sample_days": 3, "sites": list(TROPOMI_SITES), "sample_seconds": round(time.time() - t0, 1),
                  "sample_rx_bytes": rx_since(rx0)}
        stream26, orb26 = src.tropomi_orbits(date(2026, 9, 1))
        vers |= {f"{stream26}:{src.processor_version(k)}" for k, _ in orb26}
        return {"versions": sorted(vers), "orbits_3_days": n_orb, "orbits_near_singapore_3_days": n, **sample}

    def viirs():
        """One day as the pull reads it: every receptor, each granule downloaded once."""
        r = src.viirs_day(month[0], c.RECEPTORS, TMP)
        files = {g["name"]: g["bytes"] for v in r.values() for g in v["granules"]}
        return {"day": str(month[0]), "sites": r, "granules_downloaded": len(files), "day_bytes": sum(files.values())}

    def omi():
        sites = src.omi_day(month[0], c.RECEPTORS, TMP)
        return {"day": str(month[0]), "sites": sites, "bytes": (sites.get("_file") or {}).get("bytes")}

    def toms():
        day = date(1997, 9, 1)
        r = src.toms_day(day, TMP)
        cells = None if r["cells"] is None else np.array(r["cells"], float)
        return {"day": str(day), "parsed": cells is not None, "bytes": r.get("bytes"),
                "rows_cols": None if cells is None else list(cells.shape),
                "cells_with_values": None if cells is None else int(np.isfinite(cells).sum())}

    def firms():
        import requests
        ok = {}
        for country in c.FIRE_COUNTRIES:
            u = c.FIRMS_URL.format(year=2015, country=country)
            ok[country] = requests.head(u, headers={"User-Agent": c.UA}, timeout=60).status_code
            time.sleep(1)
        u26 = c.FIRMS_URL.format(year=2026, country="Indonesia")
        ok["Indonesia 2026"] = requests.head(u26, headers={"User-Agent": c.UA}, timeout=60).status_code
        return {"head_status": ok}

    def skdr():
        import hh_skdr as sk
        html = c.polite_get(sk.LISTING, min_interval=2).text
        reps = sk.list_reports(html)
        return {"reports": len(reps), "years": sorted({y for y, _, _ in reps})}

    sept26 = c.days(date(2026, 9, 1), date(2026, 9, 30))
    timed("MERRA-2", merra2)
    timed("CAMS-F", lambda: cams("CAMS-F", src.camsf_request(sept26), src.CAMSF, len(sept26)))
    timed("CAMS-R", lambda: cams("CAMS-R", src.camsr_request(month), src.CAMSR, len(month)))
    timed("GEOS-CF v1", lambda: geoscf("v1", datetime(2019, 9, 1)))
    timed("GEOS-CF v2", lambda: geoscf("v2", datetime(2026, 9, 1)))
    timed("TROPOMI", tropomi, redo_without="sample_days")
    timed("VIIRS-DB", viirs, redo_without="day_bytes")
    timed("OMI", omi, redo_without="bytes")
    timed("TOMS", toms)
    timed("FIRMS", firms)
    timed("SKDR", skdr)
    try:
        last = src.merra2_last_day()
        out["merra2_last_day"] = last.isoformat() if last else None
    except Exception as e:  # noqa: BLE001 - recorded; MERRA-2's coverage then stays open-ended
        c.log(f"  MERRA-2's last day not found: {type(e).__name__}")
    out["coverage"] = coverage_table(out)
    out["estimate"] = size_estimate(out)
    c.write_json(TIMING, out)
    shutil.rmtree(TMP, ignore_errors=True)
    bad = [p for p, r in out["products"].items() if r.get("fields_match_spec") is False]
    est = out["estimate"]
    c.log(f"timing: issues {issues}; fields differing from the spec {bad}; MERRA-2 to {out.get('merra2_last_day')}; "
          f"full pull at most {est['total']['GB']} GB in {est['total']['hours']} h (GB, h: "
          + "; ".join(f"{p} {v.get('GB')}, {v.get('hours')}" for p, v in est["products"].items()) + ")")
    if bad:
        raise c.StopForAmendment(f"timing run: fields differ from the spec's definitions for {bad}")
    return REVIEW


def rx_bytes() -> int | None:
    """Bytes the machine has received so far (every interface but loopback; Linux), else None: the timing run's
    transfer measure for readers that stream (GEOS-CF's chunks, TROPOMI's windows). It counts any other traffic too."""
    try:
        rows = Path("/proc/net/dev").read_text().splitlines()[2:]
        return sum(int(r.split(":", 1)[1].split()[0]) for r in rows if r.split(":", 1)[0].strip() != "lo")
    except (OSError, IndexError, ValueError):
        return None


def rx_since(rx0: int | None) -> int | None:
    rx = rx_bytes()
    return None if rx is None or rx0 is None else rx - rx0


def coverage_table(t: dict) -> dict:
    """First and last days each product covers (from the products' documentation and the timing run; MERRA-2's last
    day is its latest granule in NASA's CMR at the timing run)."""
    last_v1 = (t["products"].get("GEOS-CF v1") or {}).get("last_time_with_values")
    return {"MERRA-2": ("1980-01-01", t.get("merra2_last_day")), "CAMS-F": ("2015-01-01", None),
            "CAMS-R": ("2003-01-01", "2025-12-31"), "GEOS-CF v1": ("2018-01-01", last_v1[:10] if last_v1 else None),
            "GEOS-CF v2": (c.GEOSCF_V2_FROM.isoformat(), None), "TROPOMI": ("2018-04-30", None)}


def _sample(p: str, r: dict) -> tuple:
    """(unit, bytes per unit, seconds per unit, seconds per ADS request) from a product's timing record."""
    if p == "MERRA-2":
        d = r.get("days", 30)
        return "day", r["bytes_month"] / d, r["seconds"] / d, 0.0
    if p in ("CAMS-F", "CAMS-R"):                      # bytes grow with the days asked; time is per request
        return "request-day", r["bytes_month"] / r.get("days", 30), 0.0, r["seconds"]
    if p.startswith("GEOS-CF"):                        # whole chunks are read: one month's chunks per pull_month call
        return "month", r.get("slice_rx_bytes"), r["slice_seconds"], 0.0
    if p == "TROPOMI":                                 # a day: both sites read from each orbit's files
        k, b = r.get("sample_days"), r.get("sample_rx_bytes")
        return ("day", None if b is None else b / k, r["sample_seconds"] / k, 0.0) if k else (None,) * 4
    if p == "VIIRS-DB":                                # a day: every receptor, each granule downloaded once
        return ("day", r["day_bytes"], r["seconds"], 0.0) if "day_bytes" in r else (None,) * 4
    return "day", r.get("bytes"), r["seconds"], 0.0    # OMI, TOMS: one file a day


def size_estimate(t: dict) -> dict:
    """The full pull's download and time from the timing run's samples: bytes and seconds per unit (a day, an ADS
    request, or a month of GEOS-CF chunks) times the units the pull plan needs. Quiet years are chosen only at
    step 2, so every product is counted with the most it can take (five covered years besides those it pulls anyway,
    or all it has): an upper bound. Bytes are file sizes where files are downloaded and the machine's received bytes
    where a reader streams (GEOS-CF, TROPOMI). 'kept_GB' is the daily cell fields the PM2.5 products keep (three
    offsets, float32 before compression), also an upper bound."""
    import hh_smoke as sm
    cov = {p: (date.fromisoformat(a), date.fromisoformat(b) if b else None) for p, (a, b) in t["coverage"].items()}
    pulled = set(c.SEASONS) | {2025}
    quiet = {p: {"years": [y for y in c.FIRE_YEARS if y not in c.QUIET_EXCLUDED and y not in pulled
                           and sm.covers_window(p, y, cov)][:c.QUIET_MAX]}
             for p in ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF v1", "TROPOMI")}
    plan = pull_plan(quiet)
    prods = {}
    for p in PM_PRODUCTS + OTHER_PRODUCTS:
        r = t["products"].get(p) or {}
        unit, b, s, per_req = _sample(p, r) if r.get("ok") else (None,) * 4
        if unit is None:
            prods[p] = {"missing": "no timing sample (the product failed or was not timed)"}
            continue
        n = req = nd = 0
        for y in plan[p]:
            ds_all = pull_days_of(p, y, t)
            nd += len(ds_all)
            if p == "CAMS-R":                          # one request a year, from the day before the first
                req, n = req + bool(ds_all), n + (len(ds_all) + 1 if ds_all else 0)
                continue
            for ds in months_of(ds_all).values():      # one pull_month call each
                a, z = utc_span(ds)
                n += {"MERRA-2": (z.date() - a.date()).days + 1, "CAMS-F": len(ds) + 1, "TROPOMI": len(ds),
                      "VIIRS-DB": len(ds), "OMI": len(ds), "TOMS": len(ds)}.get(p, 1)
                req += p == "CAMS-F"
        gb = None if b is None else n * b / 1e9
        sec = n * s + req * per_req
        cells = len(r["lat"]) * len(r["lon"]) if p in PM_PRODUCTS and "lat" in r else 0
        prods[p] = {"years": plan[p], "quiet_years_counted": len(quiet[p]["years"]) if p in quiet else 0,
                    "days": nd, "unit": unit, "units": n, "ads_requests": req,
                    "MB_per_unit": None if b is None else round(b / 1e6, 3), "seconds_per_unit": round(s, 2),
                    "GB": None if gb is None else round(gb, 2), "hours": round(sec / 3600, 2),
                    "GB_per_month": None if gb is None or not nd else round(gb / nd * 30, 3),
                    "hours_per_month": round(sec / 3600 / nd * 30, 2) if nd else None,
                    "kept_GB": round(nd * 3 * cells * 4 / 1e9, 2)}
    done = [v for v in prods.values() if "GB" in v]
    return {"products": prods,
            "total": {"GB": round(sum(v["GB"] or 0 for v in done), 1), "hours": round(sum(v["hours"] for v in done), 1),
                      "kept_GB": round(sum(v["kept_GB"] for v in done), 1),
                      "missing": [p for p, v in prods.items() if "missing" in v],
                      "bytes_not_measured": [p for p, v in prods.items() if "GB" in v and v["GB"] is None]},
           "basis": "timing-run samples x the pull plan's units; up to five quiet years a product (step 2 fixes "
                    "them), so an upper bound; GB_per_month is per 30 days of data",
           "not_included": "FIRMS's country files (step 2), Natural Earth and WorldPop (places, worldpop), GHSL "
                           "(M-7) and the SKDR reports (step 4); ADS queue times vary, so CAMS's hours may grow",
           "note": "the owner hears the estimate before the pulls start"}


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. fire counts, quiet years and the pull plan
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def fires() -> int:
    import csv as _csv
    import io
    import hh_smoke as sm
    c.setup_log("fires", "vm")
    old = c.read_json(QUIET)
    if old and c.read_json(PLAN):                          # a rerun resumes: the record keeps its first writing,
        c.log(f"fires: kept as written {old.get('written_utc')}")    # made before any PM2.5 was read
        return c.OK
    tim = c.read_json(TIMING)
    if not tim:
        c.log("run the timing step first")
        return c.ERROR
    folder = c.RAW / "firms"
    folder.mkdir(parents=True, exist_ok=True)
    counts, files = {}, {}
    cleaned = {}
    for y in list(c.FIRE_YEARS) + [2026]:
        rows = []
        for country in c.FIRE_COUNTRIES:
            u = c.FIRMS_URL.format(year=y, country=country)
            dest = folder / f"modis_{y}_{country}.csv"
            try:
                if not dest.exists():
                    c.download(u, dest, min_interval=2.0)
                c.add_to_manifest(folder, dest.name, u)
                rows += list(_csv.DictReader(io.StringIO(dest.read_text())))
                files[dest.name] = "ok"
            except Exception as e:  # noqa: BLE001 - a missing country-year is recorded
                files[dest.name] = f"absent: {type(e).__name__}"
        rows = sm.clean_fire_rows(rows)
        if y in (2015, 2019, 2023, 2026):
            cleaned[y] = rows
        if y != 2026:
            counts[y] = len(rows)
    cov = {p: (date.fromisoformat(a), date.fromisoformat(b) if b else None) for p, (a, b) in tim["coverage"].items()}
    quiet = {}
    for p in ("MERRA-2", "CAMS-F", "CAMS-R", "GEOS-CF v1", "TROPOMI"):
        yrs = [y for y in c.FIRE_YEARS if sm.covers_window(p, y, cov)]
        quiet[p] = sm.quiet_years(counts, yrs)
    quiet["GEOS-CF v2"] = {**quiet["GEOS-CF v1"], "note": "v1's quiet years, only if G-3 finds the seam comparable"}
    c.write_json(QUIET, {"written_utc": c.utc_now(), "spec": c.SPEC, "counts": counts, "products": quiet,
                         "files": files, "cleaning": "box, 1 Jul-31 Oct, confidence >= 30, types 1-3 dropped",
                         "note": "written before any product's PM2.5 is read and before the pulls"})
    import hh_measures as ms
    for y, rows in cleaned.items():                        # M-4's clusters (2026 only if FIRMS's bulk file exists)
        if rows:
            c.write_json(DER / f"fire_clusters_{y}.json",
                         {d.isoformat(): v for d, v in ms.fire_clusters(rows).items()})
    plan = pull_plan(quiet)
    c.write_json(PLAN, plan)
    c.log(f"fires: counts for {len(counts)} years; quiet years {{{', '.join(f'{p}: {v['years']}' for p, v in quiet.items())}}}")
    return c.OK


def pull_plan(quiet: dict) -> dict:
    """Only what the checks need, each from 29 June to 31 October (plus the pre-season weeks of 2025 and 2026)."""
    plan = {}
    for p in ("MERRA-2", "CAMS-F", "GEOS-CF v1", "GEOS-CF v2", "TROPOMI"):
        q = quiet[p if p != "GEOS-CF v2" else "GEOS-CF v1"]["years"]
        seasons = {"MERRA-2": [2015, 2019, 2023, 2026], "CAMS-F": [2015, 2019, 2023, 2026],
                   "GEOS-CF v1": [2019, 2023, 2026], "GEOS-CF v2": [2025, 2026], "TROPOMI": [2019, 2023, 2026]}[p]
        # GEOS-CF v2 uses v1's quiet years (v1's fields), so v2 is pulled for 2025 and 2026 only
        plan[p] = sorted(set(seasons + [2025])) if p == "GEOS-CF v2" else sorted(set(seasons + q + [2025]))
    plan["MERRA-2"] = sorted(set(plan["MERRA-2"]) | {1997})
    plan["CAMS-R"] = sorted({2015, 2019, 2023} | set(quiet["CAMS-R"]["years"]))
    plan["VIIRS-DB"] = list(c.SEASONS)
    plan["OMI"] = list(c.SEASONS)
    plan["TOMS"] = [1997]
    return plan


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# places and WorldPop
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def places() -> int:
    """Natural Earth 1:10m admin-0 polygons (public domain) for Singapore, Malaysia, Brunei and the countries of
    Crippa's and Kiely's domains, as WKT."""
    import zipfile
    import shapefile                                          # pyshp
    from shapely.geometry import box, shape
    c.setup_log("places", "vm")
    folder = c.RAW / "natural_earth"
    folder.mkdir(parents=True, exist_ok=True)
    z = folder / "ne_10m_admin_0_countries.zip"
    if not z.exists():
        c.download(NATURAL_EARTH_URL, z)
    c.add_to_manifest(folder, z.name, NATURAL_EARTH_URL, licence="public domain (Natural Earth)")
    with zipfile.ZipFile(z) as zz:
        zz.extractall(folder / "shp")
    shp = next((folder / "shp").rglob("*.shp"))
    r = shapefile.Reader(str(shp))
    fields = [f[0] for f in r.fields[1:]]
    dom = box(c.CRIPPA_DOMAIN["lon0"], c.CRIPPA_DOMAIN["lat0"], c.CAMSR_AREA["lon1"], c.CRIPPA_DOMAIN["lat1"])
    out = {}
    for sr in r.iterShapeRecords():
        rec = dict(zip(fields, sr.record))
        iso = rec.get("ADM0_A3") or rec.get("ISO_A3")
        g = shape(sr.shape.__geo_interface__)
        if iso in M5_COUNTRIES or g.intersects(dom):
            out[iso] = {"name": rec.get("NAME"), "wkt": g.wkt}
    c.write_json(DER / "places" / "countries.json", out)
    import hh_reduce as rd
    from shapely import wkb
    from shapely.ops import unary_union
    units = rd.regencies_table()
    cents = {}
    for code, grp in units.dropna(subset=["bps_code"]).groupby("bps_code"):
        geom = unary_union([wkb.loads(bytes(gm)) for gm in grp["geometry"]])
        pt = geom.representative_point()
        cents[str(code)] = [pt.y, pt.x]
    c.write_json(DER / "places" / "regency_centroids.json", cents)        # M-4's regency locations
    c.log(f"places: {len(out)} countries in or near the domains: {sorted(out)}")
    return c.OK


def worldpop() -> int:
    """The fixed 2026 weights W[r, c] per product grid; regency people by band for 2015, 2019, 2023 and 2026; the
    countries' people per product cell (2015 for Q7-1/Q7-2, 2026 for M-5). Rasters are deleted once reduced."""
    import hh_reduce as rd
    c.setup_log("worldpop", "vm")
    tim = c.read_json(TIMING)
    folder = c.RAW / "worldpop"
    out = DER / "worldpop"
    out.mkdir(parents=True, exist_ok=True)
    units = rd.regencies_table()
    grids = {p: (np.asarray(tim["products"][p]["lat"]), np.asarray(tim["products"][p]["lon"]))
             for p in PM_PRODUCTS if tim["products"].get(p, {}).get("lat")}
    with c.heavy_lock():
        for year in (2026, 2015, 2019, 2023):
            done = out / f"regency_bands_{year}.npz"
            if done.exists():
                continue
            bands, ras, codes, unmatched, total = {}, None, None, None, None
            for age in rd.WORLDPOP_AGES:
                url = rd.WORLDPOP_URL.format(year=year, ISO="IDN", iso="idn", age=age)
                tif = folder / f"idn_t_{age}_{year}.tif"
                if not tif.exists():
                    c.download(url, tif)
                c.add_to_manifest(folder, tif.name, url, licence=c.LICENCE_WORLDPOP)
                if ras is None:
                    ras, codes, unmatched = rd.rasterize_regencies(tif, units)
                    lat_rows, lon_cols = rd.pixel_axes(tif)
                a = rd.read_band(tif)
                bands[f"t_{age}"] = rd.regency_sums(a, ras, len(codes))
                total = a if total is None else np.where(np.isfinite(a), np.nan_to_num(total) + a, total)
                if year != 2026:
                    tif.unlink()
            lost = float(np.nansum(total[ras == -2]))
            if year == 2015 and "CAMS-R" in grids:          # Q7-1, Q7-2: Indonesia's 2015 people per CAMS-R cell
                papua = np.array([cd[:2] in ("91", "92", "94", "95", "96", "97") for cd in codes])
                grp = np.where(ras >= 0, np.where(papua[np.clip(ras, 0, None)], 1, 0), -1).astype(np.int32)
                per = {}
                for age in rd.WORLDPOP_AGES:
                    url = rd.WORLDPOP_URL.format(year=2015, ISO="IDN", iso="idn", age=age)
                    tif = folder / f"idn_t_{age}_2015_cells.tif"
                    c.download(url, tif)
                    w = rd.cell_weights_grid(lat_rows, lon_cols, rd.read_band(tif), grp, *grids["CAMS-R"], 2)
                    per[f"t_{age}__rows"], per[f"t_{age}__cols"], per[f"t_{age}__vals"] = w["rows"], w["cols"], w["vals"]
                    tif.unlink()
                np.savez_compressed(out / "idn_cells_2015_CAMS-R.npz", groups=np.array(["outside Papua", "Papua"]),
                                    **per)
            np.savez_compressed(done, codes=np.array(codes), **bands)
            c.write_json(out / f"regency_bands_{year}.json", {"unmatched_units": unmatched,
                                                             "people_in_units_without_bps_code": lost})
            if year == 2026:
                for p, (lat_c, lon_c) in grids.items():
                    w = rd.cell_weights_grid(lat_rows, lon_cols, total, ras, lat_c, lon_c, len(codes))
                    np.savez_compressed(out / f"weights_{p.replace(' ', '_')}.npz", rows=w["rows"], cols=w["cols"],
                                        vals=w["vals"], lat=lat_c, lon=lon_c, codes=np.array(codes))
                for tif in folder.glob("idn_t_*_2026.tif"):
                    tif.unlink()
            c.log(f"  worldpop {year}: {len(codes)} regencies; people in units without a BPS code {lost:,.0f}")
        countries(grids, folder, out)
    return c.OK


def countries(grids: dict, folder: Path, out: Path) -> None:
    """People per product cell inside each country's Natural Earth polygon: 2015 (every country of the Q7 domains,
    by age band on CAMS-R's grid) and 2026 (Malaysia, Brunei, Singapore, on every grid)."""
    import hh_reduce as rd
    from rasterio import features
    import rasterio
    from shapely import wkt
    pl = c.read_json(DER / "places" / "countries.json", {})
    for year, isos, which in ((2015, [i for i in CRIPPA_COUNTRIES if i in pl and i != "IDN"], ["CAMS-R"]),
                              (2026, [i for i in M5_COUNTRIES if i in pl], list(grids))):
        for iso in isos:
            dest = out / f"country_{iso}_{year}.npz"
            if dest.exists():
                continue
            per = {}
            for age in rd.WORLDPOP_AGES:
                url = rd.WORLDPOP_URL.format(year=year, ISO=iso, iso=iso.lower(), age=age)
                tif = folder / f"{iso.lower()}_t_{age}_{year}.tif"
                c.download(url, tif)
                c.add_to_manifest(folder, tif.name, url, licence=c.LICENCE_WORLDPOP)
                with rasterio.open(tif) as s:
                    inside = features.geometry_mask([wkt.loads(pl[iso]["wkt"])], (s.height, s.width), s.transform,
                                                    invert=True)
                a = rd.read_band(tif)
                a[~inside] = np.nan
                lat_rows, lon_cols = rd.pixel_axes(tif)
                reg = np.where(np.isfinite(a) & (a > 0), 0, -1).astype(np.int32)
                for p in which:
                    lat_c, lon_c = grids[p]
                    w = rd.cell_weights_grid(lat_rows, lon_cols, a, reg, lat_c, lon_c, 1)
                    per[f"{p.replace(' ', '_')}__t_{age}__cols"] = w["cols"]
                    per[f"{p.replace(' ', '_')}__t_{age}__vals"] = w["vals"]
                tif.unlink()
            np.savez_compressed(dest, **per)
            c.log(f"  worldpop {iso} {year}: per-cell people on {which}")


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. pulls, month by month
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _weights(product: str) -> dict:
    z = np.load(DER / "worldpop" / f"weights_{product.replace(' ', '_')}.npz", allow_pickle=False)
    codes = [str(x) for x in z["codes"]]
    return {"rows": z["rows"], "cols": z["cols"], "vals": z["vals"], "n_reg": len(codes), "codes": codes,
            "n_cells": len(z["lat"]) * len(z["lon"]), "lat": z["lat"], "lon": z["lon"]}


def _sg_weights(lat, lon) -> dict:
    import hh_reduce as rd
    from shapely import wkt
    pl = c.read_json(DER / "places" / "countries.json")
    return rd.overlap_weights(np.asarray(lat), np.asarray(lon), wkt.loads(pl["SGP"]["wkt"]))


def reduce_and_keep(product: str, label: str, times: list[datetime], fields: np.ndarray, lat, lon, days: list[date],
                    prov: dict, keep_as: str | None = None) -> None:
    """Daily cell fields for offsets 7, 8, 9 (kept); regency days at each province's offset; Singapore's (UTC+8)."""
    import hh_reduce as rd
    folder = DER / (keep_as or product).replace(" ", "_")
    folder.mkdir(parents=True, exist_ok=True)
    lat, lon = np.asarray(lat), np.asarray(lon)
    flat = fields.reshape(fields.shape[0], -1)
    want = set(days)
    cells = {}
    for off in rd.OFFSETS:
        ds, v = rd.local_daily_means(times, flat, off)
        keep = [i for i, d in enumerate(ds) if d in want]
        cells[off] = ([ds[i] for i in keep], v[keep])
        np.savez_compressed(folder / f"cells_off{off}_{label}.npz", days=np.array([d.isoformat() for d in cells[off][0]]),
                            lat=lat, lon=lon, values=cells[off][1].reshape(len(keep), len(lat), len(lon)).astype("float32"),
                            steps=np.array([rd.steps_per_day(times, off).get(d, 0) for d in cells[off][0]]))
    if product in PM_PRODUCTS:
        w = _weights(product)
        if not (np.allclose(w["lat"], lat) and np.allclose(w["lon"], lon)):
            raise c.StopForAmendment(f"{product}: the grid differs from the timing run's (weights would not apply)")
        offs = c.province_offsets()
        reg_off = np.array([offs[code[:2]] for code in w["codes"]])
        ds8 = cells[8][0]
        x = np.full((len(ds8), w["n_reg"]), np.nan)
        for off in rd.OFFSETS:
            dsx, vx = cells[off]
            rx = rd.reduce_cells(vx, w)
            ix = {d: i for i, d in enumerate(dsx)}
            for j, d in enumerate(ds8):
                if d in ix:
                    x[j, reg_off == off] = rx[ix[d], reg_off == off]
        np.savez_compressed(folder / f"regency_{label}.npz", days=np.array([d.isoformat() for d in ds8]),
                            codes=np.array(w["codes"]), values=x.astype("float32"))
        sg = rd.weighted_point_series(cells[8][1], _sg_weights(lat, lon))
        c.write_json(folder / f"singapore_{label}.json", {d.isoformat(): float(v) for d, v in zip(ds8, sg)})
    c.write_json(folder / f"manifest_{label}.json", {"product": product, "label": label, "days": len(days),
                                                    "provenance": prov, "written_utc": c.utc_now()})


def tropomi_day(src, day: date, sites: dict) -> tuple[set, dict, dict]:
    """One day's TROPOMI orbits: (processor versions, {site: the orbit means with valid pixels, in orbit order}, the
    day's record). Each orbit's files are opened at most once for all the sites (window_means), TROPOMI_AT_ONCE orbits
    at a time (the wait is the network's). The record keeps every orbit mean with its file name (so its processor
    version) and names the orbits the bucket holds without a qa file, with the sites whose value was lost by it."""
    from concurrent.futures import ThreadPoolExecutor
    stream, orbits = src.tropomi_orbits(day)

    def read(pair):
        lost: list = []
        return src.window_means(*pair, sites, c.Q63["radius_km"], no_qa=lost), lost

    with ThreadPoolExecutor(TROPOMI_AT_ONCE) as ex:
        read_all = list(ex.map(read, orbits))
    vers, vals = set(), {s: [] for s in sites}
    rec = {"orbits": {s: [] for s in sites}, "no_qa_file": []}
    for (kc, kq), (got, lost) in zip(orbits, read_all):
        vers.add(f"{stream}:{src.processor_version(kc)}")
        if kq is None:
            rec["no_qa_file"].append({"file": kc.rsplit("/", 1)[-1], "sites_that_lost_a_value": lost})
        for s in sites:
            if got[s] is not None and math.isfinite(got[s]):
                vals[s].append(got[s])
                rec["orbits"][s].append([kc.rsplit("/", 1)[-1], got[s]])
    return vers, vals, rec


def pull_days_of(product: str, year: int, tim: dict) -> list[date]:
    """The days a product is pulled for in a year: GEOS-CF v1 up to its last day, v2 from its first."""
    if product == "GEOS-CF v1":
        last = tim["coverage"]["GEOS-CF v1"][1]
        return [d for d in needed_days(product, year) if last is None or d <= date.fromisoformat(last)]
    if product == "GEOS-CF v2":
        return [d for d in needed_days(product, year) if d >= c.GEOSCF_V2_FROM]
    return needed_days(product, year)


def camsf_job(src, label: str, ds: list[date]) -> tuple:
    """One CAMS-F month's ADS request as (key, dataset, request, file): from the UTC day before its first day."""
    a, _ = utc_span(ds)
    return f"camsf:{label}", src.CAMSF, src.camsf_request([a.date()] + ds), TMP / f"camsf_{label}.nc"


def camsr_job(src, year: int, ds_all: list[date]) -> tuple:
    """One CAMS-R year's ADS request as (key, dataset, request, file): from the day before its first day."""
    return (f"camsr:{year}", src.CAMSR, src.camsr_request([ds_all[0] - timedelta(1)] + ds_all),
            TMP / f"camsr_{year}.nc")


def ads_jobs(src, product: str, plan: dict, tim: dict) -> list[tuple]:
    """The ADS requests still to collect for CAMS-F or CAMS-R, in plan order (months, or years for CAMS-R)."""
    folder = DER / product.replace(" ", "_")
    out = []
    for year in plan[product]:
        ds_all = pull_days_of(product, year, tim)
        if not ds_all:
            continue
        if product == "CAMS-R":
            if not (folder / f"manifest_{year}.json").exists():
                out.append(camsr_job(src, year, ds_all))
            continue
        out += [camsf_job(src, mon, ds) for mon, ds in months_of(ds_all).items()
                if not (folder / f"manifest_{mon}.json").exists()]
    return out


def ahead_of(jobs: list[tuple], key: str) -> list[tuple]:
    """The requests asked for while `key` is collected: the next ADS_AT_ONCE - 1 in plan order."""
    keys = [j[0] for j in jobs]
    i = keys.index(key) if key in keys else len(keys)
    return jobs[i + 1:i + ADS_AT_ONCE]


def pull(product: str) -> int:
    import hh_vm_sources as src
    c.setup_log(f"pull_{product.replace(' ', '_')}", "vm")
    plan = c.read_json(PLAN)
    if not plan or not c.read_json(QUIET):
        c.log("the fire counts and quiet years must be written first (step 2)")
        return c.ERROR
    tim = c.read_json(TIMING)
    TMP.mkdir(parents=True, exist_ok=True)
    folder = DER / product.replace(" ", "_")
    with c.heavy_lock():
        jobs = ads_jobs(src, product, plan, tim) if product in ("CAMS-F", "CAMS-R") else []
        for year in plan[product]:
            ds_all = pull_days_of(product, year, tim)
            if not ds_all:
                continue
            if product == "CAMS-R":
                label = f"{year}"
                if (folder / f"manifest_{label}.json").exists():
                    continue
                ads = src.Ads(ADS_LEDGER)
                job = camsr_job(src, year, ds_all)
                p = ads.get(*job, max_wait_s=ADS_WAIT_S, ahead=ahead_of(jobs, job[0]))
                t, f, lat, lon, prov = src.read_cams(p)
                reduce_and_keep(product, label, t, f, lat, lon, ds_all, {**prov, "request_bytes": p.stat().st_size,
                                                                         "sha256": c.sha256_file(p)})
                p.unlink()
                continue
            for mon, ds in months_of(ds_all).items():
                label = mon
                if (folder / f"manifest_{label}.json").exists():
                    continue
                if c.raw_gb(c.RAW) > c.RAW_CAP_GB:
                    raise RuntimeError("more than about 5 GB of raw files on disk: clear vm_tmp before going on")
                pull_month(src, product, ds, label, tim, ahead=ahead_of(jobs, f"camsf:{label}"))
                c.log(f"  {product} {label}: kept")
    shutil.rmtree(TMP, ignore_errors=True)
    return c.OK


def pre_days(year: int) -> list[date]:
    """Data weeks 1-16 of a year (Amendment 5), from 1 January: the pre-season test's days that were never pulled."""
    return [d for d in c.days(c.epi_week_start(year, 1), c.epi_week_start(year, 17) - timedelta(1)) if d.year == year]


def pull_pre() -> int:
    """CAMS-F over data weeks 1-16 of 2025 and 2026, kept apart in CAMS-F_pre: only the pre-season test reads it."""
    import hh_vm_sources as src
    c.setup_log("pull_pre", "vm")
    TMP.mkdir(parents=True, exist_ok=True)
    folder = DER / "CAMS-F_pre"
    todo = [(f"{mon}-pre", ds) for y in (c.BASELINE_YEAR, 2026) for mon, ds in months_of(pre_days(y)).items()
            if not (folder / f"manifest_{mon}-pre.json").exists()]
    with c.heavy_lock():
        jobs = [camsf_job(src, label, ds) for label, ds in todo]
        for label, ds in todo:
            pull_month(src, "CAMS-F", ds, label, {}, ahead=ahead_of(jobs, f"camsf:{label}"), keep_as="CAMS-F pre")
            c.log(f"  CAMS-F {label}: kept")
    shutil.rmtree(TMP, ignore_errors=True)
    return c.OK


def pull_month(src, product: str, ds: list[date], label: str, tim: dict, ahead=(), keep_as: str | None = None) -> None:
    a, b = utc_span(ds)
    if product == "MERRA-2":
        T, F, prov = [], [], []
        for d in c.days(a.date(), b.date()):
            t, f, lat, lon, pv = src.merra2_day(d)
            keep = [i for i, x in enumerate(t) if a <= x <= b]
            T += [t[i] for i in keep]
            F.append(f[keep])
            prov.append(pv)
        reduce_and_keep(product, label, T, np.concatenate(F), lat, lon, ds,
                        {"granules": [p["granule"] for p in prov], "bytes": sum(p["bytes"] for p in prov)})
    elif product == "CAMS-F":
        ads = src.Ads(ADS_LEDGER)
        p = ads.get(*camsf_job(src, label, ds), max_wait_s=ADS_WAIT_S, ahead=ahead)
        t, f, lat, lon, prov = src.read_cams(p)
        keep = [i for i, x in enumerate(t) if a <= x <= b]
        reduce_and_keep(product, label, [t[i] for i in keep], f[keep], lat, lon, ds, keep_as=keep_as, prov=
                        {**prov, "bytes": p.stat().st_size, "sha256": c.sha256_file(p)})
        p.unlink()
    elif product in ("GEOS-CF v1", "GEOS-CF v2"):
        v = "v1" if product.endswith("v1") else "v2"
        dsz = src.geoscf_open(v)
        var = tim["products"][product]["variable"]
        t, f, lat, lon, prov = src.geoscf_slice(dsz, var, a, b)
        reduce_and_keep(product, label, t, f, lat, lon, ds, prov)
    elif product == "TROPOMI":
        sites = {s: c.RECEPTORS[s] for s in TROPOMI_SITES}
        offs = {"Singapore": 8, "Palangkaraya": 7}
        out, vers, orbit_rec, no_qa = {s: {} for s in sites}, set(), {}, []
        for d in ds:
            day_vers, vals, rec = tropomi_day(src, d, sites)
            vers |= day_vers
            orbit_rec[d.isoformat()] = rec["orbits"]
            for miss in rec["no_qa_file"]:
                no_qa.append({"day": d.isoformat(), **miss})
                c.log(f"  TROPOMI {d}: no qa file at the source for {miss['file']}; values lost at: "
                      f"{', '.join(miss['sites_that_lost_a_value']) or 'no site (no CO pixel near either)'}")
            for s, vs in vals.items():
                if vs:
                    out[s][d.isoformat()] = vs
        folder = DER / "TROPOMI"
        folder.mkdir(parents=True, exist_ok=True)
        c.write_json(folder / f"sites_{label}.json", {s: {k: float(np.mean(v)) for k, v in dd.items()}
                                                      for s, dd in out.items()})
        c.write_json(folder / f"orbits_{label}.json", orbit_rec)    # every orbit mean with its file (its processor)
        c.write_json(folder / f"manifest_{label}.json", {"versions": sorted(vers), "written_utc": c.utc_now(),
                                                        "orbits_without_qa_file": no_qa,
                                                        "day_rule": "the orbit's UTC day (overpass about 13:30 "
                                                                    "local, the same calendar day)"})
    elif product in ("VIIRS-DB", "OMI", "TOMS"):
        folder = DER / product
        folder.mkdir(parents=True, exist_ok=True)
        rec = {}
        for d in ds:
            if product == "VIIRS-DB":
                rec[d.isoformat()] = src.viirs_day(d, c.RECEPTORS, TMP)   # each granule downloaded once
            elif product == "OMI":
                rec[d.isoformat()] = src.omi_day(d, c.RECEPTORS, TMP)
            else:
                rec[d.isoformat()] = src.toms_day(d, TMP)
        c.write_json(folder / f"sites_{label}.json", rec)
        c.write_json(folder / f"manifest_{label}.json", {"days": len(ds), "written_utc": c.utc_now()})


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. SKDR
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def skdr() -> int:
    import hh_skdr as sk
    c.setup_log("skdr", "vm")
    folder = c.RAW / "skdr"
    out = c.UNREAD / "skdr"
    folder.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    html = c.polite_get(sk.LISTING, min_interval=3).text
    (folder / "publikasi.html").write_text(html)
    c.add_to_manifest(folder, "publikasi.html", sk.LISTING)
    reps = [(y, n, u) for y, n, u in sk.list_reports(html) if y in (c.BASELINE_YEAR, 2026)]
    verdicts = c.read_json(out / "g5_verdicts.json", {})
    TMP.mkdir(parents=True, exist_ok=True)
    with c.heavy_lock():
        for y, n, u in reps:
            key = f"{y}-M{n:02d}"
            if key in verdicts:
                continue
            if not u.lower().endswith(".pdf"):              # 2025 M49 is published as .pptx only
                verdicts[key] = {f: "not read (not a PDF)" for f in sk.FIELDS}
                c.write_json(out / "g5_verdicts.json", verdicts)
                print(f"{key}: not read (not a PDF)", flush=True)
                continue
            pdf = folder / f"{key}.pdf"
            c.download(u, pdf, min_interval=3)
            c.add_to_manifest(folder, pdf.name, u)
            res = sk.g5_report(pdf, TMP)
            c.write_json(out / f"{key}.json", {"report": key, "url": u, "sha256": c.sha256_file(pdf), **res})
            verdicts[key] = res["verdicts"]
            c.write_json(out / "g5_verdicts.json", verdicts)
            # dates and availability without counts: the smoke weeks and G-6 are built from this file alone
            weeks = c.read_json(DER / "skdr_weeks.json", {})
            weeks[key] = {"year": y, "report": n, "data_week": res["data_week"],
                          "weeks": res["weeks"],
                          "readable": {f: v.startswith("pass") for f, v in res["verdicts"].items()}}
            c.write_json(DER / "skdr_weeks.json", weeks)
            print(f"{key}: " + ", ".join(f"{f} {v}" for f, v in res["verdicts"].items()), flush=True)
            pdf.unlink()
    shutil.rmtree(TMP, ignore_errors=True)
    return c.OK


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. archive
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def archive() -> int:
    c.setup_log("archive", "vm")
    bucket = c.env_value("GCS_BUCKET") or "raw-data-open-study"
    for sub in ("derived", "unread", "checks", "raw"):
        src = c.DATA / sub
        if not src.exists():
            continue
        args = ["rclone", "copy", str(src), f":gcs:{bucket}/{c.BUCKET_PATH}/{sub}", "--gcs-bucket-policy-only"]
        if sub == "raw":
            args += ["--include", "**/manifest.json", "--include", "**/*.html"]
        r = subprocess.run(args, capture_output=True, text=True,
                           env={**__import__("os").environ,
                                "RCLONE_GCS_SERVICE_ACCOUNT_FILE": c.env_value("GCS_SA_KEY_FILE")})
        c.log(f"  rclone {sub}: {'ok' if r.returncode == 0 else 'FAILED ' + r.stderr[-300:]}")
    c.log("laptop: rsync -av -e \"ssh -i <key>\" ubuntu@<host>:demo-lab/cases/haze-health/data/{derived,unread,checks} "
          "cases/haze-health/data/   (then tell the owner the VM is idle)")
    return c.OK


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["preflight", "timing", "fires", "places", "worldpop", "pull", "pull-pre", "skdr", "archive"])
    ap.add_argument("product", nargs="?")
    a = ap.parse_args()
    if a.step != "preflight" and datetime.now(timezone.utc).date() < c.VM_RUN_EARLIEST:
        print(f"refused: the VM run starts on or after {c.VM_RUN_EARLIEST}", file=sys.stderr)
        return c.NOT_YET
    if a.step == "pull":
        if a.product not in PM_PRODUCTS + OTHER_PRODUCTS:
            print(f"product must be one of {PM_PRODUCTS + OTHER_PRODUCTS}", file=sys.stderr)
            return c.ERROR
        return pull(a.product)
    return {"preflight": preflight, "timing": timing, "fires": fires, "places": places, "worldpop": worldpop,
            "pull-pre": pull_pre, "skdr": skdr, "archive": archive}[a.step]()


if __name__ == "__main__":
    c.main_guard(main)
