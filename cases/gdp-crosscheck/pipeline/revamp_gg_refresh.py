"""Track REFRESH (gg): G-G1..G-G8 re-run as vintage 2026-10 (spec revamp-2026-10.md, D-G11), set beside September 2026.

Nothing here computes a check. The checks are the pipeline's own, unchanged: pass marks from config.py as committed in
ec955aa, code as tracked. This file only (1) builds a clean copy of that code to freeze and run from, (2) runs the
unchanged make targets there, and (3) collects the records and sets them beside the September ones.

Order (the brief's):
  1. in this case directory, the pipeline's own loaders, unchanged:
       make official indicators extra comtrade-partners portwatch ; make coverage
  2. python3 -I pipeline/revamp_gg_refresh.py iso <dir>
       Copies the code the freeze fingerprints (README.md, Makefile, pyproject.toml, pipeline/*.py) and GNUmakefile,
       exactly as tracked at COMMIT, into <dir>; <dir>/data is a link to this case's data/. Why a copy: freeze.py
       fingerprints every pipeline/*.py, and the other revamp tracks add their own files there while they work, so a
       freeze taken in place would record their unfinished code as part of these checks and break as soon as they
       saved a file. The copy also has its own web/, so `make validate` cannot write this case's web/.
  3. python3 -I pipeline/revamp_gg_refresh.py run <dir>
       make freeze ; make checks ; make validate, in <dir>, with this case's .venv; then confirms web/ is unchanged.
  4. uv run python pipeline/revamp_gg_refresh.py collect      (needs the case's venv: scipy, and validate.py)
       Copies the records to data/revamp/gg_2026-10/ and writes comparison.json (September against 2026-10, with the
       data that changed) and summary.json (one record per check in the revamp's result fields, also written to
       data/revamp/checks/<ID>.json like the other tracks' checks).

September is read from the tracked records the pages were built from, at COMMIT: web/public/data/stats.json (what
validate published) and web/src/data/checks.json (each check's full record, with its series). The September
per-check JSONs and freeze history themselves were on the research VM and are not in Cloud Storage.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
OUT = DATA / "revamp" / "gg_2026-10"
REL = "cases/gdp-crosscheck"
COMMIT = "f022d48"          # HEAD on 2026-10-25. Every fingerprinted file was last committed before the September
                            # freeze 26b8cb29 (by commit times; September's file hashes are on the research VM)
PREREG = "ec955aa"          # the pass marks (config.py)
VINTAGE = "2026-10"
IDS = [f"G-G{i}" for i in range(1, 9)]
PIPE_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "inconclusive"}   # the revamp's mapping
TOL = 1e-9


def git(*args) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout


def git_bytes(path: str, commit: str = COMMIT) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:{path}"], capture_output=True,
                          check=True).stdout


# ── 2. the clean copy ────────────────────────────────────────────────────────────────────
def code_files(commit: str = COMMIT) -> list[str]:
    names = git("ls-tree", "-r", "--name-only", commit, f"{REL}/").split()
    keep = []
    for n in names:
        rel = n[len(REL) + 1:]
        if rel in ("README.md", "Makefile", "GNUmakefile", "pyproject.toml") or \
                (rel.startswith("pipeline/") and rel.count("/") == 1 and rel.endswith(".py")):
            keep.append(rel)
    return sorted(keep)


def iso(dest: Path, commit: str = COMMIT) -> None:
    if git_bytes(f"{REL}/pipeline/config.py", commit) != git_bytes(f"{REL}/pipeline/config.py", PREREG):
        raise SystemExit(f"config.py at {commit} differs from the pre-registration {PREREG}; refusing")
    root = dest / "cases" / "gdp-crosscheck"
    if root.exists():
        shutil.rmtree(root)
    (root / "pipeline").mkdir(parents=True)
    files = code_files(commit)
    for rel in files:
        (root / rel).write_bytes(git_bytes(f"{REL}/{rel}", commit))
    (root / "data").symlink_to(DATA, target_is_directory=True)
    if (CASE / "uv.lock").exists():
        shutil.copy2(CASE / "uv.lock", root / "uv.lock")
    print(f"  copied {len(files)} files at {commit} to {root}; data -> {DATA}")
    for rel in files:
        print(f"    {rel}")


# ── 3. freeze, checks, validate in the copy ─────────────────────────────────────────────
def run(dest: Path) -> None:
    root = dest / "cases" / "gdp-crosscheck"
    env = {**os.environ, "UV_PROJECT_ENVIRONMENT": str(CASE / ".venv"), "UV_PYTHON_PREFERENCE": "only-managed",
           "UV_PYTHON": "3.12"}
    before = git("status", "--porcelain", "--", f"{REL}/web")
    for target in ("freeze", "checks", "validate"):
        print(f"  make {target}", flush=True)
        subprocess.run(["make", target], cwd=root, env=env, check=True)
    after = git("status", "--porcelain", "--", f"{REL}/web")
    if before != after or after.strip():
        raise SystemExit(f"web/ changed:\n{after}")
    print("  web/: unchanged (git status clean)")


# ── 4. collect and compare ──────────────────────────────────────────────────────────────
def load(p: Path):
    return json.loads(p.read_text())


def close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= TOL
    return a == b


def diff_rows(old: list, new: list, key, fields) -> dict:
    """Rows matched by key: which are new, which are gone, and every field that moved."""
    o = {key(r): r for r in old}
    n = {key(r): r for r in new}
    out = {"added": [k for k in n if k not in o], "dropped": [k for k in o if k not in n], "changed": {}}
    for f in fields:
        moved = [{"key": k, "september": o[k].get(f), "oct_2026": n[k].get(f)}
                 for k in n if k in o and not close(o[k].get(f), n[k].get(f))]
        if moved:
            out["changed"][f] = moved
    return out


def sector_diff(old: dict, new: dict) -> dict:
    per = lambda r: r["period"]
    d = diff_rows(old["series"], new["series"], per, ["official", "indicator", "role"])
    d["tested"] = {"september": [old["test"]["first"], old["test"]["last"], old["test"]["n"]],
                   "oct_2026": [new["test"]["first"], new["test"]["last"], new["test"]["n"]]}
    d["fitted_n"] = {"september": old["fit"]["n_train"], "oct_2026": new["fit"]["n_train"]}
    for k in ("indicator_info",):
        if old.get(k) != new.get(k):
            d[k] = {"september": old.get(k), "oct_2026": new.get(k)}
    return d


def port_level_moves(d: dict) -> list:
    """For each port quarter whose growth moved and whose year-earlier quarter did not, the cargo level now and the
    level September's growth implies on today's base (tonnes, var 68, months summed by the pipeline's own
    ports_quarterly)."""
    sys.path.insert(0, str(CASE / "pipeline"))
    from checks import ports_quarterly
    g, _ = ports_quarterly()
    lv = {(int(r.year), int(r.q)): float(r.level) for r in g.itertuples()}
    moved = {m["key"]: m for m in d.get("changed", {}).get("indicator", [])}
    out = []
    for per, m in moved.items():
        y, q = int(per[:4]), int(per[-1])
        if f"{y - 1} Q{q}" in moved or (y - 1, q) not in lv or (y, q) not in lv or m["september"] is None:
            continue
        implied = lv[(y - 1, q)] * (1 + m["september"] / 100)
        out.append({"period": per, "level_now_t": lv[(y, q)], "implied_september_t": implied,
                    "difference_t": lv[(y, q)] - implied})
    return out


def numbers(rec: dict) -> dict:
    sys.path.insert(0, str(CASE / "pipeline"))
    from validate import key_numbers          # the published key numbers, computed the way validate.py does
    return key_numbers(rec)


def compare(gid: str, old: dict, new: dict) -> dict:
    out = {"id": gid, "name": new["name"],
           "september": {"outcome": old["outcome"], "status": old["status"],
                         "computed": old.get("computed") or (old.get("run_history") or [{}])[-1].get("computed"),
                         "freeze_digest": (old.get("run_history") or [{}])[-1].get("freeze_digest"),
                         "numbers": old.get("numbers")},
           "oct_2026": {"outcome": new["outcome"], "status": new["status"], "computed": new.get("computed"),
                        "freeze_digest": new.get("freeze_digest"), "numbers": numbers(new)},
           "outcome_changed": old["outcome"] != new["outcome"]}
    if gid in ("G-G1", "G-G2", "G-G3"):
        out["data"] = sector_diff(old, new)
        if gid == "G-G2":
            out["data"]["level_moves"] = port_level_moves(out["data"])
            out["sensitivities"] = {"september": {x["key"]: x["outcome_if_it_decided"] for x in old["sensitivity_list"]},
                                    "oct_2026": {x["key"]: x["outcome_if_it_decided"] for x in new["sensitivity_list"]}}
    elif gid == "G-G4":
        out["data"] = {k: {**sector_diff(old["clauses"][k], new["clauses"][k]),
                           "outcome": {"september": old["clauses"][k]["outcome"],
                                       "oct_2026": new["clauses"][k]["outcome"]}}
                       for k in ("coal", "metal_ores")}
    elif gid == "G-G5":
        d = diff_rows(old["years"], new["years"], lambda r: r["year"], ["n", "rho", "role"])
        cells = {"official": 0, "electricity": 0, "added": 0}
        for y in new["years"]:
            oy = next((r for r in old["years"] if r["year"] == y["year"]), None)
            if not oy:
                continue
            op = {p["province"]: p for p in oy["provinces"]}
            for p in y["provinces"]:
                if p["province"] not in op:
                    cells["added"] += 1
                    continue
                for f in ("official", "electricity"):
                    cells[f] += not close(op[p["province"]][f], p[f])
        d["province_cells_changed"] = cells
        d["test_years"] = {"september": old["test_years"], "oct_2026": new["test_years"]}
        out["data"] = d
    elif gid == "G-G6":
        d = diff_rows(old["provinces"], new["provinces"], lambda r: r["province"],
                      ["n_train", "n_test", "test_mean", "train_mean", "train_sd", "in_band"])
        cells = {"accounts": 0, "survey": 0, "years_added": 0}
        for p in new["provinces"]:
            op = next((r for r in old["provinces"] if r["province"] == p["province"]), None)
            if not op:
                continue
            oy = {r["year"]: r for r in op["series"]}
            for r in p["series"]:
                if r["year"] not in oy:
                    cells["years_added"] += 1
                    continue
                for f in ("accounts", "survey"):
                    cells[f] += not close(oy[r["year"]][f], r[f])
        d["series_cells_changed"] = cells
        d["test_years"] = {"september": old["test_years"], "oct_2026": new["test_years"]}
        d["national"] = diff_rows(old["national"]["series"], new["national"]["series"], lambda r: r["year"],
                                  ["accounts", "survey", "gap"])
        out["data"] = d
    elif gid == "G-G7":
        d = diff_rows(old["series"], new["series"], lambda r: r["year"],
                      ["exports_fob_usd", "partners_all_cif_usd", "reporters_all", "ratio_all", "regular_coverage"])
        d["band"] = {"september": old["band"], "oct_2026": new["band"]}
        d["years_outside"] = {"september": old["years_outside"], "oct_2026": new["years_outside"]}
        out["sensitivities"] = {"september": {x["key"]: x["outcome_if_it_decided"] for x in old["sensitivity_list"]},
                                "oct_2026": {x["key"]: x["outcome_if_it_decided"] for x in new["sensitivity_list"]}}
        out["data"] = d
    elif gid == "G-G8":
        out["data"] = {k: {"september": old["pairs"][k]["periods"], "oct_2026": new["pairs"][k]["periods"]}
                       for k in ("manufacturing", "sea_transport")}
    return out


def value_of(gid: str, rec: dict) -> tuple:
    """(value, ci, extra) for the revamp's result fields. The interval for the sector checks is the one the
    registered test implies: m +/- t(0.975, n-1) x the Newey-West standard error, so it excludes 0 exactly when
    p < 0.05. Nothing else is computed."""
    from scipy import stats as st

    def ci(t):
        if t.get("se") is None or not t.get("n") or t["n"] < 2:
            return None
        h = float(st.t.ppf(0.975, t["n"] - 1)) * t["se"]
        return [t["m"] - h, t["m"] + h]
    if gid in ("G-G1", "G-G2", "G-G3"):
        t = rec["test"]
        return t["m"], ci(t), {"p": t["p"], "n_test": t["n"], "tested": [t["first"], t["last"]],
                               "r2_train": rec["fit"]["r2"], "unit": "points of growth, official minus fitted"}
    if gid == "G-G4":
        c = rec["clauses"]
        return ({k: c[k]["test"]["m"] for k in c}, {k: ci(c[k]["test"]) for k in c},
                {k: {"outcome": c[k]["outcome"], "p": c[k]["test"]["p"], "n_test": c[k]["test"]["n"],
                     "tested": [c[k]["test"]["first"], c[k]["test"]["last"]]} for k in c})
    if gid == "G-G5":
        return rec["median_rho_test"], None, {"test_years": rec["test_years"], "median_rho_train": rec["median_rho_train"]}
    if gid == "G-G6":
        return rec["share_in_band"], None, {"n_in_band": rec["n_in_band"], "n_provinces": rec["n_provinces"],
                                            "test_years": rec["test_years"]}
    if gid == "G-G7":
        return rec["n_outside"], None, {"years_outside": rec["years_outside"], "test_years": rec["test_years"],
                                        "band": rec["band"],
                                        "ratio_by_year": {r["year"]: r["ratio_all"] for r in rec["series"]
                                                          if r["year"] >= 2022}}
    if gid == "G-G8":
        return ({k: p["relative_to_base"] for k, p in rec["pairs"].items()}, None,
                {k: p["fell_below_floor"] for k, p in rec["pairs"].items()})
    return None, None, {}


LICENCE_BPS = "BPS terms of use, with attribution; licence not checked here (as in docs/gdp/research/measurement.md)"
BPS_URL = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{{th}}/key/{{key}}/"

# The BPS tables each check reads (config.OFFICIAL / INDICATORS_BPS vars), for its inputs list.
CHECK_VARS = {"G-G1": [104, 2084], "G-G2": [104, 68, 2348], "G-G3": [104, 859], "G-G4": [104, 508],
              "G-G5": [291, 859], "G-G6": [534, 1955], "G-G7": [], "G-G8": [104, 2084, 68]}


def utc(path: Path) -> str:
    return dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def raw_vintage(paths: list, frz: dict) -> dict:
    rels = [str(p.relative_to(DATA)) for p in paths]
    times = sorted(utc(p) for p in paths)
    return {"pulled_utc": [times[0], times[-1]] if times else None,
            "sha256_raw": {r: frz["inputs"].get(r) for r in rels}}


def bps_versions() -> dict:
    """Each BPS table's own `last_update` stamp, read from the raw responses as served (the vintage marker), with
    the years it returned and its title. Static table 945 carries `updt_date` instead."""
    sys.path.insert(0, str(CASE / "pipeline"))
    from config import INDICATORS_BPS, OFFICIAL
    spec = {**OFFICIAL, **INDICATORS_BPS}
    names = {v["var"]: k for k, v in spec.items()}
    meta = {**load(DATA / "official" / "meta.json"), **load(DATA / "indicators" / "meta.json")}
    out = {}
    for f in sorted((DATA / "raw" / "bps" / "0000").glob("var*_th*.json")):
        var = int(f.name[3:].split("_")[0])
        j = load(f)
        r = out.setdefault(var, {"name": names.get(var), "last_update": set(), "years": set(), "files": 0})
        r["files"] += 1
        if j.get("last_update"):
            r["last_update"].add(j["last_update"])
        r["years"] |= {int(t["label"]) for t in j.get("tahun") or [] if str(t.get("label")).isdigit()}
    res = {str(v): {"name": r["name"], "title": (meta.get(r["name"]) or {}).get("title"),
                    "what": (spec.get(r["name"]) or {}).get("what"),
                    "last_update": sorted(r["last_update"]), "files": r["files"],
                    "years": [min(r["years"]), max(r["years"])] if r["years"] else None} for v, r in sorted(out.items())}
    st = DATA / "raw" / "bps" / "statictable_945.json"
    if st.exists():
        d = load(st).get("data") or {}
        res["statictable_945"] = {"name": "susenas", "updt_date": d.get("updt_date"), "title": d.get("title")}
    return res


def inputs_for(gid: str, tables: dict, frz: dict) -> list:
    out = []
    for v in CHECK_VARS[gid]:
        t = tables[str(v)]
        files = sorted((DATA / "raw" / "bps" / "0000").glob(f"var{v}_th*.json"))
        out.append({"dataset": f"BPS WebAPI var {v}: {t['title']}", "what": t["what"],
                    "publisher": "BPS (Statistics Indonesia)",
                    "vintage": {"last_update": t["last_update"], **raw_vintage(files, frz)},
                    "dates": f"{t['years'][0]}-{t['years'][1]}", "url": BPS_URL.format(var=v), "licence": LICENCE_BPS})
    if gid == "G-G6":
        t = tables["statictable_945"]
        out.append({"dataset": f"BPS static table 945: {t['title']}",
                    "what": "Susenas average monthly spending per person by province, March round, nominal rupiah",
                    "publisher": "BPS (Statistics Indonesia)",
                    "vintage": {"updt_date": t["updt_date"], **raw_vintage([DATA / "raw/bps/statictable_945.json"], frz)},
                    "dates": "2011-2025",
                    "url": "https://webapi.bps.go.id/v1/api/view/model/statictable/lang/ind/domain/0000/id/945/key/{key}/",
                    "licence": LICENCE_BPS})
    if gid == "G-G7":
        for tag, what in (("partners_import_from_idn_totals", "every reporter's imports from Indonesia (partner 360)"),
                          ("idn_export_to_world_totals", "Indonesia's exports to the world"),
                          ("idn_export_by_partner_totals", "Indonesia's exports by partner (a sensitivity only)")):
            files = sorted((DATA / "raw" / "comtrade").glob(f"{tag}_*.json"))
            out.append({"dataset": f"UN Comtrade public preview API, HS, cmdCode TOTAL, annual: {what}",
                        "what": what, "publisher": "United Nations Statistics Division (UN Comtrade)",
                        "vintage": {"release_stamp": None, **raw_vintage(files, frz)},
                        "dates": "2011-2025 (ingest_extra.YEARS)",
                        "url": "https://comtradeapi.un.org/public/v1/preview/C/A/HS",
                        "licence": "UN Comtrade terms of use; licence not checked here"})
    return out


def last_period(series: list, field: str):
    rows = [r for r in series if r.get(field) is not None]
    return rows[-1]["period"] if rows else None


def latest_note(gid: str, new: dict, old: dict, t: dict) -> str:
    """How far each series reaches in both vintages, read from the records, and each BPS table's own stamp."""
    def stamp(*vs):
        return "; ".join(f"var {v} ({t[str(v)]['name']}) last updated {', '.join(t[str(v)]['last_update'])}" for v in vs)

    def reach(n, o, label=""):
        return (f"{label}official to {last_period(n['series'], 'official')} (September "
                f"{last_period(o['series'], 'official')}), the indicator to {last_period(n['series'], 'indicator')} "
                f"(September {last_period(o['series'], 'indicator')})")
    if gid in ("G-G1", "G-G2", "G-G3"):
        return (f"Latest data: {reach(new, old)}. {stamp(*CHECK_VARS[gid])}. A period is tested only when both series "
                "have it.")
    if gid == "G-G4":
        return ("Latest data: " + "; ".join(reach(new["clauses"][k], old["clauses"][k], f"{k.replace('_', ' ')}: ")
                                           for k in ("coal", "metal_ores"))
                + f". {stamp(104, 508)}. A year is tested only when both series have it.")
    if gid == "G-G5":
        return (f"Latest data: official provincial growth to {t['291']['years'][1]}, electricity distributed to "
                f"{t['859']['years'][1]}; years with both: {new['years'][0]['year']}-{new['years'][-1]['year']} "
                f"(September {old['years'][0]['year']}-{old['years'][-1]['year']}). {stamp(291, 859)}.")
    if gid == "G-G6":
        ny, oy = new["national"]["series"][-1]["year"], old["national"]["series"][-1]["year"]
        s = t["statictable_945"]
        return (f"Latest data: household spending in the accounts and in Susenas both to {ny} (September {oy}). "
                f"{stamp(534, 1955)}; static table 945 updated {s['updt_date']}.")
    if gid == "G-G7":
        n, o = new["series"][-1], old["series"][-1]
        return (f"Latest data: years {new['series'][0]['year']}-{n['year']} (September {o['year']}), the years "
                f"ingest_extra.py asks for; {n['reporters_all']} partners have reported {n['year']} (September "
                f"{o['reporters_all']}).")
    if gid == "G-G8":
        return ("Latest data: the G-G1 and G-G2 series; later period " + "; ".join(
            f"{k} {p['periods']['late']['years'][0]}-{p['periods']['late']['years'][1]}, n={p['periods']['late']['n']} "
            f"(September n={old['pairs'][k]['periods']['late']['n']})" for k, p in new["pairs"].items()) + ".")
    return ""


