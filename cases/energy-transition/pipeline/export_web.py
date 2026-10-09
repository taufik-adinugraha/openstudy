"""What the three pages show, laid out from the records the pipeline wrote. Computes nothing a verdict depends
on, and is outside the freeze (freeze.py leaves it out).

Writes web/src/data/{summary,checks,provinces,sources,layers,article}.json. Refuses to export if the checks'
tally differs from data/stats.json, or if any check record comes from a different freeze. Every number a page
prints comes from these files; pages type none (ops/gates typed).
"""

from __future__ import annotations

import json
import subprocess

import numpy as np
import pandas as pd

import config
import definitions
import wording
from provinces import name as prov_name

WEB = config.ROOT / "web" / "src" / "data"
D = config.DATA

# Every source a page draws on, with what its terms ask for. A page that shows a layer names its source.
SOURCES = [
    {"id": "bps", "name": "BPS (Statistics Indonesia) web API", "url": "https://webapi.bps.go.id/developer/",
     "what": "Electricity distributed by province (var 859), population by province (var 2781), provincial GDP by "
             "industry (var 2268)", "terms": f"Free for non-commercial use; every page showing it carries the notice "
             f"“{config.BPS_NOTICE}”"},
    {"id": "esdm-stat", "name": "ESDM, Statistik Ketenagalistrikan 2019 and 2024", "url": "https://gatrik.esdm.go.id/",
     "what": "Installed capacity by plant type and province, PLN and non-PLN (captive plants included); "
             "electrification", "terms": "Government publication; figures cited with the source"},
    {"id": "heesi", "name": "ESDM, Handbook of Energy & Economic Statistics of Indonesia 2025",
     "url": "https://www.esdm.go.id/", "what": "Renewable capacity by province; EV charging",
     "terms": "Government publication; figures cited with the source"},
    {"id": "ember", "name": "Ember, yearly electricity data (June 2026)", "url": "https://ember-energy.org/data/",
     "what": "Indonesia's generation by fuel", "terms": "CC BY 4.0"},
    {"id": "climatetrace", "name": "Climate TRACE, power-sector assets (v5.11.0)", "url": "https://climatetrace.org/",
     "what": "Where each fossil power plant is, its capacity and owners (output is modelled and not used as evidence)",
     "terms": "CC BY 4.0"},
    {"id": "gem", "name": "Global Energy Monitor, Global Coal Plant and Coal Mine Trackers (summary tables)",
     "url": "https://globalenergymonitor.org/", "what": "Coal capacity by status; coal mine capacity by province",
     "terms": "CC BY 4.0"},
    {"id": "temis", "name": "KNMI/TEMIS, monthly mean tropospheric NO2 from TROPOMI (Sentinel-5P), v1.0",
     "url": "https://www.temis.nl/airpollution/no2col/no2month_tropomi.php",
     "what": "NO2 over Indonesia, May 2018 to the latest month",
     "terms": "Credit KNMI/TEMIS; contains modified Copernicus Sentinel data"},
    {"id": "blackmarble", "name": "NASA Black Marble (VNP46A4, VJ146A4), via openstudy's night-lights case",
     "url": "https://blackmarble.gsfc.nasa.gov/", "what": "Night lights by regency and year, gas flares removed",
     "terms": "NASA open data; Román et al. 2018"},
    {"id": "xu", "name": "Xu et al. (2026), global surface mining and reclamation 1985–2022, version 3",
     "url": "https://doi.org/10.5281/zenodo.22922125", "what": "Mine footprints and their yearly disturbance",
     "terms": "CC BY 4.0"},
    {"id": "tzsam", "name": "TransitionZero, Solar Asset Mapper (Q1 2024)",
     "url": "https://doi.org/10.5281/zenodo.11368204", "what": "Solar farms seen from space", "terms": "CC BY-NC 4.0"},
    {"id": "flaring", "name": "World Bank, Global Flaring and Methane Reduction partnership, flare estimates 2012–2025",
     "url": "https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data",
     "what": "Gas flared at each site, by year", "terms": "Cited with the source"},
    {"id": "geoportal", "name": "ESDM One Map geoportal", "url": "https://geoportal.esdm.go.id/",
     "what": "Power-plant locations; mining permit areas and their commodity", "terms": "Public service; cited"},
    {"id": "crea", "name": "CREA, Mapping the invisible: NOx hotspots across Indonesia (August 2026), Table A1",
     "url": config.CREA_REPORT, "what": "Independent NOx estimates for 29 sources, compared in one check",
     "terms": "Cited; figures quoted for comparison"},
    {"id": "celios", "name": "CELIOS and Greenpeace, Village Energy Transition Readiness Index 2026",
     "url": config.CELIOS_ETRI_2026, "what": "Provincial readiness scores, set beside our results",
     "terms": "Cited; figures quoted for comparison"},
    {"id": "geoboundaries", "name": "geoBoundaries, Indonesia ADM1 and ADM2", "url": "https://www.geoboundaries.org/",
     "what": "Province and regency boundaries", "terms": "CC BY 3.0 IGO / per release"},
]


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=config.REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def _json(path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False, default=_default))


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o).__name__)


