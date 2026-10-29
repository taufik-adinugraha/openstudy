"""VM step 4, the country files (spec "Operations: data, once", On the VM 4; "Wikipedia and Wikidata").

    python3 -I pipeline/revamp_wikifiles.py          (resumable by day; logs ~/logs/narrative/wikifiles.log)

The 335 daily files of the readers' window (1 September 2025 to 31 August 2026 without November 2025), from
analytics.wikimedia.org/published/datasets/country_project_page/<YYYY-MM-DD>.tsv, streamed one at a time and never
written to disk. Kept, per day:
- rows/<day>.parquet: the rows of Wikipedias only (projects ending ".wikipedia"): day, country, country code,
  project, page id, page title, Wikidata ID, count;
- totals/<day>.parquet: each country's daily total over Wikipedias.
Nothing in these tables is read until the universe is frozen (W-7 (a)); the laptop froze it before the run, and this
step refuses to start without the frozen universe's record. A missing file is recorded; with more than 10% of the
days missing (more than 33 of 335) the reader checks are undecidable, which files.json says.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

BASE = "https://analytics.wikimedia.org/published/datasets/country_project_page/{d}.tsv"
DIR = rc.OUT / "wikifiles"
MAX_MISSING_SHARE = 0.10


def fetch_day(s, day: str) -> dict:
    import pyarrow as pa
    import pyarrow.parquet as pq
    import requests
    url = BASE.format(d=day)
    cols = {k: [] for k in ("country", "cc", "project", "page_id", "title", "qid", "count")}
    totals: dict[tuple[str, str], float] = {}
    n_lines = n_bad = 0
    nbytes = 0
    for attempt in range(3):
        if attempt:
            time.sleep(60 * attempt)
        try:
            with s.get(url, stream=True, timeout=(30, 600)) as r:
                if r.status_code == 404:
                    return {"day": day, "status": "missing", "reason": "http 404", "url": url}
                if r.status_code != 200:
                    reason = f"http {r.status_code}"
                    continue
                for k in cols:
                    cols[k].clear()
                totals.clear()
                n_lines = n_bad = nbytes = 0
                for raw in r.iter_lines():
                    nbytes += len(raw) + 1
                    if not raw:
                        continue
                    n_lines += 1
                    f = raw.decode("utf-8", "replace").split("\t")
                    if len(f) != 7:
                        n_bad += 1
                        continue
                    if not f[2].endswith(".wikipedia"):
                        continue
                    try:
                        c = float(f[6])
                    except ValueError:
                        n_bad += 1
                        continue
                    cols["country"].append(f[0])
                    cols["cc"].append(f[1])
                    cols["project"].append(f[2])
                    cols["page_id"].append(int(f[3]) if f[3].isdigit() else None)
                    cols["title"].append(f[4])
                    cols["qid"].append(f[5] or None)
                    cols["count"].append(c)
                    key = (f[0], f[1])
                    totals[key] = totals.get(key, 0.0) + c
            break
        except requests.RequestException as e:
            reason = f"network: {type(e).__name__}"
    else:
        return {"day": day, "status": "missing", "reason": reason, "url": url}
    sch = pa.schema([("day", pa.string()), ("country", pa.string()), ("cc", pa.string()), ("project", pa.string()),
                     ("page_id", pa.int64()), ("title", pa.string()), ("qid", pa.string()), ("count", pa.float64())])
    t = pa.table({"day": [day] * len(cols["cc"]), **cols}, schema=sch)
    for name, table in (("rows", t), ("totals", pa.table({
            "day": [day] * len(totals), "country": [k[0] for k in totals], "cc": [k[1] for k in totals],
            "wikipedia_views": list(totals.values())}))):
        out = DIR / name / f"{day}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        pq.write_table(table, tmp, compression="zstd")
        tmp.replace(out)
    return {"day": day, "status": "ok", "url": url, "bytes": nbytes, "lines": n_lines, "malformed": n_bad,
            "wikipedia_rows": len(cols["cc"])}


def main() -> int:
    import requests
    rc.setup_log("wikifiles")
    rc.log("step 4, the country files")
    if not rc.not_before_run_start():
        return rc.NOT_YET
    if not (rc.OUT / "universe" / "universe.json").exists():
        raise SystemExit("the universe is not frozen here (W-7 (a) comes before any view is read): copy "
                         "data/revamp/universe/ from the laptop first")
    rec = rc.read_json(DIR / "files.json", {"files": {}})
    s = requests.Session()
    s.headers.update({"User-Agent": rc.UA_WIKIMEDIA})
    with rc.heavy_lock():
        for d in rc.READERS_DAYS:
            day = d.isoformat()
            if rec["files"].get(day, {}).get("status") == "ok" and (DIR / "rows" / f"{day}.parquet").exists():
                continue
            if rec["files"].get(day, {}).get("status") == "missing":
                continue                                  # recorded as missing: each file once
            t0 = time.time()
            r = fetch_day(s, day)
            r["seconds"] = round(time.time() - t0, 1)
            rec["files"][day] = r
            rc.write_json(DIR / "files.json", rec)
            rc.log(f"  {day}: {r['status']} {r.get('bytes', 0) / 1e6:.0f} MB in {r['seconds']} s")
    missing = sorted(d for d, r in rec["files"].items() if r["status"] != "ok")
    share = len(missing) / len(rc.READERS_DAYS)
    rec.update({"days": len(rc.READERS_DAYS), "missing": missing, "missing_share": share,
                "outcome": "reader checks undecidable: more than 10% of the days are missing"
                if share > MAX_MISSING_SHARE else "enough days", "finished_utc": rc.utc_now(),
                "licence": "Wikimedia's differentially private country files state no licence; computed from and "
                           "credited, aggregates only (decision 9)", "code_md5": rc.code_hashes()})
    rc.write_json(DIR / "files.json", rec)
    rc.log(f"  country files: {len(rc.READERS_DAYS) - len(missing)} of {len(rc.READERS_DAYS)} days; {rec['outcome']}")
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