def change_note(c: dict) -> list:
    """What moved between September and 2026-10, in words, from the comparison."""
    d, gid, out = c["data"], c["id"], []

    def sector(x, label=""):
        tested = x["tested"]
        same = tested["september"] == tested["oct_2026"]
        s = (f"{label}tested {tested['oct_2026'][0]}-{tested['oct_2026'][1]} (n={tested['oct_2026'][2]})"
             + (", as in September" if same else f"; September {tested['september'][0]}-{tested['september'][1]} "
                                                  f"(n={tested['september'][2]})"))
        ch = x.get("changed", {})
        parts = []
        for f, word in (("official", "official growth"), ("indicator", "the indicator's growth")):
            moved = ch.get(f, [])
            if moved:
                big = max(abs((m["oct_2026"] or 0) - (m["september"] or 0)) for m in moved)
                parts.append(f"{word} moved in {len(moved)} period(s) ({', '.join(str(m['key']) for m in moved)}; "
                             f"largest move {big:.1g} points)")
            else:
                parts.append(f"{word} unchanged in every period both vintages have")
        if x.get("added"):
            parts.append(f"periods new in either series: {', '.join(map(str, x['added']))}")
        return s + "; " + "; ".join(parts) + "."
    if gid in ("G-G1", "G-G2", "G-G3"):
        out.append("Data: " + sector(d))
    elif gid == "G-G4":
        for k in ("coal", "metal_ores"):
            out.append("Data: " + sector(d[k], f"{k.replace('_', ' ')} clause ({d[k]['outcome']['oct_2026']}): "))
    elif gid == "G-G5":
        out.append(f"Data: test years {d['test_years']['oct_2026']} (September {d['test_years']['september']}); "
                   f"province values changed: {d['province_cells_changed']}; yearly correlations changed in "
                   f"{len(d.get('changed', {}).get('rho', []))} year(s).")
    elif gid == "G-G6":
        out.append(f"Data: test years {d['test_years']['oct_2026']} (September {d['test_years']['september']}); "
                   f"province series cells changed: {d['series_cells_changed']}; province bands changed in "
                   f"{len(d.get('changed', {}).get('in_band', []))} province(s); national series rows changed: "
                   f"{sum(len(v) for v in d['national'].get('changed', {}).values())}.")
    elif gid == "G-G7":
        ch = d.get("changed", {})
        ratio = {m["key"]: m for m in ch.get("ratio_all", [])}
        rep = {m["key"]: m for m in ch.get("reporters_all", [])}
        bits = []
        for y in sorted(set(ratio) | set(rep)):
            r, n = ratio.get(y), rep.get(y)
            bits.append(f"{y}: ratio {r['september']:.6f} -> {r['oct_2026']:.6f}" if r else f"{y}: ratio unchanged")
            if n:
                bits[-1] += f", reporters {n['september']} -> {n['oct_2026']}"
        band_same = d["band"]["september"] == d["band"]["oct_2026"]
        out.append("Data: partners' records arrived late for recent years: " + "; ".join(bits) + ". Indonesia's own "
                   f"exports {'unchanged' if 'exports_fob_usd' not in ch else 'changed'}. Band 2012-2019 "
                   f"{'unchanged' if band_same else 'changed'} "
                   f"[{d['band']['oct_2026']['lo']:.4f}, {d['band']['oct_2026']['hi']:.4f}]; years outside "
                   f"{d['years_outside']['oct_2026']} (September {d['years_outside']['september']}).")
        s = c["sensitivities"]
        moved = [f"{k}: {s['september'].get(k)} -> {v}" for k, v in s["oct_2026"].items() if s["september"].get(k) != v]
        if moved:
            out.append("Sensitivities that decide nothing, changed: " + "; ".join(moved) + ".")
    elif gid == "G-G8":
        bits = []
        for k, v in d.items():
            for per in ("base", "mid", "late"):
                a, b = v["september"][per], v["oct_2026"][per]
                for f in ("sd_official", "sd_indicator"):
                    if not close(a[f], b[f]):
                        bits.append(f"{k} {per} {f} {a[f]:.9g} -> {b[f]:.9g}")
        out.append("Data: " + ("; ".join(bits) if bits else "every standard deviation unchanged") +
                   " (the periods' series come from G-G1 and G-G2).")
    if gid == "G-G2" and d.get("level_moves"):
        out.append("Port cargo levels behind those moves (var 68, tonnes, September's level implied from its growth on "
                   "today's year-earlier level): " + "; ".join(
                       f"{m['period']} {m['level_now_t']:,.0f} now against {m['implied_september_t']:,.2f} "
                       f"(difference {m['difference_t']:+.2f} t)" for m in d["level_moves"]) + ".")
    if gid == "G-G8":
        out.append("Any move here comes from the G-G1 and G-G2 series; see G-G2 for the port-cargo levels behind it.")
    return out


