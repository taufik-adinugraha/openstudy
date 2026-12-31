# Ready for the Energy Transition?

An open energy-transition readiness index for Indonesia's 514 regencies and cities and its provinces, in
2021 and 2024. Same objective as CELIOS's Energy Transition Readiness Index; open data and a documented
method. Plan: `docs/proposal-energy-readiness.md` (committed ca7d60c before any data was loaded).

## Steps (research VM only)

1. `make official programmes trackers village`: load BPS's village-census books and API series, BPK's audit
   opinions, the fiscal-capacity maps, ESDM's solar street lights (counted by regency), CELIOS's published
   scores and Kemendesa's Indeks Desa 2025.
2. `make coverage`: record what every table covers. Compares nothing.
3. `make freeze`: fingerprint the code and inputs before any check.
4. `make census index checks descriptive`: check R-1 (do the free tables add up to BPS's printed totals; it
   decides which tables the index may use), the index, checks R-2 to R-6, and the descriptive comparisons.
   `make validate` joins the checks into one record and refuses anything computed under another fingerprint.
5. `make after` adds figures written after the results (they decide nothing); `make export` lays the records
   out for the pages; `make hero tile geo` builds the display files.

## Data layout (`data/`, git-ignored)

| File | Columns | Written by |
|---|---|---|
| `official/regions.parquet` | code, level, name, province_code, wave | ingest_official.py |
| `official/podes_{wave}.parquet` | wave, level, code, name, table, item, count | ingest_official.py (podes_tables.py) |
| `official/podes_units_{wave}.parquet` | code, level, name, desa, kelurahan, total | ingest_official.py |
| `official/podes_sums.json` | per table and wave: (sum of rows, printed total) pairs, for R-1 | ingest_official.py |
| `official/bps_{name}.parquet` | code, level, name, year, value | ingest_official.py |
| `official/bpk_opinions.parquet` | code, level, name, year, opinion | ingest_official.py |
| `official/pmk_fiscal.parquet` | code, level, name, year, ratio, category | ingest_official.py |
| `programmes/pjuts_counts.parquet` | code, level, year, count | ingest_programmes.py |
| `trackers/celios_etri.parquet` | level, code, name, province_code, year, etri, cei, er, gc | ingest_trackers.py |
| `village/indeks_desa_2025.parquet` | kode_desa, regency_code, item_id, score, text | ingest_village.py |
| `index/scores.parquet`, `alternatives.parquet`, `meta.json` | indicators, scaled values, pillars, overall | index.py |
| `check_R-*.json`, `stats.json`, `freeze.json` | the checks, their tally, the fingerprints | checks.py, validate.py, freeze.py |

Codes are BPS's: 4 digits for a regency, 2 for a province.
