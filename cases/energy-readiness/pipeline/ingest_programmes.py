"""Government programmes: ESDM's solar street lights (PJU-TS), counted by regency and install year.

ESDM One Map's PJU-TS layer has one point per light (114,923 on 9 October 2026), each with its install year
and the province, regency, kecamatan and desa named in its record. The server adds them up (`outStatistics`,
grouped), so only those counts are fetched: no point and no coordinate is ever requested, saved or published
(ESDM's access decree marks the layer view-only).

How a record is placed in a regency (definition D3 as amended by A2):
1. Points without an install year are left out.
2. Names are cleaned of contract words first: 'Lot', 'Paket' and their numbers, and in a regency name a lot
   number printed without its word ('Garut 3'; no regency name ends in a number).
3. The regency name is matched within its province (regions.Gazetteer: without 'Kabupaten', 'Kab.', 'Kota',
   punctuation, spaces and case). Failing that, a name one letter away from exactly one regency of its
   province is matched, and listed.
4. A record with a blank regency name is placed through BPS's list of kecamatan in its province (the code
   bridge, 2024 period): a kecamatan name found in exactly one regency places it there; a name found in
   several is settled by the desa name if that occurs in only one of them (the bridge's desa lists, fetched
   only for those kecamatan); otherwise it is left out and listed. These records are fetched grouped by
   province, kecamatan, desa and year, one query per province as printed (the server does not page grouped
   counts), and must add up to the blank-name counts of the main query.
Everything left out is listed in data/programmes/pjuts_unmatched.json; data/programmes/pjuts_checks.json gives,
per install year, the points placed by regency name, by one-letter match, by kecamatan and by desa, and those
left out.

Output, data/programmes/pjuts_counts.parquet: code, level, year (install year), count.
- level 'regency': the 514 regencies on their 2024 codes;
- level 'regency_2021': the 26 regencies the 2022 Papua split renumbered, again under their 2021 codes with the
  same counts, so a 2021-wave table finds them under its own codes (summing all rows would count them twice);
- level 'province': the 38 provinces of 2024, each the sum of its regencies. The 2021 wave's Papua (94) and
  Papua Barat (91) were larger; their 2021 totals are the sums of their 2021 regencies, not these rows.

    uv run python pipeline/ingest_programmes.py [pjuts]
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict

import pandas as pd

import config
import regions
import util

# Common abbreviations of regency names seen in the layer's records; listed as suggestions, never applied.
ABBREVIATIONS = {"PANGKEP": "Pangkajene dan Kepulauan", "MUBA": "Musi Banyuasin", "PALI": "Penukal Abab Lematang Ilir",
                 "MURATARA": "Musi Rawas Utara", "SIDRAP": "Sidenreng Rappang"}
STATS = json.dumps([{"statisticType": "count", "onStatisticField": "objectid", "outStatisticFieldName": "n"}])
GROUP = "provinsi,kabupaten,tahun_pasa"
GROUP_BLANK = "provinsi,kecamatan,desa,tahun_pasa"
BRIDGE_PERIOD = regions.PERIODS[2024]
METHODS = ("regency_name", "one_letter", "kecamatan", "desa", "left_out")
_CONTRACT = re.compile(r"\b(?:lot|paket|pkt)\b\.?\s*(?:no\.?\s*)?(?:\d+|[ivx]+\b)?", re.I)
_PLACE_WORDS = {"kecamatan": {"KECAMATAN", "KEC", "DISTRIK"},
                "desa": {"DESA", "KELURAHAN", "KEL", "KAMPUNG", "KAMPONG", "GAMPONG", "NAGARI"}}


def _out():
    p = config.DATA / "programmes"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _query(base: str, dest, where: str, group: str) -> list[dict]:
    """Grouped point counts as the server computes them. It answers at most 2,000 groups and ignores paging for
    grouped counts, so a query that hits the limit is refused here, never trusted."""
    j = util.get_json(f"{base}/query", dest, params={"where": where, "groupByFieldsForStatistics": group,
                                                     "outStatistics": STATS, "returnGeometry": "false",
                                                     "orderByFields": group, "f": "json"})
    if "error" in j:
        raise SystemExit(f"PJU-TS: the server refused a grouped count ({where}): {j['error']}")
    if j.get("exceededTransferLimit"):
        raise SystemExit(f"PJU-TS: a grouped count hit the server's limit ({where}); split it further")
    return [f["attributes"] for f in j.get("features", [])]


def _sql(value: str) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def clean_regency(name: str) -> str:
    """A regency name without contract words and their numbers, nor a lot number at its end."""
    s = _CONTRACT.sub(" ", str(name or ""))
    return re.sub(r"\s+\d+\s*$", "", s).strip()


def _place_key(name: str, kind: str) -> str:
    """Matching key of a kecamatan or desa name: contract words, bracketed text and a leading 'Kecamatan',
    'Distrik', 'Desa', 'Kelurahan' and the like removed; then letters and digits only, upper case."""
    s = re.sub(r"\(.*?\)", " ", _CONTRACT.sub(" ", str(name or ""))).upper()
    words = [w for w in re.split(r"[\s.]+", s) if w]
    while words and words[0] in _PLACE_WORDS[kind]:
        words = words[1:]
    return re.sub(r"[^A-Z0-9]", "", "".join(words))


class _Places:
    """BPS's kecamatan (and, when needed, desa) lists from the code bridge, by folded province."""

    def __init__(self, gz: regions.Gazetteer):
        self.gz = gz
        self._kec: dict[str, dict[str, set[tuple[str, str]]]] = {}
        self._desa: dict[str, set[str]] = {}

    def _bridge(self, level: str, parent: str) -> list[dict]:
        return util.get_json(regions.BRIDGE, config.RAW / "bps_bridge" / BRIDGE_PERIOD / f"{level}_{parent}.json",
                             params={"level": level, "parent": parent, "periode_merge": BRIDGE_PERIOD}) or []

    def kecamatan(self, province: str) -> dict[str, set[tuple[str, str]]]:
        """kecamatan key -> {(regency code, kecamatan code)} for every regency of the folded province."""
        group = regions.fold(province)
        if group not in self._kec:
            df = self.gz.df
            regs = df[(df.wave == 2024) & (df.level == "regency") & (df.province_code.map(regions.fold) == group)]
            idx: dict[str, set[tuple[str, str]]] = defaultdict(set)
            for kab in regs.code:
                rows = self._bridge("kecamatan", kab)
                if not rows:
                    raise SystemExit(f"BPS bridge {BRIDGE_PERIOD}: no kecamatan for regency {kab}")
                for k in rows:
                    for nm in {k.get("nama_bps"), k.get("nama_dagri")} - {None, ""}:
                        idx[_place_key(nm, "kecamatan")].add((kab, k["kode_bps"]))
            self._kec[group] = idx
        return self._kec[group]

    def desa_keys(self, kecamatan_code: str) -> set[str]:
        if kecamatan_code not in self._desa:
            self._desa[kecamatan_code] = {_place_key(nm, "desa") for d in self._bridge("desa", kecamatan_code)
                                          for nm in (d.get("nama_bps"), d.get("nama_dagri")) if nm}
        return self._desa[kecamatan_code]


