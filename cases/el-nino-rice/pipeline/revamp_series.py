"""Revamp (spec revamp-2026-10): the page's data series, as CSV, from the files revamp_fetch.py saved.

Writes data/revamp/series/:
  enso_seasonal.csv     NOAA CPC RONI and traditional ONI, three-month seasons, 1950-2026
  enso_weekly.csv       NOAA CPC weekly Nino indices (OISST v2.1, 1991-2020 base), 1981-2026
  iod_weekly.csv        NOAA OSMC weekly Dipole Mode Index (OISST v2, 1991-2020 base), 1981-2026
  harvest_monthly.csv   BPS national monthly harvested area and production, 2018-2026
  prices_monthly.csv    World Bank Thai 5%, ECB rupiah rate, BPS wholesale and mill-gate rice, 2017-2026
  policy_steps.csv      dated price rules, India's export ban and its lifting, import decisions
  reserves.csv          stated rice stocks held by Bulog / the government reserve, with sources
  imports_annual.csv    BPS rice imports by origin, 2021-2025 (static table 1043)
  ntp_food_monthly.csv  BPS farmers' terms of trade for food crops (2018 = 100), 2019-2026
  sources.json          what each file holds, where it came from, its licence and coverage
(onset_java.csv is written by revamp_e4.py and rainfed_province.csv by revamp_e3.py.)

Nothing here is estimated: values are read, converted (units, months) or, for the policy, stock and
import rows, copied from the research notes with the source's own words. Each such row carries how far
its source was checked: "file" (read from the document itself), "fetch" (a page read through a
summarising fetch tool), "secondary" (a reprint), "snippet" (a search-engine excerpt: do not publish
unchecked).
"""

from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent
sys.path.insert(0, str(PIPELINE))

import numpy as np                  # noqa: E402
import pandas as pd                 # noqa: E402

from revamp_bpspub import national, tables, text_of   # noqa: E402

ROOT = PIPELINE.parent
DATA = ROOT / "data"
REV = DATA / "revamp"
RAW = REV / "raw"
OUT = REV / "series"
MONTHS_ID = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7, "agustus": 8,
             "september": 9, "oktober": 10, "november": 11, "desember": 12}
SEASON_CENTRE = {"DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6, "JJA": 7, "JAS": 8, "ASO": 9,
                 "SON": 10, "OND": 11, "NDJ": 12}


def manifest() -> dict:
    return json.loads((RAW / "manifest.json").read_text())


def bps(var: int, year: int) -> dict:
    f = RAW / "bps_api" / f"var{var}_{year}.json"
    j = json.loads(f.read_text())
    if j.get("data-availability") != "available" and var == 1718:
        f = RAW / "bps_api_research_copy" / f"var{var}_{year}.json"     # the live API returned nothing today
        if f.exists():
            j = json.loads(f.read_text())
    dc = j.get("datacontent") or {}
    return {"content": dc if isinstance(dc, dict) else {}, "last_update": j.get("last_update"), "file": f.name,
            "folder": f.parent.name}


def month_values(var: int, year: int, vervar: int, turvar: int = 0) -> dict:
    d = bps(var, year)
    pre = f"{vervar}{var}{turvar}{year - 1900}"
    return {int(k[len(pre):]): v for k, v in d["content"].items() if k.startswith(pre) and 1 <= int(k[len(pre):]) <= 12}


# ── ENSO and IOD ────────────────────────────────────────────────────────────────────────────────
def enso_seasonal() -> pd.DataFrame:
    def read(path: Path, col: int) -> pd.Series:
        rows = {}
        for line in path.read_text().splitlines():
            t = line.split()
            if len(t) > col and t[0] in SEASON_CENTRE and t[1].isdigit():
                rows[(int(t[1]), t[0])] = float(t[col])
        return pd.Series(rows)
    roni = read(RAW / "noaa_cpc" / "RONI.ascii.txt", 2)
    oni = read(RAW / "noaa_cpc" / "oni.ascii.txt", 3)
    d = pd.DataFrame({"roni": roni, "oni_traditional": oni})
    d.index.names = ["year", "months"]
    d = d.reset_index()
    d["centre_month"] = d["months"].map(SEASON_CENTRE)
    return d.sort_values(["year", "centre_month"])[["year", "months", "centre_month", "roni", "oni_traditional"]]


