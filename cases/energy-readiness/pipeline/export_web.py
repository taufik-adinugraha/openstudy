"""What the three pages show, laid out from the records the pipeline wrote. Computes nothing a verdict depends
on, and is outside the freeze (freeze.py leaves it out).

Writes web/src/data/{summary,checks,regencies,provinces,sources,article}.json. Refuses to export if the checks'
tally differs from data/stats.json, if any check record or the figures added after the results come from a
different freeze. Every number a page prints comes from these files; pages type none (ops/gates typed).

No overall score leaves this file unless check R-3 passed (config.OVERALL): the regency and province rows carry
the three parts only. CELIOS's scores are never written here, only their correlations with this study's.
"""

from __future__ import annotations

import json
import re
import subprocess
import time

import numpy as np
import pandas as pd

import config
import definitions
import regions
import wording

WEB = config.ROOT / "web" / "src" / "data"
D = config.DATA
OFF = D / "official"

SOURCES = [
    {"id": "podes", "name": "BPS (Statistics Indonesia), Statistik Potensi Desa: the national book and the provincial "
                            "books of 2021 and 2024, and of the 2025 update round",
     "url": "https://www.bps.go.id/id/publication",
     "what": "Village counts by regency: uses of the river, skills courses, credit, main income, the village "
             "financial system, crime, street lighting, electricity and renewable energy use",
     "terms": "Government publication; cited"},
    {"id": "bps", "name": "BPS web API: households with electricity (var 2832), adjusted spending per person (var 416), "
                          "mean years of schooling (var 415), by regency; BPS's code bridge for region codes",
     "url": "https://webapi.bps.go.id/developer/",
     "what": "Three measures of economic resilience, and which regency is which in each year",
     "terms": f"Free for non-commercial use; pages showing it carry the notice “{config.BPS_NOTICE}”"},
    {"id": "bpk", "name": "BPK (Audit Board of Indonesia), Ikhtisar Hasil Pemeriksaan Semester I 2025, annex C.1.1",
     "url": "https://www.bpk.go.id/ihps", "what": "The audit opinion on every regional government's accounts, 2020 to 2024",
     "terms": "Government publication; cited"},
    {"id": "esdm", "name": "ESDM One Map geoportal, solar street lights (PJU-TS) layer",
     "url": "https://geoportal.esdm.go.id/", "what": "Government solar street lights installed since 2019, counted by "
     "regency and install year; no light's location is fetched or shown", "terms": "Public service; cited"},
    {"id": "kemendesa", "name": "Ministry of Villages (Kemendesa), Indeks Desa 2025, items 159 (street lighting) and 166 "
                                "(electricity service)", "url": "https://id.kemendesa.go.id/",
     "what": "Each desa's own scores, compared with BPS's census in one check", "terms": "Public service; cited"},
    {"id": "celios", "name": "CELIOS, Energy Transition Readiness Index (2024 edition, and the 2026 edition with "
                             "Greenpeace), province tables and regency appendices",
     "url": config.CELIOS["etri_2026_id"],
     "what": "Readiness scores built from BPS's village microdata; only their correlations with this study's "
             "scores are shown", "terms": "© CELIOS; cited, scores not reproduced"},
    {"id": "energy", "name": "openstudy.id, Energy Transition, Measured", "url": "/electric-car/data/",
     "what": "Province outcomes (clean power built, coal and gas flaring, access to electricity), compared once",
     "terms": "This site's own records"},
    {"id": "kkpe", "name": "Widhiyanto, Nuryartono, Harianto and Siregar (2017), Kredit Ketahanan Pangan dan Energi: "
                           "implementasi dan persepsi oleh petani padi, Analisis Kebijakan Pertanian 15(2): 99-112",
     "url": "https://doi.org/10.21082/akp.v15n2.2017.99-112",
     "what": "That the KKP-E credit scheme ended from the 2016 budget year, replaced by KUR for agriculture",
     "terms": "Cited"},
    {"id": "codab", "name": "HDX common operational boundaries for Indonesia (COD-AB), from BPS and BIG, 8 April 2020",
     "url": "https://data.humdata.org/dataset/cod-ab-idn", "what": "Regency and province outlines on the maps",
     "terms": "CC BY-IGO", "licence_url": "https://creativecommons.org/licenses/by/3.0/igo/"},
]

