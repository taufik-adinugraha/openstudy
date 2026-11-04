#!/usr/bin/env python3
"""Why does an electric car use so much less energy? Measured, not said.

Plan and pass marks: docs/energy-transition/efficiency-proof.md, written and committed before any of this ran. Uses only the
standard library. Reads the EPA's records in data/raw/efficiency/epa/ (git-ignored; see SOURCES for where each came from) and
car.json for the Indonesian side, and writes web/src/data/efficiency.json.

Two gates stop the run, because nothing after them could be believed: the code must reproduce Oak Ridge's published Nissan Leaf
values from the 2012 list, and the rule for reading electric units must agree with the EPA's own figures. A check that misses its
pass mark does not stop the run: it is written down as failed, and the page has to say so.
"""
from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import re
import statistics as st
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/efficiency/epa"
CAR = ROOT / "web/src/data/car.json"
OUT = ROOT / "web/src/data/efficiency.json"

KWH_GAL = 33.705        # the EPA's own: how an MPGe is defined
MI_KM = 1.609344
LBF_N = 4.4482216152605
LB_KG = 0.45359237
MPH_MS = 0.44704
L_GAL = 3.785411784

FE_ZIP = "vehicles.csv.zip"
TCL = {2024: "24-testcar-2025-05.xlsx", 2025: "25-testcar-2026-01-21.xlsx", 2026: "26-testcar-2026-01-21.xlsx"}
TCL12, TCL13 = "12tstcar.csv", "13tstcar.csv"
CYCLES = {"city": "uddscol.txt", "highway": "hwycol.txt", "hot": "sc03col.txt"}
PLAIN_FUEL = {"Regular Gasoline", "Midgrade Gasoline", "Premium Gasoline"}
HAND_TWINS = [("Fiat", "500e", "500"), ("Ford", "F-150 Lightning", "F150")]   # the EPA's names differ only by the electric suffix

def norm(s: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower().replace("”", " inch ").replace('"', " inch ").replace("''", " inch ")).strip()


def num(s) -> float | None:
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def med(xs: list[float]) -> float:
    return st.median(xs)


def pct(xs: list[float], p: float) -> float:
    s = sorted(xs)
    i = (len(s) - 1) * p
    lo, hi = int(i), min(int(i) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ── the records ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def xlsx_rows(path: Path):
    z = zipfile.ZipFile(path)
    strings = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf8"), flags=re.S)]
    sheet = z.read("xl/worksheets/sheet1.xml").decode("utf8")

    def col(c: str) -> int:
        n = 0
        for ch in c:
            n = n * 26 + ord(ch) - 64
        return n - 1
    head = None
    for r in re.finditer(r"<row[^>]*>(.*?)</row>", sheet, flags=re.S):
        vals = {}
        for m in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r.group(1), flags=re.S):
            v = re.search(r"<v>(.*?)</v>", m.group(3) or "")
            if v:
                vals[col(m.group(1))] = strings[int(v.group(1))] if 't="s"' in m.group(2) else html.unescape(v.group(1))
        if head is None:
            head = {i: vals[i].strip() for i in vals}
            continue
        yield {head[i]: vals.get(i) for i in head}


def load_fe() -> list[dict]:
    z = zipfile.ZipFile(RAW / FE_ZIP)
    return list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin-1")))


def trace(name: str) -> list[float]:
    out = []
    for line in (RAW / name).read_text().splitlines()[2:]:
        p = line.split("\t")
        if len(p) >= 2 and p[0].strip():
            out.append(float(p[1]))
    return out


def road(v_mph: list[float], a: float, b: float, c: float, etw_lb: float) -> dict:
    """Thomas's equations 1 to 4 over a speed trace, per km: what drag took, what the brakes took, what the wheels had to deliver."""
    m = etw_lb * LB_KG
    pt = d = br = dist = 0.0
    for i in range(len(v_mph) - 1):
        v0, v1 = v_mph[i] * MPH_MS, v_mph[i + 1] * MPH_MS
        vm = (v0 + v1) / 2
        mph = vm / MPH_MS
        fd = (a + b * mph + c * mph * mph) * LBF_N if vm > 0 else 0.0
        f = fd + m * (v1 - v0)
        ds = vm
        dist += ds
        d += fd * ds
        if f > 0:
            pt += f * ds
        else:
            br += -f * ds
    per = lambda j: j / dist / 36.0   # joules per metre to kWh per 100 km
    return {"wheels": per(pt), "drag": per(d), "brakes": per(br), "km": dist / 1000}


def kwh100_petrol(mpg: float) -> float:
    return KWH_GAL / mpg * 100 / MI_KM


def kwh100_from_ev(v: float) -> float:
    """The list labels every electric result MPG, but makers report either MPGe or kWh per 100 miles. Above 60 is MPGe."""
    per100mi = 100 * KWH_GAL / v if v > 60 else v
    return per100mi / MI_KM