def _suggest(gz: regions.Gazetteer, prov: str, kab: str) -> dict | None:
    """What a record left out would match under rules A2 does not have: listed for review, never applied."""
    pcs = [gz.province(prov)] if gz.province(prov) else gz.province_near(prov)
    if len(pcs) != 1 or not kab.strip():
        return None
    pc, name = pcs[0], dict(zip(gz.df.loc[gz.df.wave == 2024, "code"], gz.df.loc[gz.df.wave == 2024, "name"]))
    abbrev = ABBREVIATIONS.get(regions.norm(clean_regency(kab)))
    for rule, k in (("'Pemda' dropped", re.sub(r"^\s*(PEMDA|Pemkab|Pemkot)\s+", "", kab, flags=re.I)),
                    ("abbreviation", abbrev or kab)):
        c = gz.regency(k, pc, wave=2024) if k != kab else None
        if c:
            return {"code": c, "name": name[c], "rule": rule}
    near = gz.regency_near(clean_regency(kab), [pc], wave=2024)
    if len(near) == 1 and not gz.province(prov):
        return {"code": near[0], "name": name[near[0]], "rule": f"province one letter off, read as {name[pc]}"}
    return None


def _year(y) -> str:
    return str(int(y)) if y is not None and 2000 <= y <= 2100 else "none"