PART_SHOWN = {"A": "Clean-energy initiatives", "B": "Economic resilience", "C": "Government capacity"}
PART_SHORT = {"A": "clean energy", "B": "economy", "C": "government"}
INDICATOR_SHOWN = {
    "A1": "Villages using a river to generate power",
    "A2": "Government solar street lights per village",
    "A3": "Villages with skills-training centres (languages, computers, electronics)",
    "B1": "Villages reporting KKP-E farm credit in the past year",
    "B2": "Villages whose main income is neither farming nor mining",
    "B3": "Households with electricity",
    "B4": "Spending per person, adjusted for prices",
    "B5": "Mean years of schooling",
    "C1": "Desa whose village finance system (Siskeudes) is up to date",
    "C2": "Villages reporting no corruption incident in the past year",
    "C3": "Unqualified (WTP) audit opinions, census year and the year before",
}
UNITS = {"A1": "% of villages", "A2": "lights per village", "A3": "% of villages", "B1": "% of villages",
         "B2": "% of villages", "B3": "% of households", "B4": "thousand rupiah a year", "B5": "years",
         "C1": "% of desa", "C2": "% of villages", "C3": "of 2"}
PERCENT = {"A1", "A3", "B1", "B2", "C1", "C2"}          # shares stored 0-1, shown as %
ALT_SHOWN = {"pca": "weights from the first principal component", "without_A": "without clean-energy initiatives",
             "without_B": "without economic resilience", "without_C": "without government capacity",
             "rank_scaling": "percentile ranks in place of 0-100 scaling", "celios_set": "CELIOS's indicators only"}
CHECK_NAMES = {g["id"]: g["name"] for g in config.GATES}

# Frozen texts keep their codes and file names; readers get words. Each substitution refuses to run if its frozen
# string is missing, so a later edit of the frozen text cannot silently drop it.
READER_SUBS = [
    ("D6", "before the freeze", "before the inputs were fingerprinted"),
    ("D5", "for the two years in config.AUDIT_YEARS", "for the two years before each census (2020 and 2021; 2023 and "
                                                      "2024)"),
    ("D10", " (config.CELIOS_SET)", ""),
    ("D11", " (config.PODES_TABLES[2025])", ""),
]
AMENDMENT_SUBS = [
    ("A5", " The loader records every book found, read or missing (podes_readers.json).",
     " Every book found, read or missing is recorded."),
    ("A5", "Check R-1 compares", "R-1 compares"),
    ("A7", "Written after the readers reported that", "Written after the books were read and showed that"),
    ("A7", "one province's misprint would remove", "one province's disagreement would remove"),
    ("A8", "and the reader confirms the year from the book's running heads and refuses a mismatch",
     "and the year is confirmed from the book's running heads; a book whose heads name another year is not used"),
    ("A8", "Written after the readers found the two books", "Written after the two books were found"),
]
# Reasons an indicator was left out of the index, in reader words where the registered wording is a note to ourselves
LEFT_OUT_SHOWN = {"SKTM poverty letters": "its direction is unclear: more letters can mean more poor households or "
                                          "better access to support",
                  "resource potential": "it is an opportunity, not readiness; CELIOS leaves it out too"}
FREEZE_NOTES = ["Fixed after every input was loaded and its coverage recorded, before any check or index value was "
                "computed.",
                "Fixed again after the results, when Amendment 9 corrected two errors in the code: check 6 had left out "
                "the 26 regencies renumbered in the 2022 split of Papua, and the comparison of change had counted "
                "CELIOS's provinces over 34 instead of 32. Every check was run again, with the same outcomes."]


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=config.REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def _utc(epoch: str) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(epoch))) if epoch.strip().isdigit() else ""


