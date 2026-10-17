"""BPS tables for the October 2026 revamp (spec/revamp-2026-10.md, D-R2, D-R4, D-R5): people and household electricity,
read through the same cached WebAPI client as the GDP tables (bps.py), on the national domain 0000.

  var 2790  Jumlah Penduduk menurut Kabupaten/Kota dan Kelompok Umur, 2020–2026 (turvar 23 = TOTAL; people)
  var 2832  Persentase Rumah Tangga yang menggunakan Listrik (PLN/Non PLN), by regency, 2020–2025 (Susenas)
  var 87    Persentase Rumah Tangga ... Sumber Penerangan Utama dari Listrik PLN, by province, 1993–2025
  var 772   Persentase Rumah Tangga ... Sumber Penerangan Utama dari Listrik, by province, 1993–2025

Rows whose code ends in 00 are provinces; the rest are regencies and cities, recoded to the 2020-vintage codes of the
case's boundaries the same way the GDP tables are (bps.recode_map, written here to its own file so the GDP recode is
left as it is). Writes data/bps_people.parquet and data/bps_electricity_prov.parquet.

    uv run --no-project --with pandas --with requests --with pyarrow python3 pipeline/revamp_bps.py
"""
from __future__ import annotations

import re

import pandas as pd

import bps
import config

TABLES = {2790: {"turvar": 23, "what": "population"}, 2832: {"turvar": 0, "what": "hh_electricity_pct"},
          87: {"turvar": 0, "what": "hh_pln_pct"}, 772: {"turvar": 0, "what": "hh_any_electricity_pct"}}
OUT_REG = config.DATA_DIR / "bps_people.parquet"
OUT_PROV = config.DATA_DIR / "bps_electricity_prov.parquet"


def parse(payload: dict, var: int, turvar: int) -> pd.DataFrame:
    if "datacontent" not in payload:                                     # a year the table lists but holds no data for
        return pd.DataFrame()
    content, th, year = payload["datacontent"], int(payload["tahun"][0]["val"]), int(payload["tahun"][0]["label"])
    rows = []
    for vv in payload["vervar"]:
        key = f"{vv['val']}{var}{turvar}{th}0"
        if key in content and content[key] not in ("", None):
            code = f"{int(vv['val']):04d}"
            rows.append({"bps_code": code, "bps_name": re.sub(r"<[^>]+>", "", vv["label"]).strip(), "year": year,
                         "var_id": var, "value": float(content[key]), "is_province": code.endswith("00")})
    return pd.DataFrame(rows)


def main() -> int:
    frames = []
    for var, spec in TABLES.items():
        for th, year in sorted(bps.years(var).items()):
            if var in (87, 772) and year < 2015:
                continue                                                 # the province series is used from 2015 only
            df = parse(bps.fetch_year(var, th), var, spec["turvar"])
            if df.empty:
                print(f"[revamp-bps] var {var} {year}: no data in the table")
                continue
            df["what"] = spec["what"]
            frames.append(df)
            print(f"[revamp-bps] var {var} {year}: {len(df)} rows ({(~df['is_province']).sum()} regencies)")
    allr = pd.concat(frames, ignore_index=True)
    allr = allr[allr["bps_code"] != "9999"]                              # the national row
    reg = allr[~allr["is_province"]].copy()
    bps.RECODE = bps.RAW / "code_recode_revamp.csv"                       # keep the GDP calibration's recode file as it is
    rc = bps.recode_map(reg[["bps_code", "bps_name"]].drop_duplicates("bps_code"))
    reg = reg.merge(rc[["xw_code", "bps_code"]], on="bps_code", how="left")
    # THE 2022 PAPUA SPLIT. BPS lists the 26 regencies that moved to the new provinces under their new codes (92xx,
    # 95xx-97xx) and, in the population table, under their 2020 codes as well, with the same values; the electricity
    # table has them under the new codes only from 2025. Each new code is matched to its 2020 code by name, and a value
    # under the 2020 code is preferred, so every regency is counted once.
    old = reg[reg["xw_code"].notna() & reg["bps_code"].str.match(r"9[14]")][["bps_code", "bps_name"]].drop_duplicates("bps_code")
    new = reg[reg["xw_code"].isna()][["bps_code", "bps_name"]].drop_duplicates("bps_code")
    by_name = dict(zip(old["bps_name"], old["bps_code"]))
    assert old["bps_name"].is_unique, "two 2020-vintage Papua regencies share a name"
    to_old = {r.bps_code: by_name.get(r.bps_name) for r in new.itertuples()}
    missing = [c for c, o in to_old.items() if o is None]
    assert not missing, f"new Papua codes with no 2020 twin: {missing}"
    reg.loc[reg["xw_code"].isna(), "xw_code"] = reg.loc[reg["xw_code"].isna(), "bps_code"].map(to_old)
    reg["new_code"] = reg["bps_code"].isin(to_old)
    reg = reg.sort_values("new_code").drop_duplicates(["xw_code", "var_id", "year"], keep="first")   # the 2020 code's value first
    reg.to_parquet(OUT_REG, index=False)
    allr[allr["is_province"]].to_parquet(OUT_PROV, index=False)
    pop25 = reg[(reg["var_id"] == 2790) & (reg["year"] == 2025)]
    nat = float(pd.concat(frames).query("bps_code == '9999' and var_id == 2790 and year == 2025")["value"].iloc[0])
    el25 = reg[(reg["var_id"] == 2832) & (reg["year"] == 2025)]
    print(f"[revamp-bps] {OUT_REG.name}: {len(reg)} regency rows; 2025 population {pop25['value'].sum():,.0f} over "
          f"{pop25['xw_code'].nunique()} regencies (BPS national total {nat:,.0f}); 2025 electricity for {el25['xw_code'].nunique()} "
          f"regencies, {len(to_old)} Papua codes matched to their 2020 codes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
