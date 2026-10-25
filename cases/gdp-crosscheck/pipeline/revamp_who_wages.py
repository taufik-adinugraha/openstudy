"""G-W1: real wages against real output per worker (spec revamp-2026-10.md, G-W1 and "Data for G-W1").

r = cumulative log change of the real average wage / cumulative log change of real output per worker.
Decisive window 2015-2025; 2015-2019 and 2019-2025 reported beside it.
Kept up: r >= 0.5. Fell behind: r < 0.25. Partly otherwise. Inconclusive if output per worker grew less than 5%.

Inputs, all BPS:
- wage: Sakernas average monthly net wage of employees ("buruh/karyawan/pegawai"), August (WebAPI var 1521);
- prices: the August CPI, chained by BPS's official August year-on-year inflation (press releases), which carries the
  index across the 2012=100 -> 2018=100 (2020) and 2018=100 -> 2022=100 (2024) rebasings by growth rates;
- output: annual GDP at constant 2010 prices (var 65, "Tahunan");
- workers: employed persons in August (var 1953).

Series breaks (fixed before any ratio was computed):
- BPS documents a change of Sakernas weights from the SP2010 projection to the SUPAS 2015 projection, with 2018-2019
  re-estimated ("backcasting") on the new weights. The years 2018 and 2019 therefore exist on both weights. Both series
  are spliced by growth rates across the first overlap year, 2018: new-basis levels from 2018 on, old-basis growth
  before it.
  * wage, new basis 2018 and 2019: "Keadaan Pekerja di Indonesia Agustus 2020", Table A.1 (2018-2020); old basis 2018:
    "Keadaan Pekerja di Indonesia Agustus 2018", Table A.1 (2016-2018), equal to var 1521's 2018 value;
  * employed, new basis 2018: var 1953; old basis 2018: BRS 468 (5 November 2018), 124.01 million.
- BPS weights August 2023 onward with the SP2020 projection (August 2022 with SUPAS 2015). BPS published no overlap
  year for this change and compares August 2023 with August 2022 directly in its own releases (BRS 65953); it did
  not re-estimate earlier years. It is not treated as a series break; it is reported in the notes.
"""

from __future__ import annotations

import html
import json
import logging
import math
import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import requests

import revamp_who_common as C

logging.disable(logging.CRITICAL)
warnings.filterwarnings("ignore")

YEARS = range(2015, 2026)
WINDOWS = {"2015-2025": (2015, 2025), "2015-2019": (2015, 2019), "2019-2025": (2019, 2025)}
DECISIVE = "2015-2025"
CPI_BRS = {2016: 33644, 2017: 28084, 2018: 290, 2019: 622, 2020: 850, 2021: 992, 2022: 194, 2023: 65933,
           2024: 67406, 2025: 151723}
PUBS = {"kp_aug2018": "de7c87ed6a6ec2513667033e", "kp_aug2020": "351ae49ac1ea9d5f2e42c0da"}
API_TABLE = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{var}/th/{{year-1900}}/key/{{KEY}}/"
API_PR = "https://webapi.bps.go.id/v1/api/view/model/pressrelease/lang/ind/domain/0000/id/{id}/key/{{KEY}}/"
API_PUB = "https://webapi.bps.go.id/v1/api/view/model/publication/lang/ind/domain/0000/id/{id}/key/{{KEY}}/"


def num(s: str) -> float:
    return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)


def abstract(brs: int) -> tuple[str, dict]:
    d = (C.bps_view("pressrelease", brs) or {}).get("data") or {}
    ab = html.unescape(re.sub(r"<[^>]+>", " ", d.get("abstract") or ""))
    return re.sub(r"\s+", " ", ab).strip(), d


