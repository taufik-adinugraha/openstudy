"""E-3, the 2024 part (spec revamp-2026-10, frozen in b05377f): do rain-fed provinces lose more?

The rule, as written in the spec:
    Spearman rho across provinces between the rain-fed share of rice land (the latest BPS or ministry
    year by province, stated) and the January-April change in production. 2024 against 2023
    (replication) and 2027 against 2026 (prospective), each scored separately. "Rain-fed provinces lost
    more": rho <= -0.3 with at least 25 provinces. "No sign": rho >= 0. Otherwise inconclusive. not_run
    if the provincial January-April figures for that year cannot be obtained.
Only 2024 against 2023 is computed here; 2027 against 2026 is pending (scored from saved first releases).

Readings fixed here, before rho is first computed (the spec leaves them open):
  * January-April production by province: BPS, "Luas Panen dan Produksi Padi di Indonesia 2024"
    (released 1 August 2025), Lampiran 4 (2024) and Lampiran 5 (2023), tonnes of dry grain (GKG), the
    months January to April summed. Both years from the one edition, so one vintage (2023 and 2024 final).
  * Rain-fed share: the latest ministry year by province with an irrigation split is 2019 (Kementerian
    Pertanian, Statistik Lahan Pertanian 2015-2019 / Satu Data workbooks, Tables 2 and 3: paddy land from
    ATR/BPN's Lahan Baku Sawah, Kepmen 686/2019, and the irrigated part, LBS overlaid with PUPR's
    irrigation schemes). BPS has no later province table with the split (var 179 is empty after 2015;
    no static table found). Share = 1 - irrigated / total paddy land, the case's own definition
    (definitions.py, G-K3b). "Not irrigated" includes tidal and swamp paddy as well as rain-fed fields.
  * Provinces: the 34 of 2019, the only ones with a share. BPS's six Papua provinces of 2024 are added
    back into their 2019 parents (Papua Barat + Papua Barat Daya; Papua + Papua Selatan + Papua Tengah +
    Papua Pegunungan). Every province is kept, however small.
  * Change = 100 x (Jan-Apr 2024 / Jan-Apr 2023 - 1). Spearman with average ranks for ties.
  * Status: "Rain-fed provinces lost more" -> pass; "No sign" -> fail; otherwise inconclusive.
  * Reported beside it, deciding nothing: a 95% interval for rho (Fisher z, Bonett-Wright variance), and
    the same rho with 38 provinces (each new Papua province given its parent's 2019 share) and with 32
    (the Papua group dropped), because the province split is our reading, not the spec's.

Writes data/revamp/checks/E-3_2024.json and data/revamp/series/rainfed_province.csv.

    uv run --no-project --python-preference only-managed --python 3.12 --with 'numpy<2.3' \
        --with 'pandas>=2.2,<3' --with openpyxl python3 -I revamp_e3.py
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent
sys.path.insert(0, str(PIPELINE))

import numpy as np                    # noqa: E402
import pandas as pd                   # noqa: E402

from revamp_bpspub import province_tokens, provinces_first_page, tables, text_of   # noqa: E402

ROOT = PIPELINE.parent
DATA = ROOT / "data"
REV = DATA / "revamp"
RAW = REV / "raw"
PUB = RAW / "bps_pub" / "luas_panen_produksi_padi_2024.pdf"
SATUDATA = DATA / "raw" / "satudata"
FILES = {"irrigated_ha": "29_3_Luas_Lahan_Sawah_Irigasi_2015-2019.xlsx",
         "total_ha": "1_Luas_Total_Lahan_Pertanian_Pangan.xlsx"}
SHARE_YEAR = 2019
CODES = {"Aceh": 11, "Sumatera Utara": 12, "Sumatera Barat": 13, "Riau": 14, "Jambi": 15, "Sumatera Selatan": 16,
         "Bengkulu": 17, "Lampung": 18, "Kep. Bangka Belitung": 19, "Kep. Riau": 21, "DKI Jakarta": 31,
         "Jawa Barat": 32, "Jawa Tengah": 33, "DI Yogyakarta": 34, "Jawa Timur": 35, "Banten": 36, "Bali": 51,
         "NTB": 52, "NTT": 53, "Kalimantan Barat": 61, "Kalimantan Tengah": 62, "Kalimantan Selatan": 63,
         "Kalimantan Timur": 64, "Kalimantan Utara": 65, "Sulawesi Utara": 71, "Sulawesi Tengah": 72,
         "Sulawesi Selatan": 73, "Sulawesi Tenggara": 74, "Gorontalo": 75, "Sulawesi Barat": 76, "Maluku": 81,
         "Maluku Utara": 82, "Papua Barat": 91, "Papua Barat Daya": 92, "Papua": 94, "Papua Selatan": 95,
         "Papua Tengah": 96, "Papua Pegunungan": 97}
PARENT_2019 = {"Papua Barat Daya": "Papua Barat", "Papua Selatan": "Papua", "Papua Tengah": "Papua",
               "Papua Pegunungan": "Papua"}
SATUDATA_NAMES = {"Bangka Belitung": "Kep. Bangka Belitung", "Kepulauan Riau": "Kep. Riau",
                  "D.I. Yogyakarta": "DI Yogyakarta", "Nusa Tenggara Barat": "NTB", "Nusa Tenggara Timur": "NTT"}
RHO_PASS, RHO_FAIL, MIN_PROVINCES = -0.3, 0.0, 25


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def spearman(x, y) -> float:
    x, y = pd.Series(np.asarray(x, float)).rank(), pd.Series(np.asarray(y, float)).rank()
    return float(x.corr(y))


def fisher_ci(rho: float, n: int) -> list[float]:
    se = np.sqrt((1 + rho ** 2 / 2) / (n - 3))
    z = np.arctanh(rho)
    return [float(np.tanh(z - 1.959964 * se)), float(np.tanh(z + 1.959964 * se))]


def satudata_2019() -> pd.DataFrame:
    out = {}
    for col, f in FILES.items():
        x = pd.read_excel(SATUDATA / f, sheet_name="Indonesia", header=None)
        head = next(i for i in range(12) if any(str(v).strip().startswith(str(SHARE_YEAR)) for v in x.iloc[i]))
        c = next(j for j in x.columns if str(x.iloc[head, j]).strip().startswith(str(SHARE_YEAR)))
        rows = {}
        for _, r in x.iloc[head + 1:].iterrows():
            if str(r[0]).strip().rstrip(".").isdigit():
                name = str(r[1]).strip()
                rows[SATUDATA_NAMES.get(name, name)] = float(r[c])
        out[col] = pd.Series(rows)
    d = pd.DataFrame(out)
    d["rainfed_share"] = 1 - d["irrigated_ha"] / d["total_ha"]
    return d


def janapr(lines, tabs, number: int, year: int) -> tuple[pd.Series, dict]:
    t = next(t for t in tabs if t["word"] == "Lampiran" and t["number"] == number)
    if t["kind"] != "production_t_gkg" or t["year"] != year:
        raise SystemExit(f"Lampiran {number} is not production {year}: {t['title']}")
    cols, rows, nat, filled = provinces_first_page(lines, t)
    if cols != [1, 2, 3, 4]:
        raise SystemExit(f"Lampiran {number}: first page has months {cols}, not January-April")
    fill_check = {}
    for p, v in filled.items():
        # the province's printed May-December months and its annual total, from the table's other pages
        toks = province_tokens(lines, t, p)
        if len(toks) != 9:
            raise SystemExit(f"Lampiran {number}: {p} not printed on page 1 and {len(toks)} numbers elsewhere")
        implied = toks[-1] - sum(toks[:-1])
        if abs(implied - sum(v)) > 0.05:
            raise SystemExit(f"Lampiran {number}: {p} January-April {sum(v)} from the INDONESIA row, {implied} implied")
        fill_check[p] = {"janapr_from_indonesia_row_gap_t": round(sum(v), 2),
                         "annual_total_minus_printed_may_dec_t": round(implied, 2)}
    s = pd.Series({p: sum(v) for p, v in rows.items()})
    missing = [p for p in CODES if p not in s.index]
    if missing:
        raise SystemExit(f"Lampiran {number}: provinces not read: {missing}")
    meta = {"table": t["title"], "provinces_printed_on_page": len(rows) - len(filled),
            "not_printed_filled_from_indonesia_row": fill_check,
            "indonesia_janapr_t": round(sum(nat.values()), 2),
            "provinces_add_to_indonesia_within_t": round(abs(s.sum() - sum(nat.values())), 2)}
    return s.reindex(list(CODES)), meta


def score(rho: float, n: int) -> tuple[str, str]:
    if rho <= RHO_PASS and n >= MIN_PROVINCES:
        return "Rain-fed provinces lost more", "pass"
    if rho >= RHO_FAIL:
        return "No sign", "fail"
    return "inconclusive", "inconclusive"


def main() -> None:
    lines = text_of(PUB)
    tabs = tables(lines)
    p24, m24 = janapr(lines, tabs, 4, 2024)
    p23, m23 = janapr(lines, tabs, 5, 2023)
    prov38 = pd.DataFrame({"janapr_2023_t": p23, "janapr_2024_t": p24})
    prov38["parent_2019"] = [PARENT_2019.get(p, p) for p in prov38.index]
    prov34 = prov38.groupby("parent_2019")[["janapr_2023_t", "janapr_2024_t"]].sum()
    shares = satudata_2019()
    if set(shares.index) != set(prov34.index):
        raise SystemExit(f"province names differ: {set(shares.index) ^ set(prov34.index)}")
    d = prov34.join(shares)
    d["change_pct"] = 100 * (d["janapr_2024_t"] / d["janapr_2023_t"] - 1)
    used = d.dropna(subset=["rainfed_share", "change_pct"])
    used = used[np.isfinite(used["change_pct"])]
    n = len(used)
    rho = spearman(used["rainfed_share"], used["change_pct"])
    outcome, status = score(rho, n)

    # reported, deciding nothing
    s38 = prov38.assign(rainfed_share=[shares.loc[PARENT_2019.get(p, p), "rainfed_share"] for p in prov38.index])
    s38["change_pct"] = 100 * (s38["janapr_2024_t"] / s38["janapr_2023_t"] - 1)
    s38 = s38[np.isfinite(s38["change_pct"])]
    papua = ["Papua", "Papua Barat"]
    s32 = used.drop(index=papua)
    alt = {"38_provinces_new_papua_with_parent_share": {"n": len(s38),
                                                         "rho": round(spearman(s38["rainfed_share"], s38["change_pct"]), 4),
                                                         "dropped_no_2023_production": sorted(set(prov38.index) - set(s38.index))},
           "32_provinces_papua_group_dropped": {"n": len(s32), "rho": round(spearman(s32["rainfed_share"], s32["change_pct"]), 4)}}
    for v in alt.values():
        v["outcome_if_it_decided"] = score(v["rho"], v["n"])[0]

    # the page's table: the 34 provinces scored, plus the new provinces as printed (not scored)
    out = d.reset_index(names="province")
    out.insert(1, "bps_code", out["province"].map(CODES))
    out["share_year"] = SHARE_YEAR
    out["scored_in_e3"] = out["province"].isin(used.index)
    out["note"] = np.where(out["province"].isin(papua),
                           "2019 boundaries: includes the provinces split off in 2022 (BPS reports them separately "
                           "from 2023)", "")
    extra = prov38[prov38.index.isin(list(PARENT_2019))].reset_index(names="province")
    extra = extra.assign(bps_code=extra["province"].map(CODES), rainfed_share=np.nan, share_year=np.nan,
                         irrigated_ha=np.nan, total_ha=np.nan, scored_in_e3=False,
                         change_pct=100 * (extra["janapr_2024_t"] / extra["janapr_2023_t"].replace(0, np.nan) - 1),
                         note=["new in 2022; no 2019 share; counted inside " + PARENT_2019[p] for p in extra["province"]])
    cols = ["province", "bps_code", "rainfed_share", "share_year", "janapr_2023_t", "janapr_2024_t", "change_pct",
            "irrigated_ha", "total_ha", "scored_in_e3", "note"]
    table = pd.concat([out[cols], extra[cols]], ignore_index=True).sort_values("bps_code")
    table = table.round({"rainfed_share": 4, "janapr_2023_t": 2, "janapr_2024_t": 2, "change_pct": 2,
                         "irrigated_ha": 1, "total_ha": 1})
    table["share_year"] = table["share_year"].astype("Int64")
    series = REV / "series"
    series.mkdir(parents=True, exist_ok=True)
    table.rename(columns={"irrigated_ha": "irrigated_ha_2019", "total_ha": "paddy_land_ha_2019"}).to_csv(
        series / "rainfed_province.csv", index=False)

    manifest = json.loads((RAW / "manifest.json").read_text())
    pub = manifest.get(str(PUB.relative_to(RAW)), {})
    rec = {
        "id": "E-3", "part": "2024 against 2023 (replication)", "name": "Rain-fed provinces lose more",
        "spec": "cases/el-nino-rice/spec/revamp-2026-10.md (b05377f)",
        "status": status, "outcome": outcome,
        "value": round(rho, 4), "unit": "Spearman rho, rain-fed share vs January-April production change",
        "ci": [round(c, 3) for c in fisher_ci(rho, n)],
        "ci_note": "95%, Fisher z with the Bonett-Wright variance; descriptive, not part of the rule",
        "n_provinces": n,
        "rainfed_source": f"Kementerian Pertanian (Pusdatin), Statistik Lahan Pertanian 2015-2019: paddy land and "
                          f"irrigated paddy land by province, {SHARE_YEAR}",
        "rainfed_year": SHARE_YEAR,
        "production_source": "BPS, Luas Panen dan Produksi Padi di Indonesia 2024 (Lampiran 4 and 5), final figures",
        "pass_mark": "'Rain-fed provinces lost more' if rho <= -0.3 with at least 25 provinces; 'No sign' if "
                     "rho >= 0; otherwise inconclusive",
        "status_mapping": {"Rain-fed provinces lost more": "pass", "No sign": "fail", "inconclusive": "inconclusive"},
        "national_janapr_change_pct": round(100 * (p24.sum() / p23.sum() - 1), 2),
        "reported_not_decisive": alt,
        "part_2027": {"status": "pending", "note": "2027 against 2026 is scored from BPS's saved first releases "
                                                  "(operation O-1); not computed"},
        "inputs": [
            {"dataset": "BPS, Luas Panen dan Produksi Padi di Indonesia 2024: Lampiran 4 (production by province "
                        "and month, 2024) and Lampiran 5 (2023), tonnes GKG", "version": "final figures (angka tetap) "
                        "for 2023 and 2024, edition released 2025-08-01 (pub_id c9aa01258cbe8b4b0b974baf)",
             "dates": f"January-April 2023 and 2024; downloaded {pub.get('fetched_utc')}",
             "url": "https://www.bps.go.id (WebAPI publication c9aa01258cbe8b4b0b974baf; PDF via webapi.bps.go.id/download.php)",
             "licence": "BPS: free to use with attribution to BPS (formal licence not checked)", "sha256": pub.get("sha256"),
             "read_check": {"2024": m24, "2023": m23}},
            {"dataset": "Kementerian Pertanian (Pusdatin), Statistik Lahan Pertanian 2015-2019 / Satu Data "
                        "workbooks: Table 2 (paddy land by province) and Table 3 (irrigated paddy land by province)",
             "version": f"year {SHARE_YEAR}: Lahan Baku Sawah (Kepmen ATR/BPN 686/SK-PG.03.03/XII/2019) and its "
                        "overlay with PUPR irrigation schemes", "dates": "2019",
             "url": "https://satudata.pertanian.go.id/assets/docs/publikasi/Statistik_Lahan_Pertanian_Tahun_2015-2019.pdf "
                    "(workbooks restored from the case archive)",
             "licence": "not stated by the ministry",
             "sha256": {f: sha(SATUDATA / f) for f in FILES.values()}},
        ],
        "notes": [
            f"Rain-fed share = 1 - irrigated / total paddy land, {SHARE_YEAR}, the latest ministry year by province "
            "with an irrigation split; BPS has none later. 'Not irrigated' also covers tidal and swamp paddy.",
            "34 provinces (2019 boundaries); BPS's 2024 Papua provinces are summed back into their 2019 parents.",
            "A province row missing from a January-April page is filled from the gap between the printed rows and "
            "the INDONESIA row, and accepted only if it equals that province's annual total minus its printed "
            f"May-December months: 2023 {m23['not_printed_filled_from_indonesia_row']}, "
            f"2024 {m24['not_printed_filled_from_indonesia_row']}.",
            "Every province is kept, however small (DKI Jakarta and Kepulauan Riau grow little rice); Spearman uses "
            "ranks, so size does not weigh.",
            "Status mapping is ours (the spec names outcomes): lost more -> pass, no sign -> fail.",
            "Seen before the spec: national and Java figures for 2024 and the 2023->2024 annual changes by province "
            "(harvest.md 4.4). Not seen: this provincial January-April relation.",
            "Honest explanations from the spec apply: one share year, which may be old; irrigation varies in "
            "reliability; provincial changes carry the area frame's sampling noise; a few big provinces dominate "
            "national output.",
        ],
        "computed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    checks = REV / "checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "E-3_2024.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=float))
    print(f"E-3 (2024) {status}: {outcome}; rho {rho:.4f} over {n} provinces, CI {rec['ci']}")
    print(f"   read checks: 2024 {m24}; 2023 {m23}")
    print(f"   reported: {alt}")


if __name__ == "__main__":
    main()