def rules_record(gid: str, new: dict, old: dict, c: dict, tables: dict, frz: dict) -> dict:
    v, ci, extra = value_of(gid, new)
    sv, sci, sextra = value_of(gid, old)
    notes = [f"Vintage {VINTAGE} of a registered check (spec D-G11): config.py as committed in {PREREG} "
             f"(byte-identical at {COMMIT}), the pipeline code as tracked at {COMMIT}, run by the unchanged make targets "
             f"(freeze, checks, validate) in a clean copy of that code; freeze {frz['digest'][:16]} "
             f"({frz['n_code']} code files, {frz['n_inputs']} input files), frozen {frz['frozen']}.",
             latest_note(gid, new, old, tables), *change_note(c)]
    if new.get("deviation"):
        notes.append("The pipeline's own deviation note: " + new["deviation"])
    if new["outcome"] == "inconclusive":
        notes.append("The pipeline's own status word for inconclusive is 'disclosed'.")
    if ci is not None:
        notes.append("ci: m +/- t(0.975, n-1) x the Newey-West standard error of the registered test, so it excludes 0 "
                     "exactly when p < 0.05; derived from the record, not a pass mark.")
    return {
        "id": gid, "track": "refresh (revamp_gg_)", "spec": "D-G11: G-G1..G-G8 re-run with the latest data, vintage 2026-10",
        "status": PIPE_STATUS[new["outcome"]], "outcome": new["outcome"], "value": v, "ci": ci, "details": extra,
        "pass_mark": f"{new['rule']} (threshold {json.dumps(new['threshold'])}; registered in config.py, {PREREG})",
        "inputs": inputs_for(gid, tables, frz), "notes": notes, "computed_utc": new["computed"], "vintage": VINTAGE,
        "freeze_digest": new["freeze_digest"], "pipeline_record": f"data/revamp/gg_2026-10/check_{gid}.json",
        "september": {"status": PIPE_STATUS[old["outcome"]], "outcome": old["outcome"], "value": sv, "ci": sci,
                      "details": sextra, "computed_utc": c["september"]["computed"],
                      "freeze_digest": c["september"]["freeze_digest"],
                      "record": f"{REL}/web/src/data/checks.json and web/public/data/stats.json at {COMMIT}"},
        "outcome_changed": c["outcome_changed"],
    }