CITY = {"Federal fuel 2-day exhaust (w/can load)", "Federal fuel 3-day exhaust", "CVS 75 and later (w/o can. load)", "Charge Depleting UDDS"}
HIGHWAY = {"HWFE", "Charge Depleting Highway"}
HOT = {"SC03", "Charge Depleting SC03"}


def kind_of_test(p: str | None) -> str | None:
    return "city" if p in CITY else "highway" if p in HIGHWAY else "hot" if p in HOT else None


# ── the gates ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def wheel_share(r: dict, cyc: dict, k: str) -> float:
    return road(cyc[k], r["a"], r["b"], r["c"], r["etw_lb"])["wheels"] / r[k]


def gate_leaf(cyc: dict) -> dict:
    """Thomas's Appendix B: the 2012 Leaf needs 5,762 kJ at the wheels over the 11.99 km city test. Within 2%, or the code is wrong."""
    rows = list(csv.DictReader(io.StringIO((RAW / TCL12).read_text(encoding="latin-1"))))
    r = next(x for x in rows if "leaf" in norm(x.get("Represented Test Veh Model")) and kind_of_test(x.get("Test Procedure Description")) == "city")
    rd = road(cyc["city"], num(r["Target Coef A (lbf)"]), num(r["Target Coef B (lbf/mph)"]), num(r["Target Coef C (lbf/mph**2)"]), num(r["Equivalent Test Weight (lbs.)"]))
    want = 5762 / 3600 / 11.99 * 100
    return {"car": "2012 Nissan Leaf", "wheels_kwh": rd["wheels"], "want_kwh": want, "off": rd["wheels"] / want - 1, "brake_of_wheels": rd["brakes"] / rd["wheels"], "pass": abs(rd["wheels"] / want - 1) <= 0.02}


def gate_old_petrol(fe: list[dict], cyc: dict) -> dict:
    """On the 2012 and 2013 lists, the median plain petrol share must sit inside Thomas's published ranges for model year 2013."""
    conf: dict = {}
    fam, exact = kind_index(fe, 2011, 2014)
    for name in (TCL12, TCL13):
        for r in csv.DictReader(io.StringIO((RAW / name).read_text(encoding="latin-1"))):
            kind = kind_of_test(r.get("Test Procedure Description"))
            if kind not in ("city", "highway") or r.get("Test Fuel Type Description") not in ("Tier 2 Cert Gasoline", "Tier 2 Cert Gasoline"):
                continue
            if (r.get("Analytically Derived FE?") or "").strip().upper().startswith("Y") or (r.get("Police - Emergency Vehicle?") or "").strip().upper().startswith("Y"):
                continue
            a, b, c, etw, v = (num(r.get(k)) for k in ("Target Coef A (lbf)", "Target Coef B (lbf/mph)", "Target Coef C (lbf/mph**2)", "Equivalent Test Weight (lbs.)", "RND_ADJ_FE"))
            if None in (a, b, c, etw, v) or v <= 0 or etw <= 0:
                continue
            if classify(fam, exact, norm(r.get("Represented Test Veh Make")), norm(r.get("Represented Test Veh Model")), num(r.get("Test Veh Displacement (L)")) or 0) != "petrol":
                continue
            d = conf.setdefault((norm(r.get("Represented Test Veh Make")), norm(r.get("Represented Test Veh Model")), etw, a, b, c), {"a": a, "b": b, "c": c, "etw_lb": etw, "tests": defaultdict(list)})
            d["tests"][kind].append(kwh100_petrol(v))
    city, hw = [], []
    for d in conf.values():
        for k, out in (("city", city), ("highway", hw)):
            if d["tests"].get(k):
                out.append(road(cyc[k], d["a"], d["b"], d["c"], d["etw_lb"])["wheels"] / med(d["tests"][k]))
    mc, mh = med(city), med(hw)
    return {"years": "2012 and 2013", "n_city": len(city), "n_highway": len(hw), "city": mc, "highway": mh, "want_city": [0.154, 0.204], "want_highway": [0.238, 0.308],
            "pass": 0.154 <= mc <= 0.204 and 0.238 <= mh <= 0.308}