def _clean(x):
    """NaN, infinities and numpy scalars to plain JSON, recursively."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def _json(path, obj, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(obj), indent=None if compact else 1, separators=(",", ":") if compact else None,
                               ensure_ascii=False, allow_nan=False))


def _codes(text: str, amendments: bool = False) -> str:
    """Internal codes in frozen texts become what readers see: checks by number and name, decisions and amendments
    by number, the comparisons by what they compare, indicators by their names."""
    text = re.sub(r"\bR-(\d)'s\b", r"check \1's", text)
    text = re.sub(r"\bR-(\d) to R-(\d)\b", r"checks \1 to \2", text)
    named = set()

    def name_once(m):          # a check's name at its first mention in a text, its number after that
        if m.group(0) in named:
            return f"check {m.group(1)}"
        named.add(m.group(0))
        return f"check {m.group(1)} (“{CHECK_NAMES[m.group(0)]}”)"
    text = re.sub(r"\bR-(\d)\b", name_once, text)
    text = text.replace("D-1", "the comparison with CELIOS's province scores")
    text = text.replace("D-2", "the comparison with the energy case")
    text = text.replace("D-3", "the comparison of change")
    text = re.sub(r"\bD(\d{1,2})\b", r"Decision \1", text)
    if amendments:
        text = re.sub(r"\bA(\d)\b(?!\d)", r"Amendment \1", text)
    return re.sub(r"(^|[.!?]\s+)(the comparison|check \d)", lambda m: m.group(1) + m.group(2)[0].upper() + m.group(2)[1:],
                  text)


def _sub(text: str, subs: list, where: str) -> str:
    for old, new in subs:
        if old not in text:
            raise SystemExit(f"reader substitution for {where} no longer finds {old!r}; update the substitutions")
        text = text.replace(old, new)
    return text


def reader_decisions() -> list:
    out = []
    for k, d in enumerate(definitions.DECISIONS, 1):
        subs = [(o, n) for i, o, n in READER_SUBS if i == d["id"]]
        out.append({"id": d["id"], "label": f"Decision {k}", "when": d["when"], "edited_for_readers": bool(subs),
                    "text": _codes(_sub(d["text"], subs, d["id"]) if subs else d["text"])})
    return out


def reader_amendments() -> list:
    out = []
    for k, a in enumerate(definitions.AMENDMENTS, 1):
        subs = [(o, n) for i, o, n in AMENDMENT_SUBS if i == a["id"]]
        out.append({"id": a["id"], "label": f"Amendment {k}", "when": a["when"], "edited_for_readers": bool(subs),
                    "replaces": _codes(a["replaces"], amendments=True),
                    "text": _codes(_sub(a["text"], subs, a["id"]) if subs else a["text"], amendments=True)})
    return out


def stats_and_checks() -> tuple[dict, list]:
    stats = json.loads((D / "stats.json").read_text())
    digest = stats["freeze"]["digest"]
    out = []
    for g in stats["gates"]:
        rec = json.loads((D / f"check_{g['id']}.json").read_text())
        if rec["freeze_digest"] != digest:
            raise SystemExit(f"{g['id']} comes from another freeze; run validate first")
        out.append({"id": g["id"], "number": len(out) + 1, "name": g["name"], "rule": _codes(g["rule"]),
                    "threshold": rec["threshold"], "outcome": rec["outcome"], "status": rec["status"],
                    "numbers": rec["numbers"], "rules_out": rec["rules_out"],
                    "words": wording.OUTCOME_WORDS[rec["outcome"]]})
    return stats, out


def verdicts(checks: list) -> list:
    """The fixed sentence for each outcome (wording.py), filled from the record's numbers; R-3's weakest
    alternative is named in words."""
    out = []
    for c in checks:
        n = dict(c["numbers"])
        if c["id"] == "R-1":
            n = {k: v for k, v in n.items() if k in ("n_tables", "n_failed")}
        if c["id"] == "R-3":
            n["weakest"] = ALT_SHOWN[n["weakest"]]
        o = c["outcome"]
        out.append({**c, "verdict": wording.fill(c["id"], o, n), "plain": wording.fill(c["id"], o, n, "plain")})
    return out


def load_after(stats: dict) -> dict:
    after = json.loads((D / "after_results.json").read_text())
    if after.get("freeze_digest") != stats["freeze"]["digest"]:
        raise SystemExit("after_results.json read another fingerprint: run make after again")
    return after


def _amendment_commits() -> list:
    """The commit that added each amendment, oldest first, grouped: when each was fixed, from git."""
    out = {}
    for a in definitions.AMENDMENTS:
        log = _git("log", "--format=%h %ct", "-S", f'"id": "{a["id"]}"', "--", "cases/energy-readiness/pipeline/definitions.py")
        if log:
            h, t = log.splitlines()[-1].split()
            out.setdefault((h, t), []).append(a["id"])
    return [{"commit": h, "time_utc": _utc(t), "amendments": [f"Amendment {i[1:]}" for i in ids]}
            for (h, t), ids in sorted(out.items(), key=lambda x: x[0][1])]


def _round(v, d):
    return None if v is None or not np.isfinite(v) else round(float(v), d)


def _indicator_value(k: str, v):
    """A raw indicator as the pages show it: shares as %, the rest as they are."""
    if v is None or not np.isfinite(v):
        return None
    return round(float(v) * 100, 1) if k in PERCENT else round(float(v), 2 if k == "A2" else 1)


def regencies_table(after: dict) -> list:
    """One row per regency on its 2024 code: the three parts in 2021 and 2024, the measures behind them, and the
    share of its villages using renewable energy in 2025. No overall score."""
    s = pd.read_parquet(D / "index" / "scores.parquet")
    gz = regions.load()
    xw = regions.crosswalk(gz).set_index("code_2021")["code_2024"]
    r = pd.read_parquet(OFF / "regions.parquet")
    reg24 = r[(r["wave"] == 2024) & (r["level"] == "regency")].set_index("code")
    prov24 = r[(r["wave"] == 2024) & (r["level"] == "province")].set_index("code")["name"]
    c = pd.read_parquet(OFF / "podes_2025.parquet")
    c = c[c["level"] == "regency"]
    use = c[c["item"] == "renewables_yes"].groupby("code")["count"].sum()
    counted = c[c["item"].isin(["renewables_yes", "renewables_no"])].groupby("code")["count"].sum()
    ren = use / counted.replace(0, np.nan)
    inds = [k for k in INDICATOR_SHOWN]
    rows = {}
    for code, x in reg24.iterrows():
        rows[code] = {"code": code, "name": x["name"], "province": x["province_code"],
                      "province_name": prov24.get(x["province_code"]), "city": int(code[2:4]) >= 71,
                      "parts": {}, "measures": {}, "scaled": {}, "renewables_2025": _round(ren.get(code), 4)}
    for wave in config.WAVES:
        w = s[(s["wave"] == wave) & (s["level"] == "regency")].copy()
        if wave == 2021:
            w["code"] = w["code"].map(lambda k: xw.get(k, k))
        for x in w.itertuples():
            row = rows.get(x.code)
            if row is None:
                raise SystemExit(f"regency {x.code} ({wave}) is not one of BPS's 2024 regencies")
            row["parts"][str(wave)] = {p: _round(getattr(x, p), 3) for p in ("A", "B", "C")}
            row["measures"][str(wave)] = {k: _indicator_value(k, getattr(x, k)) for k in inds}
            row["scaled"][str(wave)] = {k: _round(getattr(x, f"{k}_s"), 1) for k in inds}
    for code, d in after["measures_differ"]["by_regency"].items():   # a part's measures differ between the years
        rows[code]["measures_differ"] = d
    return [rows[k] for k in sorted(rows)]


def provinces_table() -> list:
    s = pd.read_parquet(D / "index" / "scores.parquet")
    r = pd.read_parquet(OFF / "regions.parquet")
    names = r[r["level"] == "province"].drop_duplicates("code", keep="last").set_index("code")["name"]
    rows = {}
    for x in s[s["level"] == "province"].itertuples():
        row = rows.setdefault(x.code, {"code": x.code, "name": names.get(x.code), "parts": {}, "measures": {}})
        row["parts"][str(x.wave)] = {p: _round(getattr(x, p), 1) for p in ("A", "B", "C")}
        row["measures"][str(x.wave)] = {k: _indicator_value(k, getattr(x, k)) for k in INDICATOR_SHOWN}
    return [rows[k] for k in sorted(rows)]


def article_base(stats: dict, checks: list, after: dict) -> dict:
    freezes = json.loads((D / "freeze.json").read_text())
    meta = json.loads((D / "index" / "meta.json").read_text())
    by = {c["id"]: c for c in checks}
    caps = {k: [_indicator_value(k, lo), _indicator_value(k, hi)] for k, (lo, hi) in meta["caps"].items()}
    steps = [("ca7d60c", "The plan, with its indicators, method, six checks and their pass marks"),
             ("e9bff23", "The checks as the code reads them, and the fixed sentence for every outcome")]
    return {
        "plan": config.PLAN,
        "rules_registered": [{"id": g["id"], "number": k, "name": g["name"], "rule": _codes(g["rule"]),
                              "threshold": g["threshold"]} for k, g in enumerate(config.GATES, 1)],
        "prereg_timeline": [{"commit": c, "what": w, "time_utc": _utc(_git("show", "-s", "--format=%ct", c))}
                            for c, w in steps],
        "amendment_commits": _amendment_commits(),
        "decisions": reader_decisions(),
        "amendments": reader_amendments(),
        "disclosed": list(config.DISCLOSED),
        "parts": {p: {"name": PART_SHOWN[p], "registered_name": config.PILLARS[p]["name"],
                      "indicators": {k: {"name": INDICATOR_SHOWN[k], "registered": v, "unit": UNITS[k], "caps": caps.get(k)}
                                     for k, v in config.PILLARS[p]["indicators"].items() if k not in config.DROPPED}}
                  for p in config.PILLARS},
        "dropped": {k: {"registered": config.PILLARS[k[0]]["indicators"][k], "by": _codes(f"A{a[1:]}", amendments=True)}
                    for k, a in config.DROPPED.items()},
        "left_out_of_index": {k: LEFT_OUT_SHOWN.get(k, v) for k, v in config.LEFT_OUT.items()},
        "overall_rule": "the mean of the three parts, equal weights; shown, with a ranking, only if check 3 passed",
        "winsor": list(config.WINSOR),
        "r1": {"left_out": after["left_out"], "n_tables": by["R-1"]["numbers"]["n_tables"],
               "n_failed": by["R-1"]["numbers"]["n_failed"], "per_wave": by["R-1"]["numbers"]["per_wave"]},
        "r3": {"alternatives": [{"id": k, "name": ALT_SHOWN[k], "rho": v} for k, v in by["R-3"]["numbers"]["rho"].items()],
               "n": by["R-3"]["numbers"]["n"]},
        "descriptive_registered": config.DESCRIPTIVE,
        "fingerprints": [{"frozen": f["frozen"], "digest": f["digest"][:16],
                          "note": FREEZE_NOTES[i] if i < len(FREEZE_NOTES) else "",
                          "n_code": f["n_code"], "n_inputs": f["n_inputs"]} for i, f in enumerate(freezes)],
        "sources": SOURCES,
        "bps_notice": config.BPS_NOTICE,
        "author_line": definitions.AUTHOR_LINE,
        "reproduce": {"dir": f"cases/{config.CASE}",
                      "commands": ["make official programmes trackers village coverage",
                                   "make freeze census index checks descriptive validate",
                                   "make after export geo hero tile"]},
        "code_commit": _git("rev-parse", "--short", "HEAD"),
    }


def descriptive_shown() -> dict:
    """The three comparisons without a pass mark, per part only: no overall score is shown (check 3)."""
    d = json.loads((D / "descriptive" / "descriptive.json").read_text())
    part = {"A_cei": "A", "B_er": "B", "C_gc": "C"}
    d1 = {w: {part[k]: v for k, v in d["D-1"][w].items() if k in part} for w in ("2021", "2024")}
    out_names = {"out_A": "Clean power built", "out_B": "Coal and gas flaring", "out_C": "Access to electricity"}
    d2 = [{"part": k[0], "outcome": out_names[k.split("_vs_")[1]], **v}
          for k, v in d["D-2"].items() if k[0] in "ABC" and "_vs_" in k]
    d3 = {p: d["D-3"][p] for p in ("A", "B", "C")}
    return {"d1": d1, "d2": d2, "d3": d3,
            "notes": {
                "d1": "CELIOS builds its province scores from village microdata with its own weights; this study's "
                      "province values come from BPS's printed tables, scaled as the regencies are. Correlations "
                      "only: CELIOS's scores are not reproduced here.",
                "d2": "The energy case's access pillar and this study's economic resilience both count households "
                      "with electricity, so part of their agreement is built in.",
                "d3": "Over the 32 provinces the 2022 split of Papua did not touch. Only correlations with CELIOS's "
                      "scores are shown here, so CELIOS's own changes are not."}}


def _w(n: int) -> str:
    words = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    return words[n] if 0 <= n < len(words) else f"{n:,}"


def lead(checks: list, stats: dict, after: dict, regs: list) -> dict:
    """The opening sentences on the three pages and the card, composed from the records."""
    by = {c["id"]: c for c in checks}
    n24 = sum(1 for r in regs if r["parts"].get("2024"))
    split = after["parts"]["split_2024"]
    passed, total = stats["counts"]["pass"], len(checks)
    r6 = by["R-6"]["numbers"]["rho"]
    shown_ranking = by["R-3"]["outcome"] == "passes"
    y0, y1, y3 = config.WAVES[0], config.WAVES[1], config.CHECK_WAVE
    no_ranking = ("one overall ranking is shown" if shown_ranking else
                  "no overall ranking is shown, because the order of regencies changed too much when the parts were "
                  "combined in other reasonable ways")
    return {
        "sentences": [
            f"This dashboard scores {n24:,} of Indonesia's {len(regs):,} regencies and cities on three parts of "
            f"readiness for the move from coal, oil and gas to clean energy: clean-energy initiatives, economic "
            f"resilience and government capacity, all measured from free government data.",
            f"It shows where each regency has a footing and where it needs support; {no_ranking}, and readiness in "
            f"{y0} did not predict where villages used renewable energy by {y3}.",
            f"Below: a map of every regency you can switch between parts and years, how the scores compare with "
            f"CELIOS's index, and the {_w(total)} checks set in advance, {_w(passed)} of which passed.",
        ],
        "answer": (f"No single list can say. Scored on three parts (clean-energy initiatives, economic resilience and "
                   f"government capacity), regencies often lead on one and trail on another, and the order changed too "
                   f"much under other reasonable ways of combining the parts for one ranking to hold. Readiness in "
                   f"{y0} also did not predict where villages used renewable energy by {y3}."
                   if not shown_ranking else
                   f"Scored on three parts, regencies can be ranked overall. Readiness in {y0} did "
                   f"{'' if by['R-6']['outcome'] == 'passes' else 'not '}predict where villages used renewable energy "
                   f"by {y3}."),
        "glance": {
            "what": (f"A readiness score for each of {n24:,} regencies and cities, in three parts, from BPS's village "
                     f"census books and other free government data, for {y0} and {y1}."),
            "why": (f"Moving from coal, oil and gas to clean energy needs villages and local governments that can take "
                    f"part. If you plan, fund or advise on energy programmes, these scores show for each regency which "
                    f"of three footings is in place and which is thin. One caution: regencies that scored higher in "
                    f"{y0} did not have more villages using renewable energy by {y3}."),
            "use": (f"Find your regency: its score on each part in {y0} and {y1}, the measures behind each score, and "
                    f"how many of its villages used renewable energy in {y3}."),
            "use_plain": (f"Find your regency: its score on each part in {y0} and {y1}, and how many of its villages "
                          f"used renewable energy in {y3}. The dashboard adds the measures behind each score."),
        },
        "numbers": {"regencies_scored_2024": n24, "regencies": len(regs), "split": split["n"], "split_of": split["of"],
                    "checks_passed": passed, "checks": total, "r6_rho": r6,
                    "r2_rho_2021": by["R-2"]["numbers"]["rho_2021"], "r2_rho_2024": by["R-2"]["numbers"]["rho_2024"],
                    "ranking_shown": shown_ranking},
    }


def summary(checks: list, stats: dict, after: dict, regs: list, provs: list) -> dict:
    by = {c["id"]: c for c in checks}

    def top(p: str, k: int = 5, low: bool = False) -> list:
        rows = [r for r in regs if r["parts"].get("2024") and r["parts"]["2024"][p] is not None]
        rows.sort(key=lambda r: r["parts"]["2024"][p], reverse=not low)
        return [{"code": r["code"], "name": r["name"], "province_name": r["province_name"],
                 "score": r["parts"]["2024"][p]} for r in rows[:k]]
    ren = [r["renewables_2025"] for r in regs if r["renewables_2025"] is not None]
    return {
        "title": "Ready for the Energy Transition?",
        "question": "Which regencies are ready for the energy transition?",
        "n_checks": len(checks), "counts": stats["counts"], "freeze": stats["freeze"],
        "prereg_commits": list(config.PREREG_COMMITS), "ranking_shown": by["R-3"]["outcome"] == "passes",
        "parts": {p: {"name": PART_SHOWN[p], "short": PART_SHORT[p],
                      "indicators": [k for k in config.PILLARS[p]["indicators"] if k not in config.DROPPED]}
                  for p in ("A", "B", "C")},
        "indicators": {k: {"name": v, "unit": UNITS[k]} for k, v in INDICATOR_SHOWN.items()},
        "top": {p: top(p) for p in ("A", "B", "C")},
        "after": after,
        "renewables_2025": {"median": float(np.median(ren)), "n": len(ren)},
        "descriptive": descriptive_shown(),
        "waves": list(config.WAVES), "check_wave": config.CHECK_WAVE,
        "bps_notice": config.BPS_NOTICE,
        "codab": "Outlines: HDX COD-AB (BPS, BIG), CC BY-IGO",
        "wording_rule": "Low readiness is a need, not a failing.",
    }


def main() -> None:
    stats, checks = stats_and_checks()
    if sum(stats["counts"].values()) != len(checks):
        raise SystemExit("the tally in stats.json does not match the checks")
    after = load_after(stats)
    checks = verdicts(checks)
    regs = regencies_table(after)
    provs = provinces_table()
    for row in regs + provs:
        if "overall" in json.dumps(row):
            raise SystemExit("an overall score reached a page row")
    _json(WEB / "checks.json", checks)
    _json(WEB / "regencies.json", regs, compact=True)
    _json(WEB / "provinces.json", provs)
    _json(WEB / "sources.json", SOURCES)
    summ = summary(checks, stats, after, regs, provs)
    summ["lead"] = lead(checks, stats, after, regs)
    _json(WEB / "summary.json", summ)
    _json(WEB / "article.json", article_base(stats, checks, after))
    for f in sorted(WEB.glob("*.json")):
        print(f"  [export] {f.name}: {f.stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
