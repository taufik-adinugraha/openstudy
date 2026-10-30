"""The checks that wait for the held-out data (spec: Q3-1, Q3-2, Q3-3, M3-1, M3-3, Q7-1; Part A's target).

    POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py latest     # which March is the latest
    POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py fetch      # regency vars for the latest March
    POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py score      # Q3-3 first, then Q3-1, Q3-2, M3-1
    POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py target     # Part A's target table
    POVERTY_READ_HELD_OUT=yes python3 -I pipeline/revamp_heldout.py q7_1 BOOK.pdf

Written on 30 October 2026 and not run: nothing here may run before BPS publishes the March 2026 regency figures
(expected late November 2026) or the fallback date, 31 December 2026, and only after the M3-3 noise floor is frozen
(data/checks/M3-3-noise-floor.json), which the spec requires before any 2026 value is read. Without the environment
switch every step refuses before any request is sent.

"Latest March" is March 2026 if BPS publishes the regency values by 31 December 2026, else March 2025 (marked partly
blind). Ties in Q3-1 are broken by BPS code, ascending.
"""
from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_rules as rr  # noqa: E402

TARGET = rc.INPUTS / "target"
OLD_PAPUA = {"91": "91", "92": "91", "94": "94", "95": "94", "96": "94", "97": "94"}   # current -> pre-2024


def unlock() -> None:
    if os.environ.get("POVERTY_READ_HELD_OUT") != "yes":
        raise SystemExit("held-out data stay closed: set POVERTY_READ_HELD_OUT=yes only when the spec allows it")
    if not (rc.CHECKS / "M3-3-noise-floor.json").exists():
        raise SystemExit("the M3-3 noise floor must be frozen before any 2026 value is read")


def bps_get(var: int, year: int):
    """Fetch through revamp_bps with the guard lifted for this one call (the guard stays for everything else)."""
    import revamp_bps as rb
    saved = rc.HELD_OUT_TH
    try:
        rc.HELD_OUT_TH = 10_000
        return rb.data(var, year)
    finally:
        rc.HELD_OUT_TH = saved


def latest() -> int:
    """March 2026 if BPS's var 621 holds 2026 regency values published by the fallback date (the response's own
    last_update), else March 2025 once the fallback date has passed; before it, wait."""
    unlock()
    import revamp_bps as rb
    j = bps_get(621, 2026)
    have = sum(1 for c in rb.decode(j) if not str(c["vervar"]).endswith("00")) if j else 0
    published = str((j or {}).get("last_update", ""))[:10]
    today = date.today().isoformat()
    if have >= 500 and published <= rc.FALLBACK_DATE:
        year = 2026
    elif today > rc.FALLBACK_DATE:
        year = 2025
    else:
        raise SystemExit(f"March 2026 regency values not yet published ({have} cells); wait until "
                         f"{rc.FALLBACK_DATE} before falling back to March 2025")
    rc.write_json(TARGET / "latest.json", {"checked_utc": rc.utc_now(), "latest_march": year,
                                           "regency_cells_2026": have, "last_update_2026": published,
                                           "fallback_date": rc.FALLBACK_DATE, "partly_blind": year == 2025})
    rc.log(f"  latest March for regencies: {year}")
    return year


def regency_table(var: int, year: int) -> dict[str, float]:
    import revamp_bps as rb
    j = bps_get(var, year) if year >= rc.HELD_OUT_TH else rb.data(var, year)
    return {str(c["vervar"]): float(c["value"]) for c in rb.decode(j) if not str(c["vervar"]).endswith("00")}


def fetch() -> None:
    unlock()
    y = json.loads((TARGET / "latest.json").read_text())["latest_march"]
    for var in (619, 621, 622, 623, 624):
        for yr in range(2016, y + 1):
            regency_table(var, yr)
    import revamp_bps as rb
    for yr in range(2016, y + 1):
        rb.data(185, yr)
    rc.log(f"  regency vars 619 and 621-624, 2016-{y}, and province counts saved")


