"""VM step 2, the old archive (spec "Operations: data, once", On the VM 2; "The event record (question 2)"; "Loud
days: Q2-a's rule"; I-2).

    python3 -I pipeline/revamp_archive.py [restore|extend|rank|all]      (all is the default; each part resumes)

- restore: gs://raw-data-open-study/cases/global-narrative/data/ to data/old_archive/, with rclone and the service
  account the VM's .env names (GCS_SA_KEY_FILE, GCS_BUCKET), then every file checked against the bucket's MD5. A
  mismatch, a missing file or a file without a checksum stops the step for a fresh restore (exit 3).
- extend: the event record from the archive's last complete day to 31 October 2026, with the old pipeline's filter and
  denominators: events.process_file, unchanged (its User-Agent and its own four tries included), on every export
  file the master lists name for those days, four at a time. A day is complete in the archive when both feeds'
  daily_stats count as many files as the master list names; the days after the last complete one are pulled whole
  (the archive's partial day is replaced, not merged). Per day: data/revamp/events/ext/events_<day>.parquet and a
  row per feed in data/revamp/events/ext_daily_stats.csv.
- rank: daily totals (both feeds) and outage days; I-2 (a)'s share of days with totals (recorded; under 98% the step
  goes on and question 2 is undecidable); F_ev with the starting outlet rule; Q2-a's 30 episodes. F_ev, the breadth
  of Q2-f, the rows by host and the ranking go to data/revamp/unread/, which no one reads before scoring; the peak
  days go to data/revamp/pull_list.json by date only, with the milestone and baseline days.

A day "has totals" when at least one export file of either feed was read; days without totals are left out of every
median and ranking. An outage day has totals under half the median of the days with totals among the 28 before it.
"""
from __future__ import annotations

import csv
import json
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402

EV = rc.OUT / "events"
EXT = EV / "ext"
EXT_STATS = EV / "ext_daily_stats.csv"
STATS_COLS = ["day", "feed", "files", "ok", "missing", "failed", "rows", "kept", "bytes"]
PULL_LIST = rc.OUT / "pull_list.json"
N_EPISODES, GAP = 30, 3


# ── restore ─────────────────────────────────────────────────────────────────────────────────────────────────────
def rclone_args() -> tuple[list[str], str]:
    key = rc.env_value("GCS_SA_KEY_FILE") or rc.env_value("GOOGLE_APPLICATION_CREDENTIALS")
    bucket = rc.env_value("GCS_BUCKET") or "raw-data-open-study"
    if not key or not Path(key).exists():
        raise SystemExit("GCS_SA_KEY_FILE in the VM's .env names no file")
    return ["rclone", "--gcs-service-account-file", key, "--gcs-bucket-policy-only"], bucket


def restore() -> int:
    rec_p = EV / "restore.json"
    if (rc.read_json(rec_p) or {}).get("outcome") == "restored and checked":
        rc.log("  restore: already restored and checked")
        return rc.OK
    rcl, bucket = rclone_args()
    src = f":gcs:{bucket}/{rc.BUCKET_OLD}"
    rc.OLD_ARCHIVE.mkdir(parents=True, exist_ok=True)
    rc.log(f"  rclone copy gs://{bucket}/{rc.BUCKET_OLD}/ -> {rc.OLD_ARCHIVE}")
    subprocess.run(rcl + ["copy", src, str(rc.OLD_ARCHIVE), "--checksum", "--transfers", "4", "--stats", "60s",
                          "--stats-one-line"], check=True)
    out = subprocess.run(rcl + ["md5sum", src], capture_output=True, text=True, check=True).stdout
    remote = {}
    for line in out.splitlines():
        h, _, path = line.partition("  ")
        remote[path.strip()] = h.strip()
    bad, nohash, missing = [], [], []
    for path, h in sorted(remote.items()):
        p = rc.OLD_ARCHIVE / path
        if not p.exists():
            missing.append(path)
        elif not h:
            nohash.append(path)
        elif rc.md5_file(p) != h:
            bad.append(path)
    size = sum((rc.OLD_ARCHIVE / p).stat().st_size for p in remote if (rc.OLD_ARCHIVE / p).exists())
    rec = {"checked_utc": rc.utc_now(), "source": f"gs://{bucket}/{rc.BUCKET_OLD}/", "files": len(remote),
           "bytes": size, "spec_says": "307 files, 450 MB", "mismatch": bad, "missing": missing,
           "without_checksum": nohash}
    if bad or missing or nohash:
        rec["outcome"] = "stop: a checksum mismatch (or a file that cannot be checked); restore again"
        rc.write_json(rec_p, rec)
        rc.log(f"STOP: {len(bad)} mismatches, {len(missing)} missing, {len(nohash)} without a checksum")
        return rc.STOP
    rec["outcome"] = "restored and checked"
    rc.write_json(rec_p, rec)
    rc.log(f"  restore: {len(remote)} files, {size / 1e6:.0f} MB, every MD5 matches the bucket")
    return rc.OK


