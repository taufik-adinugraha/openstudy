"""Ready for the Energy Transition?: configuration and the pre-registered checks.

The plan is docs/proposal-energy-readiness.md (draft 1.0). It fixed the indicators, the method, the checks
and their pass marks on 9 October 2026 in commit 3f9e38e, before any data was loaded into this case. This
file writes the same rules in the form the code reads, with the identifiers R-1 to R-6. How the plan's
words are computed, where it leaves a choice, is in definitions.py, each entry stamped with the UTC time it
was written. Nothing that computes an index value or a check may run while any threshold is None
(require_thresholds).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]
RAW = DATA / "raw"
CASE = "energy-readiness"
SLUG = "readiness"
PLAN = "docs/proposal-energy-readiness.md"
PREREG_COMMITS = ("3f9e38e",)        # the plan, with its pass marks, before any data was loaded into the case

# ── waves ──────────────────────────────────────────────────────────────────────────────────────────
WAVES = (2021, 2024)          # the Podes census years; every indicator from the same year or the one listed
CHECK_WAVE = 2025             # the Podes update round, used only by R-5 and R-6
PJUTS_CUTOFF = {2021: 2021, 2024: 2023}   # solar street lights installed up to the end of this year (A2)
AUDIT_YEARS = {2021: (2020, 2021), 2024: (2023, 2024)}   # BPK opinions on these years' accounts (C3)

# ── sources (verified 9 October 2026; plan, section 3) ─────────────────────────────────────────────
BPS = {
    "households_electricity": {"var": 2832, "what": "households with electricity, PLN or other (%)", "level": "regency"},
    "spending_per_person": {"var": 416, "what": "adjusted per-capita expenditure (HDI component)", "level": "regency"},
    "years_schooling": {"var": 415, "what": "mean years of schooling (HDI component)", "level": "regency"},
}
BPS_NOTICE = "Layanan ini menggunakan API Badan Pusat Statistik (BPS)"   # required on every page that shows BPS data
PODES_BOOKS = {
    "national": "Statistik Potensi Desa Indonesia {wave}",
    "provincial": "Statistik Potensi Desa Provinsi … {wave} (DKI Jakarta: Statistik Potensi Kelurahan)",
}
# Podes tables (national numbering; provincial books use the same numbers, by regency). Plan, section 3.
PODES_TABLES = {
    2021: {"income": "2.1", "electricity": "3.1", "river": "3.8", "courses": "4.1", "credit": "9.2",
           "finance": "10.1", "crime": "18.4"},
    2024: {"income": "2.1", "electricity": "3.1", "river": "3.8", "courses": "4.2", "credit": "9.5",
           "finance": "10.1", "crime": "18.4"},
    2025: {"income": "1.5", "electricity": "2.1", "street_lighting": "2.2", "renewables": "2.8", "credit": "5.5",
           "finance": "6.2"},
}
ESDM_PJUTS = ("https://geoportal.esdm.go.id/gis5/rest/services/Penerangan_Jalan_Umum_Tenaga_Surya__PJUTS_/"
              "MapServer/0")      # points are counted by regency; the points themselves are never published
BPK_IHPS = "BPK, Ikhtisar Hasil Pemeriksaan Semester I 2025, annex C.1.1 (audit opinions 2020-2024)"
PMK_FISCAL = "Ministry of Finance, Peta Kapasitas Fiskal Daerah (PMK 97/2025 and the map in force for 2021)"
INDEKS_DESA = {"api": "https://id.kemendesa.go.id/api/v1/rekomendasi/rumusan-pokok", "year": 2025,
               "items": {"street_lighting": 159, "electricity_service": 166}}
CELIOS = {
    "etri_2024": "https://celios.co.id/wp-content/uploads/2024/12/CELIOS_Transition_Energy_Readiness_Index_96d3177666.pdf",
    "etri_2026_id": "https://celios.co.id/wp-content/uploads/2026/03/Indeks-Kesiapan-Transisi-Energi-Desa-2026.pdf",
}
ENERGY_CASE = REPO / "cases" / "energy-transition" / "web" / "src" / "data"   # outcome pillars for D-2

# ── the index (plan, section 4) ───────────────────────────────────────────────────────────────────
# Every indicator is oriented so that higher means more ready.
PILLARS = {
    "A": {"name": "Clean-energy initiatives", "indicators": {
        "A1": "share of villages whose river is used for power",
        "A2": "government solar street lights installed since 2019, per village",
        "A3": "share of villages with skills courses (mean of foreign-language, computer and electronics)"}},
    "B": {"name": "Economic resilience", "indicators": {
        "B1": "share of villages where residents received KKP-E credit",
        "B2": "share of villages whose main income is from industry or services",
        "B3": "households with electricity (%)",
        "B4": "adjusted spending per person",
        "B5": "mean years of schooling"}},
    "C": {"name": "Government capacity", "indicators": {
        "C1": "share of desa with an up-to-date village financial system",
        "C2": "share of villages without a corruption case in the past year",
        "C3": "clean audit opinions (WTP) in the two years to the wave, 0-2",
        "C4": "fiscal-capacity ratio"}},
}
DROPPED = {"C4": "A1"}         # indicators an amendment left out of both waves (definitions.AMENDMENTS)
CELIOS_SET = ("A3", "B1", "B2", "B3", "C1", "C2")   # the indicators that match CELIOS's (R-3 alternative)
WINSOR = (0.05, 0.95)          # caps at the 5th and 95th percentiles of the pooled 2021 and 2024 regency values
MIN_PER_PILLAR = 2             # a pillar needs at least two scaled indicators
OVERALL = "mean of the three pillars, equal weights; published (and regencies ranked) only if R-3 passes"
LEFT_OUT = {
    "SKTM poverty letters": "direction ambiguous: CELIOS's published scores rise with them, its text reads them as "
                            "vulnerability",
    "solar-lamp kits (LTSHE)": "they mark villages without the grid, so they would reward lacking access",
    "village meetings, household solar, biogas, electric cooking": "no open source",
    "resource potential": "opportunity, not readiness; CELIOS leaves it out; shown beside the index as context",
}

# ── seen before the checks were written (disclosed; plan, section 3) ──────────────────────────────
DISCLOSED = (
    "CELIOS's published province and regency scores (ETRI 2024 and 2026), read to document its method; our "
    "arithmetic on its printed tables (research note celios-method.md, section 4)",
    "national totals in BPS's Podes books 2021, 2024 and 2025 for the tables used (KKP-E credit, corruption, courses, "
    "village finance, renewable use), and NTT 2024's table 3.1 for Sumba Timur",
    "sample values from the BPS API (households with electricity in Nduga), ESDM's solar street-light layer (114,923 "
    "points; the first record) and Kemendesa's Indeks Desa 2025 (one village)",
    "the energy case's results, including CELIOS's 2024 province scores against its outcome pillars",
)

# ── the checks, with pass marks (THE PRE-REGISTRATION, from the plan, section 5) ──────────────────
GATES = [
    {"id": "R-1", "name": "The open tables are the same census",
     "threshold": {"tolerance": 0.005, "min_tables": 6},
     "rule": "for every Podes table and wave used, the regency counts sum to the province total printed in the "
             "national book, and the provinces sum to the printed national total, each within 0.5%: passes if every "
             "table in every wave does; inconclusive if fewer than six tables could be read for a wave; a failing "
             "table is left out of the index"},
    {"id": "R-2", "name": "Agreement with CELIOS",
     "threshold": {"rho": 0.50, "min_matched": 300},
     "rule": "Spearman rho between this study's overall regency score and CELIOS's regency ETRI is at least 0.50 in "
             "2021 and in 2024 (passes if both), else fails; not testable if fewer than 300 regencies match in either "
             "year"},
    {"id": "R-3", "name": "The ranking survives other weights",
     "threshold": {"rho": 0.85},
     "rule": "in 2024, Spearman rho between the registered overall regency score and each alternative (weights from "
             "the first principal component; each pillar left out in turn; percentile ranks in place of 0-100 "
             "scaling; CELIOS's indicator set only) is at least 0.85 for every alternative (passes), else fails and "
             "no overall score or ranking is published"},
    {"id": "R-4", "name": "Stable between waves",
     "threshold": {"rho": 0.70, "min_regencies": 300},
     "rule": "Spearman rho between the 2021 and 2024 overall regency scores, over regencies with both waves, is at "
             "least 0.70 (passes), else fails; not testable if fewer than 300 regencies have both"},
    {"id": "R-5", "name": "Two village surveys agree",
     "threshold": {"rho_lighting": 0.60, "rho_electricity": -0.60, "desa_share": 0.90, "min_regencies": 100},
     "rule": "at regency level in 2025, over regencies where at least 90% of units are desa: Spearman rho between the "
             "share of villages with electric street lighting (Podes) and the mean Indeks Desa street-lighting score "
             "is at least 0.60, and between the share of villages with families not using electricity (Podes) and "
             "the mean Indeks Desa electricity-service score is at most -0.60: passes if both hold, else fails; not "
             "testable if fewer than 100 regencies qualify"},
    {"id": "R-6", "name": "Readiness comes before renewable use",
     "threshold": {"rho": 0.30, "min_regencies": 300},
     "rule": "Spearman rho between the 2021 overall regency score and the share of villages using new and renewable "
             "energy in 2025 (Podes) is at least 0.30 (passes), else fails; not testable if fewer than 300 regencies "
             "have both"},
]
OUTCOME_STATUS = {"passes": "pass", "fails": "fail", "inconclusive": "disclosed", "not_testable": "disclosed"}

# Descriptive, with no pass mark (plan, section 5): never counted as checks.
DESCRIPTIVE = {
    "D-1": "province scores against CELIOS's, 2021 and 2024, with each method's construction stated",
    "D-2": "province readiness (2024) against the energy case's three outcome pillars",
    "D-3": "change from 2021 to 2024 by pillar, beside CELIOS's published direction of change",
}

# Wording rule: the pages measure. Low readiness is reported as a need, not a failing; no page says that a
# regency, a government or CELIOS did something wrong, and a failed check is published with what it rules out.


def require_thresholds() -> None:
    """Refuse to compute an index value or a check until every pass mark is fixed."""
    missing = [g["id"] for g in GATES if g["threshold"] is None]
    if missing:
        raise SystemExit(f"pass marks not fixed for {missing}: write them into config.GATES and commit first")