# ── the twins ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def twins(fe: list[dict]) -> list[dict]:
    ev, pet = defaultdict(list), defaultdict(list)
    for v in fe:
        y = int(v["year"])
        if y < 2012:
            continue
        if v["atvType"] == "EV" and num(v["combE"]):
            ev[(v["make"], v["baseModel"], y)].append(v)
        elif v["fuelType1"] in PLAIN_FUEL and v["atvType"] in ("", "FFV") and num(v["comb08"]):
            pet[(v["make"], v["baseModel"], y)].append(v)
    fam = defaultdict(list)
    for (mk, bm, y) in ev:
        if (mk, bm, y) in pet:
            fam[(mk, bm, bm)].append(y)
    for mk, e, p in HAND_TWINS:
        ys = [y for (m, b, y) in ev if m == mk and b == e and (mk, p, y) in pet]
        if ys:
            fam[(mk, e, p)].extend(ys)
    out = []
    for (mk, e, p), ys in sorted(fam.items()):
        y = max(ys)
        evs, pts = ev[(mk, e, y)], pet[(mk, p, y)]
        ev_k = lambda v: num(v["combE"]) / MI_KM
        pt_k = lambda v: kwh100_petrol(num(v["comb08U"]) or num(v["comb08"]))
        worst_ev = max(evs, key=ev_k)         # the thirstiest electric version
        best_pet = min(pts, key=pt_k)         # against the thriftiest petrol version
        out.append({"make": mk, "model": p if p == e else e, "petrol_base": p, "year": y,
                    "ev_name": worst_ev["model"], "petrol_name": best_pet["model"], "petrol_engine": f"{best_pet['displ']} L",
                    "ev_kwh": ev_k(worst_ev), "petrol_kwh": pt_k(best_pet), "ratio": pt_k(best_pet) / ev_k(worst_ev),
                    "ev_city": num(worst_ev["cityE"]) / MI_KM, "petrol_city": kwh100_petrol(num(best_pet["city08U"]) or num(best_pet["city08"])),
                    "ev_highway": num(worst_ev["highwayE"]) / MI_KM, "petrol_highway": kwh100_petrol(num(best_pet["highway08U"]) or num(best_pet["highway08"])),
                    "ev_versions": len(evs), "petrol_versions": len(pts),
                    "typical_ratio": med([pt_k(v) for v in pts]) / med([ev_k(v) for v in evs]),
                    "ids": [best_pet["id"], worst_ev["id"]]})
    return sorted(out, key=lambda t: -t["ratio"])


NEAR_TWINS = [("BMW", "i4", "4 Series"), ("BMW", "i5", "5 Series"), ("BMW", "i7", "7 Series"), ("Audi", "SQ8 e-tron", "SQ8")]


def near_twins(fe: list[dict]) -> list[dict]:
    """Close names the rule leaves out, worked out the same hard way. Reported beside the result; they decide nothing."""
    out = []
    for mk, e, p in NEAR_TWINS:
        best = None
        for y in sorted({int(v["year"]) for v in fe if v["make"] == mk and v["baseModel"] == e}, reverse=True):
            evs = [num(v["combE"]) / MI_KM for v in fe if v["make"] == mk and v["baseModel"] == e and int(v["year"]) == y and v["atvType"] == "EV" and num(v["combE"])]
            pts = [kwh100_petrol(num(v["comb08U"]) or num(v["comb08"])) for v in fe if v["make"] == mk and v["baseModel"] == p and int(v["year"]) == y and v["fuelType1"] in PLAIN_FUEL and v["atvType"] in ("", "FFV") and num(v["comb08"])]
            if evs and pts:
                best = {"make": mk, "ev": e, "petrol": p, "year": y, "ratio": min(pts) / max(evs)}
                break
        if best:
            out.append(best)
    return out


def extremes(fe: list[dict], year: int) -> dict:
    evs = [v for v in fe if int(v["year"]) == year and v["atvType"] == "EV" and num(v["combE"])]
    pts = [v for v in fe if int(v["year"]) == year and v["fuelType1"] in PLAIN_FUEL and v["atvType"] in ("", "FFV") and num(v["comb08"])]
    he = max(evs, key=lambda v: num(v["combE"]))
    tp = min(pts, key=lambda v: kwh100_petrol(num(v["comb08U"]) or num(v["comb08"])))
    return {"year": year, "n_ev": len(evs), "n_petrol": len(pts),
            "hungriest_ev": f"{he['make']} {he['model']}", "hungriest_ev_kwh": num(he["combE"]) / MI_KM, "hungriest_ev_id": he["id"],
            "thriftiest_petrol": f"{tp['make']} {tp['model']}", "thriftiest_petrol_kwh": kwh100_petrol(num(tp["comb08U"]) or num(tp["comb08"])), "thriftiest_petrol_id": tp["id"],
            "median_ev": med([num(v["combE"]) / MI_KM for v in evs]), "median_petrol": med([kwh100_petrol(num(v["comb08U"]) or num(v["comb08"])) for v in pts])}


# ── the tests ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

JOIN_NEXT = re.compile(r"^(?:[a-z]{1,2})$")


def family(make: str, model: str) -> str:
    """A model's family for matching: the make dropped, short letter groups joined to what follows (cx 5, cr v, f 150, c 43)."""
    t = model.split()
    for w in make.split():
        if t and t[0] == w:
            t = t[1:]
    out: list[str] = []
    i = 0
    while i < len(t):
        if JOIN_NEXT.match(t[i]) and i + 1 < len(t):
            out.append(t[i] + t[i + 1])
            i += 2
        else:
            out.append(t[i])
            i += 1
    if not out:
        return ""
    return " ".join(out[:2]) if out[0] in {"amg", "new", "grand", "range", "model", "john", "land"} and len(out) > 1 else out[0]