# ── the archive's daily totals ──────────────────────────────────────────────────────────────────────────────────
def archive_stats() -> dict[tuple[str, str], dict]:
    p = rc.OLD_ARCHIVE / "events" / "daily_stats.csv"
    out = {}
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            out[(r["day"], r["feed"])] = {k: int(r[k]) for k in STATS_COLS[2:]}
    return out


def ext_stats() -> dict[tuple[str, str], dict]:
    out = {}
    if EXT_STATS.exists():
        with open(EXT_STATS, newline="") as fh:
            for r in csv.DictReader(fh):
                out[(r["day"], r["feed"])] = {k: int(r[k]) for k in STATS_COLS[2:]}
    return out


def export_listing(ml) -> dict[tuple[str, str], list]:
    """(YYYYMMDD, feed as events.py names it) -> [(ts, url)] for every export file listed that day."""
    e = ml[ml["kind"] == "export"]
    out = defaultdict(list)
    for r in e.itertuples(index=False):
        out[(r.ts[:8], "en" if r.feed == "en" else "trans")].append((r.ts, r.url))
    return out


def last_complete_day(arch: dict, listing: dict) -> date:
    days = sorted({d for d, _ in arch}, reverse=True)
    for d in days:
        if all(arch.get((d, f), {}).get("files", -1) == len(listing.get((d, f), [])) and listing.get((d, f))
               for f in ("en", "trans")):
            return date(int(d[:4]), int(d[4:6]), int(d[6:]))
    raise SystemExit("no complete day in the archive's daily_stats")


# ── extend ──────────────────────────────────────────────────────────────────────────────────────────────────────
def extend(ml) -> int:
    import pyarrow as pa
    import pyarrow.parquet as pq
    from concurrent.futures import ThreadPoolExecutor
    import events                                       # the old pipeline, unchanged
    arch = archive_stats()
    listing = export_listing(ml)
    last = last_complete_day(arch, listing)
    first = last + timedelta(1)
    rc.write_json(EV / "extension.json", {"archive_last_complete_day": last, "extension_from": first,
                                          "extension_to": rc.WINDOW_END, "filter": "events.process_file, unchanged",
                                          "workers": 4})
    rc.log(f"  the archive's last complete day is {last}; extending {first} to {rc.WINDOW_END}")
    EXT.mkdir(parents=True, exist_ok=True)
    done = {d for d, _ in ext_stats()}
    for d in rc.days(first, rc.WINDOW_END):
        ds = d.strftime("%Y%m%d")
        out = EXT / f"events_{d.isoformat()}.parquet"
        if ds in done and out.exists():
            continue
        t0 = time.time()
        files = [(ts, url, f) for f in ("en", "trans") for ts, url in listing.get((ds, f), [])]
        stats = {f: {"day": ds, "feed": f, "files": 0, "ok": 0, "missing": 0, "failed": 0, "rows": 0, "kept": 0,
                     "bytes": 0} for f in ("en", "trans")}
        cols: list[list] = [[] for _ in events.SCHEMA.names]
        with ThreadPoolExecutor(max_workers=4) as ex:
            for (ts, url, f), (n, kept, nbytes, status) in zip(files, ex.map(
                    lambda a: events.process_file(a[0], a[1], a[2]), files)):
                st = stats[f]
                st["files"] += 1
                st[status if status in ("ok", "missing", "failed") else "failed"] += 1
                st["rows"] += n
                st["kept"] += len(kept)
                st["bytes"] += nbytes
                for row in kept:                          # events.SCHEMA's column order
                    for col, v in zip(cols, row):
                        col.append(v)
        table = pa.table({name: pa.array(col, type=events.SCHEMA.field(name).type)
                          for name, col in zip(events.SCHEMA.names, cols)}, schema=events.SCHEMA)
        tmp = out.with_suffix(".tmp")
        pq.write_table(table, tmp, compression="zstd")
        tmp.replace(out)
        new = not EXT_STATS.exists()
        with open(EXT_STATS, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=STATS_COLS)
            if new:
                w.writeheader()
            for f in ("en", "trans"):
                w.writerow(stats[f])
        rc.log(f"  {d}: {sum(s['files'] for s in stats.values())} files "
               f"({sum(s['missing'] + s['failed'] for s in stats.values())} not read) in {time.time() - t0:.0f} s")
    return rc.OK