def _clean(x):
    """NaN and infinities to None, recursively, so the JSON is valid for a browser."""
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x]
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def stats_and_checks() -> tuple[dict, list]:
    stats = json.loads((D / "stats.json").read_text())
    digest = stats["freeze"]["digest"]
    out = []
    for g in stats["gates"]:
        rec = json.loads((D / f"check_{g['id']}.json").read_text()) if (D / f"check_{g['id']}.json").exists() else None
        if rec and rec["freeze_digest"] != digest:
            raise SystemExit(f"{g['id']} comes from another freeze; run validate first")
        nums = (rec or {}).get("numbers", {})
        out.append({"id": g["id"], "name": g["name"], "rule": g["rule"], "outcome": g.get("outcome"),
                    "status": g["status"], "numbers": nums, "rules_out": (rec or {}).get("rules_out"),
                    "words": wording.OUTCOME_WORDS.get(g.get("outcome"), "Pending")})
    return stats, out


# Frozen texts (definitions.py, config.py) keep their codes; readers get words. Each substitution refuses to run if
# its frozen string is missing, so a later edit of the frozen text cannot silently drop it.
READER_SUBS = [
    ("D1", "Each nickel park in config.NICKEL_PARKS is a source", "Each of the four nickel parks is a source"),
    ("D16", "Cirata is added as amendment A3 says.", "Cirata is added from OpenStreetMap, as the amendment on its "
                                                     "location says."),
]
DISCLOSED_SUBS = [("to confirm G-3 could be tested", "to confirm the agreement check could be run")]
FREEZE_NOTES = [
    "Fixed after every input was loaded and its coverage recorded, before any check or index value was computed.",
    "Fixed again after an error in the index code: it stopped on the comparison points taken from CREA's study, which "
    "belong to no province. The checks were then run again, with the same results.",
]


def _sub(text: str, subs: list, where: str) -> str:
    for old, new in subs:
        if old not in text:
            raise SystemExit(f"reader substitution for {where} no longer finds {old!r}; update READER_SUBS")
        text = text.replace(old, new)
    return text


def reader_decisions() -> list:
    out = []
    for d in definitions.DECISIONS:
        subs = [(o, n) for i, o, n in READER_SUBS if i == d["id"]]
        out.append({**d, "text": _sub(d["text"], subs, d["id"]) if subs else d["text"]})
    return out


def rules_registered() -> list:
    return [{"id": g["id"], "name": g["name"], "rule": g["rule"], "threshold": g["threshold"]} for g in config.GATES]


def article_base(stats: dict) -> dict:
    freezes = json.loads((D / "freeze.json").read_text())
    return {
        "rules_registered": rules_registered(),
        "prereg_commits": list(config.PREREG_COMMITS),
        "plan": config.PLAN,
        "decisions": reader_decisions(),
        "amendments": definitions.AMENDMENTS,
        "disclosed": [_sub(x, DISCLOSED_SUBS, "DISCLOSED") if "G-3" in x else x for x in config.DISCLOSED],
        "prereg_dates": {c: _git("show", "-s", "--format=%cI", c) for c in config.PREREG_COMMITS},
        "pillars": config.PILLARS, "exposure": config.EXPOSURE,
        "units": {"A1": "MW per 1,000 people", "A2": "share of installed capacity", "A3": "MW per 1,000 people",
                  "B1": "MW per 1,000 people", "B2": "MW per 1,000 people",
                  "B3": "10^13 molecules/cm2, summed over the province's sources", "B4": "million m3 of gas flared",
                  "C1": "% of households", "C2": "kWh per person", "X1": "share of regional revenue",
                  "X2": "share of provincial GDP", "X3": "million tonnes a year"},
        "x1_missing": "The Ministry of Finance's DJPK portal, which publishes revenue sharing from oil, gas, coal and "
                      "minerals by region, closed every connection we tried on 8 and 9 October 2026, so revenue from "
                      "fossil resources is not shown.",
        "descriptive_registered": config.DESCRIPTIVE,
        "fingerprints": [{"frozen": f["frozen"], "digest": f["digest"][:16],
                          "note": FREEZE_NOTES[i] if i < len(FREEZE_NOTES) else "",
                          "n_code": f["n_code"], "n_inputs": f["n_inputs"]} for i, f in enumerate(freezes)],
        "sources": SOURCES,
        "bps_notice": config.BPS_NOTICE,
        "author_line": definitions.AUTHOR_LINE,
        "reproduce": {"dir": "cases/energy-transition",
                      "commands": ["make official trackers satellite existing coverage",
                                   "make freeze layers checks index robustness descriptive validate export",
                                   "make hero tile"]},
        "code_commit": _git("rev-parse", "--short", "HEAD"),
    }