def enso_weekly() -> pd.DataFrame:
    rows = []
    for line in (RAW / "noaa_cpc" / "wksst9120.for").read_text().splitlines():
        if len(line) < 49 or not line[1:3].isdigit():
            continue
        r = {"date": pd.to_datetime(line[1:10], format="%d%b%Y").date()}
        for k, name in enumerate(("nino12", "nino3", "nino34", "nino4")):
            r[f"{name}_sst"] = float(line[10 + 13 * k:19 + 13 * k])
            r[f"{name}_anom"] = float(line[19 + 13 * k:23 + 13 * k])
        rows.append(r)
    d = pd.DataFrame(rows).rename(columns={"nino34_anom": "nino34_weekly"})
    return d[["date", "nino34_weekly", "nino34_sst", "nino12_anom", "nino3_anom", "nino4_anom"]]


def iod_weekly() -> pd.DataFrame:
    from scipy.io import netcdf_file
    with netcdf_file(RAW / "noaa_osmc" / "dmi.nc", "r", mmap=False) as nc:
        t = np.array(nc.variables["TIME"][:], dtype=float)
        v = np.array(nc.variables["DMI"][:], dtype=float)
        units = nc.variables["TIME"].units.decode()
    if not units.startswith("days since 1800-01-01"):
        raise SystemExit(f"unexpected time units {units}")
    dates = pd.Timestamp("1800-01-01") + pd.to_timedelta(t, unit="D")
    v[np.abs(v) > 1e30] = np.nan
    return pd.DataFrame({"date": dates.date, "dmi": np.round(v, 4)}).dropna()


# ── harvest ─────────────────────────────────────────────────────────────────────────────────────
PUB_YEARS = {2018: (2019, 2), 2019: (2019, 1), 2020: (2021, 2), 2021: (2021, 1), 2022: (2022, 1),
             2023: (2024, 2), 2024: (2024, 1)}                        # data year: (edition, area table number)
PUB_RELEASED = {2019: "2020-12-01", 2021: "2022-07-12", 2022: "2023-08-03", 2024: "2025-08-01"}


def pub_tables(edition: int) -> tuple[list[str], list[dict]]:
    lines = text_of(RAW / "bps_pub" / f"luas_panen_produksi_padi_{edition}.pdf")
    return lines, tables(lines)


def harvest_monthly() -> tuple[pd.DataFrame, dict]:
    rows, checks = [], {}
    prod_vintage = bps(2345, 2024)["last_update"]
    for year in range(2018, 2027):
        prod = month_values(2345, year, 1)
        area, area_src, pub_prod = {}, None, {}
        if year in PUB_YEARS:
            ed, num = PUB_YEARS[year]
            lines, tabs = pub_tables(ed)
            ta = next(t for t in tabs if t["number"] == num and t["kind"] == "area_ha" and t["year"] == year)
            tp = next(t for t in tabs if t["number"] == num + 3 and t["kind"] == "production_t_gkg" and t["year"] == year)
            na, npd = national(lines, ta), national(lines, tp)
            area = {m: na[m] for m in range(1, 13)}
            pub_prod = {m: npd[m] for m in range(1, 13)}
            area_src = (f"BPS, Luas Panen dan Produksi Padi di Indonesia {ed} (released {PUB_RELEASED[ed]}), "
                        f"{ta['word']} {ta['number']}" + (" (marked 2018*)" if ta["starred"] else ""))
            checks[year] = {"area_table": ta["title"], "area_total_ha": na.get("total"),
                            "production_table": tp["title"],
                            "max_abs_diff_production_pub_vs_var2345_t": round(max(abs(pub_prod[m] - prod[m])
                                                                                for m in prod), 2)}
        else:
            area = month_values(2504, year, 9999)
            area_src = f"BPS WebAPI var 2504 (national row), last_update {bps(2504, year)['last_update']}"
        # The latest year's status follows the tables themselves, never a typed month: a month that var 2345 (the
        # national production table) reports is measured; a month it does not yet hold is filled from var 2506's
        # national row, which BPS marks "angka potensi" (a projection). On 2 November 2026 BPS's release made
        # September 2026 measured while the provincial table still carried the 1 October projections for the
        # months after it, so the two tables can disagree by a month and the rule above keeps them straight.
        pot = month_values(2506, year, 9999) if year == max(range(2018, 2027)) else {}
        for m in range(1, 13):
            p, status = prod.get(m), "final"
            src = f"BPS WebAPI var 2345 (padi), last_update {bps(2345, year)['last_update']}"
            if p is None and m in pot:
                p, status = pot[m], "potential"
                src = f"BPS WebAPI var 2506 (national row), last_update {bps(2506, year)['last_update']}: angka potensi"
            a = area.get(m)
            if a is None and p is None:
                continue
            rows.append({"year": year, "month": m, "harvested_area_ha": a, "production_t_gkg": p, "status": status,
                         "source_vintage": src, "area_source_vintage": area_src,
                         "production_in_publication_t": pub_prod.get(m)})
    d = pd.DataFrame(rows)
    return d, checks


