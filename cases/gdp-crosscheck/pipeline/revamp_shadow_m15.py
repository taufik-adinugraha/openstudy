"""Track SHADOW, measure M-15: farming from outside BPS, set beside BPS's food-crop and estate-crop
sub-sectors, 2011-2025, no pass mark (owner approved).

- BPS: GDP by industry at constant 2010 prices (var 65), annual ("Tahunan"), rows "a. Tanaman Pangan"
  (food crops, 11011) and "c. Tanaman Perkebunan" (estate crops, 11013); percent growth.
- USDA FAS PSD, "Rice, Milled", Indonesia, Production (1000 MT), file psd_grains_pulses_csv.zip.
  PSD market year y is calendar year y+1 for Indonesian rice (USDA's rice trade year 2023/24 is calendar
  2024, and PSD's market-year imports equal its trade-year imports in every Indonesian row), so calendar
  year c uses Market_Year c-1.
- GAPKI: crude palm oil (CPO) production, million tonnes, from GAPKI's annual press releases on gapki.id;
  for each year the figure of the latest release that states it, quoted verbatim. Years no release
  states are left empty (reported, not guessed).
"""

from __future__ import annotations

import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "revamp" / "raw" / "shadow"
OUTM = ROOT / "data" / "revamp" / "measures"
OUTS = ROOT / "data" / "revamp" / "shadow"

GAPKI = "https://gapki.id/news/"
# year -> (million tonnes CPO, release path, verbatim sentence). Latest release stating the year wins.
GAPKI_CPO = {
    2014: (31.5, "2016/04/28/refleksi-industri-kelapa-sawit-2015-dan-prospek-2016/",
           "Angka produksi ini naik 3% dibandingkan total produksi tahun 2014 yang hanya mencapai 31,5 juta "
           "ton."),
    2015: (32.5, "2017/02/02/refleksi-industri-kelapa-sawit-2016-prospek-2017/",
           "Angka ini menunjukkan penurunan sebesar 3% jika dibandingkan dengan produksi tahun 2015 yaitu "
           "35,5 juta ton yang terdiri dari CPO 32,5 juta ton dan PKO 3 juta ton."),
    2016: (32.52, "2018/02/02/refleksi-industri-kelapa-sawit-2017-dan-prospek-2018/",
           "Angka ini menunjukkan peningkatan produksi sebesar 18% jika dibandingkan dengan produksi tahun "
           "2016 yaitu 35,57 juta ton yang terdiri dari CPO 32,52 juta ton dan PKO 3,05 juta ton."),
    2017: (38.17, "2018/02/02/refleksi-industri-kelapa-sawit-2017-dan-prospek-2018/",
           "Berdasarkan data yang diolah GAPKI, produksi CPO tahun 2017 mencapai 38,17 juta ton dan PKO "
           "sebesar 3,05 juta ton sehingga total keseluruhan produksi minyak sawit Indonesia adalah 41,98 "
           "juta ton."),
    2020: (47.034, "2022/01/29/kinerja-industri-sawit-2021-prospek-2022/",
           "Untuk Indonesia, produksi CPO di tahun 2021 mencapai 46,888 juta ton atau 0,31% lebih rendah dari "
           "pencapaian 2020 sebesar 47,034 juta ton."),
    2021: (46.888, "2023/01/25/kinerja-industri-minyak-sawit-2022/",
           "Situasi ini berkontribusi terhadap pencapaian produksi CPO tahun 2022 sebesar 46,729 juta ton "
           "yang lebih rendah dari produksi tahun 2021 sebesar 46,888 juta ton dan merupakan tahun ke-4 "
           "berturut-turut dimana produksi cenderung terus turun/stagnan sejak kelapa sawit diusahakan "
           "secara komersial di Indonesia."),
    2022: (46.73, "2024/02/27/kinerja-industri-minyak-sawit-tahun-2023-prospek-tahun-2024/",
           "Produksi CPO tahun 2023 diperkirakan mencapai 50,07 juta ton atau naik sebesar 7,15% dari tahun "
           "2022 yakni sebesar 46,73 juta ton."),
    2023: (50.07, "2024/02/27/kinerja-industri-minyak-sawit-tahun-2023-prospek-tahun-2024/",
           "Produksi CPO tahun 2023 diperkirakan mencapai 50,07 juta ton atau naik sebesar 7,15% dari tahun "
           "2022 yakni sebesar 46,73 juta ton."),
    2024: (48.164, "2026/03/13/kinerja-sawit-2025-menguat-produksi-naik-ekspor-tembus-rp590-triliun/",
           "Produksi CPO tahun 2025 mencapai 51.660 ribu ton, lebih tinggi 7,26% dibandingkan dengan "
           "produksi tahun 2024 yang mencapai 48.164 ribu ton."),
    2025: (51.66, "2026/03/13/kinerja-sawit-2025-menguat-produksi-naik-ekspor-tembus-rp590-triliun/",
           "Produksi CPO tahun 2025 mencapai 51.660 ribu ton, lebih tinggi 7,26% dibandingkan dengan "
           "produksi tahun 2024 yang mencapai 48.164 ribu ton."),
}
GAPKI_NOTES = {
    2014: "the 2016 release words 2014 as total production of 'CPO dan turunannya' (CPO and derivatives)",
    2016: "an earlier release (2017-02-02) gave CPO 2016 as 31.5 million tonnes; the later 32.52 is used",
    2023: "'diperkirakan' (estimated) in the release of 2024-02-27; no later release stating 2023 was found",
    2018: "no GAPKI release on gapki.id found that states 2018 CPO production in its text",
    2019: "the 2020-02-06 release states 'Produksi minyak sawit 2019 mencapai 51,8 juta ton CPO', which reads "
          "as CPO plus kernel oil; not used as CPO",
}


