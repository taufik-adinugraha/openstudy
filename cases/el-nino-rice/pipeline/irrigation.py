"""How much of each regency's paddy is irrigated: Kementan Satu Data, 2019.

Two public workbooks (satudata.pertanian.go.id, one sheet per province, regency rows, years
1993-2019): irrigated paddy land (29_3_...) and total paddy land (1_...). The 2019 figures come
from ATR/BPN's baseline paddy map (Lahan Baku Sawah, Kepmen 686/2019) overlaid with PUPR's
irrigation-scheme areas, so "irrigated" means inside a scheme, not that water is delivered;
2019 is not comparable with the BPS-based years before it. Fixed before the 2023/24 outcome,
as G-K3b and G-K7 require. The site refuses cloud networks: the workbooks are fetched
elsewhere and placed in data/raw/satudata/.

Writes data/irrigation.parquet (bps_code, total_ha, irrigated_ha, rainfed_share).
"""

from __future__ import annotations

import json
import re

import pandas as pd

from config import DATA

RAW = DATA / "raw" / "satudata"
FILES = {"irrigated_ha": "29_3_Luas_Lahan_Sawah_Irigasi_2015-2019.xlsx",
         "total_ha": "1_Luas_Total_Lahan_Pertanian_Pangan.xlsx"}
SHEETS = {"JaBar": "32", "JaTim": "35", "JaTeng": "33", "D.I Yogya": "34", "Banten": "36", "DKI Jakarta": "31",
          "Bali": "51"}
YEAR = 2019


TYPOS = {"karangasern": "karangasem", "wonosoho": "wonosobo"}      # as spelled in the workbooks


def norm(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s)).strip().lower().replace("kab.", "").replace("kabupaten", "").strip()
    s = s.replace("kota adm.", "kota").replace("kota administrasi", "kota").replace(" ", "")
    return TYPOS.get(s, s)                                # spaces dropped: "P a t i", "Karang Asem"


def read(file: str) -> pd.DataFrame:
    book = pd.read_excel(RAW / file, sheet_name=None, header=None)
    rows = []
    for sheet, prov in SHEETS.items():
        name = next((k for k in book if k.strip() == sheet.strip()), None)
        if name is None:
            continue
        x = book[name]
        # year headers carry footnote marks as text ("2019", "20192)" = 2019 with note 2)
        def is_year(v) -> bool:
            t = str(v).strip().replace(".0", "")
            return t == str(YEAR) or (t.startswith(str(YEAR)) and t.endswith(")"))
        head = next(i for i in range(12) if any(is_year(v) for v in x.iloc[i]))
        col = next(c for c in x.columns if is_year(x.iloc[head, c]))
        for _, r in x.iloc[head + 1:].iterrows():
            if pd.isna(r[0]) or not str(r[0]).strip().isdigit():
                continue
            rows.append({"prov": prov, "key": norm(r[1]), "value": pd.to_numeric(r[col], errors="coerce")})
    return pd.DataFrame(rows)


def main() -> None:
    regs = pd.read_parquet(DATA / "regencies.parquet")
    regs["prov"] = regs["bps_code"].str[:2]
    regs["key"] = regs["name"].map(norm)
    out = regs[["bps_code", "name", "prov", "key"]].copy()
    unmatched = {}
    for col, f in FILES.items():
        d = read(f).rename(columns={"value": col})
        out = out.merge(d, on=["prov", "key"], how="left")
        unmatched[col] = sorted(set(d["key"] + "|" + d["prov"]) - set(regs["key"] + "|" + regs["prov"]))
    out["rainfed_share"] = (1 - out["irrigated_ha"] / out["total_ha"]).clip(0, 1)
    out.drop(columns="key").to_parquet(DATA / "irrigation.parquet", index=False)
    meta = {"year": YEAR, "files": FILES, "matched": int(out["total_ha"].notna().sum()), "regencies": len(out),
            "unmatched_source_rows": unmatched,
            "missing": out.loc[out["total_ha"].isna(), "name"].tolist()}
    (DATA / "irrigation.json").write_text(json.dumps(meta, indent=1))
    print(f"  matched {meta['matched']} of {len(out)}; unmatched source rows {unmatched}; missing {meta['missing']}")


if __name__ == "__main__":
    main()