# ── rank ────────────────────────────────────────────────────────────────────────────────────────────────────────
def daily_totals(last: date) -> dict[date, dict]:
    """Total event rows per day (both feeds): the archive's up to its last complete day, the extension's after."""
    arch, ext = archive_stats(), ext_stats()
    out = {}
    for d in rc.WINDOW_DAYS:
        ds = d.strftime("%Y%m%d")
        src = arch if d <= last else ext
        rows = {f: src.get((ds, f)) for f in ("en", "trans")}
        ok = sum((r or {}).get("ok", 0) for r in rows.values())
        out[d] = {"rows_en": (rows["en"] or {}).get("rows", 0), "rows_trans": (rows["trans"] or {}).get("rows", 0),
                  "ok_files": ok, "has_totals": ok > 0}
        out[d]["total"] = out[d]["rows_en"] + out[d]["rows_trans"]
    return out


def outages(tot: dict[date, dict]) -> dict[date, bool]:
    out = {}
    for d in rc.WINDOW_DAYS:
        if not tot[d]["has_totals"]:
            out[d] = False
            continue
        prev = [tot[p]["total"] for p in (d - timedelta(i) for i in range(1, 29)) if p in tot and tot[p]["has_totals"]]
        out[d] = bool(prev) and tot[d]["total"] < 0.5 * statistics.median(prev)
    return out


def rows_by_host(last: date) -> "pd.DataFrame":
    """Indonesia event rows per day and source host (the archive keeps full host names), month by month."""
    import pandas as pd
    import pyarrow.parquet as pq
    parts = []
    for folder, keep in ((rc.OLD_ARCHIVE / "events", lambda d: d <= last), (EXT, lambda d: d > last)):
        for p in sorted(folder.glob("events_*.parquet")):
            t = pq.read_table(p, columns=["added_day", "source_domain"]).to_pandas()
            t = t[t["added_day"].map(keep)]
            parts.append(t.groupby(["added_day", "source_domain"], dropna=False).size().reset_index(name="rows"))
    df = pd.concat(parts, ignore_index=True).rename(columns={"added_day": "day", "source_domain": "host"})
    df["host"] = df["host"].fillna("")
    return df.groupby(["day", "host"], as_index=False)["rows"].sum()


def loud_days(fev: dict[date, float], excluded: set[date], n: int = N_EPISODES, gap: int = GAP) -> list[dict]:
    """Q2-a: L(d) = F_ev(d) / the median of F_ev over the same weekday in the same year, with outage days (and days
    without totals) left out of every median and ranking. Going down the days by L (a tie to the earlier date), a day
    becomes the peak of a new episode unless it lies within `gap` days of a peak already taken; the first n peaks."""
    groups: dict[tuple[int, int], list[float]] = defaultdict(list)
    for d, v in fev.items():
        if d not in excluded and v is not None:
            groups[(d.year, d.weekday())].append(v)
    med = {k: statistics.median(v) for k, v in groups.items()}
    scored = []
    for d, v in fev.items():
        if d in excluded or v is None:
            continue
        m = med[(d.year, d.weekday())]
        if m > 0:
            scored.append((v / m, d))
    scored.sort(key=lambda x: (-x[0], x[1]))
    peaks: list[dict] = []
    for L, d in scored:
        if any(abs((d - p["day"]).days) <= gap for p in peaks):
            continue
        peaks.append({"rank": len(peaks) + 1, "day": d, "L": L})
        if len(peaks) == n:
            break
    return peaks


