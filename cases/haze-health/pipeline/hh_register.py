"""The 2026 school-order register (spec G-7, Q8-1, PT-2, PT-3, PT-8): merge, validation, and the gate's arithmetic.

    python -I hh_register.py merge      # data/register/{sumatra,kalimantan-east}/orders.csv -> orders-2026.csv

The register is built by hand from public sources (spec decision 12: every province with an order, 2026 only),
extending the protection research's table; every row's dates rest on a quote found in a saved copy (SHA-256 in each
source's meta.txt). antaranews.com is never fetched; ASMC and BMKG are never read by robot.

merge() validates and writes the merged file; it computes nothing that answers G-7 or Q8-1. g7() and covered_days()
are the gate's and the check's arithmetic, run after the VM pull in the order of scoring (hh_score.py).

Readings applied here (each follows the spec's words; listed so an amendment can overrule any of them):
- an order belongs to every regency inside its area (a province-wide order to each regency of the province);
- for G-7 an order "has start and end dates" when both dates are evidenced (an order the issuer left open counts
  as closed once a later official notice gives its end); it counts against the regency when a date is missing,
  when the dates conflict (hand-set below, with reasons), when it is a per-school decision, or when it is a
  madrasah order (Kemenag, or levels MI/MTs/MA only);
- an order shortened or revoked by a later official order is not a conflict: its end is the day before the
  resumption that order sets;
- for Q8-1 an order covers a regency's day when it is remote learning or closure (PJJ, BDR, libur), its dates are
  closed, it covers the whole regency (province, regency), and its levels include SD and SMP, or its levels are
  unstated and its issuer is the regency's or city's own authority (whose remit under SE 20/2026 is PAUD-SMP).
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402

PARTS = ("sumatra", "kalimantan-east")
HEADER = ("order_id,province,bps_prov_code,area_level,regency,bps_code,kecamatan,issuer,issuer_level,number,"
          "date_issued,start_date,end_date,end_open,levels,mode,trigger_stated,source_slug,source_url,publisher,"
          "published_date,quote_start,quote_end,quote_other,conflicts,notes").split(",")
AREA = {"province", "regency", "kecamatan", "school"}
ISSUER = {"governor", "province_dinas", "regent_mayor", "regency_dinas", "kemenag", "school", "other"}
MODES = {"PJJ", "BDR", "libur", "terbatas", "jam_pendek"}
LEVELS = {"PAUD", "TK", "SD", "SMP", "SMA", "SMK", "SLB", "MI", "MTs", "MA", "all"}
MADRASAH = {"MI", "MTs", "MA"}
REGENCY_ISSUERS = {"regent_mayor", "regency_dinas"}

# Hand-set while merging (30 October 2026): rows whose own sources disagree on a date (G-7: "conflicting dates
# count against it"). Rows whose conflicts note concerns only counts or the mode, or an order cut short by a later
# official order (end evidenced), are not listed.
DATE_CONFLICTS = {
    "RIAU-PLW-01": "the same SE is reported for 10 kecamatan with an end, and for all schools 'hingga kondisi kabut "
                   "asap hilang'",
    "KALBAR-SGU-04": "'hingga 14 September' against the regent's letter returning pupils on 14 September",
    "KALBAR-SNT-00": "the source pairs 14 August with 'Kamis'; 14 August 2026 is a Friday",
    "KALTENG-KOTIM-01": "Kemendikdasmen lists PJJ by 22 August; the press reports normal classes with a later start",
    "KALTIM-KBR-01": "regent's letter 27 August-2 September; education head 26 August-11 September",
    "KALTIM-KBR-02": "letter ends 12 September; education head 11 September",
    "KALTIM-SMD-02": "the report's 'Kamis ... 12 Oktober' (12 October is a Monday)",
}
NOT_DATE_CONFLICTS = {
    "SUMUT-PROV-01": "shortened by the provincial office's 20 October notice (face-to-face from 21 October)",
    "RIAU-MRT-04": "ended by the letter of 20 October (face-to-face from 21 October); only the extension count differs",
    "RIAU-RHU-01": "shortened by SE of 27 August (face-to-face from 28 August)",
    "RIAU-BKS-01": "shortened by SE 1221 of 27 August (face-to-face from 28 August)",
    "JAMBI-KJB-03": "an official's expectation, overtaken by SE 25 (PJJ 3-4 September)",
    "SUMSEL-OI-02": "revoked on 26 October (face-to-face from 28 October)",
    "KALBAR-PTK-02": "resolved: two orders (from 10 August and from 24 August)",
    "MALUKU-PROV-01": "mode only (closure or PJJ; both count as remote or closure)",
}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for a, b in [("“", '"'), ("”", '"'), ("„", '"'), ("‘", "'"), ("’", "'"), ("–", "-"), ("—", "-"),
                 ("−", "-"), (" ", " "), ("​", ""), ("﻿", ""), ("­", "")]:
        s = s.replace(a, b)
    return " ".join(s.split())


def _found(q: str, text: str) -> bool:
    pos = 0
    for seg in [_norm(x) for x in re.split(r"\s*…\s*", q) if _norm(x)]:
        k = text.find(seg, pos)
        if k < 0:
            return False
        pos = k + len(seg)
    return True


def _iso(s: str) -> date | None:
    s = (s or "").strip()
    return date.fromisoformat(s) if s else None


def regencies() -> dict[str, dict]:
    return {r["bps_code"]: r for r in c.read_csv(c.REGISTER / "tools" / "regencies.csv")}


def validate(rows: list[dict], part: str) -> dict:
    """Schema, codes, dates and evidence of one part; returns counts and the list of problems."""
    src = c.REGISTER / part / "sources"
    provs = {r["province"]: r["bps_prov_code"] for r in c.provinces()}
    regs = regencies()
    problems, texts = [], {}
    ids = set()
    n_quotes = n_xref = 0
    for r in rows:
        oid = r["order_id"]
        if oid in ids:
            problems.append((oid, "duplicate order_id"))
        ids.add(oid)
        if provs.get(r["province"]) != r["bps_prov_code"]:
            problems.append((oid, f"province/code {r['province']}/{r['bps_prov_code']}"))
        if r["area_level"] not in AREA:
            problems.append((oid, f"area_level {r['area_level']}"))
        if r["area_level"] != "province":
            g = regs.get(r["bps_code"])
            if g is None or g["bps_prov_code"] != r["bps_prov_code"]:
                problems.append((oid, f"bps_code {r['bps_code']}"))
        elif r["bps_code"]:
            problems.append((oid, "province-wide order with a regency code"))
        if r["issuer_level"] not in ISSUER:
            problems.append((oid, f"issuer_level {r['issuer_level']}"))
        if r["mode"] not in MODES:
            problems.append((oid, f"mode {r['mode']}"))
        lv = [x for x in r["levels"].split(";") if x]
        if any(x not in LEVELS for x in lv):
            problems.append((oid, f"levels {r['levels']}"))
        try:
            a, b = _iso(r["start_date"]), _iso(r["end_date"])
            if a and b and a > b:
                problems.append((oid, "start after end"))
            if (a and a.year != 2026) or (b and b.year != 2026):
                problems.append((oid, "date outside 2026"))
        except ValueError as e:
            problems.append((oid, f"date {e}"))
        if r["end_open"] not in ("yes", "no", ""):
            problems.append((oid, f"end_open {r['end_open']}"))
        for u in (r["source_url"],):
            if any(h in u.lower() for h in c.NEVER_FETCH + c.BY_HAND_ONLY):
                problems.append((oid, f"forbidden source {u}"))
        slug = r["source_slug"]
        meta = src / slug / "meta.txt"
        if not meta.exists() or "sha256:" not in meta.read_text():
            problems.append((oid, f"no saved copy with SHA-256: {slug}"))
        for col in ("quote_start", "quote_end", "quote_other"):
            q = r[col].strip()
            if not q:
                continue
            t = texts.setdefault(slug, _norm((src / slug / "text.txt").read_text(errors="replace"))
                                 if (src / slug / "text.txt").exists() else "")
            n_quotes += 1
            if not _found(q, t):
                problems.append((oid, f"{col} not in {slug}"))
        # cross-source quotes in notes/conflicts: [slug] "quote" (Sumatra) and per slug: «quote» (Kalimantan)
        for col in ("notes", "conflicts"):
            cell = r[col] or ""
            pairs = re.findall(r"\[([a-z0-9][a-z0-9-]*)\]\s*\"(.+?)\"", cell) + \
                re.findall(r"per ([a-z0-9][a-z0-9-]*): «(.+?)»", cell)
            for s2, q in pairs:
                t = texts.setdefault(s2, _norm((src / s2 / "text.txt").read_text(errors="replace"))
                                     if (src / s2 / "text.txt").exists() else "")
                n_xref += 1
                if not _found(q, t):
                    problems.append((oid, f"cross-source quote not in {s2}"))
    return {"rows": len(rows), "quotes_checked": n_quotes, "cross_source_quotes_checked": n_xref,
            "problems": problems}


def merge() -> int:
    c.setup_log("register_merge")
    out, report = [], {}
    for part in PARTS:
        p = c.REGISTER / part / "orders.csv"
        rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
        assert list(rows[0].keys()) == HEADER, f"{part}: header differs"
        v = validate(rows, part)
        report[part] = {**v, "csv_sha256": c.sha256_file(p)}
        c.log(f"  {part}: {v['rows']} rows, {v['quotes_checked']} quotes and {v['cross_source_quotes_checked']} "
              f"cross-source quotes checked, {len(v['problems'])} problems")
        for pr in v["problems"][:20]:
            c.log("    ", *pr)
        for r in rows:
            lv = [x for x in r["levels"].split(";") if x]
            r2 = {"part": part, **r,
                  "levels_norm": ";".join(lv) if lv and lv != ["all"] else "unstated",
                  "dates_conflict": "yes" if r["order_id"] in DATE_CONFLICTS else "no",
                  "dates_conflict_reason": DATE_CONFLICTS.get(r["order_id"], "")}
            out.append(r2)
    ids = [r["order_id"] for r in out]
    assert len(ids) == len(set(ids)), "order ids repeat across parts"
    unknown = sorted(set(DATE_CONFLICTS) - set(ids))
    assert not unknown, unknown
    dest = c.REGISTER / "orders-2026.csv"
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    sources = {}
    for part in PARTS:
        for meta in sorted((c.REGISTER / part / "sources").glob("*/meta.txt")):
            m = dict(l.split(": ", 1) for l in meta.read_text().splitlines() if ": " in l)
            sources[f"{part}/{meta.parent.name}"] = {k: m.get(k) for k in ("url", "accessed_utc", "http", "sha256",
                                                                            "bytes")}
    c.add_to_manifest(c.REGISTER, dest.name, "merged from the two hand-built parts (hh_register.py merge)",
                      rows=len(out), parts={k: {kk: vv for kk, vv in v.items() if kk != "problems"}
                                            for k, v in report.items()},
                      problems=sum(len(v["problems"]) for v in report.values()),
                      date_conflicts_hand_set=DATE_CONFLICTS,
                      not_date_conflicts=NOT_DATE_CONFLICTS)
    c.manifest_meta(c.REGISTER, dataset="2026 school-mode orders (smoke), hand-built from public sources",
                    scope="every province with an order, 2026 only (spec decision 12)", n_sources=len(sources),
                    sources=sources,
                    rules="antaranews.com never fetched; ASMC and BMKG never read by robot; no accounts")
    by_prov = defaultdict(int)
    for r in out:
        by_prov[r["province"]] += 1
    c.log(f"register: {len(out)} rows from {len(sources)} saved sources; by province {dict(by_prov)}")
    return c.OK if not any(v["problems"] for v in report.values()) else c.ERROR


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G-7 and Q8-1's coverage (run in the order of scoring, after the VM pull)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
def order_regencies(o: dict, prov_regs: dict[str, list[str]]) -> list[str]:
    if o["area_level"] == "province":
        return list(prov_regs.get(o["bps_prov_code"], []))
    return [o["bps_code"]] if o.get("bps_code") else []


def is_madrasah(o: dict) -> bool:
    lv = {x for x in o["levels"].split(";") if x}
    return o["issuer_level"] == "kemenag" or (bool(lv) and lv <= MADRASAH)


def closed_dates(o: dict) -> bool:
    """Counts for G-7: both dates evidenced, no conflicting dates, not a per-school decision, not madrasah."""
    return bool(o["start_date"] and o["end_date"]) and o.get("dates_conflict", "no") != "yes" \
        and o["area_level"] != "school" and not is_madrasah(o)


def g7(orders: list[dict], prov_regs: dict[str, list[str]]) -> dict:
    per = defaultdict(lambda: [0, 0])                      # regency -> [orders, orders with closed dates]
    for o in orders:
        for r in order_regencies(o, prov_regs):
            per[r][0] += 1
            per[r][1] += closed_dates(o)
    qual = sorted(r for r, (n, k) in per.items() if n and k / n >= c.G7["order_share"])
    n_any = len(per)
    share = len(qual) / n_any if n_any else 0.0
    usable = n_any > 0 and share >= c.G7["regency_share"] and len(qual) >= c.G7["min_regencies"]
    return {"status": "usable" if usable else "not usable", "regencies_with_any_order": n_any,
            "qualifying": qual, "n_qualifying": len(qual), "share_qualifying": share,
            "per_regency": {r: {"orders": n, "closed": k} for r, (n, k) in sorted(per.items())}}


def covers_paud_smp(o: dict) -> bool:
    if o["mode"] not in c.Q81["remote_modes"]:
        return False
    lv = {x for x in o["levels"].split(";") if x and x != "all"}
    if lv:
        return set(c.Q81["levels_needed"]) <= lv
    return o["issuer_level"] in REGENCY_ISSUERS


def covered_days(orders: list[dict], prov_regs: dict[str, list[str]], start: date, end: date) -> dict[str, set]:
    """Regency -> the days a PAUD-SMP remote-learning or closure order with closed dates covered."""
    out: dict[str, set] = defaultdict(set)
    for o in orders:
        if not closed_dates(o) or o["area_level"] not in ("province", "regency") or not covers_paud_smp(o):
            continue
        a, b = max(_iso(o["start_date"]), start), min(_iso(o["end_date"]), end)
        for r in order_regencies(o, prov_regs):
            d = a
            while d <= b:
                out[r].add(d)
                d += timedelta(1)
    return out


def first_order_day(orders: list[dict], prov_regs: dict[str, list[str]]) -> dict[str, list[tuple[date, date]]]:
    """Regency -> sorted closed intervals of PAUD-SMP remote or closure orders (PT-2's timing)."""
    out: dict[str, list] = defaultdict(list)
    for o in orders:
        if closed_dates(o) and o["area_level"] in ("province", "regency") and covers_paud_smp(o):
            for r in order_regencies(o, prov_regs):
                out[r].append((_iso(o["start_date"]), _iso(o["end_date"])))
    return {r: sorted(v) for r, v in out.items()}


def load() -> list[dict]:
    return list(csv.DictReader(open(c.REGISTER / "orders-2026.csv", newline="", encoding="utf-8")))


def province_regencies() -> dict[str, list[str]]:
    out: dict[str, list] = defaultdict(list)
    for code, r in regencies().items():
        out[r["bps_prov_code"]].append(code)
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["merge"]:
        c.main_guard(merge)
    print(__doc__)