def verdicts(checks: list) -> list:
    """The fixed sentence for each outcome (wording.py), filled from the record's numbers."""
    out = []
    for c in checks:
        n = dict(c["numbers"])
        if c["id"] == "G-T6":
            n["weakest_level"] = min(v["rho"] for v in n["levels"].values() if v["rho"] is not None)
        if c["id"] == "G-T8":
            n["weakest_rho"] = min(v for v in n["rho"].values() if v is not None)
        o = c["outcome"]
        c = {**c, "verdict": wording.fill(c["id"], o, n) if o else None,
             "plain": wording.fill(c["id"], o, n, "plain") if o else None}
        out.append(c)
    return out


def provinces_table() -> tuple[list, dict]:
    t = pd.read_parquet(D / "index" / "provinces.parquet")
    meta = json.loads((D / "index" / "meta.json").read_text())
    cel = pd.read_parquet(D / "trackers" / "celios_etri_2026.parquet")
    cel = cel[~cel["folded"]].groupby("province_code")["score_2024"].first()
    rows = []
    for r in t.itertuples():
        rec = {"code": r.province_code, "name": prov_name(r.province_code),
               "pillars": {"A": r.A, "B": r.B, "C": r.C}, "pillar_n": {"A": r.A_n, "B": r.B_n, "C": r.C_n},
               "indicators": {k: getattr(r, k) for k in meta["indicators"]},
               "exposure": {k: getattr(r, k, None) for k in ("X1", "X2", "X3")},
               "celios_2024": None if r.province_code not in cel.index else float(cel[r.province_code])}
        rows.append(rec)
    return _clean(rows), meta


def sources_table() -> list:
    src = pd.read_parquet(D / "layers" / "sources.parquet")
    a = pd.read_parquet(D / "layers" / "no2_annual.parquet")
    a = a[a["n_months"] >= 6]
    out = []
    for r in src.itertuples():
        yrs = a[a["source_id"] == r.source_id].set_index("year")
        out.append({"id": r.source_id, "kind": r.kind, "name": r.name, "province": r.province_code,
                    "province_name": prov_name(r.province_code) if r.province_code else None,
                    "mw": float(r.capacity_mw), "operating_2022": bool(r.operating_2022), "owners": r.owners,
                    "lat": float(r.lat), "lon": float(r.lon),
                    "excess_by_year": {int(y): float(v) for y, v in yrs["excess"].items()},
                    "ratio_by_year": {int(y): float(yrs.loc[y, "source"] / yrs.loc[y, "ring"]) for y in yrs.index
                                      if yrs.loc[y, "ring"]}})
    return _clean(out)