def load_pjuts(place_provinces: list[str] | None = None) -> None:
    """Count the lights by regency. `place_provinces` (BPS province codes) limits the kecamatan placement of
    blank-name records to those provinces, for a test; the record then says so, and the rest are left out."""
    base = config.ESDM_PJUTS
    raw = config.RAW / "esdm" / "pjuts"
    layer = util.get_json(base, raw / "layer.json", params={"f": "json"})
    fields = {f["name"] for f in layer.get("fields", [])}
    if not {"provinsi", "kabupaten", "kecamatan", "desa", "tahun_pasa", "objectid"} <= fields:
        raise SystemExit(f"PJU-TS: the layer's fields changed: {sorted(fields)}")
    total = util.get_json(f"{base}/query", raw / "count.json",
                          params={"where": "1=1", "returnCountOnly": "true", "f": "json"})["count"]
    groups = _query(base, raw / "counts_by_province_regency_year.json", "1=1", GROUP)
    if sum(g["n"] for g in groups) != total:
        raise SystemExit(f"PJU-TS: the grouped counts add to {sum(g['n'] for g in groups):,}, the layer has {total:,}")
    gz = regions.Gazetteer()
    places = _Places(gz)
    name24 = dict(zip(gz.df.loc[gz.df.wave == 2024, "code"], gz.df.loc[gz.df.wave == 2024, "name"]))
    tally = defaultdict(lambda: dict.fromkeys(METHODS, 0))          # install year -> method -> points
    rows, named_left, blank_left, listed = [], {}, defaultdict(int), {"one_letter": {}, "contract_words": {},
                                                                       "settled_by_desa": {}}

    def place(code: str, y: str, n: int, method: str) -> None:
        tally[y][method] += n
        rows.append({"code": code, "year": int(y), "count": n})

    # records with a regency name
    blank_values, blank_main = set(), defaultdict(int)
    for gr in groups:
        y, n, prov, kab = _year(gr.get("tahun_pasa")), int(gr["n"]), gr.get("provinsi") or "", gr.get("kabupaten")
        if not (kab or "").strip():
            blank_values.add(kab)
            blank_main[prov] += n
            continue
        if y == "none":
            tally[y]["left_out"] += n
            continue
        pc = gz.province(prov)
        cleaned = clean_regency(kab)
        code = gz.regency(cleaned, pc, wave=2024) if pc else None
        method = "regency_name"
        if code is None and pc:
            near = gz.regency_near(cleaned, [pc], wave=2024)
            if len(near) == 1:
                code, method = near[0], "one_letter"
                e = listed["one_letter"].setdefault(f"{prov} | {kab}", {"matched": f"{code} {name24[code]}", "points": 0})
                e["points"] += n
        if code is not None and cleaned != kab.strip():
            e = listed["contract_words"].setdefault(f"{prov} | {kab}", {"read_as": cleaned, "points": 0})
            e["points"] += n
        if code is None:
            u = named_left.setdefault(f"{prov} | {kab}", {"provinsi": prov, "kabupaten": kab, "province_matched": pc,
                                                          "by_year": {}, "points": 0,
                                                          "suggested_not_applied": _suggest(gz, prov, kab)})
            u["by_year"][y] = u["by_year"].get(y, 0) + n
            u["points"] += n
            tally[y]["left_out"] += n
            continue
        place(code, y, n, method)

    # records without one: placed by kecamatan, and by desa where the kecamatan name is in several regencies
    blank_sql = " OR ".join(["kabupaten IS NULL" if v is None else f"kabupaten = {_sql(v)}" for v in sorted(
        blank_values, key=lambda v: (v is None, v or ""))]) or "1=0"
    attempted = []
    for prov, n_main in sorted(blank_main.items(), key=lambda kv: -kv[1]):
        pc = gz.province(prov)
        if pc is None or (place_provinces is not None and pc not in place_provinces):
            reason = "province not recognised" if pc is None else "not attempted in this run (test)"
            for gr in groups:
                if (gr.get("provinsi") or "") == prov and not (gr.get("kabupaten") or "").strip():
                    tally[_year(gr.get("tahun_pasa"))]["left_out"] += int(gr["n"])
            blank_left[(prov, "", reason)] += n_main
            continue
        attempted.append(prov)
        slug = re.sub(r"[^A-Za-z0-9]+", "_", prov).strip("_") or "blank"
        detail = _query(base, raw / f"blank_regency_by_kecamatan_desa_year_{slug}.json",
                        f"({blank_sql}) AND provinsi = {_sql(prov)}", GROUP_BLANK)
        if sum(int(d["n"]) for d in detail) != n_main:
            raise SystemExit(f"PJU-TS: {prov}: the kecamatan counts add to {sum(d['n'] for d in detail):,}, the "
                             f"blank-regency count is {n_main:,}")
        kec_index = places.kecamatan(pc)
        for d in detail:
            y, n = _year(d.get("tahun_pasa")), int(d["n"])
            if y == "none":
                tally[y]["left_out"] += n
                continue
            kk = _place_key(d.get("kecamatan"), "kecamatan")
            cands = kec_index.get(kk, set()) if kk else set()
            regs = {r for r, _ in cands}
            if len(regs) == 1:
                place(regs.pop(), y, n, "kecamatan")
                continue
            if len(regs) > 1:
                dk = _place_key(d.get("desa"), "desa")
                hit = {r for r, kc in cands if dk and dk in places.desa_keys(kc)}
                if len(hit) == 1:
                    code = hit.pop()
                    e = listed["settled_by_desa"].setdefault(f"{prov} | {d.get('kecamatan')} | {d.get('desa')}",
                                                             {"placed_in": f"{code} {name24[code]}", "points": 0})
                    e["points"] += n
                    place(code, y, n, "desa")
                    continue
                reason = "kecamatan in several regencies; desa does not settle it"
            else:
                reason = "no kecamatan name" if not kk else "kecamatan not in the province's list"
            tally[y]["left_out"] += n
            blank_left[(prov, d.get("kecamatan") or "", reason)] += n

    # the table
    reg = pd.DataFrame(rows).groupby(["code", "year"], as_index=False)["count"].sum()
    reg.insert(1, "level", "regency")
    xw = regions.crosswalk(gz.df)
    moved = xw[xw.code_2021 != xw.code_2024].set_index("code_2024")["code_2021"]
    old = reg[reg.code.isin(moved.index)].assign(code=lambda d: d.code.map(moved), level="regency_2021")
    prov_rows = (reg.assign(code=reg.code.map(lambda c: gz.province_of(c, 2024)))
                 .groupby(["code", "year"], as_index=False)["count"].sum())
    prov_rows.insert(1, "level", "province")
    out = pd.concat([reg, old, prov_rows], ignore_index=True)[["code", "level", "year", "count"]]
    placed = int(reg["count"].sum())
    left = sum(t["left_out"] for t in tally.values())
    if placed + left != total or int(prov_rows["count"].sum()) != placed:
        raise SystemExit(f"PJU-TS: placed {placed:,} and left out {left:,} do not add up to {total:,}")
    o = _out()
    out.to_parquet(o / "pjuts_counts.parquet", index=False)
    by_year = {y: tally[y] for y in sorted(tally)}
    totals = {m: sum(t[m] for t in tally.values()) for m in METHODS}
    (o / "pjuts_checks.json").write_text(json.dumps(
        {"layer": base, "points": total, "rule": "D3 as amended by A2", "bridge_period": BRIDGE_PERIOD,
         "blank_regency_provinces_placed": "all" if place_provinces is None else attempted,
         "points_by_install_year_and_method": by_year, "totals": totals,
         "one_letter_matches": listed["one_letter"], "contract_words_removed": listed["contract_words"],
         "settled_by_desa": listed["settled_by_desa"]}, indent=1))
    unm = sorted(named_left.values(), key=lambda u: -u["points"])
    blank = [{"provinsi": p, "kecamatan": k, "reason": r, "points": n}
             for (p, k, r), n in sorted(blank_left.items(), key=lambda kv: -kv[1])]
    (o / "pjuts_unmatched.json").write_text(json.dumps(
        {"layer": base, "points": total, "placed": placed, "left_out": left,
         "named_regency_left_out": unm, "blank_regency_left_out": blank,
         "note": "'suggested_not_applied' shows what rules A2 does not have would give, for review only"}, indent=1))
    print(f"  [pjuts] {total:,} points; placed {placed:,} in {reg.code.nunique()} regencies; by method {totals}; "
          f"blank-regency records placed in {'all provinces' if place_provinces is None else attempted}")
    for y, t in by_year.items():
        print(f"    {y}: {t}")


STEPS = {"pjuts": load_pjuts}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