def bps_subsectors() -> pd.DataFrame:
    d = pd.read_csv(RAW / "bps" / "tidy" / "var65.csv")
    d = d[(d.cat == 237) & (d.period == 35) & d.item.isin([11011, 11013])]
    p = d.pivot_table(index="year", columns="item", values="value", aggfunc="first").sort_index()
    g = 100 * (p / p.shift(1) - 1)
    return pd.DataFrame({"bps_food_crops_growth": g[11011], "bps_estate_crops_growth": g[11013]})


def usda_rice() -> tuple[pd.Series, dict]:
    z = zipfile.ZipFile(RAW / "usda" / "psd_grains_pulses_csv.zip")
    info = z.infolist()[0]
    d = pd.read_csv(z.open(info.filename))
    r = d[(d.Country_Name == "Indonesia") & (d.Commodity_Description == "Rice, Milled")
          & (d.Attribute_Description == "Production")]
    s = r.set_index("Market_Year")["Value"].astype(float)
    cal = pd.Series({my + 1: v for my, v in s.items()})
    return cal, {"file_date": "-".join(f"{x:02d}" for x in info.date_time[:3]),
                 "vintage_rows": r[["Market_Year", "Calendar_Year", "Month"]].tail(3).to_dict("records")}


def main() -> None:
    bps = bps_subsectors()
    rice, rmeta = usda_rice()
    years = range(2011, 2026)
    rows = []
    for y in years:
        rg = 100 * (rice.get(y) / rice.get(y - 1) - 1) if rice.get(y) and rice.get(y - 1) else None
        c1, c0 = GAPKI_CPO.get(y), GAPKI_CPO.get(y - 1)
        pg = 100 * (c1[0] / c0[0] - 1) if c1 and c0 else None
        rows.append({"year": y,
                     "bps_food_crops_growth": float(bps.loc[y, "bps_food_crops_growth"]),
                     "usda_rice_production_kt": rice.get(y), "usda_rice_growth": rg,
                     "bps_estate_crops_growth": float(bps.loc[y, "bps_estate_crops_growth"]),
                     "gapki_cpo_mt": c1[0] if c1 else None, "gapki_cpo_growth": pg})
    df = pd.DataFrame(rows)
    OUTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTS / "m15_farming.csv", index=False, float_format="%.6g")

    def corr(a, b):
        m = df[[a, b]].dropna()
        return (float(np.corrcoef(m[a], m[b])[0, 1]), int(len(m))) if len(m) >= 3 else (None, int(len(m)))

    rc, rn = corr("bps_food_crops_growth", "usda_rice_growth")
    pc, pn = corr("bps_estate_crops_growth", "gapki_cpo_growth")
    res = {
        "id": "M-15", "status": None, "outcome": "measured (no pass mark)",
        "value": {"food_crops_vs_usda_rice": {"pearson_r_growth": rc, "n_years": rn},
                  "estate_crops_vs_gapki_cpo": {"pearson_r_growth": pc, "n_years": pn},
                  "by_year": df.to_dict("records")},
        "ci": None, "pass_mark": None,
        "inputs": [
            {"dataset": "BPS GDP by industry, constant 2010 prices (var 65), Tanaman Pangan and Tanaman "
                        "Perkebunan, annual", "publisher": "BPS-Statistics Indonesia",
             "vintage": "WebAPI last_update 2026-08-05 (2024 provisional, 2025 very provisional)",
             "dates": "2010-2025", "url": "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/"
                                          "var/65/th/{th}/key/{key}/", "licence": "BPS terms of use (attribution)"},
            {"dataset": "PSD Online, Rice, Milled, Indonesia, Production", "publisher": "USDA Foreign "
             "Agricultural Service", "vintage": f"psd_grains_pulses_csv.zip, file date {rmeta['file_date']}",
             "dates": "market years 2009-2024 = calendar 2010-2025",
             "url": "https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip",
             "licence": "US government work (public domain)"},
            {"dataset": "GAPKI annual press releases (CPO production)", "publisher": "GAPKI (Indonesian Palm "
             "Oil Association)", "vintage": "releases of 2016-04-28 to 2026-03-13",
             "dates": "2014-2025 with gaps", "url": GAPKI, "licence": "none stated; figures quoted with "
             "attribution"}],
        "gapki_quotes": {str(y): {"value_million_tonnes_cpo": v[0], "url": GAPKI + v[1], "quote": v[2]}
                         for y, v in GAPKI_CPO.items()},
        "notes": [
            "No pass mark (spec M-15, owner approved as the substitute for the radar rice study, which is not "
            "used): shown beside BPS's sub-sectors as measured.",
            "USDA PSD market year y = calendar y+1 for Indonesian rice (see the pipeline docstring); the "
            "USDA series is milled-rice production, BPS's food crops include maize, cassava, soybeans and "
            "others, at value-added prices.",
            "GAPKI: CPO only (palm kernel oil excluded); for each year the latest GAPKI release that states it. "
            + " ".join(f"{y}: {n}." for y, n in sorted(GAPKI_NOTES.items())),
            "GAPKI 2011-2013 not found: GAPKI's current site holds releases from 2016 on, and older releases "
            "were not retrieved (archive.org rate limits); growth is shown only between consecutive years "
            "that both have a figure.",
            "BPS estate crops cover all estate crops (palm oil, rubber, coffee, cocoa, sugar cane, coconut, "
            "tea and others), not palm oil alone.",
            "Correlations are descriptive only, on the years where both growth rates exist."],
        "computed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    OUTM.mkdir(parents=True, exist_ok=True)
    (OUTM / "M-15.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    print(df.round(2).to_string())
    print("food vs rice r=", rc, rn, " estate vs cpo r=", pc, pn)


if __name__ == "__main__":
    main()