def cpi_yoy() -> tuple[dict, list]:
    out, quotes = {}, []
    for year, brs in CPI_BRS.items():
        ab, d = abstract(brs)
        m = re.search(r"tingkat inflasi tahun ke tahun \(Agustus (\d{4}) terhadap Agustus \d{4}\) sebesar ([\d,]+) persen",
                      ab)
        if not m:
            m = re.search(r"Pada Agustus (\d{4}),? terjadi inflasi year[- ]on[- ]year \(\s*y-on-y\s*\) sebesar ([\d,]+) "
                          r"persen", ab)
        assert m and int(m.group(1)) == year, f"August {year} y-on-y not found in BRS {brs}"
        lvl = re.search(r"Indeks Harga Konsumen \(IHK\) sebesar ([\d,]+)", ab)
        out[year] = {"yoy_pct": num(m.group(2)), "ihk": num(lvl.group(1)) if lvl else None}
        quotes.append({"year": year, "brs_id": brs, "released": d.get("rl_date"), "title": d.get("title"),
                       "quote": m.group(0), "url": API_PR.format(id=brs)})
    return out, quotes


def pub_pdf(tag: str) -> Path:
    dest = C.RAW / "bps_pdf" / f"{tag}.pdf"
    if not dest.exists():
        d = (C.bps_view("publication", PUBS[tag]) or {}).get("data") or {}
        r = requests.get(d["pdf"], headers=C.UA, timeout=300)
        r.raise_for_status()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
    return dest


def august_wage_rows(tag: str) -> dict:
    """Table A.1 (employees: hours, net wage, number) of a Keadaan Pekerja publication: {year: (wage, line)}."""
    import pdfplumber
    with pdfplumber.open(pub_pdf(tag)) as pdf:
        for page in pdf.pages[25:45]:
            t = page.extract_text() or ""
            if "Status Pekerjaan Utama" not in t or "Agustus/August" not in t:
                continue
            out, year = {}, None
            for line in t.splitlines():
                y = re.match(r"\s*(20\d\d)\s+Februari/February", line)
                if y:
                    year = int(y.group(1))
                m = re.match(r"\s*(?:20\d\d\s+)?Agustus/August\s+(\d{2})\s+(\d{1,3}(?: \d{3}){2})\s+(\d{1,3}(?: \d{3}){2})",
                             line)
                if m and year:
                    out[year] = (int(m.group(2).replace(" ", "")), f"{year} " + m.group(0).strip(), page.page_number)
            if out:
                return out
    raise SystemExit(f"Table A.1 not found in {tag}")


def weights_statement() -> tuple[str | None, int | None]:
    """BPS's own statement of the weights change, Keadaan Pekerja di Indonesia Agustus 2020 (technical notes)."""
    import pdfplumber
    with pdfplumber.open(pub_pdf("kp_aug2020")) as pdf:
        for page in pdf.pages[:30]:
            q = page.filter(lambda o: o.get("object_type") != "char" or (o["size"] < 15 and o["text"] != " "))
            t = re.sub(r"\s+", " ", q.extract_text(x_tolerance=1.5) or "")
            m = re.search(r"Terjadi perubahan penggunaan penimbang[^.]*\.", t)
            if m:
                return m.group(0), page.page_number
    return None, None


def series(var: int, years, pick) -> dict:
    rows, meta = C.bps_table(var, years)
    out = {}
    for r in rows:
        if pick(r):
            out[int(r["year"])] = r["value"]
    return out, meta