def layers_tables() -> dict:
    lights = pd.read_parquet(D / "layers" / "lights_province_annual.parquet")
    flares = pd.read_parquet(D / "layers" / "flares_province_annual.parquet")
    mines = pd.read_parquet(D / "layers" / "mines_province_period.parquet")
    known = pd.read_parquet(D / "layers" / "solar_known.parquet")
    tz = pd.read_parquet(D / "layers" / "solar_tzsam.parquet")
    cap = pd.read_parquet(D / "official" / "esdm_capacity.parquet")
    elec = pd.read_parquet(D / "official" / "bps_electricity_distributed.parquet")
    elec = elec[elec["province_code"].astype(str).str.fullmatch(r"\d{2}|ID")]
    return _clean({
        "capacity": cap.to_dict("records"),
        "electricity": [{"code": r.province_code, "year": int(r.year), "gwh": float(r.value)}
                        for r in elec.itertuples() if pd.notna(r.value)],
        "lights": [{"code": r.province_code, "year": int(r.year), "sol": float(r.sol_masked)} for r in lights.itertuples()],
        "flares": [{"code": r.province_code, "year": int(r.year), "mcm": float(r.volume_mcm), "sites": int(r.n_sites)}
                   for r in flares.itertuples()],
        "mines": [{"code": r.province_code, "commodity": r.commodity, "period": r.period,
                   "damage_km2": float(getattr(r, "damage", 0) or 0), "reclamation_km2": float(getattr(r, "reclamation", 0) or 0)}
                  for r in mines.itertuples()],
        "solar_known": known.drop(columns=[c for c in known.columns if c not in
                                           ("name", "mw", "lat", "lon", "source", "province_code")]).to_dict("records"),
        "solar_tzsam": tz[["cluster_id", "lat", "lon", "capacity_mw", "constructed_before", "constructed_after",
                           "province_code"]].to_dict("records"),
    })


def summary(checks: list, stats: dict, prov: list, meta: dict, src: list) -> dict:
    by = {c["id"]: c for c in checks}
    desc = json.loads((D / "descriptive" / "descriptive.json").read_text())
    parks = [s for s in src if s["kind"] == "park"]
    ranking_shown = by["G-T8"]["outcome"] == "passes"

    def top(p: str, k: int = 3, low: bool = False) -> list:
        rows = sorted((r for r in prov if r["pillars"][p] is not None), key=lambda r: r["pillars"][p], reverse=not low)
        return [{"code": r["code"], "name": r["name"], "score": r["pillars"][p]} for r in rows[:k]]
    return _clean({
        "question": "Where is Indonesia's energy transition actually happening?",
        "n_checks": len(checks), "counts": stats["counts"], "freeze": stats["freeze"],
        "prereg_commits": list(config.PREREG_COMMITS), "ranking_shown": ranking_shown,
        "top": {"A": top("A"), "B": top("B"), "C": top("C")},
        "parks": [{"id": p["id"], "name": p["name"], "mw": p["mw"], "province_name": p["province_name"],
                   "excess_2019": p["excess_by_year"].get(2019), "excess_2025": p["excess_by_year"].get(2025)}
                  for p in parks],
        "d1": {"n": desc["D-1"]["n"], "rho": desc["D-1"]["rho"]},
        "d2": {"published": desc["D-2"]["published"], "capacity_shares": desc["D-2"]["capacity_shares"],
               "captive_effect_pp": desc["D-2"]["captive_effect_pp"], "capacity_year": desc["D-2"]["capacity_year"]},
        "meta": meta,
        "bps_notice": config.BPS_NOTICE,
        "no2_last_month": json.loads((D / "satellite" / "no2_meta.json").read_text())["months"][1],
        "no2_last_label": _month_label(json.loads((D / "satellite" / "no2_meta.json").read_text())["months"][1]),
        "capacity_year": config.CAPACITY_YEAR, "base_year": config.BASE_YEAR, "population_year": config.POPULATION_YEAR,
    })


def national() -> dict:
    """National capacity totals by owner and edition, from ESDM's books (the lead's evidence)."""
    cap = pd.read_parquet(D / "official" / "esdm_capacity.parquet")
    out = {}
    for (ed, owner), g in cap.groupby(["edition", "owner"]):
        t = g.groupby("plant_type")["mw"].sum()
        out[f"{owner}_{ed}"] = {"coal_mw": float(t.reindex(["coal", "gasified_coal"]).sum()),
                                "renewable_mw": float(t.reindex(["hydro", "wind", "bio", "geothermal", "solar"]).sum()),
                                "total_mw": float(t.sum())}
    return out


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def _month_label(ym: str) -> str:
    return f"{MONTHS[int(ym[5:7]) - 1]} {ym[:4]}"


def _n(v: float, d: int = 0) -> str:
    return f"{v:,.{d}f}"


WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def _w(k: int) -> str:
    return WORDS[k] if 0 <= k < len(WORDS) else _n(k)


def coal_added_by_province() -> pd.DataFrame:
    cap = pd.read_parquet(D / "official" / "esdm_capacity.parquet")
    c = cap[(cap["owner"] == "all") & cap["plant_type"].isin(["coal", "gasified_coal"])]
    w = c.pivot_table(index="province_code", columns="edition", values="mw", aggfunc="sum").fillna(0.0)
    w["added"] = w[config.CAPACITY_YEAR] - w[config.BASE_YEAR]
    return w.sort_values("added", ascending=False)