def collect() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    stats = load(DATA / "stats.json")
    freezes = load(DATA / "freeze.json")
    names = [f"check_{g}.json" for g in IDS] + ["stats.json", "freeze.json", "coverage.json", "context.json",
                                                 "portwatch_panel.json"]
    for n in names:
        shutil.copy2(DATA / n, OUT / n)
    for sub in ("official", "indicators"):
        if (DATA / sub / "meta.json").exists():
            shutil.copy2(DATA / sub / "meta.json", OUT / f"{sub}_meta.json")
    if (CASE / "uv.lock").exists():
        shutil.copy2(CASE / "uv.lock", OUT / "uv.lock")
    sep_stats = json.loads(git_bytes(f"{REL}/web/public/data/stats.json"))
    sep_recs = {r["id"]: r for r in json.loads(git_bytes(f"{REL}/web/src/data/checks.json"))}
    new = {g: load(DATA / f"check_{g}.json") for g in IDS}
    cmp = [compare(g, sep_recs[g], new[g]) for g in IDS]
    last = freezes[-1]
    comparison = {
        "vintage": VINTAGE, "spec": "cases/gdp-crosscheck/spec/revamp-2026-10.md, D-G11", "prereg_commit": PREREG,
        "code_commit": COMMIT,
        "september": {"freeze": sep_stats["freeze"], "counts": sep_stats["counts"],
                      "source": f"{REL}/web/public/data/stats.json and web/src/data/checks.json at {COMMIT}"},
        "oct_2026": {"freeze": {k: last[k] for k in ("frozen", "digest", "n_code", "n_inputs")},
                     "freezes_in_history": len(freezes), "counts": stats["counts"],
                     "code_files": sorted(last["code"]), "bps_tables": bps_versions()},
        "checks": cmp,
    }
    (OUT / "comparison.json").write_text(json.dumps(comparison, indent=1, ensure_ascii=False, default=str))
    tables = comparison["oct_2026"]["bps_tables"]
    recs = [rules_record(g, new[g], sep_recs[g], next(x for x in cmp if x["id"] == g), tables, last) for g in IDS]
    (OUT / "summary.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False, default=str))
    checks_dir = DATA / "revamp" / "checks"
    checks_dir.mkdir(parents=True, exist_ok=True)
    for r in recs:
        (checks_dir / f"{r['id']}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    print(f"  wrote {OUT.relative_to(CASE)}: {', '.join(sorted(p.name for p in OUT.iterdir()))}")
    print(f"  wrote {checks_dir.relative_to(CASE)}: {', '.join(r['id'] + '.json' for r in recs)}")
    for c in cmp:
        print(f"  {c['id']:5s} September {c['september']['outcome']:12s} -> 2026-10 {c['oct_2026']['outcome']:12s}"
              f"{'  CHANGED' if c['outcome_changed'] else ''}")


def main() -> None:
    cmd, *rest = sys.argv[1:] or ["help"]
    if cmd == "iso":
        iso(Path(rest[0]).resolve(), *(rest[1:2] or [COMMIT]))
    elif cmd == "run":
        run(Path(rest[0]).resolve())
    elif cmd == "collect":
        collect()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
