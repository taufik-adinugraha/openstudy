"""VM step 1, the timing run (spec "Operations: data, once", On the VM 1). No row is read.

    python3 -I pipeline/revamp_timing.py          (resumable; the record is data/revamp/timing.json)

1. Before anything: today (UTC) is 1 November 2026 or later; the laptop's inputs are here and match their manifests;
   the old case's starting list is unchanged; the VM's crontab is read and recorded (spec: "The VM's crontab is
   checked at the start of the run, and the result recorded").
2. Both feeds' master lists, fetched once (steps 2 and 3 read the same copy).
3. One GKG file of each feed for each year 2017-2026: the file stamped 120000 on the first day by key (draw gkg-day)
   of October. Checked against the codebook: 27 tab-separated columns; the record id (a "T" in the translation feed
   only), the date, the collection, the tone block (seven numbers), the locations (seven '#'-separated parts, type 1
   to 5), the theme and name lists ('name,offset'), the translation information (none in the English feed, 'srclc:'
   and a code in the other); <PAGE_TITLE> in no record before 22 September 2019 and in some after; the srclc codes
   used; Bali's ADM1 code (B-5 names ID02). These files are staged like the pull's, so the pull reads them once.
4. The first-ordered days of January, February and March 2017, pulled and filtered whole (both feeds, at most four
   downloads at once); throughput = bytes downloaded / wall seconds.
5. For k = 1, 2, 3: the bytes of the regular sample at rate k (the first k days of every month's order, from the
   master lists' sizes) plus 30 peak days and 51 milestone and baseline days at the regular days' mean size, divided
   by the throughput. k is the largest whose projection is at most 20 hours.
Stop (exit 3; nothing is pulled until an amendment): even k = 1 projects over 20 hours, or the fields differ from
the codebook. Exit 4 before 1 November 2026.
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402

RECORD = rc.OUT / "timing.json"
MAX_HOURS = 20.0
N_PEAKS, N_MILESTONE_DAYS = 30, 51
NUM = r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"
TONE_RE = re.compile(rf"^{NUM}(?:,{NUM}){{6}}$")
LOC_TYPES = {"1", "2", "3", "4", "5"}


def crontab() -> dict:
    try:
        out = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=30)
        text = out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        text = ""
    active = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    narrative = [ln for ln in active if "global-narrative" in ln or "make refresh" in ln]
    return {"read_utc": rc.utc_now(), "active_lines": active, "narrative_refresh_lines": narrative,
            "outcome": "no scheduled narrative job" if not narrative else "a narrative job is scheduled: remove it"}


def structure_jobs(ml) -> list[dict]:
    out = []
    for y in range(2017, 2027):
        day = g.month_order(y, 10)[0]
        for feed in ("en", "tr"):
            f = g.day_files(ml, day, feed)
            f = f[f["ts"].str[8:] == "120000"]
            if len(f) != 1:
                raise SystemExit(f"no 120000 file listed for {day} ({feed}): the structure check cannot be done "
                                 f"as written")
            r = f.iloc[0]
            out.append({"day": day, "feed": feed, "ts": r.ts, "url": r.url, "size": int(r["size"]), "md5": r.md5})
    return out


def check_structure(job: dict, content: bytes) -> dict:
    """Format checks on every line of one file (counts of failures per field, no values)."""
    fails: Counter = Counter()
    srclc: set[str] = set()
    bali: set[tuple[str, str]] = set()
    lines = with_title = 0
    tr = job["feed"] == "tr"
    for line in g.read_lines(content):
        lines += 1
        f = line.split("\t")
        if len(f) != g.N_COLS:
            fails["columns"] += 1
            continue
        m = g.RID_RE.match(f[g.C_RID])
        if not m or (m.group(2) == "T") != tr:
            fails["record id"] += 1
        if not re.fullmatch(r"\d{14}", f[g.C_DATE]):
            fails["date"] += 1
        if f[g.C_COLL] not in {"1", "2", "3", "4", "5", "6"}:
            fails["collection"] += 1
        if not TONE_RE.match(f[g.C_TONE]):
            fails["tone block"] += 1
        for blk in filter(None, f[g.C_V1LOC].split(";")):
            p = blk.split("#")
            if len(p) != 7 or p[0] not in LOC_TYPES:
                fails["locations"] += 1
                break
            parts = [x.strip().lower() for x in p[1].split(",")]
            if p[2] == rc.INDONESIA and (parts[0] == "bali" or (p[0] == "4" and len(parts) > 2
                                                                 and parts[1] == "bali")):
                bali.add((p[0], p[3], "name" if parts[0] == "bali" else "state"))
        for col, name in ((g.C_V2THEMES, "v2 themes"), (g.C_ALLNAMES, "all names")):
            if any("," not in tok or not tok.rsplit(",", 1)[1].isdigit() for tok in f[col].split(";") if tok):
                fails[name] += 1
        ti = f[g.C_TRANS]
        if tr:
            mm = g.SRCLC_RE.search(ti)
            if not mm:
                fails["translation info"] += 1
            else:
                srclc.add(mm.group(1).lower())
        elif ti:
            fails["translation info"] += 1
        with_title += "<PAGE_TITLE>" in f[g.C_EXTRAS]
    before = job["day"] < rc.TITLES_FROM.isoformat()
    if lines == 0:
        fails["empty file"] += 1
    if before and with_title:
        fails["titles before 22 September 2019"] += 1
    if not before and not with_title:
        fails["no titles after 22 September 2019"] += 1
    return {"day": job["day"], "feed": job["feed"], "ts": job["ts"], "lines": lines,
            "share_with_title": round(with_title / lines, 4) if lines else None, "failures": dict(fails),
            "srclc": sorted(srclc), "bali_locations": sorted(bali)}


def structure(ml) -> dict:
    """Download each structure file once, check it, and stage it as the pull would."""
    import json
    g.worker_init()
    out = rc.read_json(rc.OUT / "timing_structure.json", {"files": []})
    seen = {(x["feed"], x["ts"]) for x in out["files"]}
    for job in structure_jobs(ml):
        if (job["feed"], job["ts"]) in seen:
            continue
        t0 = time.time()
        content, reason, attempts = g.download(job["url"], job["md5"])
        if content is None:
            out["files"].append({"day": job["day"], "feed": job["feed"], "ts": job["ts"],
                                 "failures": {"download": 1}, "reason": reason})
        else:
            chk = check_structure(job, content)
            out["files"].append(chk)
            if (job["feed"], job["ts"]) not in g.records(job["day"]):
                g.append_record(g.stage(job, content, reason, attempts, t0))
        rc.write_json(rc.OUT / "timing_structure.json", out)
        rc.log(f"  structure {job['day']} {job['feed']}: {json.dumps(out['files'][-1].get('failures'))}")
    return out


def projection(ml, throughput: float) -> dict:
    sizes = ml[(ml["kind"] == "gkg") & ml["ts"].str[8:].isin(g.STAMPS)].groupby("day")["size"].sum()
    out = {}
    for k in (1, 2, 3):
        reg = [d for (y, m) in rc.MONTHS for d in g.month_order(y, m)[:k]]
        b_reg = float(sum(sizes.get(d, 0) for d in reg))
        mean_day = b_reg / len(reg)
        b_all = b_reg + (N_PEAKS + N_MILESTONE_DAYS) * mean_day
        hours = b_all / throughput / 3600 if throughput > 0 else float("inf")
        out[str(k)] = {"regular_days": len(reg), "regular_bytes": b_reg, "mean_regular_day_bytes": mean_day,
                       "all_bytes": b_all, "projected_hours": hours}
    return out


def main() -> int:
    rc.setup_log("timing")
    rc.log("step 1, the timing run")
    if not rc.not_before_run_start():
        return rc.NOT_YET
    ro.check_inputs()
    ro.old_lists()
    rec = rc.read_json(RECORD, {})
    rec["crontab"] = crontab()
    rc.log(f"  crontab: {rec['crontab']['outcome']}")
    with rc.heavy_lock():
        ml = g.master_lists()
        rec["master_lists"] = rc.read_json(g.GDELT_DIR / "manifest.json")
        st = structure(ml)
        fails = {f"{x['day']} {x['feed']}": x["failures"] for x in st["files"] if x.get("failures")}
        codes = sorted({c for x in st["files"] for c in x.get("srclc", [])})
        bali = sorted({tuple(b) for x in st["files"] for b in x.get("bali_locations", [])})
        adm1_state = sorted({a for t, a, how in bali if t == "5" and how == "name"})       # "Bali, Indonesia"
        adm1_city = sorted({a for t, a, how in bali if t == "4" and how == "state"})       # "Kuta, Bali, Indonesia"
        rec["structure"] = {
            "files": len(st["files"]), "fields_differ": fails, "srclc_codes": codes,
            "srclc_read_as": {"ind": "Indonesian", "msa": "Malay", "may": "Malay", "zho": "Chinese", "chi": "Chinese"},
            "bali_locations_type_adm1": bali,
            "bali_adm1_of_the_province": adm1_state, "bali_adm1_of_places_in_bali": adm1_city,
            "bali_adm1_confirmed": adm1_state == [g.BALI_ADM1] or (not adm1_state and adm1_city == [g.BALI_ADM1]),
            "bali_note": "B-5 names ID02; if not confirmed, B-5 needs an amendment before it is scored (the article "
                         "table keeps V1LOCATIONS of every article with a location in Indonesia, so it can be redone)"}
        rc.log(f"  structure: {len(st['files'])} files, {len(fails)} with a difference; srclc codes {codes}; "
               f"Bali ADM1 confirmed: {rec['structure']['bali_adm1_confirmed']}")
        if fails:
            rec["outcome"] = "stop: the fields differ from the codebook; nothing is pulled until an amendment"
            rc.write_json(RECORD, rec)
            rc.log("STOP: " + rec["outcome"])
            return rc.STOP
        # throughput: three 2017 days, whole
        days = [g.month_order(2017, m)[0] for m in (1, 2, 3)]
        jobs = [j for d in days for j in g.jobs_for(ml, d)]
        if "throughput" not in rec:
            todo = g.pending(jobs)
            if len(todo) != len(jobs):
                rc.log(f"  {len(jobs) - len(todo)} of the timing files are already done (a resumed run): their "
                       f"time is not counted; throughput is measured on the {len(todo)} left")
            res = g.pull_files(todo, workers=4)
            if res["done"] == 0:
                raise SystemExit("nothing was pulled for the throughput: remove the timing days' records to redo it")
            rec["throughput"] = {"days": days, "files": res["done"], "bytes": res["bytes"],
                                 "seconds": res["seconds"], "bytes_per_second": res["bytes"] / res["seconds"]}
        bps = rec["throughput"]["bytes_per_second"]
        rc.log(f"  throughput: {bps / 1e6:.1f} MB/s over {rec['throughput']['files']} files")
    proj = projection(ml, bps)
    rec["projection"] = proj
    ok = [int(k) for k, v in proj.items() if v["projected_hours"] <= MAX_HOURS]
    for k, v in proj.items():
        rc.log(f"  k={k}: {v['regular_days']} regular days, {v['all_bytes'] / 1e9:.0f} GB in all, "
               f"{v['projected_hours']:.1f} h")
    if not ok:
        rec["outcome"] = "stop: even k = 1 projects over 20 hours; nothing is pulled until an amendment"
        rec["k"] = None
        rc.write_json(RECORD, rec)
        rc.log("STOP: " + rec["outcome"])
        return rc.STOP
    rec["k"] = max(ok)
    rec["outcome"] = f"k = {rec['k']}"
    rec.update(finished_utc=rc.utc_now(), code_md5=rc.code_hashes(), inputs=ro.input_fingerprints())
    rc.write_json(RECORD, rec)
    rc.log(f"  the rate is k = {rec['k']} (fixed for the whole run)")
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
