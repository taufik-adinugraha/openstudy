"""GDP cross-check: configuration, and (once fixed) the pre-registered checks.

The proposal is docs/proposal-gdp-crosscheck.md. At this stage the checks have their shape but
NO pass marks: `threshold` is None in every gate, and nothing that compares an indicator with
official GDP may run while any is None (require_thresholds). The pass marks are written in after
the data is loaded and its coverage recorded (coverage.py), and before any comparison; the commit
that fills them in is the pre-registration.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]
RAW = DATA / "raw"

# ── the official figures (what is checked) ───────────────────────────────────────────
# BPS web API, national domain 0000. Verified 2026-09-25 (proposal, section 3).
OFFICIAL = {
    "gdp_industry_q":   {"var": 65,   "what": "GDP by industry, quarterly, constant and current prices"},
    "gdp_growth_q":     {"var": 104,  "what": "GDP growth, quarterly"},
    "gdp_expend_q_a":   {"var": 1956, "what": "GDP by expenditure, quarterly"},
    "gdp_expend_q_b":   {"var": 1955, "what": "GDP by expenditure, quarterly (second table)"},
    "pdrb_industry_q_a": {"var": 2267, "what": "provincial GDP by industry, quarterly"},
    "pdrb_industry_q_b": {"var": 2268, "what": "provincial GDP by industry, quarterly (second table)"},
    "pdrb_expend_q_a":  {"var": 533,  "what": "provincial GDP by expenditure, quarterly"},
    "pdrb_expend_q_b":  {"var": 534,  "what": "provincial GDP by expenditure, quarterly (second table)"},
    "gdp_growth_a":     {"var": 291,  "what": "GDP growth, annual"},
}
OFFICIAL_YEARS = (2010, 2026)

# ── independent evidence from BPS tables ─────────────────────────────────────────────
INDICATORS_BPS = {
    "ports_interisland_m": {"var": 68,   "what": "cargo loaded/unloaded, inter-island, 5 main ports, monthly"},
    "ports_international_m": {"var": 2348, "what": "cargo loaded/unloaded, international, 4 main ports, monthly"},
    "ibs_index_m":         {"var": 2077, "what": "production index, large and medium manufacturing, monthly (2010=100)"},
    "ibs_index_q":         {"var": 2084, "what": "production index, large and medium manufacturing, quarterly"},
    "imk_province_q":      {"var": 401,  "what": "small and micro manufacturing growth by province, quarterly"},
    "electricity_prov_a":  {"var": 859,  "what": "electricity distributed by province, annual (GWh)"},
    "pln_class_a":         {"var": 314,  "what": "PLN sales by customer class, annual (GWh)"},
    "mining_a":            {"var": 508,  "what": "mining output (coal, nickel ore, ...), annual"},
    "vehicles_a":          {"var": 57,   "what": "registered vehicles by type, annual"},
}
INDICATOR_YEARS = (2006, 2026)

# IMF PortWatch: AIS-based port calls and trade volume, daily, no key (verified 2026-09-25).
PORTWATCH = {
    "daily": "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query",
    "ports": "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/PortWatch_ports_database/FeatureServer/0/query",
    "country_iso3": "IDN",
}

# ── seen before the checks were written (disclosed) ──────────────────────────────────
DISCLOSED = (
    "BPS year-on-year GDP growth revisions 2022-2026 (small: 2022Q2 5.44 -> 5.46, 2023Q1 5.03 -> 5.04)",
    "GDP growth 2026Q1 5.61% and Q2 5.29%, and Jawa Timur 2026Q2 +5.72%",
    "PLN electricity sales +3.7% in 2025 against reported GDP growth of about 5.1%",
    "tax revenue +24.1% January-August 2026, much of it administrative (Coretax, refunds)",
    "one sample value from each indicator source, taken to confirm access (proposal, section 3)",
)

# ── the checks: shape fixed, pass marks NOT YET (None) ───────────────────────────────
GATES = [
    {"id": "G-G1", "name": "National tracking", "threshold": None,
     "rule": "out of sample (2021-2026), the independent index's quarterly growth is within a stated margin "
             "of official growth on average, and beats the previous quarter's growth as a forecast"},
    {"id": "G-G2", "name": "Steadiness", "threshold": None,
     "rule": "official growth's quarter-to-quarter variation relative to the independent index's, compared "
             "across periods"},
    {"id": "G-G3", "name": "Provinces", "threshold": None,
     "rule": "official and independent growth rank provinces in a similar order, year by year"},
    {"id": "G-G4", "name": "Physical output", "threshold": None,
     "rule": "sector by sector, the direction of change agrees in a stated share of years"},
    {"id": "G-G5", "name": "Household spending", "threshold": None,
     "rule": "the gap between survey spending and national-accounts household consumption stays within its "
             "historical range"},
    {"id": "G-G6", "name": "Trade", "threshold": None,
     "rule": "the gap between partners' records and Indonesia's own trade figures stays within its historical "
             "range"},
]


def require_thresholds() -> None:
    """Refuse to compare anything with official GDP until every pass mark is fixed."""
    missing = [g["id"] for g in GATES if g["threshold"] is None]
    if missing:
        raise SystemExit(f"pass marks not fixed for {missing}: write them into config.GATES and commit "
                         "(the pre-registration) before any comparison runs")
