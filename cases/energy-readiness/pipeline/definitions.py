"""How the plan's words are computed, where the plan leaves a choice.

Every entry was written before the check or index value it affects was computed, and before any data was
loaded into this case, and carries the UTC time it was written. None changes a threshold in config.GATES. A
later change is a dated amendment appended to AMENDMENTS, never an edit of an entry here.
"""

from __future__ import annotations

PREREG_COMMITS = ("3f9e38e",)
AUTHOR_LINE = "Analysis: Taufik Adi Nugraha (openstudy.id)"

DECISIONS = [
    {"id": "D1", "when": "2026-10-09T08:15Z", "affects": ["all"],
     "text": "The regencies are BPS's regencies and cities as its 2024 provincial Podes books list them (514), on BPS's "
             "4-digit codes. 2021 regencies are matched to 2024 by code; where the 2022 split of Papua changed a code, "
             "by name within the folded province. Provinces are 38 in 2024 and 34 in 2021. Province comparisons across "
             "waves or with the energy case (D-2, D-3) use the 32 provinces the 2022 split of Papua did not touch; "
             "Papua and Papua Barat and the four provinces carved from them are compared at regency level only. (The "
             "plan, section 4a, says provinces are folded to 34 where waves are compared; folding BPS's province "
             "series would need weights the plan does not give, so the comparison leaves those provinces out "
             "instead. Written before any data was loaded.)"},
    {"id": "D2", "when": "2026-10-09T08:15Z", "affects": ["A1", "A3", "B1", "B2", "C1", "C2", "R-1"],
     "text": "A Podes share is the count of villages with the feature over all villages (desa, kelurahan and other "
             "units) in the regency, from the regency's row in its provincial book. The exception is C1, whose "
             "denominator is desa only. Columns: A1, villages whose river is used for power (generating electricity); "
             "A3, the mean of three shares, villages with foreign-language, computer and electronics courses; B1, "
             "villages where residents received KKP-E credit; B2, villages whose main income source is neither "
             "agriculture (crops, plantations, livestock, forestry, fisheries) nor mining and quarrying; C1, desa "
             "whose village financial system is available and up to date; C2, one minus the share of villages with a "
             "corruption case in the past year."},
    {"id": "D3", "when": "2026-10-09T08:15Z", "affects": ["A2"],
     "text": "Solar street lights: ESDM's PJU-TS points, counted by the regency named in each point's record, with "
             "install year up to 2021 for the 2021 wave and up to 2023 for the 2024 wave. Points without a year are "
             "left out. Regency names are matched to BPS codes within their province after removing 'Kabupaten', "
             "'Kab.', 'Kota', spaces and case; unmatched names are listed. A2 is the count over the regency's number "
             "of villages in that wave's Podes book. A regency with no points scores zero."},
    {"id": "D4", "when": "2026-10-09T08:15Z", "affects": ["B3", "B4", "B5"],
     "text": "BPS web API series by regency for 2021 and 2024: B3 var 2832 (households with electricity, PLN or "
             "other, %), B4 var 416 (adjusted per-capita expenditure), B5 var 415 (mean years of schooling). Where a "
             "regency has no value for the wave year, the nearest year within one year is used and listed."},
    {"id": "D5", "when": "2026-10-09T08:15Z", "affects": ["C3"],
     "text": "Audit opinions: BPK's opinion on each regional government's own accounts (the regency government for a "
             "regency; the provincial government for a province), for the two years in config.AUDIT_YEARS. C3 counts "
             "the unqualified (WTP) opinions, 0 to 2. A missing opinion counts as not WTP and is listed."},
    {"id": "D6", "when": "2026-10-09T08:15Z", "affects": ["C4"],
     "text": "Fiscal capacity: the ratio (rasio kapasitas fiskal) in the Ministry of Finance's map that applies to the "
             "wave year. If the map for 2021 is not found openly before the freeze, C4 is left out of both waves so "
             "that the two stay comparable."},
    {"id": "D7", "when": "2026-10-09T08:15Z", "affects": ["A", "B", "C", "overall", "R-2", "R-3", "R-4", "R-6"],
     "text": "Scaling: for each indicator, the 5th and 95th percentiles of the pooled 2021 and 2024 regency values are "
             "the caps; values are clipped to them and scaled 0-100 between them. Provinces are scaled with the same "
             "caps. A pillar is the mean of its scaled indicators when at least two are present, else missing. The "
             "overall score is the mean of the three pillars and needs all three."},
    {"id": "D8", "when": "2026-10-09T08:15Z", "affects": ["province values"],
     "text": "Province values: Podes shares from the summed counts of the province's regencies (so a province's share "
             "is the share across all its villages); BPS series as BPS publishes them for the province; C3 from the "
             "provincial government's own opinions; C4 from the province's own ratio; A2 from the province's summed "
             "points over its summed villages."},
    {"id": "D9", "when": "2026-10-09T08:15Z", "affects": ["R-2", "D-1"],
     "text": "CELIOS's scores: regency ETRI for 2021 from the 2024 edition's appendix (a), and for 2024 from the 2026 "
             "edition's Indonesian text appendix; province ETRI from each edition's Table 1. Regencies are matched to "
             "BPS codes by province and normalised name (as D3). Rows CELIOS prints without an ETRI are left out."},
    {"id": "D10", "when": "2026-10-09T08:15Z", "affects": ["R-3"],
     "text": "Alternatives for R-3, all on 2024 regencies with an overall score: (a) the first principal component of "
             "the scaled indicators (complete cases; absolute loadings, normalised to sum to one, as weights; then "
             "applied to every regency with all indicators); (b, c, d) the mean of two pillars, leaving out A, B or C "
             "in turn; (e) every indicator as its percentile rank (0-100) in place of capped 0-100 scaling, then the "
             "same pillars and mean; (f) pillars from CELIOS's indicator set only (config.CELIOS_SET); a pillar with "
             "a single indicator in that set is that indicator. Six alternatives in all."},
    {"id": "D11", "when": "2026-10-09T08:15Z", "affects": ["R-5"],
     "text": "R-5's Podes side uses the 2025 update round's tables (config.PODES_TABLES[2025]): the share of villages "
             "whose main street lighting is electric (from the government or not), and the share of villages with "
             "families not using electricity. Its Indeks Desa side is the mean score (1-5) over the regency's desa "
             "for items 159 (street lighting) and 166 (electricity service), matched to BPS regencies through the "
             "village code's first four digits after BPS's code bridge. A regency qualifies when desa are at least 90% "
             "of its units in the 2025 Podes book."},
    {"id": "D12", "when": "2026-10-09T08:15Z", "affects": ["R-6"],
     "text": "R-6's outcome is the share of villages using new and renewable energy (solar, wind, micro-hydro, biogas, "
             "biomass, tidal) in the 2025 update round, over all villages in the regency."},
]