def kind_index(fe: list[dict], y0: int, y1: int) -> tuple[dict, dict]:
    fam: dict = defaultdict(set)
    exact: dict = defaultdict(set)
    for v in fe:
        if y0 <= int(v["year"]) <= y1:
            mk, md = norm(v["make"]), norm(v["model"])
            exact[(mk, md)].add(v["atvType"])
            fam[(mk, family(mk, md), round(num(v["displ"]) or 0, 1))].add(v["atvType"])
    return fam, exact


def sort_kinds(k: set) -> str | None:
    if "Plug-in Hybrid" in k and not k - {"Plug-in Hybrid"}:
        return "plug-in"
    if "Hybrid" in k and not k - {"Hybrid"}:
        return "hybrid"
    if k <= {"", "FFV"}:
        return "petrol"
    if k <= {"Diesel", "EV", "FCV", "CNG", "Bifuel (CNG)", "Bifuel (LPG)"}:
        return "other"
    return None   # both a plain and a hybrid version at this name and engine size: ambiguous, left out


def classify(fam: dict, exact: dict, make: str, model: str, disp: float) -> str | None:
    words = set(model.split())
    if words & {"phev", "plug", "plugin"}:
        return "plug-in"
    if words & {"hybrid", "hev", "mhev"}:
        return "hybrid"
    k = exact.get((make, model))
    if k:
        return sort_kinds(k)
    k = fam.get((make, family(make, model), round(disp, 1)))
    return sort_kinds(k) if k else None


def ev_lab(fe: list[dict]) -> dict:
    """The EPA's unadjusted lab figures for every electric version since 2024, by make: city and highway, kWh per 100 km from the wall."""
    out: dict = defaultdict(list)
    for v in fe:
        c, h = num(v["UCity"]), num(v["UHighway"])
        if v["atvType"] == "EV" and int(v["year"]) >= 2024 and c and h:
            mk, md = norm(v["make"]), norm(v["model"])
            out[mk].append({"id": v["id"], "model": md, "flat": md.replace(" ", ""), "words": set(md.split()), "city": kwh100_from_ev(c), "highway": kwh100_from_ev(h), "year": v["year"], "name": f"{v['make']} {v['model']}"})
    return out


def lab_for(lab: dict, make: str, model: str) -> dict | None:
    """Exact name; then the versions sharing the most words with the test's name. Versions that fit equally must agree within 10%."""
    rows = lab.get(make, [])
    if not rows:
        return None
    flat = model.replace(" ", "")
    hits = [r for r in rows if r["flat"] == flat]
    if not hits:
        w = set(model.split()) - set(make.split())
        best = 0.0
        for r in rows:
            j = len(w & r["words"]) / len(w | r["words"]) if w | r["words"] else 0
            if j > best + 1e-9:
                best, hits = j, [r]
            elif abs(j - best) <= 1e-9 and j > 0:
                hits.append(r)
        if best < 0.5:
            return None
    c, h = [r["city"] for r in hits], [r["highway"] for r in hits]
    if max(c) / min(c) > 1.10 or max(h) / min(h) > 1.10:
        return None
    return {"city": med(c), "highway": med(h), "names": sorted({r["name"] for r in hits})[:3]}


def load_tests(fe: list[dict]) -> tuple[list[dict], dict]:
    fam, exact = kind_index(fe, 2023, 2027)
    lab = ev_lab(fe)
    conf = {}
    seen = Counter()
    for year, name in TCL.items():
        for r in xlsx_rows(RAW / name):
            seen["rows"] += 1
            kind = kind_of_test(r.get("Test Procedure Description"))
            if not kind:
                continue
            if (r.get("Analytically Derived FE?") or "").strip().upper().startswith("Y") or (r.get("Police - Emergency Vehicle?") or "").strip().upper().startswith("Y"):
                seen["derived or police"] += 1
                continue
            a, b, c, etw, v = (num(r.get(k)) for k in ("Target Coef A (lbf)", "Target Coef B (lbf/mph)", "Target Coef C (lbf/mph**2)", "Equivalent Test Weight (lbs.)", "RND_ADJ_FE"))
            if None in (a, b, c, etw) or etw <= 0:
                seen["incomplete"] += 1
                continue
            fuel = r.get("Test Fuel Type Description")
            make, model = norm(r.get("Represented Test Veh Make")), norm(r.get("Represented Test Veh Model"))
            if make.isdigit():
                make = norm(r.get("Vehicle Manufacturer Name")).split(" ")[0]
                model = re.sub(rf"^(?:{make} )", "", model)
            disp = num(r.get("Test Veh Displacement (L)")) or 0
            if fuel == "Electricity":
                if 0.05 < disp < 99:
                    seen["plug-in on electricity"] += 1
                    continue
                g = "electric"
            elif fuel == "Tier 2 Cert Gasoline":
                g = classify(fam, exact, make, model, disp)
                if g is None:
                    seen["name not matched or ambiguous"] += 1
                    continue
                if g not in ("petrol", "hybrid"):
                    seen["plug-in, diesel or other"] += 1
                    continue
                if not v or v <= 0:
                    seen["no result"] += 1
                    continue
            else:
                seen["other fuels"] += 1
                continue
            key = (g, make, model, etw, a, b, c)
            d = conf.setdefault(key, {"group": g, "make": make, "model": model, "name": f"{r.get('Represented Test Veh Make')} {r.get('Represented Test Veh Model')}", "etw_lb": etw,
                                      "a": a, "b": b, "c": c, "hp": num(r.get("Rated Horsepower")), "tests": defaultdict(list), "listed": defaultdict(list)})
            if g == "electric":
                if v and v > 0:
                    d["listed"][kind].append(kwh100_from_ev(v))
            else:
                d["tests"][kind].append(kwh100_petrol(v))
            seen["used"] += 1
    out = []
    unit = {"compared": 0, "agree": 0}
    for d in conf.values():
        t, listed = d.pop("tests"), d.pop("listed")
        if d["group"] == "electric":
            m = lab_for(lab, d["make"], d["model"])
            if not m:
                seen["electric with no clear lab figure"] += 1
                continue
            d["city"], d["highway"], d["lab_names"] = m["city"], m["highway"], m["names"]
            # the heat test only where this maker's city row is shown to be the lab value (amendment A4)
            if listed.get("city"):
                unit["compared"] += 1
                good = abs(med(listed["city"]) / m["city"] - 1) <= 0.05
                unit["agree"] += good
                if good and listed.get("hot"):
                    d["hot"] = med(listed["hot"])
        else:
            for k, xs in t.items():
                d[k] = med(xs)
        out.append(d)
    seen["electric city rows against the lab figure"] = f"{unit['agree']} of {unit['compared']} within 5%"
    return out, dict(seen)