# ── prices ──────────────────────────────────────────────────────────────────────────────────────
def pink_sheet() -> pd.DataFrame:
    x = pd.read_excel(RAW / "world_bank" / "CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None)
    head = next(i for i in range(10) if x.iloc[i].astype(str).str.contains("Rice, Thai 5%").any())
    cols = {"thai5_usd_t": "Rice, Thai 5%", "viet5_usd_t": "Rice, Viet Namese 5%"}
    out = pd.DataFrame({"period": x.iloc[head + 1:, 0].astype(str)})
    for k, label in cols.items():
        c = int(x.iloc[head][x.iloc[head].astype(str).str.contains(label, regex=False)].index[0])
        out[k] = pd.to_numeric(x.iloc[head + 1:, c], errors="coerce")
    out = out[out["period"].str.match(r"^\d{4}M\d{2}$")]
    out["month"] = out["period"].str[:4] + "-" + out["period"].str[5:]
    return out.drop(columns="period").set_index("month")


def fx_monthly() -> pd.DataFrame:
    r = json.loads((RAW / "ecb_frankfurter" / "usd_idr_daily.json").read_text())["rates"]
    d = pd.DataFrame({"date": pd.to_datetime(list(r)), "idr": [v["IDR"] for v in r.values()]})
    d = d[d["date"] >= "2017-01-01"]
    d["month"] = d["date"].dt.strftime("%Y-%m")
    return d.groupby("month").agg(idr_per_usd=("idr", "mean"), idr_days=("idr", "size"))


def millgate_from_releases() -> dict:
    """{'YYYY-MM': (premium, medium)} from the NTP press releases' abstracts and, where the abstract leaves the
    sentence out, from the release PDF."""
    out = {}
    pat = re.compile(r"Pada (\w+) (\d{4}), rata-rata harga beras kualitas premium di penggilingan sebesar Rp([\d.]+)"
                     r".*?beras kualitas medium di penggilingan sebesar Rp([\d.]+)", re.S)
    texts = []
    for p in sorted((RAW / "bps_api").glob("pressrelease_ntp_p*.json")):
        for r in (json.loads(p.read_text()).get("data") or [None, []])[1]:
            texts.append(re.sub(r"<[^>]+>", " ", r.get("abstract") or "").replace("&nbsp;", " "))
    for p in sorted((RAW / "bps_brs").glob("*.txt")):
        texts.append(p.read_text())
    for t in texts:
        for m in pat.finditer(re.sub(r"\s+", " ", t)):
            mon = MONTHS_ID.get(m.group(1).lower())
            if mon:
                out[f"{m.group(2)}-{mon:02d}"] = (float(m.group(3).replace(".", "")), float(m.group(4).replace(".", "")))
    return out


def prices_monthly() -> pd.DataFrame:
    wb = pink_sheet()
    fx = fx_monthly()
    rows = {}
    for y in range(2017, 2027):
        for m, v in month_values(295, y, 1).items():
            rows.setdefault(f"{y}-{m:02d}", {})["bps_wholesale_idr_kg"] = v
    for y in range(2017, 2024):
        for m, v in month_values(500, y, 1).items():
            rows.setdefault(f"{y}-{m:02d}", {})["millgate_premium_idr_kg"] = v
        for m, v in month_values(500, y, 2).items():
            rows.setdefault(f"{y}-{m:02d}", {})["millgate_medium_idr_kg"] = v
    for y in (2024, 2025):
        for m, v in month_values(2277, y, 1).items():
            rows.setdefault(f"{y}-{m:02d}", {})["millgate_premium_idr_kg"] = v
        for m, v in month_values(2277, y, 2).items():
            rows.setdefault(f"{y}-{m:02d}", {})["millgate_medium_idr_kg"] = v
    rel = millgate_from_releases()
    for k, (prem, med) in rel.items():
        if k >= "2026-01":
            rows.setdefault(k, {}).update({"millgate_premium_idr_kg": prem, "millgate_medium_idr_kg": med})
    dom = pd.DataFrame.from_dict(rows, orient="index")
    d = wb.join(fx, how="outer").join(dom, how="outer")
    d = d[d.index >= "2017-01"]
    d["thai5_idr_kg"] = d["thai5_usd_t"] * d["idr_per_usd"] / 1000
    d["millgate_basis"] = np.select(
        [d.index < "2018-01", d.index < "2024-01", d.index < "2026-01"],
        ["Permentan 5/2011, 3 classes (BPS var 500)", "Permentan 31/2017: premium <= 15% broken, medium 15-25% "
         "(BPS var 500)", "Bapanas 2/2023, 4 classes (BPS var 2277)"],
        "BPS NTP release, mill prices now from the producer price survey (SHP), 33 provinces")
    d.loc[d[["millgate_premium_idr_kg", "millgate_medium_idr_kg"]].isna().all(axis=1), "millgate_basis"] = ""
    # month-to-month cross-check where a release and the table both give a value (2024-2025)
    both = {k: v for k, v in rel.items() if k in d.index and k < "2026-01"}
    diffs = [abs(d.loc[k, "millgate_premium_idr_kg"] - v[0]) + abs(d.loc[k, "millgate_medium_idr_kg"] - v[1])
             for k, v in both.items() if pd.notna(d.loc[k, "millgate_premium_idr_kg"])]
    d.attrs["release_vs_table_months"] = len(diffs)
    d.attrs["release_vs_table_max_abs_diff"] = float(max(diffs)) if diffs else None
    cols = ["thai5_usd_t", "idr_per_usd", "thai5_idr_kg", "bps_wholesale_idr_kg", "millgate_medium_idr_kg",
            "millgate_premium_idr_kg", "viet5_usd_t", "idr_days", "millgate_basis"]
    out = d[cols].copy()
    out["idr_per_usd"] = out["idr_per_usd"].round(2)
    out["thai5_idr_kg"] = out["thai5_idr_kg"].round(1)
    out["idr_days"] = out["idr_days"].astype("Int64")
    return out.reset_index(names="month")


# ── imports and terms of trade ──────────────────────────────────────────────────────────────────
def imports_annual() -> pd.DataFrame:
    import html as h
    j = json.loads((RAW / "bps_api" / "statictable_1043.json").read_text())["data"]
    t = h.unescape(j["table"])
    years, block, rows = None, None, []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        if cells and cells[0] == "Negara Asal":
            years = [int(c) for c in cells[1:]]
            continue
        if len(cells) == 2 and cells[0] == "":
            block = "tonnes" if "Berat" in cells[1] else ("cif_usd_thousand" if "CIF" in cells[1] else block)
            continue
        if years and block and len(cells) == len(years) + 1 and cells[0]:
            for y, c in zip(years, cells[1:]):
                rows.append({"year": y, "origin": cells[0].rstrip("1"), "measure": block,
                             "value": float(c.replace(".", "").replace(",", "."))})
    d = pd.DataFrame(rows).pivot_table(index=["year", "origin"], columns="measure", values="value").reset_index()
    names = {"Jumlah": "Total", "Vietnam": "Viet Nam", "Tiongkok": "China", "Jepang": "Japan", "Lainnya": "Other"}
    d["origin"] = d["origin"].replace(names)
    d.columns.name = None
    d.attrs["updated"] = j.get("updt_date")
    order = {"Total": 99, "Other": 98}
    return d.sort_values(["year", "origin"], key=lambda s: s.map(order).fillna(0) if s.name == "origin" else s)[
        ["year", "origin", "tonnes", "cif_usd_thousand"]]


def ntp_food_monthly() -> pd.DataFrame:
    rows = []
    for y in range(2018, 2027):
        ntpp = month_values(1718, y, 24, 1390)
        itp = month_values(1718, y, 2, 1390)
        for m in sorted(ntpp):
            rows.append({"month": f"{y}-{m:02d}", "ntp_food_crops": ntpp[m], "it_paddy": itp.get(m),
                         "source": f"BPS WebAPI var 1718 ({bps(1718, y)['folder']}/{bps(1718, y)['file']}, "
                                   f"last_update {bps(1718, y)['last_update']})"})
    return pd.DataFrame(rows)


# ── policy, reserves (copied from the research notes, with the source's own words) ──────────────
POLICY = [
    # date, kind, text, value, unit, source_url, quote, check
    ("2023-03-30", "ceiling_medium_zone1", "Retail ceiling (HET) for medium rice, Java, Lampung and South Sumatra: "
     "Bapanas Regulation 7/2023 (signed 30 March, promulgated 31 March 2023)", 10900, "IDR/kg",
     "https://peraturan.go.id/files/peraturan-bapanas-no-7-tahun-2023.pdf", "10.900 13.900", "file (annex image, OCR)"),
    ("2023-03-30", "ceiling_premium_zone1", "Retail ceiling (HET) for premium rice, zone 1, Regulation 7/2023", 13900,
     "IDR/kg", "https://peraturan.go.id/files/peraturan-bapanas-no-7-tahun-2023.pdf", "10.900 13.900",
     "file (annex image, OCR)"),
    ("2023-07-20", "export_ban_india", "India bans exports of non-basmati white rice", None, "",
     "https://www.deccanherald.com/amp/story/india%2Fgovernment-lifts-curb-on-non-basmati-white-rice-exports-removes-floor-price-3245381",
     "The government had imposed a ban on non-basmati rice exports on July 20, 2023.", "file"),
    ("2023-11-18", "import_decision", "Bulog authorised to import 1.5 million tonnes, holding 1.4 million tonnes "
     "(Bapanas, via a regional reprint)", 1500000, "t",
     "https://en.aecvcci.vn/tin-tuc-n12373/indonesia%E2%80%99s-rice-harvest-to-be-delayed-next-year-bapanas.htm",
     "Bulog currently has 1.4 million tonnes of rice in stock and has been authorised to import 1.5 million tonnes.",
     "secondary"),
    ("2024-06-03", "ceiling_medium_zone1", "Retail ceiling (HET) for medium rice, zone 1: Bapanas Regulation 5/2024",
     12500, "IDR/kg", "https://peraturan.go.id/files/peraturan-bapanas-no-5-tahun-2024.pdf", "1 12.500 14.900", "file"),
    ("2024-06-03", "ceiling_premium_zone1", "Retail ceiling (HET) for premium rice, zone 1: Regulation 5/2024", 14900,
     "IDR/kg", "https://peraturan.go.id/files/peraturan-bapanas-no-5-tahun-2024.pdf", "1 12.500 14.900", "file"),
    ("2024-06-03", "floor_gkp_farm", "Government purchase price (HPP) for freshly harvested paddy (GKP) at the "
     "farm: Bapanas Regulation 4/2024", 6000, "IDR/kg", "https://peraturan.go.id/files/peraturan-bapanas-no-4-tahun-2024.pdf",
     "Gabah Kering Panen Maks 25 Maks 10 6.000", "file"),
    ("2024-06-03", "floor_rice_bulog", "Government purchase price for rice at Bulog's warehouse: Regulation 4/2024",
     11000, "IDR/kg", "https://peraturan.go.id/files/peraturan-bapanas-no-4-tahun-2024.pdf", "95 14 20 2 11.000", "file"),
    ("2024-09-28", "export_ban_india_lifted", "India lifts the ban, with a minimum export price of US$490/t", 490,
     "USD/t",
     "https://www.deccanherald.com/amp/story/india%2Fgovernment-lifts-curb-on-non-basmati-white-rice-exports-removes-floor-price-3245381",
     "On September 28, the government withdrew the blanket ban on overseas shipments of non-basmati white rice and "
     "imposed the floor price.", "file"),
    ("2024-10-23", "export_floor_india_removed", "India removes the minimum export price", None, "",
     "https://www.deccanherald.com/amp/story/india%2Fgovernment-lifts-curb-on-non-basmati-white-rice-exports-removes-floor-price-3245381",
     "The Centre on Wednesday removed the minimum export price (MEP) of $490 per tonne on non-basmati white rice.",
     "file"),
    ("2025-01-15", "floor_gkp_farm", "HPP for GKP at the farm raised to Rp 6,500 (Bapanas Decision 2/2025); the "
     "decision's text was not found, the level is confirmed by Bulog in October 2026", 6500, "IDR/kg",
     "https://ekonomi.bisnis.com/read/20250113/12/1831012/tok-aturan-terbit-hpp-gabah-naik-rp500-per-kg-mulai-15-januari",
     "Tok! Aturan Terbit, HPP Gabah Naik Rp500 per Kg Mulai 15 Januari", "snippet (headline only)"),
    ("2025-08-22", "ceiling_medium_zone1", "Retail ceiling (HET) for medium rice, Java, Lampung and South Sumatra: "
     "Head of Bapanas Decision 299/2025 (known from news; the decision's text not found)", 13500, "IDR/kg",
     "https://www.jawapos.com/bisnis/2508270441/bapanas-resmi-naikkan-het-beras-medium-jadi-rp-13500kg",
     "Dalam keputusan itu telah ditetapkan HET beras medium di wilayah Jawa, Lampung, dan Sumatera Selatan sebesar "
     "Rp 13.500/kg.", "fetch"),
    ("2026-01-01", "import_decision", "The 2026 commodity balance plans no imports of consumption rice",
     None, "", "https://www.metrotvnews.com/read/kWDCzPrM-pemerintah-pastikan-beras-gula-konsumsi-tak-akan-impor-di-2026",
     "Dalam pembahasan Neraca Komoditas (NK) Tahun 2026 yang dipimpin oleh Kementerian Koordinator Bidang Pangan "
     "(Kemenko Pangan), kesepakatan yang dibuat lebih mengutamakan pasokan dari produksi dalam negeri.", "fetch"),
    ("2026-10-08", "floor_gkp_farm", "Bulog's chief says Bulog buys farmers' paddy at Rp6,500 a kilogram, whatever its "
     "quality. The date is that of his statement, not of the rule that set the price", 6500,
     "IDR/kg", "https://emitennews.com/news/stok-beras-bulog-2026-capai-54-juta-ton-tertinggi-sepanjang-sejarah",
     "“Perum Bulog menyerap gabah petani dengan kondisi any quality harganya adalah Rp6.500,” ucap Rizal.", "file"),
]
DATE_BASIS = {"2023-03-30": "signed (promulgated 31 March 2023)", "2023-07-20": "in force", "2023-11-18": "reported",
              "2024-06-03": "signed", "2024-09-28": "in force", "2024-10-23": "in force (with immediate effect)",
              "2025-01-15": "in force (as reported)", "2025-08-22": "decision dated", "2026-01-01": "reported",
              "2026-10-08": "stated"}
RESERVES = [
    # date, precision, stock_t, holder, measure, source_url, quote, check
    ("2023-09-27", "day", 1700000, "Bulog", "all rice stock held by Bulog",
     "https://investortrust.id/macro/17362/bulog-cadangan-pasokan-beras-aman-hingga-panen-raya-2024",
     "jumlah stok beras yang dikuasai BULOG saat ini sebanyak 1,7 juta ton", "file"),
    ("2023-11-18", "day", 1400000, "Bulog", "rice stock (Bapanas, via a regional reprint)",
     "https://en.aecvcci.vn/tin-tuc-n12373/indonesia%E2%80%99s-rice-harvest-to-be-delayed-next-year-bapanas.htm",
     "Bulog currently has 1.4 million tonnes of rice in stock and has been authorised to import 1.5 million tonnes.",
     "secondary"),
    ("2026-01-01", "day", 3248000, "Government rice reserve (CBP) at Bulog", "start of 2026",
     "https://ekonomi.republika.co.id/berita/t8fbn3451/indonesia-raih-swasembada-beras-2025-stok-awal-2026-tertinggi-sepanjang-sejarah",
     "Angka fantastis tersebut mencakup Cadangan Beras Pemerintah (CBP) di Perum Bulog sebesar 3,248 juta ton",
     "file"),
    ("2026-02-01", "month", 3530000, "Government rice reserve (CBP)", "Indef monitoring report, February 2026",
     "https://money.kompas.com/read/2026/08/18/174150526/stok-beras-54-juta-ton-tapi-el-nino-menguji-ketahanan-pangan",
     "CBP meningkat dari 3,53 juta ton pada Februari 2026 menjadi 4,50 juta ton pada April, kemudian 5,33 juta ton "
     "pada Juni dan mencapai 5,40 juta ton pada Juli.", "file"),
    ("2026-03-17", "day", 4000000, "Bulog", "more than 4 million tonnes in Bulog's warehouses (Bulog's chief)",
     "https://investortrust.id/business/97569/bos-bulog-pastikan-stok-beras-aman-jelang-lebaran-cadangan-capai-4-juta-ton",
     "Stok cukup melimpah dan sampai dengan hari ini stok beras kita di gudang lebih dari 4 juta ton", "fetch"),
    ("2026-04-01", "month", 4500000, "Government rice reserve (CBP)", "Indef monitoring report, April 2026",
     "https://money.kompas.com/read/2026/08/18/174150526/stok-beras-54-juta-ton-tapi-el-nino-menguji-ketahanan-pangan",
     "CBP meningkat dari 3,53 juta ton pada Februari 2026 menjadi 4,50 juta ton pada April", "file"),
    ("2026-06-01", "month", 5330000, "Government rice reserve (CBP)", "Indef monitoring report, June 2026",
     "https://money.kompas.com/read/2026/08/18/174150526/stok-beras-54-juta-ton-tapi-el-nino-menguji-ketahanan-pangan",
     "kemudian 5,33 juta ton pada Juni", "file"),
    ("2026-06-23", "day", 5250000, "Stock stated by the minister (holder not named; the level of the government "
     "reserve at Bulog that month)", "5.2 to 5.3 million tonnes (the midpoint)",
     "https://www.metrotvnews.com/read/bzGCeBO8-stok-beras-ri-dipastikan-aman-hingga-mei-2027",
     "Stok kita sampai detik ini, itu 5,2 juta sampai 5,3 juta ton. Itu stok tertinggi sepanjang sejarah.", "fetch"),
    ("2026-07-01", "month", 5400000, "Government rice reserve (CBP)", "Indef monitoring report, July 2026; Bulog "
     "later called 5.4 million tonnes its 2026 peak",
     "https://money.kompas.com/read/2026/08/18/174150526/stok-beras-54-juta-ton-tapi-el-nino-menguji-ketahanan-pangan",
     "dan mencapai 5,40 juta ton pada Juli", "file"),
    ("2026-10-07", "day", 4500000, "Bulog", "about 4.5 million tonnes, government reserve and commercial stock",
     "https://pustaka.badanpangan.go.id/publikasi/c9f95a0a5af052bffce5c89917335f67",
     "Ketersediaan nasional juga diperkuat stok beras Bulog yang mencapai sekitar 4,5 juta ton per 7 Oktober 2026. "
     "Stok tersebut terdiri atas cadangan pangan pemerintah dan komersial", "file"),
]


def write(name: str, d: pd.DataFrame) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / name, index=False)
    return {"rows": len(d)}


