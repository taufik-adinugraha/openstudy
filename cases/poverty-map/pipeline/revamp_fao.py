"""M2-4: BPS's food line against FAOSTAT's cost of a healthy diet in Indonesia (spec: "Measured, not judged").

    python3 -I pipeline/revamp_fao.py     # fetch (bulk files, no account) and print the year rule's state

Rules kept: Y = 2025 if FAOSTAT publishes Indonesia's cost of a healthy diet (CoAHD domain, code CAHD) for 2025 by
31 December 2026, else the latest year it publishes by then; the rupiah cost is FAOSTAT's local-currency value if
published, else its PPP-dollar value x the PPP factor FAOSTAT's metadata states for Y; R = BPS's national food line
(GKM) for March Y per person per day / that cost. Reading: 'buys it' at R >= 1.0, 'about the cost' at
0.9 <= R < 1.0, 'does not' below 0.9. Shown only if FAOSTAT's metadata, re-read at the build, keeps FAO's database
licence (CC BY 4.0); the build does that re-read (licence_at_build below stays 'to re-read').
"""
from __future__ import annotations

import csv
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

RAWF = rc.RAW / "fao"
CATALOGUE = "https://bulks-faostat.fao.org/production/datasets_E.json"
TERMS_SPEC_READ = rc.RESEARCH / "spec-reads" / "fao_db_terms.txt"


def _get(url: str, dest: Path, what: str) -> Path:
    if not dest.exists():
        req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
    man = rc.read_json(RAWF / "manifest.json", {"files": {}})
    if dest.name not in man.get("files", {}):
        rc.add_to_manifest(RAWF, dest.name, url, rc.utc_now(), what=what)
    return dest


def fetch() -> tuple[dict, Path]:
    cat = _get(CATALOGUE, RAWF / "datasets_E.json", "FAOSTAT bulk catalogue")
    ds = json.loads(cat.read_text())["Datasets"]["Dataset"]
    d = next(x for x in ds if x.get("DatasetCode") == "CAHD")
    z = _get(d["FileLocation"], RAWF / "cahd.zip", f"FAOSTAT CAHD bulk file, DateUpdate {d.get('DateUpdate')}")
    return d, z


def rows(z: Path) -> list[dict]:
    with zipfile.ZipFile(z) as zf:
        name = next(n for n in zf.namelist() if "All_Data" in n)
        txt = zf.read(name).decode("latin-1")
    return [r for r in csv.DictReader(io.StringIO(txt)) if r.get("Area") == "Indonesia"]


def status() -> dict:
    d, z = fetch()
    idn = rows(z)
    cohd = [r for r in idn if r["Item"].startswith("Cost of a healthy diet")]
    years = sorted({int(r["Year"]) for r in cohd if r["Value"] not in ("",)})
    out = {"catalogue_date_update": d.get("DateUpdate"), "years_published": years,
           "inputs": [rc.source_ref(RAWF / "datasets_E.json"), rc.source_ref(z), rc.source_ref(TERMS_SPEC_READ)]}
    if 2025 in years:
        out["year_fixed"] = 2025
        out["why"] = "FAOSTAT publishes Indonesia's 2025 cost of a healthy diet (before 31 December 2026)"
    else:
        out["year_fixed"] = None
        out["why"] = ("FAOSTAT does not yet publish Indonesia's 2025 value; Y is fixed on 31 December 2026 (2025 if "
                      "published by then, else the latest year)")
    out["cohd_rows"] = [{k: r[k] for k in ("Year", "Unit", "Value", "Flag", "Release")} for r in cohd]
    return out


def score(st: dict) -> dict:
    import revamp_rules as rr
    y = st["year_fixed"]
    lcu = [r for r in st["cohd_rows"] if int(r["Year"]) == y and r["Unit"].startswith("LCU")]
    ppp = [r for r in st["cohd_rows"] if int(r["Year"]) == y and "PPP" in r["Unit"]]
    if lcu and lcu[0]["Value"] not in ("",):
        cost_rp = float(lcu[0]["Value"])
        basis = "FAOSTAT local-currency value (LCU/cap/d)"
    else:
        return rc.stop_record("M2-4", "The line and a healthy diet", "see the spec",
                              problem="no local-currency value; the PPP factor 'FAOSTAT's metadata states for Y' "
                                      "is not in the bulk file", smallest_fix="name the PPP factor's source",
                              inputs=st["inputs"])
    gkm = None
    for r in csv.DictReader(open(rc.INPUTS / "brs_values" / "values.csv")):
        if r["level"] == "national" and r["var"] == "line_food" and r["area"] == "total" and \
                r["round"] == f"{y}-03":
            gkm = float(r["printed"].replace(",", "."))
            gkm_src = r["brs_id"]
    if gkm is None:
        return rc.stop_record("M2-4", "The line and a healthy diet", "see the spec",
                              problem=f"BPS's March {y} food line was not read", smallest_fix="read it",
                              inputs=st["inputs"])
    R = rr.per_day(gkm) / cost_rp
    reading = "buys it" if R >= 1.0 else ("about the cost" if R >= 0.9 else "does not")
    return rc.record("M2-4", "The line and a healthy diet (measurement; was Q2-1)",
                     "R = BPS's national food line (GKM) for March Y per person per day / FAOSTAT's cost of a "
                     "healthy diet in Indonesia for Y in rupiah per person per day; 'buys it' R >= 1.0, 'about the "
                     "cost' 0.9 <= R < 1.0, 'does not' below 0.9", "Reported",
                     inputs=st["inputs"] + [rc.source_ref(rc.RAW / "brs" / f"brs_{gkm_src}.pdf")],
                     value={"Y": y, "gkm_rp_month": gkm, "gkm_rp_day": rr.per_day(gkm), "cost_rp_day": cost_rp,
                            "cost_basis": basis, "cost_ppp_usd_day": float(ppp[0]["Value"]) if ppp else None,
                            "R": R, "reading": reading, "fao_flag": lcu[0]["Flag"], "fao_release": lcu[0]["Release"]},
                     shown_only_if="FAOSTAT's metadata for CAHD, re-read at the build, keeps FAO's database licence "
                                   "(CC BY 4.0); otherwise FAO's figure is quoted as context",
                     licence_at_build="to re-read", beside="the local-price study (arXiv 2509.20203): least-cost "
                                                          "healthy diets within reach of over 98%",
                     brs_copies=(rc.read_json(rc.INPUTS / "brs_values" / "reissued.json", {}).get("brs", {})
                                 .get(str(gkm_src), {"identical": True})))


if __name__ == "__main__":
    s = status()
    rc.log(f"  FAOSTAT CAHD: years {s['years_published']}; Y fixed: {s['year_fixed']}")