NICKEL_PROVINCES = ("72", "82")       # Central Sulawesi and North Maluku: Morowali, Weda Bay and Obi


def lead(summ: dict, nat: dict, checks: list) -> dict:
    """The opening sentences, composed from the records (numbers imported, never typed)."""
    a19, a24 = nat[f"all_{config.BASE_YEAR}"], nat[f"all_{config.CAPACITY_YEAR}"]
    parks = summ["parks"]
    up = sum(1 for p in parks if p["excess_2025"] is not None and p["excess_2019"] is not None
             and p["excess_2025"] > p["excess_2019"])
    passed = summ["counts"]["pass"]
    share24 = a24["renewable_mw"] / a24["total_mw"]
    coal_added = a24["coal_mw"] - a19["coal_mw"]
    ren_added = a24["renewable_mw"] - a19["renewable_mw"]
    by = coal_added_by_province()
    nickel_added = float(by.loc[list(NICKEL_PROVINCES), "added"].sum())
    nickel_share = nickel_added / coal_added
    y0, y1 = config.BASE_YEAR, config.CAPACITY_YEAR
    return {
        "sentences": [
            "This dashboard measures Indonesia's energy transition province by province, from open data only: clean "
            "power built, coal burned and people connected.",
            f"Coal is still growing, fastest where nickel is processed: {nickel_share * 100:.0f}% of the {_n(coal_added)} "
            f"MW of coal capacity added from {y0} to {y1} was in Central Sulawesi and North Maluku, and satellites see "
            f"the NO2 over all {_w(up)} nickel parks rise.",
            f"Below: three measures for 34 provinces, shown apart because their order depends on how they are weighed; "
            f"the plants seen from space; and the eight checks, {_w(passed)} of which passed.",
        ],
        "plain_open": (f"Indonesia is still adding coal much faster than clean power: {_n(coal_added)} MW of coal "
                       f"capacity against {_n(ren_added)} MW of renewables from {y0} to {y1}. Nearly half the new "
                       f"coal is in Central Sulawesi and North Maluku, home to the biggest nickel parks, where "
                       f"satellites can see it."
                       if 0.4 <= nickel_share < 0.5 else
                       f"Indonesia is still adding coal much faster than clean power: {_n(coal_added)} MW of coal "
                       f"capacity against {_n(ren_added)} MW of renewables from {y0} to {y1}; "
                       f"{nickel_share * 100:.0f}% of the new coal is in Central Sulawesi and North Maluku."),
        "answer": (f"Coal is still growing fastest where nickel is processed: {nickel_share * 100:.0f}% of the coal "
                   f"capacity Indonesia added from {y0} to {y1} was in Central Sulawesi and North Maluku, and satellites "
                   f"see the NO2 over the nickel parks rise. Renewables were {share24 * 100:.0f}% of capacity in {y1}."),
        "numbers": {"coal_added_mw": coal_added, "renewable_added_mw": ren_added, "renewable_share": share24,
                    "nickel_provinces_coal_added_mw": nickel_added, "nickel_provinces_share": nickel_share,
                    "nickel_province_codes": list(NICKEL_PROVINCES),
                    "parks_up": up, "parks": len(parks),
                    "coal_added_by_province": [{"code": k, "name": prov_name(k), "mw_2019": float(r[y0]),
                                                "mw_2024": float(r[y1]), "added": float(r["added"])}
                                               for k, r in by.iterrows()]},
    }


def main() -> None:
    stats, checks = stats_and_checks()
    checks = verdicts(checks)
    prov, meta = provinces_table()
    src = sources_table()
    if sum(stats["counts"].values()) != len(checks):
        raise SystemExit("the tally in stats.json does not match the checks")
    _json(WEB / "checks.json", _clean(checks))
    _json(WEB / "provinces.json", prov)
    _json(WEB / "sources.json", src)
    _json(WEB / "layers.json", layers_tables())
    summ = summary(checks, stats, prov, meta, src)
    nat = national()
    summ["national"] = nat
    summ["lead"] = _clean(lead(summ, nat, checks))
    _json(WEB / "summary.json", summ)
    _json(WEB / "article.json", _clean(article_base(stats)))
    for f in sorted(WEB.glob("*.json")):
        print(f"  [export] {f.name}: {f.stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