def main() -> None:
    mf = manifest()
    info = {}
    e = enso_seasonal()
    info["enso_seasonal.csv"] = {**write("enso_seasonal.csv", e),
        "coverage": f"{e['year'].min()}-{e['year'].max()} (last: {e.iloc[-1]['months']} {e.iloc[-1]['year']})",
        "source": "NOAA CPC RONI.ascii.txt (relative ONI, ERSSTv6, 1991-2020 base; NOAA's official index since "
                  "1 Feb 2026; latest values provisional) and oni.ascii.txt (traditional ONI, ERSSTv6)",
        "url": ["https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
                "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"],
        "fetched": mf["noaa_cpc/RONI.ascii.txt"]["fetched_utc"],
        "licence": "US federal government data; no copyright restriction (NOAA general terms)",
        "columns": {"year": "year of the centre month", "months": "three-month season", "centre_month": "1-12"}}
    w = enso_weekly()
    info["enso_weekly.csv"] = {**write("enso_weekly.csv", w),
        "coverage": f"{w['date'].min()} to {w['date'].max()} (weeks centred on Wednesdays)",
        "source": "NOAA CPC wksst9120.for: weekly OISST v2.1 Nino indices, anomalies against 1991-2020 "
                  "(traditional: includes the warming of the whole tropics; no weekly relative index exists)",
        "url": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for",
        "fetched": mf["noaa_cpc/wksst9120.for"]["fetched_utc"], "licence": "as enso_seasonal.csv"}
    i = iod_weekly()
    info["iod_weekly.csv"] = {**write("iod_weekly.csv", i),
        "coverage": f"{i['date'].min()} to {i['date'].max()} (the file's last update; BoM's weekly values run later)",
        "source": "NOAA OSMC / OOPC 'State of the Ocean Climate' Dipole Mode Index: weekly, Reynolds OIv2 SST, "
                  "anomalies against a 1991-2020 monthly climatology, Saji et al. (1999) boxes (WTIO minus SETIO)",
        "url": "https://stateoftheocean.osmc.noaa.gov/sur/data/dmi.nc (page: https://stateoftheocean.osmc.noaa.gov/sur/ind/dmi.php)",
        "fetched": mf["noaa_osmc/dmi.nc"]["fetched_utc"], "licence": "US federal government data (NOAA)",
        "note": "BoM's weekly IOD index (the one BoM's 2026 statements use) is not published as a file we could "
                "read; values differ a little from BoM's (different SST analysis and climatology)"}
    h, hchecks = harvest_monthly()
    info["harvest_monthly.csv"] = {**write("harvest_monthly.csv", h),
        "coverage": f"{h['year'].min()}-{h['month'].iloc[0]:02d} to {h['year'].iloc[-1]}-{h['month'].iloc[-1]:02d}",
        "source": "BPS: production from WebAPI var 2345 (national, padi, t GKG); months var 2345 does not yet hold "
                  "from var 2506's national row (angka potensi, a projection; status 'potential'); harvested area "
                  "2018-2024 from the annual publications' appendix tables (INDONESIA rows), 2025-2026 from var 2504",
        "url": "https://webapi.bps.go.id (vars 2345, 2504, 2506; publications 21930121d1e4d09459f7e195, "
               "c52d5cebe530c363d0ea4198, a78164ccd3ad09bdc88e70a2, c9aa01258cbe8b4b0b974baf)",
        "licence": "BPS: free to use with attribution to BPS (formal licence not checked)",
        "checks": hchecks,
        "note": "status follows var 2345 for every month it holds (measured) and is 'potential' for a month filled "
                "from var 2506, which BPS marks angka potensi; the two tables are updated on different days"}
    p = prices_monthly()
    info["prices_monthly.csv"] = {**write("prices_monthly.csv", p),
        "coverage": f"{p['month'].min()} to {p['month'].max()} (Thai 5% to "
                    f"{p.dropna(subset=['thai5_usd_t'])['month'].max()}, BPS wholesale to "
                    f"{p.dropna(subset=['bps_wholesale_idr_kg'])['month'].max()})",
        "source": {"thai5_usd_t": "World Bank Commodity Price Data (Pink Sheet), monthly workbook updated 2 Oct 2026, "
                                  "'Rice, Thai 5%', USD/t f.o.b. Bangkok",
                   "idr_per_usd": "ECB euro reference rates cross-rated to USD by the Frankfurter service, daily "
                                  "values averaged to months (idr_days = days averaged; the latest month is partial)",
                   "thai5_idr_kg": "thai5_usd_t x idr_per_usd / 1000 (import parity before shipping and duty)",
                   "bps_wholesale_idr_kg": "BPS WebAPI var 295 (national wholesale rice price); likely break in "
                                           "January 2021 (-14% in a month), compare levels only within 2021-",
                   "millgate": "BPS mill-gate rice price by quality: var 500 (2017-2023), var 2277 (2024-2025), the "
                               "monthly NTP releases (2026; survey merged into SHP)"},
        "url": ["https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/"
                "CMO-Historical-Data-Monthly.xlsx", "https://api.frankfurter.app", "https://webapi.bps.go.id"],
        "licence": {"world_bank": "CC BY 4.0", "ecb": "ECB reference rates, free reuse with attribution (ECB)",
                    "bps": "free to use with attribution to BPS (formal licence not checked)"},
        "release_vs_table_check": {"months": p.attrs.get("release_vs_table_months"),
                                   "max_abs_diff_idr": p.attrs.get("release_vs_table_max_abs_diff")}}
    pol = pd.DataFrame(POLICY, columns=["date", "kind", "text", "value", "unit", "source_url", "quote", "check"])
    pol.insert(1, "date_basis", pol["date"].map(DATE_BASIS))
    pol["value"] = pol["value"].astype("Int64")
    info["policy_steps.csv"] = {**write("policy_steps.csv", pol), "coverage": f"{pol['date'].min()} to {pol['date'].max()}",
        "source": "docs/elnino-rice/research/prices.md (S11-S15, S19) and harvest.md (3.2, 3.4)",
        "note": "'check' says how far each source was read: file, fetch (summarising tool), secondary (a reprint), "
                "snippet (search excerpt or headline: re-read before publishing)"}
    res = pd.DataFrame(RESERVES, columns=["date", "date_precision", "stock_t", "holder", "measure", "source_url",
                                          "quote", "check"])
    info["reserves.csv"] = {**write("reserves.csv", res), "coverage": f"{res['date'].min()} to {res['date'].max()}",
        "source": "docs/elnino-rice/research/harvest.md 3.2 and prices.md S15-S16: statements, not an official series",
        "note": "No official end-of-year reserve series was found; holders and definitions differ between rows. "
                "Search-snippet figures (Dec 2023, Jan and Mar 2025) are left out."}
    imp = imports_annual()
    info["imports_annual.csv"] = {**write("imports_annual.csv", imp), "coverage": f"{imp['year'].min()}-{imp['year'].max()}",
        "source": "BPS static table 1043, 'Impor Beras Menurut Negara Asal Utama, 2021-2025' (net weight, tonnes; "
                  f"CIF value, thousand USD), updated {imp.attrs.get('updated')}",
        "url": "https://webapi.bps.go.id/v1/api/view/model/statictable/lang/ind/domain/0000/id/1043/key/<BPS_API_KEY>/",
        "licence": "BPS: free to use with attribution to BPS (formal licence not checked)"}
    n = ntp_food_monthly()
    info["ntp_food_monthly.csv"] = {**write("ntp_food_monthly.csv", n), "coverage": f"{n['month'].min()} to {n['month'].max()}",
        "source": "BPS WebAPI var 1718: NTPP (food-crop farmers' terms of trade, 2018 = 100) and the paddy price-received "
                  "index (it_paddy); 2018 is not served; 2024 from the copy saved by the research earlier on 26 Oct "
                  "2026 (the live API answered 'list-not-available' for 2024 later that day)",
        "url": "https://webapi.bps.go.id (var 1718)",
        "licence": "BPS: free to use with attribution to BPS (formal licence not checked)"}
    for f, extra in (("onset_java.csv", "written by revamp_e4.py (see checks/E-4.json for inputs)"),
                     ("rainfed_province.csv", "written by revamp_e3.py (see checks/E-3_2024.json for inputs)")):
        if (OUT / f).exists():
            info[f] = {"rows": len(pd.read_csv(OUT / f)), "note": extra}
    (OUT / "sources.json").write_text(json.dumps(info, indent=1, ensure_ascii=False, default=str))
    for k, v in info.items():
        print(f"  {k}: {v.get('rows')} rows, {v.get('coverage', '')}")
    print("  harvest checks:", json.dumps(hchecks, default=str)[:900])
    print("  mill prices release vs table:", info["prices_monthly.csv"]["release_vs_table_check"])


if __name__ == "__main__":
    main()