def summary(values: list[float]) -> dict:
    return {"n": len(values), "median": med(values), "p5": pct(values, 0.05), "p95": pct(values, 0.95), "min": min(values), "max": max(values)} if values else {"n": 0}


def wheels(records: list[dict], cyc: dict) -> dict:
    out = {}
    for g in ("petrol", "hybrid", "electric"):
        out[g] = {}
        for k in ("city", "highway"):
            rows = [r for r in records if r["group"] == g and r.get(k)]
            sh, dr, br, ins, rd = [], [], [], [], []
            for r in rows:
                x = road(cyc[k], r["a"], r["b"], r["c"], r["etw_lb"])
                sh.append(x["wheels"] / r[k])
                dr.append(x["drag"] / r[k])
                br.append(x["brakes"] / r[k])
                ins.append(r[k])
                rd.append(x["drag"])
            out[g][k] = {"wheels_share": summary(sh), "drag_share": summary(dr), "brake_share": summary(br), "used_kwh": summary(ins), "road_kwh": summary(rd),
                         "brake_of_wheels": med([b / s for b, s in zip(br, sh)]) if sh else None,
                         "hist": hist(sh)}
    return out


def hist(xs: list[float], step: float = 0.05, top: float = 1.2) -> list[int]:
    bins = [0] * int(round(top / step))
    for x in xs:
        bins[min(len(bins) - 1, int(x / step))] += 1
    return bins


def traffic(records: list[dict]) -> dict:
    out = {}
    for g in ("petrol", "hybrid", "electric"):
        rows = [r for r in records if r["group"] == g and r.get("city") and r.get("highway")]
        worse = sum(r["city"] > r["highway"] for r in rows)
        out[g] = {"n": len(rows), "city_worse": worse, "share_city_worse": worse / len(rows) if rows else None, "share_city_better": 1 - worse / len(rows) if rows else None,
                  "median_city_over_highway": med([r["city"] / r["highway"] for r in rows]) if rows else None,
                  "median_city": med([r["city"] for r in rows]) if rows else None, "median_highway": med([r["highway"] for r in rows]) if rows else None}
    return out


def hot(records: list[dict], cyc: dict) -> dict:
    evs = [r for r in records if r["group"] == "electric" and r.get("hot")]
    if len(evs) < 3:
        return {"n_electric": len(evs), "ratio": None}
    w = [r["etw_lb"] for r in evs]
    lo, hi = pct(w, 0.1), pct(w, 0.9)
    pts = [r for r in records if r["group"] == "petrol" and r.get("hot") and lo <= r["etw_lb"] <= hi]
    inb = [r for r in evs if lo <= r["etw_lb"] <= hi]
    m_e, m_p = med([r["hot"] for r in inb]), med([r["hot"] for r in pts])
    # what the hot test costs over the same car's city figure
    both_e = [r["hot"] / r["city"] for r in inb if r.get("city")]
    both_p = [r["hot"] / r["city"] for r in pts if r.get("city")]
    return {"band_lb": [lo, hi], "band_kg": [lo * LB_KG, hi * LB_KG], "n_electric": len(inb), "n_petrol": len(pts), "electric_kwh": m_e, "petrol_kwh": m_p, "ratio": m_p / m_e,
            "electric_hot_over_city": med(both_e) if both_e else None, "petrol_hot_over_city": med(both_p) if both_p else None,
            "kmh": 3.6 * road(cyc["hot"], 0, 0, 0, 1)["km"] * 1000 / (len(cyc["hot"]) - 1)}


