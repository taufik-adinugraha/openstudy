"""Track SHADOW: build the seven D-G3 series, the official target (D-G2) and the deflators from raw files.

Every rule here was fixed before any fit was run, and none depends on how a series relates to GDP.

Deflator: the BPS CPI, national, monthly, chained from BPS's month-on-month inflation (var 1, INDONESIA),
so the 2002/2007/2012/2018/2022 rebasings are bridged the way BPS's own monthly rates bridge them.
Annual CPI = mean of the 12 months; quarterly = mean of the 3 months.

Series (annual level, then year-on-year log growth x 100):
  car      Gaikindo wholesales, units. 2000-2011: Gaikindo's own "by category 2000-2011" file, row SALES
           TOTAL (archived copy of gaikindo.or.id, June 2012). 2012-2024: Gaikindo's figure as the ASEAN
           Automotive Federation (AAF) republishes it, taken from the AAF file of the following year (the
           later vintage); 2023 and 2024 from AAF's December 2024 file. 2025: Gaikindo's own post
           "Indonesia's Vehicle Whole Sales, January-December 2025" (brand figures, summed: 803,687).
  moto     AISI domestic motorcycle sales, units: AISI statistic page (tables 1996-2000, 2001-2010,
           2011-2020; monthly tables 2021-2026, summed by year).
  cement   national cement consumption, tonnes, as the association's figure is restated in Indocement's
           annual reports (picked in revamp_shadow_cement_pick.json; see that file).
  credit   commercial-bank loans outstanding (Rupiah and foreign currency) = SEKI Table I.4 "Jumlah
           (1 s.d. 5)" minus "Bank Perkreditan Rakyat", monthly from 2002-01; deflated month by month by
           the CPI, then averaged over the year (quarter).
  vat      VAT realisation, Ministry of Finance (PAN to 2004, LKPP from 2005) as SEKI Table IV.1 restates
           it, annual; deflated by the annual CPI. FY2000 ran April-December, so 2001 growth is not
           computed (a nine-month base).
  pln      PLN electricity sold to all customers, GWh: PLN's figures as BPS restates them (var 314,
           "Kelompok Pelanggan - PLN"), 2000-2024 (2016 absent); 2025 from PLN's statement reported by
           Republika (317.69 TWh, with 2024 = 306.22 TWh, matching var 314).
  capital  partners' recorded exports of BEC capital goods to Indonesia, matched-sample growth, deflated
           by the BLS capital-goods import price index (revamp_shadow_trade.py).

Quarterly levels exist only where a monthly source exists (credit; car where Gaikindo monthly files exist).

Target (D-G2): household consumption + GFCF at constant prices, percent growth. 2001-2010 from BPS's
2000-base table (var 1634, annual "Jumlah"), 2011-2025 from the 2010 base (var 1956, "Tahunan"); joined by
growth rates. Quarterly 2011Q1-2026Q2 from var 1956. Headline GDP growth: var 104 (y-on-y), 2000-base
var 1634 GDP for 2001-2010.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pdfplumber
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "revamp" / "raw" / "shadow"
WORK = ROOT / "data" / "revamp" / "raw" / "shadow" / "work"
TIDY = RAW / "bps" / "tidy"


# ── deflator ────────────────────────────────────────────────────────────────────────
def cpi_monthly() -> pd.Series:
    d = pd.read_csv(TIDY / "var1.csv")
    d = d[(d.item == 9999) & (d.period <= 12)].copy()
    d["date"] = pd.to_datetime(dict(year=d.year, month=d.period, day=1))
    s = d.set_index("date")["value"].astype(float).sort_index()
    full = pd.date_range(s.index.min(), s.index.max(), freq="MS")
    if len(full) != len(s):
        raise SystemExit(f"CPI months missing: {sorted(set(full) - set(s.index))[:5]}")
    idx = (1 + s / 100).cumprod()
    return 100 * idx / idx[idx.index.year == 2010].mean()


# ── target ──────────────────────────────────────────────────────────────────────────
def target() -> tuple[pd.DataFrame, pd.DataFrame]:
    b0 = pd.read_csv(TIDY / "var1634.csv")
    b0a = b0[b0.period_label == "Jumlah"].pivot_table(index="year", columns="item", values="value", aggfunc="first")
    b1 = pd.read_csv(TIDY / "var1956.csv")
    b1a = b1[b1.period_label == "Tahunan"].pivot_table(index="year", columns="item", values="value", aggfunc="first")
    pdd0 = b0a[100] + b0a[300]
    pdd1 = b1a[100] + b1a[400]
    g0 = 100 * (pdd0 / pdd0.shift(1) - 1)
    g1 = 100 * (pdd1 / pdd1.shift(1) - 1)
    gdp0 = 100 * (b0a[800] / b0a[800].shift(1) - 1)
    h = pd.read_csv(TIDY / "var104.csv")
    hy = h[(h.item == 99003) & (h.cat == 5) & (h.period == 35)].set_index("year")["value"].astype(float)
    ann = pd.DataFrame(index=range(2001, 2026))
    ann.index.name = "year"
    ann["pdd_growth"] = [g0.get(y) if y <= 2010 else g1.get(y) for y in ann.index]
    ann["pdd_base"] = ["2000" if y <= 2010 else "2010" for y in ann.index]
    ann["gdp_growth_headline"] = [gdp0.get(y) if y <= 2010 else hy.get(y) for y in ann.index]
    ann["hh_growth"] = [100 * (b0a[100].get(y) / b0a[100].get(y - 1) - 1) if y <= 2010
                        else 100 * (b1a[100].get(y) / b1a[100].get(y - 1) - 1) for y in ann.index]
    ann["gfcf_growth"] = [100 * (b0a[300].get(y) / b0a[300].get(y - 1) - 1) if y <= 2010
                          else 100 * (b1a[400].get(y) / b1a[400].get(y - 1) - 1) for y in ann.index]
    q = b1[b1.period.between(31, 34)].copy()
    q["q"] = q.period - 30
    qq = q.pivot_table(index=["year", "q"], columns="item", values="value", aggfunc="first").sort_index()
    pq = qq[100] + qq[400]
    qq_g = 100 * (pq / pq.groupby(level="q").shift(1) - 1)
    hq = h[(h.item == 99003) & (h.cat == 5) & h.period.between(31, 34)].copy()
    hq["q"] = hq.period - 30
    hq = hq.set_index(["year", "q"])["value"].astype(float)
    qt = pd.DataFrame({"pdd_growth": qq_g, "gdp_growth_headline": hq})
    qt = qt.loc[(qt.index.get_level_values(0) >= 2011)]
    return ann, qt


# ── car (Gaikindo) ─────────────────────────────────────────────────────────────────
def _aaf_pair(path: Path) -> tuple[int, int, int]:
    """(year, total_y, total_y-1) from the first 'Indonesia' row of an AAF annual SALES table."""
    with pdfplumber.open(path) as p:
        t = p.pages[0].extract_text() or ""
    m = re.search(r"SALES\s*:\s*(?:DECEMBER\s*)?(\d{4})", t)
    year = int(m.group(1))
    line = next(l for l in t.split("\n") if l.startswith("Indonesia"))
    for fix in (None, "merge"):
        s = line
        if fix:
            s = re.sub(r"(\d) ,", r"\1,", s)
            s = re.sub(r"\b(\d) (\d{2},\d{3})", r"\1\2", s)
        nums = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d+(?=\s)", s)]
        if len(nums) >= 4 and nums[0] + nums[1] == nums[2]:
            return year, nums[2], nums[3]
    raise SystemExit(f"AAF row not parsed: {path.name}: {line}")


def car_annual() -> tuple[pd.Series, dict]:
    with pdfplumber.open(RAW / "gaikindo" / "past_bycat_00_11.pdf") as p:
        t = p.pages[0].extract_text()
    row = next(l for l in t.split("\n") if l.startswith("SALES TOTAL"))
    vals = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", row)]
    lv = dict(zip(range(2000, 2012), vals))
    src = {y: "Gaikindo, by category 2000-2011 (SALES TOTAL), gaikindo.or.id archived 2012-06-17" for y in lv}
    for y in range(2013, 2024):
        yy, cur, prev = _aaf_pair(RAW / "aaf" / f"AAF_Statistics_{y}.pdf")
        assert yy == y
        if y - 1 >= 2012:
            lv[y - 1] = prev
            src[y - 1] = f"AAF Statistics {y} (prior-year column), Gaikindo figure"
    # December 2024 file: monthly rows for 2024 and 2023, with totals
    with pdfplumber.open(RAW / "aaf" / "AAF_Statistics_ytd_dec2024.pdf") as p:
        t = p.pages[0].extract_text()
    lines = t.split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith("Indonesia 2023"))
    r24 = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", lines[i - 1])]
    r23 = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", lines[i])]
    # rows: '2024 m1..m12 total' and 'Indonesia 2023 m1..m12 total'
    m24, tot24 = r24[1:13], r24[13]
    m23, tot23 = r23[1:13], r23[13]
    assert sum(m24) == tot24 or abs(sum(m24) - tot24) <= 3, (sum(m24), tot24)
    assert sum(m23) == tot23, (sum(m23), tot23)
    lv[2023], src[2023] = tot23, "AAF Statistics December 2024 (2023 row), Gaikindo figure"
    lv[2024], src[2024] = tot24, "AAF Statistics December 2024 (2024 row), Gaikindo figure"
    brands = [250431, 130677, 71781, 66345, 56500, 46711, 19391, 25235, 25121, 19007, 92488]
    lv[2025] = sum(brands)
    src[2025] = ("Gaikindo post 'Indonesia's Vehicle Whole Sales, January-December 2025' (2026-01-14): "
                 "sum of the brand figures and 'Others' it states")
    s = pd.Series(lv).sort_index()
    monthly = {"2023": m23, "2024": m24}
    return s, {"sources": src, "aaf_monthly": monthly}


# ── motorbikes (AISI) ──────────────────────────────────────────────────────────────
def _num(x: str) -> int | None:
    x = x.strip().replace(".", "").replace(",", "")
    return int(x) if x.isdigit() else None


def moto() -> tuple[pd.Series, pd.Series, dict]:
    s = BeautifulSoup((RAW / "aisi" / "statistic.html").read_text(encoding="utf-8", errors="replace"), "lxml")
    tables = s.find_all("table")
    annual, monthly = {}, {}
    months = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "MEI": 5, "JUN": 6, "JUL": 7, "AUG": 8,
              "AGU": 8, "SEP": 9, "OCT": 10, "OKT": 10, "NOV": 11, "DEC": 12, "DES": 12}
    for t in tables:
        heads = [el.get_text(" ", strip=True) for el in t.find_all_previous(["p", "h1", "h2", "h3", "h4", "h5",
                                                                              "strong", "li", "a"], limit=8)]
        rows = [[c.get_text(strip=True) for c in r.find_all(["td", "th"])] for r in t.find_all("tr")]
        if rows[0][0].lower() == "year":
            for r in rows[1:]:
                if r and r[0].isdigit():
                    annual[int(r[0])] = _num(r[1])
        elif rows[0][0].lower() == "month":
            yr = next(int(m.group(1)) for h in heads for m in [re.search(r"Year (\d{4})", h)] if m)
            for r in rows[1:]:
                k = r[0].strip().upper()[:3]
                if k in months and _num(r[1]) is not None:
                    monthly[(yr, months[k])] = _num(r[1])
    ms = pd.Series(monthly).sort_index()
    for y in sorted({k[0] for k in monthly}):
        n = sum(1 for k in monthly if k[0] == y)
        if n == 12:
            annual[y] = int(sum(v for k, v in monthly.items() if k[0] == y))
    return pd.Series(annual).sort_index(), ms, {"monthly_years": sorted({k[0] for k in monthly})}


def _labels(d: pd.DataFrame) -> list[str]:
    """Row labels from columns 1 and 2 (pandas 3 keeps NaN through astype(str), so map explicitly)."""
    f = lambda v: "" if pd.isna(v) else str(v)  # noqa: E731
    return [f(a) + " | " + f(b) for a, b in zip(d.iloc[:, 1], d.iloc[:, 2])]


# ── credit (SEKI I.4) ──────────────────────────────────────────────────────────────
MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "mei": 5, "jun": 6, "jul": 7, "aug": 8, "agu": 8,
          "agt": 8, "sep": 9, "oct": 10, "okt": 10, "nov": 11, "dec": 12, "des": 12}


def _sheet_dates(d: pd.DataFrame) -> dict[int, pd.Timestamp]:
    """Column -> month. A header row of dates is used when the sheet has one for every column; otherwise
    the months are counted along the month-name row from the first column, whose year is labelled
    (some sheets place later year labels at the end of their block, so labels after the first are not
    trusted; each month name is checked against the count)."""
    is_dt = lambda v: hasattr(v, "year") and hasattr(v, "month") and not isinstance(v, str)  # noqa: E731
    n_dt = {r: sum(is_dt(v) for v in d.iloc[r, 3:]) for r in range(2, 9)}
    n_mo = {r: sum(str(v).strip().lower()[:3] in MONTHS for v in d.iloc[r, 3:]) for r in range(2, 9)}
    best = max(n_dt, key=n_dt.get)
    if n_dt[best] >= 6 and n_dt[best] >= max(n_mo.values()):
        return {c: pd.Timestamp(v.year, v.month, 1) for c, v in d.iloc[best].items() if is_dt(v)}
    mrow = next(r for r in range(2, 9) if sum(str(v).strip().lower()[:3] in MONTHS for v in d.iloc[r]) >= 6)
    out, cur = {}, None
    for c in d.columns:
        m = str(d.iloc[mrow, c]).strip().lower()[:3]
        if m not in MONTHS:
            continue
        if cur is None:
            yv = str(d.iloc[mrow - 1, c]).replace(".0", "")
            cur = pd.Timestamp(int(yv), MONTHS[m], 1)
        else:
            cur = cur + pd.DateOffset(months=1)
            if cur.month != MONTHS[m]:
                raise SystemExit(f"month sequence broken at column {c}: {m} vs {cur.date()}")
        out[c] = cur
    return out


def credit_monthly() -> tuple[pd.Series, dict]:
    path = RAW / "bi" / "TABEL1_4.xls"
    series, notes = {}, {}
    for sh in ["Th 2002-2017", "Th 2016-2024", "I.4_1", "I.4_2", "I.4_3"]:
        d = pd.read_excel(path, sheet_name=sh, header=None)
        dates = _sheet_dates(d)
        lab = _labels(d)
        tot = [i for i, l in enumerate(lab) if re.search(r"J\s*U\s*M\s*L\s*A\s*H|Jumlah \(1", l)]
        bpr = [i for i, l in enumerate(lab) if "Perkreditan Rakyat" in l]
        if not tot or not bpr:
            continue
        ti, bi_ = tot[0], bpr[0]
        for c, dt in dates.items():
            a, b = pd.to_numeric(d.iloc[ti, c], errors="coerce"), pd.to_numeric(d.iloc[bi_, c], errors="coerce")
            if pd.notna(a) and pd.notna(b):
                series[dt] = float(a - b)  # later sheets overwrite earlier ones where they overlap
        notes[sh] = {"from": str(min(dates.values()).date()), "to": str(max(dates.values()).date()),
                     "total_row": int(ti), "bpr_row": int(bi_)}
    s = pd.Series(series).sort_index()
    return s, notes


# ── VAT (SEKI IV.1) ─────────────────────────────────────────────────────────────────
def vat_annual() -> tuple[pd.Series, dict]:
    path = RAW / "bi" / "TABEL4_1.xls"
    out = {}
    for sh in ["Th 1990-2000", "Th 2001-2007", "4.1"]:
        d = pd.read_excel(path, sheet_name=sh, header=None)
        hdr_row = next(r for r in range(3, 9) if sum(str(v).replace(".0", "").isdigit() for v in d.iloc[r]) >= 5)
        lab = _labels(d)
        real = next(i for i, l in enumerate(lab) if "Realisasi" in l)
        ppn = next(i for i, l in enumerate(lab) if i > real and re.search(r"\bPPN\b|Pertambahan Nilai", l))
        seen = set()
        for c in d.columns:
            yv = str(d.iloc[hdr_row, c]).replace(".0", "")
            if yv.isdigit() and len(yv) == 4:
                y = int(yv)
                if y in seen:      # sheet 4.1 repeats 2019 and 2020 at its right edge (budget columns): skip
                    continue
                seen.add(y)
                v = pd.to_numeric(d.iloc[ppn, c], errors="coerce")
                if pd.notna(v):
                    out[y] = float(v)
    return pd.Series(out).sort_index(), {"note": "PAN to 2004, LKPP from 2005; FY2000 = April-December 2000"}


# ── PLN (BPS var 314) ───────────────────────────────────────────────────────────────
def pln_annual() -> tuple[pd.Series, dict]:
    d = pd.read_csv(TIDY / "var314.csv")
    s = d[d.item_label == "Semua Pelanggan"].set_index("year")["value"].astype(float)
    s.loc[2025] = 317690.0
    return s.sort_index(), {"2025": "PLN statement as reported by Republika, 1 Feb 2026: 317.69 TWh "
                                    "(2024 = 306.22 TWh, equal to var 314's 306,219.4 GWh)"}


# ── cement ──────────────────────────────────────────────────────────────────────────
def cement_growth() -> tuple[pd.Series, dict]:
    pick = json.loads((Path(__file__).with_name("revamp_shadow_cement_pick.json")).read_text())
    g = {}
    for y, rec in pick["years"].items():
        if rec.get("level_t") and rec.get("level_t_1"):
            g[int(y)] = 100 * np.log(rec["level_t"] / rec["level_t_1"])
        elif rec.get("growth_pct") is not None:
            g[int(y)] = 100 * np.log(1 + rec["growth_pct"] / 100)
    return pd.Series(g).sort_index(), pick


def build() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    cpi = cpi_monthly()
    cpi_a = cpi.groupby(cpi.index.year).mean()
    cpi_q = cpi.groupby([cpi.index.year, (cpi.index.month - 1) // 3 + 1]).mean()
    ann, qt = target()
    meta = {}
    years = range(2000, 2026)

    def g_log(level: pd.Series) -> pd.Series:
        level = level.astype(float)
        out = {}
        for y in level.index:
            if y - 1 in level.index and level[y] > 0 and level[y - 1] > 0:
                out[y] = 100 * np.log(level[y] / level[y - 1])
        return pd.Series(out)

    car, meta["car"] = car_annual()
    mo_a, mo_m, meta["moto"] = moto()
    cr_m, meta["credit"] = credit_monthly()
    cr_real = cr_m / cpi.reindex(cr_m.index)
    full_years = [y for y in sorted(set(cr_real.index.year)) if (cr_real.index.year == y).sum() == 12]
    cr_a = cr_real.groupby(cr_real.index.year).mean().loc[full_years]
    vat, meta["vat"] = vat_annual()
    vat_real = vat / cpi_a.reindex(vat.index)
    pln, meta["pln"] = pln_annual()
    ct = pd.read_csv(WORK / "comtrade_capital_goods_annual_growth.csv").set_index("year")

    G = pd.DataFrame(index=pd.Index(range(2001, 2026), name="year"))
    G["car"] = g_log(car)
    G["moto"] = g_log(mo_a)
    try:
        cem, meta["cement"] = cement_growth()
        G["cement"] = cem
    except FileNotFoundError:
        G["cement"] = np.nan
        meta["cement"] = {"status": "pick file absent"}
    G["credit"] = g_log(cr_a)
    vg = g_log(vat_real)
    vg.loc[2001] = np.nan          # FY2000 was nine months: no comparable base
    G["vat"] = vg
    G["pln"] = g_log(pln)
    G["capital"] = 100 * ct["g_real_log"]
    G = G.loc[2001:2025]
    G.to_csv(WORK / "annual_growth_raw.csv")

    L = pd.DataFrame({"car_units": car, "moto_units": mo_a, "credit_real_avg_bn_rp_2010cpi": cr_a,
                      "vat_nominal_bn_rp": vat, "vat_real_bn_rp_2010cpi": vat_real, "pln_gwh": pln,
                      "cpi_2010_100": cpi_a}).loc[1995:2026]
    L.index.name = "year"
    L.to_csv(WORK / "annual_levels.csv")

    # quarterly levels (monthly sources only)
    def q_of(ms: pd.Series) -> pd.Series:
        df = pd.DataFrame({"v": ms})
        df["y"], df["q"] = ms.index.year, (ms.index.month - 1) // 3 + 1
        g = df.groupby(["y", "q"]).v
        out = g.mean()[g.count() == 3]
        return out

    crq = q_of(cr_real)
    crq_g = 100 * np.log(crq / crq.groupby(level=1).shift(1))
    Q = pd.DataFrame({"credit": crq_g})
    mo_idx = pd.to_datetime([f"{y}-{m:02d}-01" for y, m in mo_m.index])
    moq = q_of(pd.Series(mo_m.values, index=mo_idx).astype(float))
    Q["moto"] = 100 * np.log(moq / moq.groupby(level=1).shift(1))
    carq_path = WORK / "car_monthly.csv"
    if carq_path.exists():
        cm = pd.read_csv(carq_path, parse_dates=["month"]).set_index("month")["units"].astype(float)
        cq = q_of(cm)
        Q["car"] = 100 * np.log(cq / cq.groupby(level=1).shift(1))
    for c in ["car", "moto", "cement", "credit", "vat", "pln", "capital"]:
        if c not in Q.columns:
            Q[c] = np.nan      # no monthly or quarterly source back to 2010 (see the docstring)
    Q = Q[["car", "moto", "cement", "credit", "vat", "pln", "capital"]]
    Q.index.names = ["year", "q"]
    Q = Q.loc[(Q.index.get_level_values(0) >= 2011)]
    Q.to_csv(WORK / "quarterly_growth_raw.csv")

    ann.to_csv(WORK / "target_annual.csv")
    qt.index.names = ["year", "q"]
    qt.to_csv(WORK / "target_quarterly.csv")
    pd.DataFrame({"cpi": cpi}).to_csv(WORK / "cpi_monthly.csv")
    cr_m.rename("credit_nominal_bn_rp").to_csv(WORK / "credit_monthly_nominal.csv")
    (WORK / "series_meta.json").write_text(json.dumps(meta, indent=1, default=str))
    write_entry_rule(G, Q)
    print("annual growth coverage 2001-2025:")
    print(G.notna().sum().to_string())
    print("quarterly coverage 2011Q1-2026Q2 (62):")
    Qw = Q.reindex(pd.MultiIndex.from_tuples([(y, q) for y in range(2011, 2027) for q in range(1, 5)
                                              if (y, q) <= (2026, 2)], names=["year", "q"]))
    print(Qw.notna().sum().to_string())


REASONS_Q = {
    "car": "no monthly Gaikindo wholesales found for 2015-2022 (AAF statistics are annual until the December 2024 "
           "file; Gaikindo's archived monthly files stop in early 2015)",
    "moto": "AISI's statistic page gives monthly sales only from 2021 (annual before)",
    "cement": "no monthly or quarterly national series found (the association's statistics are annual)",
    "vat": "no monthly VAT series reaching back to 2010 found (SEKI IV.1 and LKPP are annual; APBN KiTa starts "
           "later)",
    "pln": "no public monthly or quarterly PLN sales series found",
    "capital": "UN Comtrade's public API serves no monthly BEC data; China's monthly HS data end 2024-12 with gaps",
}


def write_entry_rule(G: pd.DataFrame, Q: pd.DataFrame) -> None:
    """D-G4 outcome, written before any fit. An existing file with the same content keeps its timestamp."""
    from datetime import datetime, timezone
    qper = pd.MultiIndex.from_tuples([(y, q) for y in range(2011, 2027) for q in range(1, 5) if (y, q) <= (2026, 2)])
    out = {"rule": "D-G4: enters the annual index with growth in >= 90% of 2001-2025 (23 of 25 years); the "
                   "quarterly index with >= 90% of 2011Q1-2026Q2 (56 of 62 quarters). Applied before any fit.",
           "annual": {c: {"years_with_growth": int(G[c].loc[2001:2025].notna().sum()), "of": 25,
                          "missing": [int(y) for y in G.index[G[c].isna()]],
                          "entered": bool(G[c].loc[2001:2025].notna().sum() >= 23)} for c in G.columns},
           "quarterly": {}}
    for c in Q.columns:
        n = int(Q[c].reindex(qper).notna().sum())
        out["quarterly"][c] = {"quarters_with_growth": n, "of": 62, "entered": bool(n >= 56),
                               **({} if n >= 56 else {"reason": REASONS_Q[c]})}
    dest = ROOT / "data" / "revamp" / "shadow" / "entry_rule.json"
    if dest.exists():
        old = json.loads(dest.read_text())
        if {k: v for k, v in old.items() if k != "computed_utc"} == out:
            return
    out["computed_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    build()