def score() -> None:
    unlock()
    import revamp_bps as rb
    y = json.loads((TARGET / "latest.json").read_text())["latest_march"]
    # Q3-3 (integrity) first
    gaps, rows, missing_years = [], [], []
    for yr in range(rc.Q3_3["first"], y + 1):
        reg = regency_table(619, yr)
        j = rb.data(185, yr)
        prov = {str(c["vervar"])[:2]: float(c["value"]) for c in rb.decode(j)
                if c["turtahun_label"].startswith("Semester 1") and c["turvar_label"] == "Jumlah"
                and str(c["vervar"]) != "9999"}
        if not prov:
            missing_years.append(yr)
            continue
        sums = defaultdict(float)
        for code, v in reg.items():
            p = code[:2] if yr >= 2024 else OLD_PAPUA.get(code[:2], code[:2])
            sums[p] += v
        for p, total in prov.items():
            if p in sums and total:
                g = (sums[p] - total) / total
                gaps.append(g)
                rows.append({"year": yr, "prov": p, "regency_sum": sums[p], "province": total, "gap": g})
    st = rr.UNDECIDABLE if missing_years else rr.q3_3_outcome(gaps)
    rc.record("Q3-3", "Regencies add up to provinces (integrity)", "var 619 summed by province against var 185, each "
              "March 2016 to the latest; 'Adds up' within +-2% in every province-year", st,
              value={"latest_march": y, "rows": rows, "max_abs_gap": max(map(abs, gaps)) if gaps else None,
                     "years_without_province_counts": missing_years})
    p0 = regency_table(621, y)
    poor = regency_table(619, y)
    r = rr.q3_1_outcome(p0, poor)
    rc.record("Q3-1", "Rate and count point to different regencies", "51 highest P0 against 51 most poor (ties by "
              "BPS code); 'Different places': at most 12 on both lists and the count list holds at least twice the "
              "poor; undecidable if more than 5 regencies lack either variable", r["status"],
              value={**r, "latest_march": y, "partly_blind": True})
    shares, shares34 = {}, {}
    for yr in range(rc.Q3_2["first"], y + 1):
        v = regency_table(621, yr)
        if len(v) < 500:
            continue
        shares[yr] = rr.between_share(v, {c: c[:2] for c in v})
        shares34[yr] = rr.between_share(v, {c: OLD_PAPUA.get(c[:2], c[:2]) for c in v})
    rc.record("Q3-2", "Which province explains most of the gaps?", "between-province share of the variance of "
              "regency P0, each March 2016 to the latest, 38 provinces; >= 0.6 every year 'most of it'",
              rr.q3_2_outcome(shares), value={"shares": shares, "sensitivity_34_provinces": shares34})
    pop = {c: poor[c] / p0[c] * 100 for c in p0 if c in poor and p0[c] > 0}
    order = sorted(poor, key=lambda c: (-poor[c], c))
    half, acc, picked = sum(poor.values()) / 2, 0.0, []
    for c in order:
        if acc >= half:
            break
        acc += poor[c]
        picked.append(c)
    rc.record("M3-1", "The fewest regencies that hold half the poor (measurement)", "population = count / P0 x 100",
              "Reported", value={"n": len(picked), "codes": picked,
                                 "population_share": sum(pop[c] for c in picked) / sum(pop.values())})
    noise = json.loads((rc.CHECKS / "M3-3-noise-floor.json").read_text())["floors"]
    prev = regency_table(621, y - 1)
    labels = {c: rr.t3_label(prev[c], p0[c], noise[c]["rmse"]) for c in p0 if c in prev and c in noise}
    rc.write_json(rc.INPUTS / "tool_changes.json", {"from": y - 1, "to": y, "labels": labels,
                                                    "rule": "T-3 (W-5), noise floor frozen before 2026"})
    rc.log("  Q3-3, Q3-1, Q3-2, M3-1 scored; the tool's change labels written")


def target() -> None:
    unlock()
    y = json.loads((TARGET / "latest.json").read_text())["latest_march"]
    TARGET.mkdir(parents=True, exist_ok=True)
    for yr in sorted({y, 2018}):
        v = regency_table(621, yr)
        with open(TARGET / f"regency_p0_{yr}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["code", "p0"])
            for c in sorted(v):
                w.writerow([c, v[c]])
    rc.log(f"  Part A target: March {y} ({len(v)} regencies) and March 2018 (Q8-S8)")


def q7_1(pdf: str) -> None:
    """Table 5.1 of the 2026 macro book (or its successor table for BPNT/Sembako), national urban-plus-rural column:
    the share of recipient households in spending deciles 1-4. Undecidable if the table changes form (no total row
    of 100, a new decile basis) or the edition is not out by the fallback date."""
    unlock()
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    lines = txt.split("\n")
    start = next((i for i, x in enumerate(lines) if re.search(r"(?i)tabel\s+5\.1\b", x)), None)
    if start is None:
        rc.record("Q7-1", "Sembako goes mostly to the poorest 40% by spending", "Table 5.1", rr.UNDECIDABLE,
                  why="Table 5.1 not found")
        return
    dec, total = {}, None
    for x in lines[start:start + 80]:
        m = re.match(r"^\s*(\d{1,2})\s+(.*)$", x)
        nums = re.findall(r"\d+,\d+", x)
        if m and 1 <= int(m.group(1)) <= 10 and nums:
            dec[int(m.group(1))] = [float(n.replace(",", ".")) for n in nums]
        if re.match(r"(?i)^\s*(jumlah|total)", x) and nums:
            total = [float(n.replace(",", ".")) for n in nums]
    if len(dec) != 10 or not total or abs(total[-1] - 100) > 0.05:
        rc.record("Q7-1", "Sembako goes mostly to the poorest 40% by spending", "Table 5.1", rr.UNDECIDABLE,
                  why="the table changed form (ten deciles and a total of 100 not found)", value={"rows": dec})
        return
    col = len(total) - 1                                   # the urban-plus-rural column is the last one
    share = sum(dec[d][col] for d in (1, 2, 3, 4))
    top = sum(dec[d][col] for d in (8, 9, 10))
    rc.record("Q7-1", "Sembako goes mostly to the poorest 40% by spending",
              "share of recipient households in Susenas spending deciles 1-4, national urban+rural column; >= 50% "
              "'Mostly the poorest 40%'", rr.q7_1_outcome(share), value={"deciles_1_4": share, "deciles_8_10": top},
              inputs=[rc.source_ref(Path(pdf))])


if __name__ == "__main__":
    step = sys.argv[1]
    rc.log(f"heldout {step}")
    {"latest": latest, "fetch": fetch, "score": score, "target": target}.get(step, lambda: q7_1(sys.argv[2]))()
