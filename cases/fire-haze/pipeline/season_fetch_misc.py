"""Season track: small downloads.

    python season_fetch_misc.py bom      # BoM Climate Driver Update archive: the issue in force at 1 Jun, 1 Jul and
                                         # 1 Aug of 2016-2026, and its latest weekly IOD as issued
    python season_fetch_misc.py gfed5    # GFED5 burned area (Chen et al. 2023, Zenodo 7668424, CC BY 4.0)

BoM: archive index http://www.bom.gov.au/climate/enso/wrap-up/archive/archive_index.json, then
<YYYYMMDD>.nino_summary_data.json for each issue needed (JSON from 2016-03-29; earlier issues are PDFs only, so
2012-2015 have no as-issued weekly IOD here). Copyright Commonwealth of Australia: used for computation only.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import season_common as S  # noqa: E402

BOM = "http://www.bom.gov.au/climate/enso/wrap-up/archive/"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")


def curl(url: str, dest: Path, browser: bool = False) -> bool:
    cmd = ["curl", "-sSL", "--fail", "--retry", "4", "--retry-delay", "10", "-o", str(dest), url]
    if browser:
        cmd[1:1] = ["-A", UA]
    return subprocess.run(cmd, timeout=3600).returncode == 0


def bom() -> None:
    d = S.RAW / "bom"
    d.mkdir(parents=True, exist_ok=True)
    idx = d / "archive_index.json"
    if not idx.exists():
        if not curl(BOM + "archive_index.json", idx):
            curl(BOM + "archive_index.json", idx, browser=True)
    issues = sorted(e["issue_date"] for e in json.loads(idx.read_text())["archive_index"]["data"]["index"])
    rows = []
    for y in range(2016, 2027):
        for md in ("06-01", "07-01", "08-01"):
            t = f"{y}-{md}"
            prior = [i for i in issues if i <= t]
            if not prior:
                rows.append({"issue_date": t, "bom_issue": None})
                continue
            b = prior[-1]
            f = d / f"{b.replace('-', '')}.nino_summary_data.json"
            if not f.exists():
                url = BOM + f.name
                if not curl(url, f):
                    curl(url, f, browser=True)
                time.sleep(1)
            j = json.loads(f.read_text())
            wk = [w for w in j["climate_influences"]["data"]["weekly"] if w.get("iodi") is not None]
            last = wk[-1] if wk else {}
            rows.append({"issue_date": t, "bom_issue": b, "week_start": last.get("start_date"),
                         "week_end": last.get("end_date"), "iod_weekly": last.get("iodi"),
                         "nino34_weekly_bom": last.get("nino34")})
    (S.WORK / "bom_iod_as_issued.json").write_text(json.dumps(rows, indent=1))
    S.log(f"bom: {len(rows)} issue dates; {sum(r.get('iod_weekly') is not None for r in rows)} with a weekly IOD")


def gfed5() -> None:
    d = S.RAW / "gfed5"
    d.mkdir(parents=True, exist_ok=True)
    meta = d / "record.json"
    if not meta.exists():
        curl("https://zenodo.org/api/records/7668424", meta)
    rec = json.loads(meta.read_text())
    for f in rec.get("files", []):
        name = f.get("key") or f.get("filename")
        url = f.get("links", {}).get("self") or f.get("links", {}).get("download")
        S.log(f"  zenodo file {name} {f.get('size')} bytes")
        if name and name.lower().startswith("ba") and name.endswith(".zip"):
            dest = d / name
            if not dest.exists() or dest.stat().st_size != f.get("size"):
                ok = curl(url, dest)
                S.log(f"  {name}: {'ok' if ok else 'FAILED'} {dest.stat().st_size if dest.exists() else 0} bytes")


if __name__ == "__main__":
    {"bom": bom, "gfed5": gfed5}[sys.argv[1]]()