def rank(ml) -> int:
    import pandas as pd
    ext = rc.read_json(EV / "extension.json")
    if not ext:
        raise SystemExit("run the extension first")
    last = date.fromisoformat(ext["archive_last_complete_day"])
    if not EXT_STATS.exists() or max(ext_stats())[0] < rc.WINDOW_END.strftime("%Y%m%d"):
        raise SystemExit("the extension has not reached 31 October 2026")
    tot = daily_totals(last)
    out_days = outages(tot)
    with_totals = sum(t["has_totals"] for t in tot.values())
    i2a = {"days": len(tot), "with_totals": with_totals, "share": with_totals / len(tot), "mark": 0.98,
           "outcome": "complete" if with_totals / len(tot) >= 0.98 else
           "too many days without totals: Q2-a to Q2-d, C2-a and C2-b are undecidable",
           "outage_days": sum(out_days.values())}
    pd.DataFrame([{"day": d, **tot[d], "outage": out_days[d]} for d in rc.WINDOW_DAYS]).to_parquet(
        EV / "daily_totals.parquet", index=False)
    rc.write_json(EV / "i2a.json", i2a)
    rc.log(f"  I-2 (a): {with_totals} of {len(tot)} days have totals ({i2a['outcome']}); "
           f"{i2a['outage_days']} outage days")
    # F_ev with the starting outlet rule
    res = ro.starting_resolver()
    hosts = rows_by_host(last)
    countries = {h: res.outlet_country(h)[0] for h in hosts["host"].unique()}
    hosts["country"] = hosts["host"].map(countries)
    foreign = hosts[hosts["country"].notna() & (hosts["country"] != rc.INDONESIA)]
    fc = foreign.groupby("day")["rows"].sum()
    breadth = hosts[hosts["country"].notna()].groupby("day")["country"].nunique()
    idn = hosts.groupby("day")["rows"].sum()
    excluded = {d for d in rc.WINDOW_DAYS if out_days[d] or not tot[d]["has_totals"]}
    fev, rows = {}, []
    for d in rc.WINDOW_DAYS:
        t = tot[d]["total"]
        v = 100 * float(fc.get(d, 0)) / t if tot[d]["has_totals"] and t > 0 else None
        fev[d] = v
        rows.append({"day": d, "total": t, "has_totals": tot[d]["has_totals"], "outage": out_days[d],
                     "indonesia_rows": int(idn.get(d, 0)), "foreign_count": int(fc.get(d, 0)), "fev": v,
                     "breadth_countries": int(breadth.get(d, 0))})
    peaks = loud_days(fev, excluded)
    rc.UNREAD.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(rc.UNREAD / "fev_daily.parquet", index=False)
    hosts.to_parquet(rc.UNREAD / "event_rows_by_host.parquet", index=False)
    rc.write_json(rc.UNREAD / "q2a_episodes.json", {
        "rule": "spec 'Loud days: Q2-a's rule'; the starting outlet rule", "computed_utc": rc.utc_now(),
        "episodes": peaks, "outlet_rule_inputs": ro.input_fingerprints(), "code_md5": rc.code_hashes()})
    curves = rc.OLD_ARCHIVE / "docapi_curves.parquet"      # I-9 (b) reads the old API curve after the archive is gone
    if curves.exists():
        import shutil
        shutil.copy2(curves, EV / "old_docapi_curves.parquet")
    pull = {"peak_days": sorted(p["day"].isoformat() for p in peaks), "milestones": rc.milestone_pull_days(),
            "written_utc": rc.utc_now(), "note": "peak days by date only; the ranking is in unread/"}
    rc.write_json(PULL_LIST, pull)
    rc.log(f"  F_ev and the {len(peaks)} episodes written to unread/ (not read); {len(peaks)} peak days added to "
           f"the pull list")
    if len(peaks) < N_EPISODES:
        rc.log(f"  NOTE: only {len(peaks)} episodes could be ranked")
    return rc.OK


def main() -> int:
    rc.setup_log("archive")
    rc.log("step 2, the old archive")
    if not rc.not_before_run_start():
        return rc.NOT_YET
    ro.check_inputs()
    parts = sys.argv[1:] or ["all"]
    if parts == ["all"]:
        parts = ["restore", "extend", "rank"]
    if not (rc.OUT / "timing.json").exists() or rc.read_json(rc.OUT / "timing.json").get("k") is None:
        raise SystemExit("step 1 (the timing run) has not set k; run it first")
    with rc.heavy_lock():
        ml = g.master_lists()
        for part in parts:
            rc.log(f"  part: {part}")
            code = {"restore": restore, "extend": lambda: extend(ml), "rank": lambda: rank(ml)}[part]()
            if code != rc.OK:
                return code
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
