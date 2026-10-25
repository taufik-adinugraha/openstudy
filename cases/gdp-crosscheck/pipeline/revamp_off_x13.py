"""G-M2: seasonal adjustment with X-13ARIMA-SEATS is sound (a gate). Spec, "Data for G-M2":
  - X-13ARIMA-SEATS on log quarterly GDP at constant 2010 prices, 2010 Q1-2026 Q2;
  - a Lebaran regressor counting the days from H-7 to H+7 of Idul Fitri falling in each quarter, official dates;
  - automatic model and outlier selection (AO, LS, TC), X-11 decomposition.
Pass mark: M7 < 1 and Q < 1, and no residual seasonality in the adjusted series (QS p > 0.01 and the
stable-seasonality F test not significant at 1%).

Settings fixed before the first run (one run only, no variants):
  - the count regressor is entered as a user-defined holiday regressor, centred by its quarterly means
    (centeruser=seasonal): X-13 assumes user regressors arrive centred, and this is its documented treatment of a
    holiday count. Without it the average Lebaran pattern would sit in the holiday factor instead of the seasonal one;
  - X-13 defaults everywhere else (automdl, outlier critical values, forecast extension, X-11 filters);
  - the regressor runs to 2027 Q4 so it covers X-13's forecast extension; 2027 uses the provisional date in the
    2027 national-holiday decree.
The binary is X-13ARIMA-SEATS from CRAN's x13binary 1.1.61.2 (native arm64 build) with the gfortran 14.3 runtime from
conda-forge, both inside the build scratchpad; nothing is installed system-wide. To rebuild the tool folder elsewhere
(set X13_DIR to it):
  1. https://cran.r-project.org/bin/macosx/big-sur-arm64/contrib/4.5/x13binary_1.1.61.2.tgz
     (MD5 8b0192e041ccc8bbdf7381b270cdd67b, as in CRAN's PACKAGES index): x13binary/bin/x13ashtml -> X13_DIR/bin/
  2. https://conda.anaconda.org/conda-forge/osx-arm64/libgfortran5-14.3.0-hb99cfcb_1.conda
     (MD5 a04bee83c6977664d3272d8cb6e82229): from pkg-*.tar.zst, lib/libgfortran.5.dylib, libquadmath.0.dylib and
     libgcc_s.1.1.dylib -> X13_DIR/lib/
  The binary links to an R framework path for libgfortran; DYLD_LIBRARY_PATH=X13_DIR/lib resolves it.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from revamp_off_common import OFFICIAL, RAW, bps_input, sha256_file, write_result  # noqa: E402

X13_DIR = Path(os.environ.get("X13_DIR", "/tmp/session/"
                                          "0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/gdp-build/off/x13"))
WORK = RAW / "x13"

KMA_BOOK = ("https://simbi.kemenag.go.id/eliterasi/storage/perpustakaan/slims/repository/"
            "b506431caef4519edd8b764ec33e58d8.pdf")
# Idul Fitri (1 Syawal) as set by the Government of Indonesia. Each quote was matched by script, character for
# character, against a copy of its source saved on 25 October 2026 (data/revamp/raw/official/idulfitri/).
IDUL_FITRI = [
    (2010, "2010-09-10", "1431 H", KMA_BOOK + " (PDF p. 389, KMA 116/2010)",
     "Menetapkan tanggal 1 Syawal 1431 H jatuh pada hari Jumat tanggal 10 September 2010 M.", "KMA"),
    (2011, "2011-08-31", "1432 H", KMA_BOOK + " (PDF p. 401, KMA 148/2011)",
     "Menetapkan Tanggal 1 Syawal 1432 H jatuh pada hari Rabu tanggal 31 Agustus 2011.", "KMA"),
    (2012, "2012-08-19", "1433 H", KMA_BOOK + " (PDF p. 413, KMA 120/2012)",
     "Menetapkan tanggal 1 Syawal 1433 H jatuh pada hari Ahad tanggal 19 Agustus 2012.", "KMA"),
    (2013, "2013-08-08", "1434 H", KMA_BOOK + " (PDF p. 428, KMA 152/2013)",
     "Menetapkan tanggal 1 Syawal 1434 H jatuh pada hari Kamis tanggal 8 Agustus 2013.", "KMA"),
    (2014, "2014-07-28", "1435 H", KMA_BOOK + " (PDF p. 441, KMA 130/2014)",
     "Menetapkan tanggal 1 Syawal 1435 H jatuh pada hari Senin tanggal 28 Juli 2014.", "KMA"),
    (2015, "2015-07-17", "1436 H", KMA_BOOK + " (PDF p. 456, KMA 206/2015)",
     "Menetapkan tanggal 1 Syawal 1436 H jatuh pada hari Jum’at tanggal 17 Juli 2015.", "KMA"),
    (2016, "2016-07-06", "1437 H", KMA_BOOK + " (PDF p. 471, KMA 343/2016)",
     "Menetapkan tanggal 1 Syawal 1437 H jatuh pada hari Rabu tanggal 6 Juli 2016.", "KMA"),
    (2017, "2017-06-25", "1438 H", KMA_BOOK + " (PDF p. 483, KMA 501/2017)",
     "Menetapkan tanggal 1 Syawal 1438 H jatuh pada hari Ahad tanggal 25 Juni 2017.", "KMA"),
    (2018, "2018-06-15", "1439 H", KMA_BOOK + " (PDF p. 495, KMA 368/2018)",
     "Menetapkan tanggal 1 Syawal 1439 Hijriyah jatuh pada hari Jum’at tanggal 15 Juni 2018.", "KMA"),
    (2019, "2019-06-05", "1440 H", KMA_BOOK + " (PDF p. 509, KMA 481/2019)",
     "Menetapkan tanggal 1 Syawal 1440 Hijriah jatuh pada hari Rabu, tanggal 5 Juni 2019.", "KMA"),
    (2020, "2020-05-24", "1441 H",
     "https://sulteng.kemenag.go.id/berita/7e8y/pemerintah-tetapkan-1-syawal-1441-h-jatuh-pada-24-mei-2020",
     "Pemerintah menetapkan 1 Syawal 1441H/2020M jatuh pada hari Minggu, 24 Mei 2020.", "isbat"),
    (2021, "2021-05-13", "1442 H",
     "https://jateng.kemenag.go.id/pemerintah-tetapkan-1-syawal-1442-h-jatuh-pada-13-mei-2021/",
     "Pemerintah menetapkan 1 Syawal 1442 H/2021 M jatuh pada hari Kamis, 13 Mei 2021.", "isbat"),
    (2022, "2022-05-02", "1443 H",
     "https://jateng.kemenag.go.id/siaran-pers/pemerintah-tetapkan-1-syawal-1443-h-jatuh-pada-2-mei-2022",
     "Pemerintah menetapkan 1 Syawal 1443 H/2022 M jatuh pada hari Senin, 2 Mei 2022.", "isbat"),
    (2023, "2023-04-22", "1444 H",
     "https://sulteng.kemenag.go.id/berita/zl43/20-04-2023-pemerintah-tetapkan-1-syawal-1444-h-jatuh-pada-22-april-2023-",
     "Pemerintah menetapkan 1 Syawal 1444H/2023M jatuh pada hari Sabtu, 22 April 2023.", "isbat"),
    (2024, "2024-04-10", "1445 H",
     "https://sulbar.kemenag.go.id/wilayah/pemerintah-tetapkan-1-syawal-1445-h-jatuh-pada-10-april-2024-Jb0hT",
     "Pemerintah menetapkan 1 Syawal 1445 H/2024 M jatuh pada hari Rabu, 10 April 2024.", "isbat"),
    (2025, "2025-03-31", "1446 H",
     "https://ntt.kemenag.go.id/berita/529267/pemerintah-tetapkan-1-syawal-1446-h-jatuh-pada-31-maret-2025",
     "Pemerintah menetapkan 1 Syawal 1446H/2025 M jatuh pada Senin, 31 Maret 2025.", "isbat"),
    (2026, "2026-03-21", "1447 H",
     "https://jateng.kemenag.go.id/pemerintah-tetapkan-1-syawal-1447-h-bertepatan-21-maret-2026/",
     "Pemerintah menetapkan 1 Syawal 1447 H bertepatan dengan Sabtu, 21 Maret 2026.", "isbat"),
    (2027, "2027-03-10", "1448 H",
     "https://aceh.kemenag.go.id/informasi/skb-tiga-menteri-tentang-hari-libur-nasional-dan-cuti-bersama-tahun-2027",
     "Rabu-Kamis, 10-11 Maret 2027: Idulfitri 1448 Hijriah;", "SKB (provisional; forecast extension only)"),
]
NOTES_DATES = {
    2011: "Muhammadiyah: 30 August 2011.", 2023: "Muhammadiyah: 21 April 2023.",
    2026: "Muhammadiyah: 20 March 2026; NU: 21 March 2026.",
    2027: "Provisional: the 2027 holiday decree leaves the date to a later decree of the Minister of Religious "
          "Affairs; Muhammadiyah's calendar gives 9 March 2027. Either date puts all 15 days in 2027 Q1.",
}


def lebaran_counts(last_year: int = 2027) -> pd.DataFrame:
    rows = []
    days = {}
    for y, d, *_ in IDUL_FITRI:
        h = dt.date.fromisoformat(d)
        for k in range(-7, 8):
            day = h + dt.timedelta(days=k)
            key = (day.year, (day.month - 1) // 3 + 1)
            days[key] = days.get(key, 0) + 1
    for y in range(2010, last_year + 1):
        for q in range(1, 5):
            rows.append({"year": y, "quarter": q, "lebaran_days_h7": days.get((y, q), 0)})
    return pd.DataFrame(rows)


def write_dates() -> None:
    d = pd.DataFrame([{"year": y, "idul_fitri_1_syawal": dd, "hijri": h, "source": src, "quote": q, "source_type": t,
                       "quote_matched_by_script": "yes, 2026-10-25", "note": NOTES_DATES.get(y, "")}
                      for y, dd, h, src, q, t in IDUL_FITRI])
    d.to_csv(OFFICIAL / "idul_fitri_dates.csv", index=False)


def wrap(items: list[str], per_line: int = 8) -> str:
    """X-13 rejects spec lines longer than 133 characters."""
    return "\n    ".join(" ".join(items[i:i + per_line]) for i in range(0, len(items), per_line))


def spec_text(gdp: pd.Series, leb: pd.DataFrame) -> str:
    vals = wrap([f"{v:.2f}" for v in gdp.values])
    reg = wrap([str(int(v)) for v in leb["lebaran_days_h7"].values], 12)
    return f"""series{{
  title="Indonesia GDP at constant 2010 prices, BPS"
  start=2010.1
  period=4
  data=({vals})
  save=(a1)
}}
transform{{ function=log }}
regression{{
  user=lebaran
  usertype=holiday
  centeruser=seasonal
  start=2010.1
  data=({reg})
  save=(hol)
}}
automdl{{ savelog=(amd) }}
outlier{{ types=(ao ls tc) }}
estimate{{ save=(mdl) }}
x11{{
  save=(d10 d11 d12 d13 d16)
  print=(+residualseasf)
  savelog=(m7 q)
}}
"""


def read_udg(p: Path) -> dict:
    out = {}
    for line in p.read_text(errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def read_table(p: Path) -> pd.Series:
    """X-13 saved table: header lines, then 'yyyyq  value' rows."""
    vals = {}
    for line in p.read_text().splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit():
            vals[(int(parts[0][:4]), int(parts[0][4:]))] = float(parts[1])
    return pd.Series(vals)


def main() -> None:
    write_dates()
    leb = lebaran_counts()
    leb.to_csv(OFFICIAL / "lebaran_regressor_quarterly.csv", index=False)
    ind = pd.read_csv(OFFICIAL / "bps_gdp_industry_2010.csv")
    q = ind[(ind.item_code == 99003) & (ind.price_basis == "constant_2010") & ind.period.str.startswith("Q")].copy()
    q["quarter"] = q.period.str[1].astype(int)
    gdp = q.set_index(["year", "quarter"]).value.sort_index()
    assert gdp.index[0] == (2010, 1) and gdp.index[-1] == (2026, 2) and len(gdp) == 66

    binary = X13_DIR / "bin" / "x13ashtml"
    if not binary.exists():
        write_result("checks", {"id": "G-M2", "status": "not_run", "outcome": "not run", "value": None, "ci": None,
                                "pass_mark": PASS_MARK, "inputs": [], "notes": [f"No X-13 binary at {binary}."]})
        raise SystemExit("no X-13 binary")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    (WORK / "gdp.spc").write_text(spec_text(gdp, leb))
    env = dict(os.environ, DYLD_LIBRARY_PATH=str(X13_DIR / "lib"))
    r = subprocess.run([str(binary), "gdp", "-s"], cwd=WORK, env=env, capture_output=True, text=True, timeout=300)
    (WORK / "run_stdout.txt").write_text(r.stdout + "\n" + r.stderr)
    udg = read_udg(WORK / "gdp.udg")
    errs = (WORK / "gdp_err.html").read_text(errors="replace") if (WORK / "gdp_err.html").exists() else ""

    def num(k, i=0):
        try:
            return float(udg[k].split()[i])
        except (KeyError, IndexError, ValueError):
            return None

    m7, qstat = num("f3.m07"), num("f3.q")
    qs_stat, qs_p = num("qssadj", 0), num("qssadj", 1)
    f_stat, f_prob_pct = num("d11.f", 0), num("d11.f", 1)
    f_p = None if f_prob_pct is None else f_prob_pct / 100
    checks = {"M7 < 1": None if m7 is None else m7 < 1, "Q < 1": None if qstat is None else qstat < 1,
              "QS p > 0.01 (seasonally adjusted series)": None if qs_p is None else qs_p > 0.01,
              "stable-seasonality F on the adjusted series not significant at 1%": None if f_p is None else f_p > 0.01}
    ran = all(v is not None for v in checks.values())
    passed = ran and all(checks.values())
    status = "pass" if passed else ("fail" if ran else "not_run")

    model = {k: udg.get(k) for k in ("arimamdl", "automdl.best5.1", "automdl.selectreason", "transform", "nreg",
                                     "nout", "nautoout", "autoout", "outlier.identified", "aicc", "converged",
                                     "f3.qm2", "qssadjevadj", "d11.3y.f", "version", "build", "mode")
             if k in udg}
    def est(v: str) -> dict:
        p = v.split()
        return {"coef": float(p[0]), "se": float(p[1]), "t": float(p[2])}

    regs = {"lebaran": est(udg["User-defined Holiday$lebaran"]) if "User-defined Holiday$lebaran" in udg else None,
            "lebaran_chi2_test": udg.get("chi$User-defined Regressors"),
            "outliers": {k.split("$", 1)[1]: est(v) for k, v in udg.items() if k.startswith("AutoOutlier$")},
            "arma": {k: est(v) for k, v in udg.items() if k.startswith(("AR$", "MA$"))},
            "outlier_critical_value": udg.get("aocrit")}
    rec = {
        "id": "G-M2",
        "status": status,
        "outcome": "passes" if passed else ("fails its own tests" if ran else "not run"),
        "value": {"M7": m7, "Q": qstat, "QS_sa_stat": qs_stat, "QS_sa_p": qs_p, "residual_seasonality_F": f_stat,
                  "residual_seasonality_F_p": f_p},
        "ci": None,
        "pass_mark": PASS_MARK,
        "criteria": checks,
        "model": model,
        "regression": regs,
        "inputs": [bps_input(65, "GDP at constant 2010 prices, quarterly, item 99003", "2010 Q1-2026 Q2"),
                   {"dataset": "Idul Fitri (1 Syawal) dates set by the Government of Indonesia, 2010-2027",
                    "publisher": "Ministry of Religious Affairs (Kementerian Agama): decrees (KMA) 2010-2019 as "
                                 "compiled by Ditjen Bimas Islam (2019); isbat press releases 2020-2026; 2027 from "
                                 "the joint holiday decree (provisional)",
                    "vintage": "read 2026-10-25; quotes matched by script against saved copies",
                    "dates": "2010-2027", "url": "data/revamp/official/idul_fitri_dates.csv lists each URL",
                    "licence": "Indonesian government publications; facts (dates) only"},
                   {"dataset": "X-13ARIMA-SEATS", "publisher": "U.S. Census Bureau",
                    "version": f"version {udg.get('version')} build {udg.get('build')} as reported by the program; "
                               "binary from CRAN package x13binary 1.1.61.2 (arm64), gfortran runtime from "
                               "conda-forge libgfortran5 14.3.0",
                    "sha256_binary": sha256_file(binary),
                    "url": "https://cran.r-project.org/bin/macosx/big-sur-arm64/contrib/4.5/x13binary_1.1.61.2.tgz "
                           "(MD5 8b0192e041ccc8bbdf7381b270cdd67b); runtime "
                           "https://conda.anaconda.org/conda-forge/osx-arm64/libgfortran5-14.3.0-hb99cfcb_1.conda "
                           "(MD5 a04bee83c6977664d3272d8cb6e82229)",
                    "licence": "U.S. Government work; royalty-free licence outside the US (see the package's LICENSE)"}],
        "notes": [
            "One run, settings fixed before it: log transform; user-defined holiday regressor = days from H-7 to H+7 "
            "of Idul Fitri in each quarter (15 days in all), centred by its quarterly means (centeruser=seasonal, "
            "X-13's documented treatment, since the program assumes user regressors arrive centred); automdl; "
            "outlier types AO, LS, TC with default critical values; X-11 decomposition with default filters and "
            "forecast extension.",
            "Criteria read from X-13's diagnostics file: M7 = f3.m07, Q = f3.q, QS on the seasonally adjusted series "
            "(D11, full span) = qssadj, residual-seasonality F on the adjusted series (entire series) = d11.f, whose "
            "second number is the probability in percent.",
            "The adjusted series (D11) removes both the seasonal and the Lebaran (holiday) effects.",
            "The selected model has seasonal differencing, so the quarterly centring of the Lebaran regressor does not "
            "change its estimated coefficient; it only decides whether the average Lebaran pattern sits in the "
            "seasonal or the holiday factor. The coefficient is small and not significant (see regression.lebaran); "
            "it stays in the model as the spec requires.",
            "Five outliers were selected automatically: AO 2019 Q4, AO 2020 Q1, AO 2020 Q2, LS 2020 Q2, AO 2021 Q3 "
            "(regression.outliers gives each coefficient on the log scale and its t-value).",
            "The spec file's data were wrapped over several lines after X-13 rejected a single 133+-character line; "
            "no setting changed, and no diagnostics existed before that fix.",
            "Lebaran days by quarter: all 15 in Q3 in 2010-2015; 2 in Q2 and 13 in Q3 in 2016; 13 in Q2 and 2 in Q3 "
            "in 2017; all in Q2 in 2018-2024; 8 in Q1 and 7 in Q2 in 2025; all in Q1 in 2026 and 2027.",
            "BPS publishes no seasonally adjusted quarterly accounts; this adjustment is ours, not BPS's.",
        ],
        "x13_files": "data/revamp/raw/official/x13/ (spec, html output, diagnostics .udg, saved tables)",
        "x13_errors_file_nonempty": bool(errs.strip()) and "ERROR" in errs.upper(),
    }
    if r.returncode != 0 or not (WORK / "gdp.udg").exists():
        rec["status"], rec["outcome"] = "not_run", "not run"
        rec["notes"].append(f"X-13 exited with code {r.returncode}; see run_stdout.txt and gdp_err.html.")

    if status == "pass":
        sa = read_table(WORK / "gdp.d11")
        sf = read_table(WORK / "gdp.d10")
        comb = read_table(WORK / "gdp.d16")
        out = pd.DataFrame({"gdp_constant_2010_billion_rp": gdp, "seasonally_adjusted": sa,
                            "seasonal_factor_d10": sf, "combined_seasonal_and_holiday_factor_d16": comb})
        out["qoq_growth_sa_pct"] = (out["seasonally_adjusted"] / out["seasonally_adjusted"].shift(1) - 1) * 100
        out["qoq_growth_sa_annualised_pct"] = ((out["seasonally_adjusted"] / out["seasonally_adjusted"].shift(1)) ** 4
                                               - 1) * 100
        out["yoy_growth_unadjusted_pct"] = (out["gdp_constant_2010_billion_rp"] /
                                            out["gdp_constant_2010_billion_rp"].shift(4) - 1) * 100
        out.index.names = ["year", "quarter"]
        out.round(6).to_csv(OFFICIAL / "gdp_seasonally_adjusted_x13.csv")
        rec["output_table"] = "data/revamp/official/gdp_seasonally_adjusted_x13.csv"
        last = out.iloc[-6:][["qoq_growth_sa_pct", "qoq_growth_sa_annualised_pct", "yoy_growth_unadjusted_pct"]]
        rec["latest_quarters"] = {f"{y} Q{q}": {k: round(float(v), 3) for k, v in row.items()}
                                  for (y, q), row in last.iterrows()}
    print(write_result("checks", rec))
    print(json.dumps({k: rec.get(k) for k in ("status", "outcome", "value", "criteria", "model", "regression")},
                     indent=1))


PASS_MARK = ("X-11 quality statistics M7 < 1 and Q < 1, and no residual seasonality in the adjusted series (QS p > 0.01 "
             "and stable-seasonality F not significant at 1%)")

if __name__ == "__main__":
    main()