# Written after the loaders were tested on samples of these sources (the fiscal maps, the street-light counts and
# the audit annex were read in full), and before any index value or check was computed.
AMENDMENTS = [
    {"id": "A1", "when": "2026-10-09T09:03Z", "replaces": "D6 (C4, the fiscal-capacity ratio)", "affects": ["C4", "C"],
     "text": "C4 is left out of both waves. The map for 2021 (PMK 120/PMK.07/2020) is open, but it measures a "
             "different thing from the map for 2024 (PMK 84/2023): PMK 193/PMK.07/2022 changed the measure from fiscal "
             "capacity over the mean of all regions ('Indeks KFD') to fiscal capacity over the region's own staff "
             "spending ('Rasio KFD'), with different bounds. D6 leaves C4 out when the two waves cannot be compared; "
             "this applies its rule. Government capacity keeps C1, C2 and C3."},
    {"id": "A2", "when": "2026-10-09T09:03Z", "replaces": "D3's matching of solar street lights to regencies",
     "affects": ["A2"],
     "text": "17,465 of ESDM's solar street-light records have no regency name, 17,364 of them installed in 2021; they "
             "carry kecamatan and desa names. Such a record is placed in a regency through BPS's list of kecamatan in "
             "its province (the 2024 code bridge): a kecamatan name found in exactly one regency places it there; a "
             "name found in several is settled by the desa name if that name occurs in only one of them; otherwise "
             "the record is left out and listed. All names are first cleaned of contract words ('Lot', 'Paket' and "
             "their numbers), and a name one letter away from exactly one regency in its province is matched and "
             "listed. Records are still only counted, never published."},
    {"id": "A3", "when": "2026-10-09T09:03Z", "replaces": "D5 for Jakarta's administrative cities and regency",
     "affects": ["C3"],
     "text": "Jakarta's five administrative cities and Kepulauan Seribu have no government of their own and so no "
             "audit opinion of their own; under D5 they would score zero. They take the Jakarta provincial "
             "government's opinions instead."},
    {"id": "A4", "when": "2026-10-09T09:07Z", "replaces": "D2's denominator for C1; the 2025 shares in D11 and D12",
     "affects": ["C1", "R-5", "R-6"],
     "text": "C1's denominator is the base of the village-finance table itself, desa plus transmigration units "
             "(UPT/SPT): its three columns add up to exactly that in every book read, and the question applies to "
             "both. In the 2025 update round, 152 units in three Papua provinces were not counted; shares for R-5 and "
             "R-6 are taken over the units each 2025 table counts (its own row total), not over table 1.2's units."},
    {"id": "A5", "when": "2026-10-09T09:07Z", "replaces": "D8's source of province Podes values", "affects": ["province values"],
     "text": "A province's Podes counts are its row in the national book of the same wave. Check R-1 compares them with "
             "the sum of the province's regency rows wherever a provincial book was read, so where R-1 passes the two "
             "are the same. Where BPS's publication lists hold no provincial book for a wave (for 2021, North "
             "Sumatra, Lampung, DI Yogyakarta, Bali, West Nusa Tenggara and South Sulawesi; for 2024, West Kalimantan "
             "and Maluku, as the lists stood on 9 October 2026), or a book prints its tables as images (DKI Jakarta), "
             "the province has values from the national book and its regencies have no Podes values for that wave. "
             "The loader records every book found, read or missing (podes_readers.json)."},
    # A6 was first stamped 12:20Z, after its own commit (11:58 UTC); A9 corrects the stamp
    {"id": "A6", "when": "2026-10-09T11:58Z", "replaces": "nothing (a reading rule for D11)", "affects": ["R-5"],
     "text": "Kemendesa's Indeks Desa holds two records for a few desa (75 of 72,243 for street lighting). The later "
             "record (the higher record id) is used, and every pair is listed with whether its scores differ. Written "
             "after the first full read of the API, before any check was computed."},
    {"id": "A7", "when": "2026-10-09T12:46Z", "replaces": "R-1's consequence ('a failing table is left out of the index')",
     "affects": ["R-1", "A1", "A3", "B1", "B2", "C1", "C2", "R-5", "R-6"],
     "text": "R-1's pass mark and outcome are unchanged: it passes only if every table adds up in every wave. What a "
             "failure leaves out is narrowed. Where a provincial book's regencies do not sum to the national book's row "
             "for that province, the table is left out for that province's regencies only; where the provinces do not "
             "sum to the printed national total, the table is left out of the wave everywhere, as registered. A "
             "printed zero against a sum that is not zero counts as not adding up. The same exclusions apply to the "
             "2025 tables that R-5 and R-6 use, and R-1's fixed wording for a failure says so. Written after the "
             "readers reported that some provincial books disagree with the national book (North Sulawesi, Southeast "
             "Sulawesi and East Nusa Tenggara in 2021; Bangka Belitung in 2025), before R-1 or the index was computed: "
             "as registered, one province's misprint would remove a table, such as the 2021 crime table behind C2, "
             "for every regency."},
    {"id": "A8", "when": "2026-10-09T12:46Z", "replaces": "A5's list of missing 2024 books", "affects": ["Podes 2024"],
     "text": "BPS's lists do hold 2024 books for West Kalimantan and Maluku, which A5 lists as missing: their titles "
             "carry no year. A title without a year is given the latest census year, not after its release, for which "
             "the province has no book with a year in its title (West Kalimantan, released 30 December 2024, and "
             "Maluku, released 30 January 2025: both 2024), and the reader confirms the year from the book's running "
             "heads and refuses a mismatch. Two more books print every page as an image (Papua Barat 2024, Southeast "
             "Sulawesi 2025); A5's rule for DKI Jakarta applies to them. Written after the readers found the two "
             "books, before R-1 or the index was computed."},
    {"id": "A9", "when": "2026-10-09T15:12Z", "replaces": "how R-6 and D-3 are computed (not their rules), and A6's time",
     "affects": ["R-6", "D-3", "R-3", "A6"],
     "text": "Written after the results, when independent reviews found two errors in the code, which this corrects. "
             "R-6 joined the 2021 scores to the 2025 village figures by code without the pairing D1 requires, so the "
             "26 regencies renumbered in the 2022 split of Papua were left out; it now pairs them, as R-4 does. D-3 "
             "counted CELIOS's rises and falls over 34 provinces, Papua and Papua Barat included, while it compares "
             "32; both now use the 32. R-3 now also records how many regencies each alternative scores. No pass "
             "mark, rule or fixed sentence changes. A6 was first stamped 12:20 UTC, but it was committed at 11:58 "
             "UTC; its stamp now gives that time."},
]
