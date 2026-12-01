// The article's fixed sentences: for each check, what could make its result mislead (the plan wrote these down before
// any check was computed, as "honest explanations"), the records it reads, and the dated changes to the plan in a
// reader's words. No figure here is a result; marks and dates are the plan's own.
export const GROUPS = [
  { id: "basket", title: "What is sold and bought, and with whom", ids: ["TR-1b", "TR-1a", "TR-1c", "TR-M1"] },
  { id: "nickel", title: "Nickel", ids: ["TR-4a", "TR-4b", "TR-4c", "TR-7b", "TR-7a"] },
  { id: "palm", title: "Palm oil", ids: ["TR-3a", "TR-3b"] },
  { id: "fuel", title: "Coal, oil and gas", ids: ["TR-2b", "TR-2a", "TR-2c", "TR-M2"] },
  { id: "food", title: "Food", ids: ["TR-6a", "TR-M4"] },
  { id: "goods", title: "Finished goods", ids: ["TR-5a", "TR-5b", "TR-M3"] },
  { id: "next", title: "What could be made next", ids: ["TR-8a", "TR-8b"] },
];
export const DATA = {
  "TR-1a": "CEPII's BACI (HS 1992), Indonesia's exports 1995 to 2024; the World Bank's WITS table that sorts HS 1988/92 codes into the UN's Broad Economic Categories, Rev.4.",
  "TR-1b": "BACI, and BPS's tables of exports by destination (2000 to 2025) and imports by origin (2017 to 2025), with BPS's December releases of 2015, 2020 and 2024 for the largest chapters.",
  "TR-1c": "BACI and BPS's records by destination and by HS chapter, 2022 to 2024.",
  "TR-M1": "BPS's tables of exports by destination and imports by origin; its annual books for imports before 2017.",
  "TR-2a": "ESDM's Handbook of Energy and Economic Statistics of Indonesia, table 6.2.6 (gasoil imports); ESDM's year-end biodiesel figures; the US Department of Agriculture's consumption series, reported beside.",
  "TR-2b": "BPS's tables of oil and gas trade by value and by weight, 2008 to 2025.",
  "TR-2c": "BPS's monthly import records by 8-digit HS line, January 2023 to September 2026; the 2022 tariff book's descriptions of the lines.",
  "TR-M2": "BPS's oil and gas imports; ESDM's diesel import volumes and its yearly statements of foreign exchange saved; Bank Indonesia working paper WP/05/2025.",
  "TR-3a": "BACI (HS 1992), export weights of crude palm oil (151110) and other palm oil (151190), Indonesia and Malaysia, 1995 to 2024.",
  "TR-3b": "The palm oil association GAPKI's annual figures for 2024, 2025 and, when published, 2026.",
  "TR-4a": "BPS's export records of nickel ore and the nickel chain; the US Geological Survey's nickel content of Indonesia's mine output; the World Bank's nickel price, reported beside.",
  "TR-4b": "BPS's export records of the nickel chain and import records of the smelter inputs; ESDM's minerals and coal performance reports (nickel ore processed at home); the World Bank's price index of manufactures.",
  "TR-4c": "BPS's export records by HS code, 2019 to 2025.",
  "TR-5a": "BACI (HS 1992) for Indonesia, Viet Nam, Thailand, Malaysia and the Philippines; the World Bank's WITS table from HS 1988/92 to SITC Rev.3; the World Bank's manufactures share.",
  "TR-5b": "Would need the UN's country-by-country records.",
  "TR-6a": "Kementan's Analisis Komoditas Pangan Strategis 2023, Tables 3.1.2 and 3.1.3; BPS's import and export records.",
  "TR-M3": "BPS's export and import records by HS chapter.",
  "TR-M4": "BPS's import records of rice (heading 1006) and its table of rice imports by origin.",
  "TR-7a": "Bank Indonesia's balance-of-payments table of equity income paid on direct investment, by quarter; BPS's monthly export records.",
  "TR-7b": "BPS's labour force survey (Sakernas), August rounds of 2014 and 2025, by province.",
  "TR-8a": "BACI (HS 1992, four-digit headings), every country's exports, 1995 to 2024.",
  "TR-8b": "BACI in two classifications, HS 1992 and HS 2012, and the WITS table that links them.",
};
export const LIMITS = {
  "TR-1a": ["The categories count crude palm oil, pig iron, ferronickel, matte and liquefied natural gas as processed, and milled rice as finished: \"processed\" includes lightly processed commodities.", "Prices move the shares by several points a year; the shares in tonnes are reported beside them."],
  "TR-1b": ["BPS records the last known destination; partners record the country of origin, so goods routed through a hub such as Singapore are counted differently.", "BPS's imports are valued on arrival (CIF) and BACI's at the port of loading (FOB)."],
  "TR-1c": ["Naming where the records differ says nothing about why.", "BPS's rows for 1999 to 2007 leave out bonded zones; those years are not in this check."],
  "TR-2a": ["Refinery output and demand also move diesel imports.", "ESDM's 2024 biodiesel figure is production, not use.", "The handbook revises past years: gasoil imports for 2015 to 2017 differ between editions."],
  "TR-2b": ["The rule counts years. Prices can lead in most years while the amount bought grows over the whole period, as it did.", "Value per tonne mixes grades: crude oils, petrol, diesel and LPG.", "The split depends on the base year; the remainder is shown."],
  "TR-2c": ["Tariff lines may not match the scope the speaker meant.", "Monthly figures are revised later.", "Small special-purpose or in-transit lots exist in most years, which is why the mark is not zero."],
  "TR-3a": ["The check compares before and after between two countries. It shows what happened after the duty change, not that the duty caused it.", "India's import duties on crude and refined oil shift both exporters' mix.", "The customs group for other palm oil includes crude fractions, so \"refined\" is approximate.", "Refineries built before 2011 in anticipation, and Malaysia's own duty changes, also move the shares."],
  "TR-3b": ["B50 began in July, so 2026 is half a B50 year.", "Output swings with El Niño, and stocks change.", "GAPKI is an industry association; its figures are not official statistics."],
  "TR-4a": ["Mine output stands in for the nickel exported: nickel used in stainless steel sold at home, stocks and imported ore are not separated.", "The US Geological Survey's 2025 figure is an estimate.", "Value per tonne of nickel mixes the world price with the move to more processed products."],
  "TR-4b": ["The ore count is the weakest part of the sum: ESDM's figure for 2025 is far above 2024's, and whether the three years count the same smelters could not be confirmed.", "Had all the ore been exported, world ore prices would have been lower, so the comparison flatters the ore.", "The 2017 to 2019 exports were low-grade ore, whose price understates higher-grade ore; that flatters processing.", "Not all imported coal goes to smelters, and power plants at the smelters burn domestic coal, a cost that is not an import.", "Profits paid abroad are not subtracted.", "Three years are scored in place of the five first planned, which makes \"in every year\" an easier bar to clear."],
  "TR-4c": ["Value shares favour battery products, which carry more nickel per tonne.", "Almost all MHP goes to China for the next steps."],
  "TR-5a": ["The table from HS codes to SITC moves some products between groups.", "The iron and steel division also holds steel with no nickel in it."],
  "TR-6a": ["Scope choices change the ratios: beans or meal, beef with or without live cattle, raw or refined sugar.", "Production series are revised."],
  "TR-7a": ["Reinvested earnings may be recorded as income paid although the money stays.", "A link would be an association, not a cause."],
  "TR-7b": ["The survey samples households, so workers living in dormitories may be missed.", "Smelting is manufacturing; mining is not.", "Workers in dormitories, Indonesian or foreign, may be missed; the study collected no count of foreign workers."],
  "TR-8a": ["A new product may have nothing to do with the metal build-out.", "The method sees goods only, not services."],
  "TR-8b": ["Nearness describes what a country already exports, not what would pay."],
};
// the dated changes to the plan, each made before the results it affects, in a reader's words (the plan's own file
// holds the full text)
export const AMEND = {
  1: "The plan stops a run when a product code changes meaning inside the years a check reads. The run stopped on one such change: from 2022 the customs code list moved the scrap of carbon electrodes and of lithium-ion cells to a new heading, while the goods themselves kept their codes. Both changes were accepted. BPS's monthly records by product turned out to start in January 2023, so earlier years are read from its annual books, each checked against its own printed totals. For the statement about consumption rice, the lines counted as fragrant rice were fixed from the tariff book's own subheading. And the checks that could not be run for lack of a record were named as such.",
  2: "The comparison of processed nickel with ore is scored on 2023 to 2025 in place of 2021 to 2025. ESDM's count of ore processed at home is usable only from 2023: its 2021 report is not published, and its 2022 report counts only the smelters that report to ESDM. The 2025 report limits its figure to smelters tied to a mining licence, and whether 2023, 2024 and 2025 count the same smelters could not be confirmed. Read as printed, 2022 would have put a small tonnage under a full year of exports and raised the ratio. The marks and the formula did not change. With three years in place of five, \"in every year\" is an easier bar to clear.",
  3: "The history chapter and the claims set beside the records were added, and World Bank figures were allowed on the page with credit. The history is context made of sourced facts; it adds no check and changes none. The rule for the claims is in the part on the claims below.",
  4: "CEPII's file writes a missing quantity as an empty field. The code now reads it as missing; a missing quantity is left out of totals in tonnes and never counted as zero. No definition or mark changed.",
  6: "This change follows a result, and is declared as such. The first comparison of the claims with the records set a claim that names no products against two counts only. It left without a match five figures that equal one of BPS's own totals: all iron and steel, all nickel and nickel articles, or the set of products the IMF counts. Claims that had named those same totals were marked as matching, so the outcome was uneven between speakers. From 1 December 2026 a claim that names no products is also set against each of those single totals, and every match names the count it matched and what that count holds. The first count now includes nickel ore. A figure for a span of years is set against the average of those years; a floor (\"more than\") matches when a count for the year is above it, and is always shown as a floor; a figure given before its year had ended is an estimate and is not scored; and BPS's export book for 2014 is read, if it passes the same check as the other books. The 5% margin, the checks and their marks did not change.",
  7: "Two notes on how records are read; no outcome changed. The saved central-bank table of profits paid abroad had its years mislabelled from 2020, so the number of complete quarters was counted too low; it is now read from the table's own period column, and the check is still not run, by its own rule. And the energy ministry's count of nickel ore processed at home could not be confirmed to be on one basis across 2023, 2024 and 2025: the outcome of the comparison with ore stays as computed, and the page gives the two other counts beside it.",
  8: "This change also follows a result. The statement that no consumption rice was imported in 2025 had been taken from a news page that turned out to be wire copy, which this site does not quote, and its sentence was the wire's paraphrase. The statement set beside the record is now the President's press bureau's own release of 7 January 2026, in the bureau's own words. Its terms are the same (consumption rice, the whole of 2025, no imports), so the lines, the months, the base and the outcome did not change. One note was added: the food agency counts Japonica rice as special rice, and Japonica is recorded on the one customs line this check reads as consumption rice, so the tonnes on that line may include some; taking it out could only lower the share.",
  5: "Product complexity is computed one year at a time. On the two latest years, computing both together and one at a time gave identical results. No definition or mark changed.",
};