# ── back to the fuel, in Indonesia ────────────────────────────────────────────────────────────────────────────────────────

def chain(car: dict, ratio: float, typical: float) -> dict:
    c = car["chain"]
    g, small = car["grid"], car["sizes"][0]
    per = lambda boe: boe / c["elec_boe_mwh"]                    # BOE per unit to MWh per unit, on ESDM's own table
    petrol_kwh_l, coal_kwh_kg = per(c["premium_boe_kl"]), per(c["coal_boe_t"])
    eta_coal = 1 / (car["kg_coal_per_kwh"] * coal_kwh_kg)
    gas_gwh = c["pltg_gwh"] + c["pltgu_gwh"] + c["pltmg_gwh"] + c["steam_gas_gwh"] + c["steam_oil_gwh"] + c["diesel_gwh"]
    gas_heat = c["gas_mmscf"] * 1000 * c["gas_boe_mscf"] / c["elec_boe_mwh"] / 1000 + c["oil_kl"] * c["gasoil_boe_kl"] / c["elec_boe_mwh"] / 1000
    eta_gas = gas_gwh / gas_heat
    wires = 1 - car["coal"]["loss_pct"] / 100
    per_socket_coal = 1 / eta_coal / wires
    per_socket_grid = (g["coal_share"] / eta_coal + g["other_share"] / eta_gas) / wires
    brio = small["l_100"] * petrol_kwh_l
    # the Brio's energy on the EPA's basis, divided by the twins' ratio: what a same-size electric car would take from the socket
    same_size = small["l_100"] * KWH_GAL / L_GAL / ratio
    row = lambda socket: {"socket_kwh": socket, "grid_kwh": socket * per_socket_grid, "coal_kwh": socket * per_socket_coal,
                          "grid_less": 1 - socket * per_socket_grid / brio, "coal_less": 1 - socket * per_socket_coal / brio}
    # the same-size car through the ICCT's climate sums, as Part two does for the Wuling
    st_ = car["stress"]
    gas_row = lambda socket, g_kwh: {"g_km": st_["rest_g_km"] + g_kwh * socket / 100, "pct_less": 100 * (1 - (st_["rest_g_km"] + g_kwh * socket / 100) / small["g_petrol"])}
    typical_size = small["l_100"] * KWH_GAL / L_GAL / typical
    # how firm the fuel count is: the coal table's note says it also covers leased, IPP and project plants, and ESDM publishes its own
    # average thermal efficiency for PLN's plants. Worked out after the results; they decide nothing.
    eta_java = 1 / (c["java_coal_t"] * 1000 / (c["java_steam_gwh"] * 1e6) * coal_kwh_kg)
    eta_off = c["thermal_2024"] / 100
    end = lambda grid_f, coal_f: {"grid_f": grid_f, "coal_f": coal_f, "same_grid_less": 1 - same_size * grid_f / brio, "same_coal_less": 1 - same_size * coal_f / brio,
                                  "wuling_grid_less": 1 - small["kwh_100"] * grid_f / brio, "wuling_coal_less": 1 - small["kwh_100"] * coal_f / brio}
    ends = {"java": {"eta": eta_java, **end((g["coal_share"] / eta_java + g["other_share"] / eta_gas) / wires, 1 / eta_java / wires)},
            "official": {"eta": eta_off, **end((g["coal_share"] + g["other_share"]) / eta_off / wires, 1 / eta_off / wires)}}
    # what the size-of-a-Brio car comes to at the plug, and the running sum with its making scaled up with its energy
    t = car["tariff"]
    pump = small["l_100"] * car["pump"]["pertalite"]
    bill = {"home_100": same_size * t["rp_2200"], "big_100": same_size * t["rp_6600"], "home_ratio": same_size * t["rp_2200"] / pump, "big_ratio": same_size * t["rp_6600"] / pump,
            "home_100_r": round(same_size * t["rp_2200"] / 1000) * 1000, "big_100_r": round(same_size * t["rp_6600"] / 1000) * 1000}
    scale = same_size / small["kwh_100"]
    scaled_rest = lambda g_kwh: 100 * (1 - (car["stress"]["rest_g_km"] * scale + g_kwh * same_size / 100) / small["g_petrol"])
    return {"typical": row(typical_size), "ends": ends, "bill": bill, "brio_epa_kwh": small["l_100"] * KWH_GAL / L_GAL, "coal_vs_epa_brio": 1 - row(same_size)["coal_kwh"] / (small["l_100"] * KWH_GAL / L_GAL),
            "scaled_making": {"frozen": scaled_rest(car["stress"]["frozen"]["g_kwh"]), "all_coal": scaled_rest(car["stress"]["all_coal"]["g_kwh"])}, "rest_g_km": car["stress"]["rest_g_km"],
            "petrol_kwh_l": petrol_kwh_l, "epa_kwh_l": KWH_GAL / L_GAL, "coal_kwh_kg": coal_kwh_kg, "eta_coal": eta_coal, "eta_gas_oil": eta_gas, "wires": wires,
            "per_socket_coal": per_socket_coal, "per_socket_grid": per_socket_grid, "brio_kwh": brio, "wuling": row(small["kwh_100"]), "same_size": row(same_size),
            "stress_same_size": {"frozen": gas_row(same_size, st_["frozen"]["g_kwh"]), "all_coal": gas_row(same_size, st_["all_coal"]["g_kwh"]),
                                 "cap_lo": gas_row(same_size, car["proof_caps"]["lo"] / (1 - car["icct"]["loss_pct"] / 100)), "cap_hi": gas_row(same_size, car["proof_caps"]["hi"] / (1 - car["icct"]["loss_pct"] / 100))},
            "coal_to_socket": eta_coal * wires}