def main() -> None:
    wage, m1521 = series(1521, (2015, 2026), lambda r: str(r["item_label"]).strip().lower() == "rata-rata"
                         and r["period_label"] == "Agustus")
    emp, m1953 = series(1953, (2015, 2026), lambda r: r["item_label"].startswith("Jumlah")
                        and r["cat_label"] == "Penduduk Bekerja" and r["period_label"] == "Agustus")
    gdp, m65 = series(65, (2015, 2025), lambda r: "PRODUK DOMESTIK BRUTO" in str(r["item_label"]).upper()
                      and r["cat_label"].startswith("Harga Konstan") and r["period_label"] == "Tahunan")
    cpi, cpi_quotes = cpi_yoy()

    old18 = august_wage_rows("kp_aug2018")       # SP2010 weights, as first published
    new20 = august_wage_rows("kp_aug2020")       # SUPAS 2015 weights (2018-2019 re-estimated)
    assert old18[2018][0] == wage[2018], "var 1521's 2018 wage is not the SP2010-weighted publication value"
    assert new20[2020][0] == wage[2020], "Keadaan Pekerja 2020 and var 1521 disagree on August 2020"
    wq, wpage = weights_statement()
    ab468, d468 = abstract(468)
    m = re.search(r"Penduduk yang bekerja sebanyak ([\d,]+) juta orang", ab468)
    emp_old_2018 = num(m.group(1)) * 1000.0                          # thousand persons
    ab598, d598 = abstract(598)
    m598 = re.search(r"Terdapat sejumlah ([\d,]+) juta orang \([\d,]+ persen\) pekerja formal", ab598)
    m598b = re.search(r"ada sebanyak ([\d,]+) juta orang \([\d,]+ persen\)\.", ab598)
    emp_old_2019 = (num(m598.group(1)) + num(m598b.group(1))) * 1000.0 if m598 and m598b else None
    ab910, d910 = abstract(910)
    q910 = re.search(r"Rata-rata Upah Buruh setahun terakhir turun [\d,]+ persen dari [\d,]+ juta menjadi [\d,]+ juta "
                     r"rupiah\.", ab910)

    # splice at 2018 (first overlap year)
    w_new = {2018: new20[2018][0], 2019: new20[2019][0]}
    wage_s = {}
    for y in YEARS:
        if y < 2018:
            wage_s[y] = w_new[2018] * wage[y] / wage[2018]
        elif y in w_new:
            wage_s[y] = w_new[y]
        else:
            wage_s[y] = wage[y]
    emp_s = {y: (emp[2018] * emp[y] / emp_old_2018 if y < 2018 else emp[y]) for y in YEARS}
    cpi_idx = {2015: 100.0}
    for y in range(2016, 2026):
        cpi_idx[y] = cpi_idx[y - 1] * (1 + cpi[y]["yoy_pct"] / 100.0)
    # within-base check: the y-on-y rates against the published August index levels
    base_of = {y: ("2012=100" if y <= 2019 else "2018=100" if y <= 2023 else "2022=100") for y in range(2015, 2026)}
    lv = {2015: 121.73, **{y: cpi[y]["ihk"] for y in cpi}}
    dev = max(abs((lv[y] / lv[y - 1] - 1) * 100 - cpi[y]["yoy_pct"]) for y in range(2016, 2026)
              if base_of[y] == base_of[y - 1])

    rows = []
    for y in YEARS:
        rows.append({"year": y, "wage_nominal_published": wage[y], "wage_nominal_spliced": round(wage_s[y], 1),
                     "cpi_aug_2015eq100": round(cpi_idx[y], 4), "real_wage_2015rp": round(wage_s[y] / cpi_idx[y] * 100, 1),
                     "employed_thousand_published": emp[y], "employed_thousand_spliced": round(emp_s[y], 2),
                     "gdp_constant2010_billion_rp": gdp[y],
                     "output_per_worker_million_rp": round(gdp[y] * 1e9 / (emp_s[y] * 1e3) / 1e6, 3)})
    df = pd.DataFrame(rows)
    df["real_wage_index"] = (df.real_wage_2015rp / df.real_wage_2015rp.iloc[0] * 100).round(2)
    df["output_per_worker_index"] = (df.output_per_worker_million_rp / df.output_per_worker_million_rp.iloc[0] * 100).round(2)
    df.to_csv(C.WHO / "wages.csv", index=False)

    res = {}
    for name, (a, b) in WINDOWS.items():
        dw = math.log((wage_s[b] / cpi_idx[b]) / (wage_s[a] / cpi_idx[a]))
        dq = math.log((gdp[b] / emp_s[b]) / (gdp[a] / emp_s[a]))
        r = dw / dq if dq != 0 else float("nan")
        if math.exp(dq) - 1 < 0.05:
            outcome = "inconclusive"
        elif r >= 0.5:
            outcome = "kept up"
        elif r < 0.25:
            outcome = "fell behind"
        else:
            outcome = "partly"
        res[name] = {"r": round(r, 3), "real_wage_log_change": round(dw, 4), "real_wage_change_pct": round((math.exp(dw) - 1) * 100, 1),
                     "output_per_worker_log_change": round(dq, 4),
                     "output_per_worker_change_pct": round((math.exp(dq) - 1) * 100, 1), "outcome": outcome}
    dec = res[DECISIVE]
    status = {"kept up": "pass", "fell behind": "fail", "partly": "inconclusive", "inconclusive": "inconclusive"}[dec["outcome"]]
    shift18_w = new20[2018][0] / old18[2018][0] - 1
    shift18_e = emp[2018] / emp_old_2018 - 1
    notes = [
        "Method fixed before any ratio was computed; window, thresholds and deflator as the spec states.",
        f"Wage break (documented by BPS: SP2010 -> SUPAS 2015 weights, 2018-2019 re-estimated): spliced by growth rates "
        f"across the first overlap year, 2018. August 2018 wage: {old18[2018][0]:,} on SP2010 weights (Keadaan Pekerja "
        f"Agustus 2018, Table A.1, p.{old18[2018][2]}) and {new20[2018][0]:,} on SUPAS 2015 weights (Keadaan Pekerja "
        f"Agustus 2020, Table A.1, p.{new20[2018][2]}), a level shift of {shift18_w*100:+.2f}%. August 2019 on SUPAS 2015 "
        f"weights: {new20[2019][0]:,} (the figure behind BRS 910's revised -5.20%); var 1521 serves {wage[2019]:,} for 2019, "
        "which is not BPS's revised figure, so the publication's value is used.",
        f"Employment break (same weights change): spliced across 2018. August 2018 employed: {emp_old_2018:,.0f} thousand "
        f"on SP2010 weights (BRS 468) and {emp[2018]:,.2f} thousand on SUPAS 2015 weights (var 1953), a shift of "
        f"{shift18_e*100:+.2f}%." + (f" BRS 598's original August 2019 (formal + informal) is {emp_old_2019:,.0f} thousand "
                                      f"against {emp[2019]:,.2f} re-estimated." if emp_old_2019 else ""),
        "BPS weights August 2023 onward with the SP2020 projection and August 2022 with SUPAS 2015 (var 1953/2563 notes). "
        "BPS published no overlap year for this change and compares August 2023 with August 2022 directly in BRS 65953 "
        "(employment +4.55 million; wage +3.50%); it re-estimated nothing. Read as not a series break, so the series runs on "
        "as published. Any level effect of the new weights on employment stays inside 2019-2025 and 2015-2025; if it raised "
        "measured employment, output-per-worker growth is understated and r overstated by the same amount. The alternative "
        "reading (a documented break with no overlap year, so the series would start in 2023) would leave neither "
        "2015-2025 nor 2019-2025 computable.",
        f"August CPI chained by BPS's official August year-on-year rates (10 press releases, quoted). Within a base, the rates "
        f"match the published August index levels to {dev:.3f} points at most; at the 2020 and 2024 rebasings the official "
        "rate is the splice.",
        "Observed and reported, not acted on: the published August wage rose from 2,069,306 (2015) to 2,552,962 (2016), "
        "+23.4% nominal against 2.79% inflation, and from 2,180,577 in February 2016. BPS documents no break there and its "
        "Keadaan Pekerja Agustus 2016 executive summary calls the year's rise in the all-worker average 'sedikit "
        "peningkatan'. The 2019-2025 window does not contain it.",
        "Output per worker = annual GDP at constant 2010 prices / employed persons in August, as the spec defines it "
        "(GDP 2024 provisional, 2025 very provisional).",
        "Honest explanations (spec): the average wage moves with who is an employee; Sakernas wages leave out the "
        "self-employed and non-wage income; output per worker includes capital income and mining rents.",
        "No confidence interval: the spec defines none for this ratio of two published aggregates.",
    ]
    rec = {
        "id": "G-W1", "status": status, "outcome": dec["outcome"], "value": dec["r"], "ci": None,
        "pass_mark": "r = wage change / output-per-worker change, cumulative log change 2015-2025. Kept up: r >= 0.5. "
                     "Fell behind: r < 0.25. Partly otherwise. Inconclusive if output per worker grew less than 5%.",
        "windows": res,
        "inputs": [
            {"dataset": "Rata-Rata Upah/Gaji (var 1521), national, August 2015-2025", "publisher": "BPS (Sakernas)",
             "vintage": "WebAPI pull 2026-10-25", "url": API_TABLE.format(var=1521), "licence": C.BPS_LICENCE},
            {"dataset": "Jumlah dan Persentase Penduduk Bekerja dan Pengangguran (var 1953), August 2015-2025",
             "publisher": "BPS (Sakernas)", "vintage": "WebAPI pull 2026-10-25", "url": API_TABLE.format(var=1953),
             "licence": C.BPS_LICENCE, "note": (m1953.get("note") or "")[:400]},
            {"dataset": "[Seri 2010] PDB Menurut Lapangan Usaha (var 65), annual, constant 2010 prices, 2015-2025",
             "publisher": "BPS", "vintage": "WebAPI pull 2026-10-25; 2024 provisional, 2025 very provisional",
             "url": API_TABLE.format(var=65), "licence": C.BPS_LICENCE},
            {"dataset": "Keadaan Pekerja di Indonesia Agustus 2018, Table A.1 (2016-2018)", "publisher": "BPS",
             "vintage": "published 2018-11-30", "url": API_PUB.format(id=PUBS["kp_aug2018"]), "licence": C.BPS_LICENCE,
             "quote": f"table row: {old18[2018][1]}"},
            {"dataset": "Keadaan Pekerja di Indonesia Agustus 2020, Table A.1 (2018-2020)", "publisher": "BPS",
             "vintage": "published 2020-11-30", "url": API_PUB.format(id=PUBS["kp_aug2020"]), "licence": C.BPS_LICENCE,
             "quote": f"table rows: {new20[2018][1]} | {new20[2019][1]}",
             "weights_change_quote": wq, "weights_change_page": wpage},
            {"dataset": "BRS 468, Keadaan Ketenagakerjaan Agustus 2018", "publisher": "BPS", "vintage": d468.get("rl_date"),
             "url": API_PR.format(id=468), "licence": C.BPS_LICENCE, "quote": m.group(0)},
            {"dataset": "BRS 910 [revised 18/02/2021], Keadaan Ketenagakerjaan Agustus 2020", "publisher": "BPS",
             "vintage": d910.get("rl_date"), "url": API_PR.format(id=910), "licence": C.BPS_LICENCE,
             "quote": q910.group(0) if q910 else None},
            {"dataset": "August consumer-price inflation, year on year, 2016-2025 (BPS press releases)", "publisher": "BPS",
             "vintage": "releases of 1 September each year", "licence": C.BPS_LICENCE, "quotes": cpi_quotes},
        ],
        "notes": notes,
        "table": "data/revamp/who/wages.csv",
    }
    print(json.dumps({k: rec[k] for k in ("status", "outcome", "value")}), json.dumps(res, indent=0))
    C.write_result("checks", "G-W1", rec)


if __name__ == "__main__":
    main()