# ── all of it ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def main() -> None:
    car = json.loads(CAR.read_text())
    cyc = {k: trace(v) for k, v in CYCLES.items()}
    fe = load_fe()
    leaf, old = gate_leaf(cyc), gate_old_petrol(fe, cyc)
    print(f"  gate, Leaf 2012 at the wheels: {leaf['wheels_kwh']:.2f} kWh per 100 km against the paper's {leaf['want_kwh']:.2f} ({leaf['off']:+.1%}): {'pass' if leaf['pass'] else 'FAIL'}")
    print(f"  gate, plain petrol on the 2012-13 lists: city {old['city']:.1%} (n {old['n_city']}, Thomas 15.4-20.4%), highway {old['highway']:.1%} (n {old['n_highway']}, Thomas 23.8-30.8%): {'pass' if old['pass'] else 'FAIL'}")
    if not (leaf["pass"] and old["pass"]):
        sys.exit("  stopped: the code does not reproduce the published method")
    records, seen = load_tests(fe)
    tw = twins(fe)
    rat = [t["ratio"] for t in tw]
    ex = extremes(fe, 2026)
    wh = wheels(records, cyc)
    tr = traffic(records)
    ho = hot(records, cyc)
    testable = ho.get("n_electric", 0) >= 10
    r_med = med(rat)
    r_typ = med([t["typical_ratio"] for t in tw])
    ch = chain(car, r_med, r_typ)
    # the list's two ends, carried back to the fuel burned: "uses less" holds at the plug, not at the plant
    ch["bugatti_grid_kwh"] = ex["hungriest_ev_kwh"] * ch["per_socket_grid"]
    ch["civic_kwh"] = ex["thriftiest_petrol_kwh"] * ch["petrol_kwh_l"] / (KWH_GAL / L_GAL)
    # how the EPA's own columns tie MPGe to kWh: the constant behind every electric figure here
    per_gal = [num(v["comb08U"]) * num(v["combE"]) / 100 for v in fe if v["atvType"] == "EV" and num(v["comb08U"]) and num(v["combE"])]
    # a few hybrids sit under plain names in the list (RAV4 AWD, Accord): the medians with anything above 35% in the city left out
    strict = [r for r in records if r["group"] == "petrol" and r.get("city") and wheel_share(r, cyc, "city") <= 0.35]
    over = [r["name"] for r in records if r["group"] == "petrol" and r.get("city") and wheel_share(r, cyc, "city") > 0.35]
    worse_ev = Counter(r["make"] for r in records if r["group"] == "electric" and r["city"] > r["highway"])
    both = [r for r in records if r["group"] == "petrol" and r.get("city") and r.get("highway")]
    under = sum(road(cyc["city"], r["a"], r["b"], r["c"], r["etw_lb"])["wheels"] / r["city"] < 0.5 and road(cyc["highway"], r["a"], r["b"], r["c"], r["etw_lb"])["wheels"] / r["highway"] < 0.5 for r in both)
    pc, ph = wh["petrol"]["city"]["wheels_share"]["median"], wh["petrol"]["highway"]["wheels_share"]["median"]
    ec, eh = wh["electric"]["city"]["wheels_share"]["median"], wh["electric"]["highway"]["wheels_share"]["median"]
    checks = [
        {"id": "E-1", "q": "Does the electric twin use far less energy?", "mark": "Typical petrol-to-electric ratio at least 3, and every twin at least 2", "pass": r_med >= 3 and min(rat) >= 2,
         "got": {"median": r_med, "min": min(rat), "max": max(rat), "n": len(tw)}},
        {"id": "E-2", "q": "Is the hungriest electric car on sale still below the thriftiest petrol-only car?", "mark": "In model year 2026, yes", "pass": ex["hungriest_ev_kwh"] < ex["thriftiest_petrol_kwh"],
         "got": {"hungriest_ev": ex["hungriest_ev_kwh"], "thriftiest_petrol": ex["thriftiest_petrol_kwh"]}},
        {"id": "E-3", "q": "Does most of the energy in petrol fail to reach the wheels?", "mark": "At least 95% of petrol-only versions deliver under half on both tests; typical car within 14–25% city, 22–35% highway",
         "pass": under / len(both) >= 0.95 and 0.14 <= pc <= 0.25 and 0.22 <= ph <= 0.35, "got": {"under_half": under / len(both), "n": len(both), "city": pc, "highway": ph}},
        {"id": "E-4", "q": "Does an electric car deliver most of what it takes from the wall?", "mark": "Typical car at least 77% city, 65% highway", "pass": ec >= 0.77 and eh >= 0.65, "got": {"city": ec, "highway": eh}},
        {"id": "E-5", "q": "Does traffic hurt petrol and not electric?", "mark": "At least 90% of petrol-only versions use more per km in the city; at least 80% of electric ones use less",
         "pass": (tr["petrol"]["share_city_worse"] or 0) >= 0.9 and (tr["electric"]["share_city_better"] or 0) >= 0.8, "got": {"petrol_city_worse": tr["petrol"]["share_city_worse"], "electric_city_better": tr["electric"]["share_city_better"]}},
        {"id": "E-6", "q": "Does the gap survive heat with the air conditioning on?", "mark": "Typical petrol-only car at least 2.5 times the typical electric car in the same weight band, with at least 10 electric versions",
         "pass": (ho["ratio"] >= 2.5) if testable else None, "testable": testable, "got": {"ratio": ho.get("ratio"), "n_electric": ho.get("n_electric"), "n_petrol": ho.get("n_petrol")}},
        {"id": "E-7a", "q": "Traced back to the fuel burned in Indonesia: the ICCT's Brio and Wuling, all coal", "mark": "Fuel burned at least 10% below the petrol car's", "pass": ch["wuling"]["coal_less"] >= 0.1, "got": {"less": ch["wuling"]["coal_less"]}},
        {"id": "E-7b", "q": "Traced back to the fuel burned in Indonesia: a same-size electric car, all coal", "mark": "Fuel burned at least 10% below the petrol car's", "pass": ch["same_size"]["coal_less"] >= 0.1, "got": {"less": ch["same_size"]["coal_less"]}},
    ]
    cycle_facts = {k: {"km": road(v, 0, 0, 0, 1)["km"], "seconds": len(v) - 1, "kmh": road(v, 0, 0, 0, 1)["km"] * 3600 / (len(v) - 1), "stopped_share": sum(s == 0 for s in v) / len(v)} for k, v in cyc.items()}
    day = car["km_day"] * car["sizes"][0]["l_100"] / 100 * KWH_GAL / L_GAL
    waste_share = 1 - pc
    out = {"note": "Plan and pass marks fixed before any check ran.",
           "fetched": "4 November 2026", "years": sorted(TCL)[::len(TCL) - 1], "kwh_gal": KWH_GAL, "kwh_l": KWH_GAL / L_GAL, "gates": {"leaf": leaf, "old_petrol": old},
           "first_run": {"leaf_list": 2012, "leaf_paper_city": 0.94, "leaf_paper_highway": 0.74, "leaf_city": 0.969, "leaf_highway": 0.82, "units_agree": 307, "units_compared": 365, "units_mark": 0.9, "loss_planned": 8.3, "e7b_with_planned_loss": 0.013}, "checks": checks, "twins": tw,
           "twin_summary": {"n": len(tw), "median": r_med, "min": min(rat), "max": max(rat), "median_ev": med([t["ev_kwh"] for t in tw]), "median_petrol": med([t["petrol_kwh"] for t in tw]),
                            "median_city": med([t["petrol_city"] / t["ev_city"] for t in tw]), "median_highway": med([t["petrol_highway"] / t["ev_highway"] for t in tw]), "typical": r_typ,
                            "wuling_ratio": car["sizes"][0]["l_100"] * KWH_GAL / L_GAL / car["sizes"][0]["kwh_100"]},
           "per_gallon": {"n": len(per_gal), "median": med(per_gal)},
           "petrol_above_35": {"n": len(over), "names": sorted(set(over)), "city_median_without": med([wheel_share(r, cyc, "city") for r in strict])},
           "electric_worse_in_city": dict(worse_ev.most_common()),
           "near_twins": near_twins(fe), "extremes": ex, "wheels": wh, "traffic": tr, "hot": ho, "chain": ch, "cycles": cycle_facts, "tests_seen": seen,
           "configs": dict(Counter(r["group"] for r in records)),
           "day": {"kwh_petrol": day, "waste_kwh": day * waste_share, "days_of_wuling": day * waste_share / (car["km_day"] * car["sizes"][0]["kwh_100"] / 100)},
           "inputs": {p.name: sha(p) for p in sorted(RAW.iterdir()) if p.is_file()}}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"  tests seen: {seen}")
    print(f"  configurations: {out['configs']}")
    for c in checks:
        print(f"  {c['id']:5} {'pass' if c['pass'] else 'not testable' if c['pass'] is None else 'FAIL'}  {c['got']}")


if __name__ == "__main__":
    main()
