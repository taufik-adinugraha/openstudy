# Q5: Prices and neighbours

Research for the El Niño and rice revamp ("El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late?").
Researched 26 October 2026. Every figure cites a source by number (S1, S2, and so on); the sources, with their exact quotes, are in section 5.

**How far each quote has been checked** (the tag is on each source):
- **[V]** taken from the file itself: the PDF text, the API JSON or the page HTML. Quotes from PDFs have their whitespace normalised.
- **[F]** returned by a fetch tool that summarises pages. It is probably verbatim, but a script must re-check it.
- **[S]** a search-engine snippet only. Treat it as unverified.
- **[T]** a headline only. The page was not read.

**Terms used below:**
- **HET** (harga eceran tertinggi): the retail price ceiling for rice, set by the National Food Agency (Bapanas).
- **HPP** (harga pembelian pemerintah): the government purchase price. It is the floor at which Bulog buys from farmers and mills.
- **Bulog** (Perum Bulog): the state logistics company. It buys, stores and releases the government rice reserve.
- **SPHP**: Bulog's programme that sells reserve rice at a set price to cap market prices.
- **GKP**: freshly harvested paddy. **GKG**: dried paddy, ready to mill.
- **Thai 5% / Viet 5%**: export white rice with at most 5% broken grains.
- **FOB** (free on board): the price at the exporter's port.
- **MEP**: India's minimum export price.
- **Import parity**: the world price converted to rupiah, before shipping and duty.
- **Transmission**: the share of a world price change that shows up in domestic prices.
- **TY / MY**: USDA's trade year and marketing year. For rice, the trade year "2025/26" is calendar 2026.

---

## 1. Summary

1. **India's 2023 ban moved world prices.** Thai 5% rose from $547/t (July 2023) to $660/t (January 2024) after India banned non-basmati white rice exports on 20 July 2023. It fell to $356/t (October 2025) after India lifted the ban on 28 September 2024 and dropped the $490 floor on 23 October 2024 (S1, S19).
2. **World prices are rising again in 2026.** Thai 5% went $381 (March) → $494 (June) → $482 (September), 29% above September 2025 (S1). Reuters (4 June 2026) cites El Niño dryness and fertiliser and diesel shortages from the Iran war (S21). We found no new Indian export curb.
3. **USDA cuts the 2026/27 harvests** (October 2026). World output falls 2.3% (−12.6 Mt): India −4.6%, Myanmar −8.3%, Pakistan −6.0%, Thailand −1.9%, Cambodia −1.2%, Viet Nam −0.4% (S20). In the 2023 El Niño only Thailand's crop fell (−4.3%).
4. **Indonesian prices are rising slowly but steadily.** BPS wholesale rice was Rp 14,992/kg in September 2026, +4.9% on a year earlier (S4). Mill-gate medium rice was Rp 14,018 (+4.72%) and premium Rp 15,185 (+10.52%) (S7).
5. **Both mill-gate averages are above Java's retail ceilings.** The ceilings are Rp 13,500 for medium (since 22 August 2025) and Rp 14,900 for premium. Medium ceiling in Java: 10,900 (2023) → 12,500 (2024) → 13,500 (2025). Farm-gate floor: Rp 6,000 (2024) → 6,500 (2025), still 6,500 "any quality" in October 2026 (S11–S15).
6. **Imports jumped in the El Niño years, then almost stopped.** They were 3.06 Mt in 2023 and 4.52 Mt in 2024, mainly from Thailand and Viet Nam, then Myanmar and Pakistan. In 2025 they were 0.45 Mt (S10). We did not find 2026 imports by origin; USDA expects 0.4 Mt (S20).
7. **Little of the world price passes through.** The case's own G-K5 model found an elasticity of 0.043 (a 10% world rise gives a 0.4% domestic rise) and could not split the 2023–24 rise (S27). Studies find weak transmission, with rises passing faster than falls (S23). The World Bank said in September 2024 that Indonesian rice costs 20% more than on world markets (S25).
8. **The price is set at home.** In September 2026, Thai 5% in rupiah (at Rp 15,000–18,000 per dollar) equals only 48–58% of BPS's wholesale price (our arithmetic). What sets the price is the floor price, Bulog's buying and stocks, and the decision whether to import.
9. **Outlook, with dates.** In April 2026 the World Bank forecast Thai 5% at $401 for 2026 and $413 for 2027; January–September 2026 already averaged $439 (S1, S3). FAO (2 October 2026): rice index +1.4% in September on weather concerns (S18). Bulog held about 4.5 Mt on 7 October 2026, after a peak of 5.4 Mt (S15, S16).
10. **Gaps.**
    - FAO index levels.
    - A retail series we may republish: PIHPS forbids it, Bapanas's terms are unknown, and BPS has no national retail rice table after 2016.
    - A 14% one-month drop in the BPS wholesale series in January 2021, which looks like a break in the series.
    - 2026 imports by origin.
    - The texts of the 2025 Bapanas decisions.

---

## 2. Findings by question

### 2.1 Indonesia's rice prices, retail and wholesale, 2018–2026

**Wholesale (BPS, national, Rp/kg; S4).** These are BPS's annual averages. The 2026 value is our mean of January–September.

| Year | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (Jan–Sep) |
|---|---|---|---|---|---|---|---|---|---|
| Rp/kg | 12,054 | 12,091 | 12,261 | 10,395 | 10,656 | 12,466 | 13,717 | 13,975 | 14,593 |

Months worth knowing:
- December 2022: 11,363.
- February 2024: 14,397, a rise of 26.7% across the G-K5 split window.
- March 2024: 14,528, the 2024 peak.
- September 2025: 14,290.
- August 2026: 14,901.
- September 2026: 14,992, up 4.9% on September 2025. The January–September 2026 mean is up 4.95% on the same months of 2025.

**Caution: a likely break in the series.** The value falls from 12,184.52 (December 2020) to 10,474 (January 2021), −14.0% in one month, and stays at the lower level. This is almost certainly a change of method or sample, not a real price fall. The API metadata does not explain it. Do not compare levels across January 2021 until BPS confirms (see Open questions).

**Mill-gate price (BPS, Rp/kg).**

| Month | Medium | Premium | Source |
|---|---|---|---|
| Dec 2022 | 10,371 | 10,954 | S5 |
| Sep 2023 | 12,685 | 12,900 | S5 |
| Feb 2024 | 14,162 | 14,525 | S6 (new quality classes from January 2024) |
| Sep 2025 | 13,386 | 13,739 | S6, S7 |
| Sep 2026 | 14,018 (+4.72% y/y) | 15,185 (+10.52% y/y) | S7 |

Two method changes affect this series:
- From January 2024, BPS sorts rice into four quality classes under Bapanas regulation 2/2023 (S6).
- From 2026, the mill-gate price survey (SHPBG) was "dihentikan" (stopped) and merged into the producer price survey (SHP). It still covers 33 provinces (S7).

In September 2026, mill prices ranged from Rp 9,000 (East Java, "other" quality) to Rp 25,000 (South Kalimantan, premium) (S7).

**Retail.** BPS has no current national monthly retail rice price in its WebAPI. Variable 79, "Rata-rata Harga Eceran Beras di Pasar Tradisional di 33 Kota", ends in 2016. What does exist:
- **BPS consumer price index.** It reports rice's contribution to inflation each month. In September 2026, rice added 0.15 percentage points to annual inflation of 3.28% and 0.03 points to the monthly change (S8). Rice was also among the wholesale items rising year on year ("beras biasa", S9).
- **PIHPS (Bank Indonesia).** The case's G-K5 check used PIHPS daily retail prices for medium rice. Its terms do not allow us to republish the series. The case's own record gives retail +23.2% from December 2022 to February 2024 (S27); BPS wholesale rose 26.7% over the same window.
- **Bapanas Panel Harga** (panelharga.badanpangan.go.id). It has daily consumer prices by province. Its terms of use were not found; the site is a JavaScript app and showed no data terms.

### 2.2 Government price rules: the HET ceiling and the HPP floor

**HET retail ceiling (Rp/kg):**

| Region | Medium, Mar 2023 (S11) | Premium, Mar 2023 | Medium, Jun 2024 (S12) | Premium, Jun 2024 | Medium, Aug 2025 (S14) | Premium, Aug 2025 |
|---|---|---|---|---|---|---|
| Java, Lampung, South Sumatra | 10,900 | 13,900 | 12,500 | 14,900 | 13,500 | 14,900 (unchanged, [S]) |
| Bali, NTB, Sulawesi | 10,900 | 13,900 | 12,500 | 14,900 | 13,500 | unchanged ([S]) |
| Rest of Sumatra, NTT, Kalimantan | 11,500 | 14,400 | 13,100 | 15,400 | 14,000 | unchanged ([S]) |
| Maluku, Papua | 11,800 | 14,800 | 13,500 | 15,800 | 15,500 | unchanged ([S]) |

Where these figures come from:
- **March 2023** (S11): Bapanas Regulation 7/2023, signed 30 March and promulgated 31 March 2023. The table is an image in the annex; we read it by OCR.
- **June 2024** (S12): Regulation 5/2024, signed 3 June 2024.
- **August 2025** (S14): Head of Bapanas Decision 299/2025, signed 22 August 2025. Known from news only. The decision's own text was not found.
- **Premium ceiling unchanged in 2025**: from search snippets only (Bisnis/Fortune IDN). Jawapos (S14) did not mention premium.
- **A March 2024 "relaxation" to Rp 12,500** before Regulation 5/2024 is a headline only ([T], Kabar Bursa).
- **2026**: we found no change to the ceilings. A Republika headline of 30 September 2026 shows Bapanas still judging premium prices against the ceiling ([T]).

**HPP floor (Rp/kg):**

| Item | Until Apr 2024 | Jun 2024: Reg. 4/2024 (S13) | From 15 Jan 2025: Decision 2/2025 | Oct 2026 |
|---|---|---|---|---|
| GKP at the farm | 5,000 ([S]) | 6,000 | 6,500 ([S]) | 6,500, "any quality" (S15) |
| GKP at the mill | — | 6,100 | 6,700 ([S]) | — |
| GKG at the mill | — | 7,300 | 8,000 ([S]) | — |
| GKG at the Bulog warehouse | — | 7,400 | — | — |
| Rice at the Bulog warehouse | — | 11,000 | 12,000? (unresolved [S]) | — |

- Snippets say the HPP rose to Rp 6,000 on 3 April 2024 under a temporary decision. Regulation 4/2024 (3 June 2024) then fixed it.
- Decision 14/2025 dropped the quality-based price cuts, so Bulog pays Rp 6,500 for paddy of any quality ([S]). The Bulog chief confirmed the "any quality" price of Rp 6,500 in October 2026 (S15).
- The 2023 text (Regulation 6/2023) could not be downloaded: peraturan.go.id returned an HTML page.

**What stands out.** The September 2026 national mill-gate averages, before any retail margin, are above the retail ceilings for Java, Bali, NTB and Sulawesi:
- medium Rp 14,018 against a ceiling of 13,500;
- premium Rp 15,185 against a ceiling of 14,900.

This is our comparison of S7 with S12 and S14. Mill and retail averages cover different provinces and samples, so this is a signal, not proof, that the ceilings are not binding.

### 2.3 World prices and India's export rules

**World Bank Pink Sheet, monthly, $/t FOB (S1, S2):**

| | Jul 2023 | Aug 2023 | Jan 2024 | Sep 2024 | Oct 2024 | Oct 2025 | Mar 2026 | Jun 2026 | Sep 2026 |
|---|---|---|---|---|---|---|---|---|---|
| Thai 5% | 547 | 635 | 660 | 580 | 515 | 356 | 381 | 494 | 482 |
| Viet 5% | 502.8 | 541.2 | 625.5 | 540.5 | 529.8 | 365.6 | 345.8 | 391.3 | 418.5 |

Annual averages:
- Thai 5%: $553.7 (2023), $588.4 (2024), $407.8 (2025).
- Viet 5%: $523.7 (2023), $557.5 (2024), $380.0 (2025).
- Viet 5% peaked at $632.9 in December 2023.

All series run monthly from 1960 to September 2026 in the workbook, which was updated 2 October 2026 (S1).

**FAO All Rice Price Index.**
- August 2023: up 9.8% in a month to "a 15-year nominal high", "in the aftermath of a ban on Indica white rice exports by India" (S17).
- September 2026: up 1.4% "as Indica quotations rose amid weather concerns and seasonally tighter supplies" (S18).
- The index levels (2014–2016 = 100) were not retrieved; FAO's rice page shows no values.

**India's export rules, 2022–2026:**

| Date | Measure | Source |
|---|---|---|
| Sep 2022 | 20% export duty on non-basmati white rice; broken rice banned | [S] (Onmanorama, LiveLaw snippets) |
| 20 Jul 2023 | Non-basmati white rice (HS 1006 30 90) moved from "Free" to "Prohibited" (DGFT Notification 20/2023) | S19 for the date; notification number [S] |
| Aug 2023 | 20% duty on parboiled rice | not verified: no source fetched |
| 27 Sep 2024 | Parboiled rice duty cut from 20% to 10% | [S]; one report gives 22 Oct as the effective date |
| 28 Sep 2024 | Ban lifted, subject to an MEP of $490/t | S19 |
| 22 Oct 2024 | Parboiled rice and husked brown rice exempted from export duty | a headline link on S19's page; the date is [S] |
| 23 Oct 2024 | MEP removed: "lifted with immediate effect" | S19 |
| 2025 | Broken rice ban lifted, reportedly March 2025 | not verified |
| 2026 | No new restriction found. USDA (Oct 2026) expects India to export 23 Mt in 2026 and 24 Mt in 2027 | S20, S22 |

**What the ban did to world prices.**
- Thai 5% rose 16.1% in one month (July → August 2023) and 20.7% by January 2024 (S1).
- After India lifted its curbs, Thai 5% fell 46% from its peak to October 2025.
- FAO (S17): traders "hold-on to stocks, re-negotiate contracts or stop making price offers".
- Valera et al. (2024) (S24): "World rice prices rose substantially within the next four weeks after July 20, 2023". Their price transmission tests show exporters were hit hardest, and importers less.
- A 2024 trade-model paper in *Foods* puts the world welfare loss at $1.7 billion ([S]).

**2026.**
- Thai 5% rose 29.7% from March to June 2026 (S1).
- Reuters, 4 June 2026 (S21): export hub prices "climbed around 15% over the past month on rising production costs and fears of tighter supplies". It adds that India "is sitting on ample supplies".
- Brent crude reached $116.8/bbl in September 2026 (S2), which fits the fertiliser and diesel cost story.
- USDA, October 2026 (S20): Thai quotes fell $24 to $466/t on weak sales, Viet fell $8 to $415, and Indian quotes rose $10 to $384 "reflecting limited availability".

### 2.4 Neighbours' harvests and exports

**Milled rice production, 1,000 t (USDA, October 2026; S20):**

| | 2022/23 | 2023/24 | 2024/25 | 2025/26 | 2026/27 (Oct) | Change 23/24 vs 22/23 | Change 26/27 vs 25/26 |
|---|---|---|---|---|---|---|---|
| India | 135,755 | 137,825 | 150,184 | 154,024 | 147,000 | +1.5% | −4.6% |
| Thailand | 20,909 | 20,000 | 20,843 | 20,700 | 20,300 | −4.3% | −1.9% |
| Viet Nam | 27,140 | 27,200 | 26,850 | 26,200 | 26,100 | +0.2% | −0.4% |
| Myanmar (Burma) | 11,800 | 12,300 | 11,900 | 12,000 | 11,000 | +4.2% | −8.3% |
| Cambodia | 7,000 | 8,050 | 8,489 | 8,100 | 8,000 | +15.0% | −1.2% |
| Pakistan | 7,322 | 9,859 | 9,723 | 9,998 | 9,400 | +34.6% (flood recovery) | −6.0% |
| Indonesia | 33,900 | 33,020 | 34,100 | 33,800 | 33,600 | −2.6% | −0.6% |
| Philippines | 12,625 | 12,325 | 12,370 | 12,350 | 12,100 | −2.4% | −2.0% |
| World | 516,927 | 523,604 | 542,157 | 545,653 | 533,083 | +1.3% | −2.3% |

Two cautions. USDA's marketing years differ by country; for some rice countries the year starts in the second calendar year (S20 endnotes). And USDA's tables give no causes, so linking these changes to El Niño needs country reports.

**Exports by calendar year, 1,000 t (USDA trade years; S20):**

| | 2023 | 2024 | 2025 | 2026 (forecast) | 2027 (Oct forecast) |
|---|---|---|---|---|---|
| India | 17,716 | 17,888 | 21,665 | 23,000 | 24,000 |
| Thailand | 8,736 | 9,886 | 7,859 | 7,000 | 7,500 |
| Viet Nam | 8,225 | 9,035 | 8,063 | 8,100 | 8,100 |
| Pakistan | 4,523 | 6,492 | 4,525 | 4,600 | 4,800 |
| Cambodia | 3,225 | 3,700 | 3,775 | 3,200 | 3,600 |
| Myanmar | 1,584 | 2,746 | 2,526 | 2,300 | 2,100 |
| World trade | 54,050 | 60,105 | 59,533 | 59,643 | 61,400 |

**El Niño 2023.**
- The supply shock was mainly a policy one: India's ban. Harvests barely moved.
- Thailand is the only major exporter whose 2023/24 crop fell (−4.3%).
- Thai and Vietnamese exports rose in 2024, filling India's gap.
- FAO warned in September 2023 that the restrictions, "and if El Niño induces production constraints in other Asian exporters", could keep the 2024 recovery in trade modest (S17).

**El Niño 2026.** This time harvests are falling (USDA cuts above), but India has large stocks: 59.0 Mt at the end of 2025/26 and 57.0 Mt forecast for 2026/27 (S20).
- UkrAgroConsult, citing USDA FAS (14 October 2026): India had its weakest monsoon since 2009, with rainfall "approximately 15% below normal" (S22).
- Reuters (June 2026): Thailand and the Philippines plant their main crops in June–July, so dryness then matters (S21).
- USDA (October 2026) cut the Philippine, Pakistani and Russian crops this month (S20).
- Not checked: Myanmar's 2026 cut and Viet Nam's dry-season and saline-intrusion effects. Use the USDA GAIN country reports or FAO GIEWS.

**Where Indonesia's imports came from (BPS, net tonnes; S10):**

| Origin | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Thailand | 69,360.0 | 80,182.5 | 1,381,921.2 | 1,364,232.8 | 101,041.0 |
| Viet Nam | 65,692.9 | 81,828.0 | 1,147,705.3 | 1,248,245.0 | 41,328.0 |
| Myanmar | 3,790.0 | 3,830.0 | 141,204.0 | 831,379.0 | 206,444.0 |
| Pakistan | 52,479.0 | 84,407.0 | 309,309.7 | 803,844.7 | 49,373.0 |
| India | 215,386.5 | 178,533.6 | 69,715.7 | 246,587.9 | 52,501.0 |
| **Total** | 407,741.4 | 429,207.3 | 3,062,857.6 | 4,519,420.6 | 450,734.0 |
| CIF value, $ thousand | 183,801.8 | 202,042.2 | 1,789,023.9 | 2,710,255.3 | 217,245.0 |

Our arithmetic gives these unit values:
- $584/t in 2023;
- $600/t in 2024;
- $482/t in 2025.

Other notes on imports:
- **2023 and 2024.** USDA's GAIN report "El Nino Conditions Compel Indonesia to Import Additional 2 MMT of Rice" (2023) ties the 2023 jump to El Niño ([T]; the page refused our fetch).
- **2026.** We have no BPS figures by origin; the BPS trade API returned errors.
  - USDA (October 2026) cut its forecast of Indonesia's 2026 imports from 500 to 400 thousand tonnes, giving the reason "High import tariff continues to constrain buying" (S20).
  - In January 2026 Bapanas said no imports were needed ([T], Bisnis, 13 January 2026). The government even talked of exporting rice ([T], Jakarta Post, 8 January 2026).
- **Conflicting stock figures.** USDA puts Indonesia's ending stocks at 4.5 Mt for 2025/26 and 3.6 Mt for 2026/27 (S20). The government's 2026 food balance starts 2026 with 12.4 Mt and projects about 16 Mt at year-end (S16). The definitions clearly differ: the government's balance counts household and trader stocks and assumes consumption of 31.2 Mt, against USDA's 35.3 Mt. Show both, labelled.

### 2.5 The domestic part of a price change

**What this case already found** (S27). G-K5 fitted a model to 2018–2022 data. It explains retail prices (PIHPS) by the import-parity price and a domestic supply term:
- The fitted elasticity to the world price is 0.043.
- Only 2 of the 24 test months (2023–24) fell within ±10%.
- Across the split window (December 2022 → February 2024), retail rose 23.2%. The model gives the world price +1.3% and the domestic supply term +0.03%, which leaves +21.6% unexplained.

This fits the literature: the 2023–24 rise was mostly not a world price effect in any form a stable model can capture.

**What studies say:**
- **Fahmid et al. (2025)**, peer-reviewed, covering 2004–2024 (S23). They find "asymmetric price transmission—domestic prices respond more quickly to global price increases than decreases—and widening marketing margins". They also say import restrictions (2004–2014) protected farmer prices but "increased vulnerability to supply shocks".
- **Valera et al. (2024)**, *Global Food Security* (S24). Rice importers' domestic prices rose after India's ban, but less than exporters' prices.
- **World Bank.**
  - The December 2022 *Indonesia Economic Prospects* said Indonesian rice cost 28% more than in the Philippines and twice as much as in Viet Nam, Cambodia and Myanmar (S26). The government disputed this ([T], Tempo).
  - In September 2024 the World Bank said rice costs 20% more than on world markets and is consistently the highest in ASEAN. It blamed import restrictions, production costs and non-tariff trade rules (S25).
  - Conflict: Detik reports the 20% as a general food-price estimate, not a rice figure ([S]). Check the World Bank's own speech text.
- **Older work, not opened:**
  - Warr (2005, *Australian Journal of Agricultural and Resource Economics*): after the 1997–98 crisis, the domestic price was 31.7% above the import price ([S]).
  - Hidayat (2012, IPB thesis): the domestic market is integrated with the world market only "with very weak degree" ([S]).
  - CIPS commentary: Bulog's stockpiling kept prices up through a record harvest ([T]).

**The mechanism, in plain terms.**
- A world price change reaches Indonesian prices mainly when the government decides to import.
- When it does, Bulog imports, and it releases rice through SPHP sales and food aid.
- Otherwise the domestic price is set by the paddy floor (HPP), Bulog's procurement, the ceiling (HET) and the harvest.
- The details of the licensing route (Bulog's import assignment after inter-ministerial meetings, Trade Ministry permits) and the current import duty were not sourced in this pass. Do not state them on the page until they are checked.

**Implication for reporting rule R-K1.** A "world part" and a "domestic part" cannot be estimated, because G-K5 failed. Show them side by side instead:
- the world price converted to rupiah;
- the domestic wholesale and mill prices;
- the dated policy steps: HPP 2024 and 2025, HET 2023, 2024 and 2025, the 2023–24 import decisions and the 2025–26 no-import stance.

This is a suggestion for the case owner, not a finding.

### 2.6 What sources say now about 2026–27 (dated)

| Date | Source | Statement |
|---|---|---|
| Apr 2026 | World Bank, Commodity Markets Outlook (S3) | Thai 5%: $588 (2024), $408 (2025), $401 forecast for 2026, $413 forecast for 2027. The 2026 forecast is already below the Jan–Sep 2026 average of $439 (S1). The October 2026 outlook was not yet on the World Bank page on 26 October |
| 4 Jun 2026 | Reuters via Aaj English TV (S21) | Export hub prices up about 15% in a month. A trader said India "may introduce some sort of export curbs if we see problems with early part of the monsoon" |
| 1 Oct 2026 | BPS (S7, S8, S9) | Mill prices up 10.52% (premium) and 4.72% (medium) year on year. Rice added 0.15 points to inflation of 3.28% |
| 2 Oct 2026 | FAO (S18) | Rice index +1.4% in September 2026, on weather concerns and seasonally tighter supplies |
| 2 Oct 2026 | World Bank Pink Sheet (S2) | Thai 5% at $482 in September 2026 |
| Oct 2026 (~10 Oct) | USDA FAS (S20) | World 2026/27 output 533.1 Mt (−2.3%). India's exports cut for 2026 and 2027. Indonesia's 2026 imports cut to 0.4 Mt |
| 8 Oct 2026 | Bulog, via EmitenNews (S15) | Bulog stock peaked at 5.4 Mt in 2026, "the highest in history", built up partly against El Niño |
| 13 Oct 2026 | Fortune Indonesia (S16) | Bulog stock about 4.5 Mt on 7 October. Procurement 4.11 Mt by 8 October (102% of target). National stock projected at ~16 Mt at the end of 2026 |
| 14 Oct 2026 | UkrAgroConsult citing USDA FAS (S22) | India's crop −7 Mt. Its stocks let it keep exporting; curbs are possible if shortages worsen |
| 16 Oct 2026 | S&P Global | Indian rice prices could rise 10–15% in Q4 2026 ([S]; the page refused our fetch) |

We found no official Indonesian price forecast for 2027.

---

## 3. Data we could use

| Need | Dataset | Coverage | Access | Terms | Notes |
|---|---|---|---|---|---|
| World export prices | World Bank Pink Sheet, monthly workbook (S1) | Thai 5%, 25%, A1 and Viet 5%, 1960–Sep 2026 | `CMO-Historical-Data-Monthly.xlsx`, updated monthly (about the 2nd) | World Bank open data; licence believed to be CC BY 4.0, to confirm | Already used by G-K5 (`pink_sheet.parquet`) |
| World price index | FAO All Rice Price Index (FAO Rice Price Update) | 2014–16 = 100, monthly | FAO page has no data file; monthly PDF releases | FAO terms, usually CC BY-NC-SA 3.0 IGO (non-commercial is fine) | Levels not retrieved |
| Exporters' production, exports, stocks | USDA PSD / *Grain: World Markets and Trade* (S20) | Every country, by marketing year | Monthly PDF circular; the bulk `psd_rice_csv.zip` came back empty today; the PSD API needs a key (do not create one) | US public domain | Use the October 2026 vintage and record which vintage |
| Wholesale price | BPS WebAPI variable 295 (S4) | National, monthly, 2017–Sep 2026 | WebAPI with `BPS_API_KEY`, one call per year | BPS: free to use with attribution (to confirm) | Break in January 2021 |
| Mill-gate price by quality | BPS variable 500 (2014–2023), 2277 (2024–2025); monthly NTP release for 2026 (S5–S7) | National, monthly | WebAPI plus the press-release PDFs | As above | Quality classes change in 2024; survey change in 2026 |
| Rice in the CPI | BPS monthly inflation release (S8) | Monthly contribution | PDF | As above | No commodity price level found |
| Imports by origin | BPS static table 1043 (S10) | 2021–2025, tonnes and CIF value | WebAPI `view/model/statictable/.../id/1043` | As above | 2026: the BPS trade API (`dataexim`) returned errors |
| Retail price | PIHPS (Bank Indonesia) | Daily, from 2017 | Already fetched in the pipeline | "All rights reserved": use, cite, don't republish | G-K5 already handles this |
| Retail price | Bapanas Panel Harga | Daily, by province, medium/premium/SPHP | Website (JavaScript app) | Unknown: ask Bapanas | Could replace PIHPS on the page if open |
| Price rules | peraturan.go.id PDFs (S11–S13) | Regulations 7/2023, 5/2024, 4/2024 | Direct PDF | Public law | The 2025 decisions (299/2025, 2/2025, 14/2025) were not found; try JDIH Bapanas |
| Bulog stocks and procurement | News quoting Bulog and Bapanas (S15, S16) | Point figures | — | — | No time series found |
| Exchange rate | Already in the pipeline (`usd_idr.parquet`) | Monthly | — | — | Needed for import parity |

Local copies of today's files are in `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/rice-research/prices/`. They include the World Bank workbook and PDFs, the BPS JSON and release PDFs, the regulation PDFs, the USDA circular and the news HTML. The fetch scripts are in `.../rice-research/scripts/`. The scratchpad belongs to this session; copy anything worth keeping.

---

## 4. Open questions

1. **The BPS wholesale break in January 2021** (−14% in a month). Did the survey or sample change? Until BPS answers, compare levels only from 2021 on.
2. **Are the ceilings binding?** National mill-gate averages are above the Java ceilings in September 2026. Is this weak enforcement, a regional mix, or a sign that the ceiling will rise again? Also confirm that no 2026 decision changed the ceilings.
3. **The 2025 Bapanas decisions** (HET 299/2025; HPP 2/2025 and 14/2025): get the texts. The HPP for rice at Bulog's warehouse is unresolved: Rp 11,000 or 12,000.
4. **Imports in 2026.** We need BPS monthly imports by origin (HS 1006). USDA blames a "high import tariff", while Bapanas says no imports were needed. Which is it, and what came in?
5. **Two stock figures.** USDA has 4.5 Mt for the end of 2025/26; the government has 12.4 Mt at the start of 2026. Which do we show, and how do we explain the gap?
6. **FAO index levels** for 2018–2026, from the monthly Rice Price Update PDFs.
7. **India's next move.** No 2026 curb was found. Watch DGFT notifications through the kharif harvest; S&P (16 October 2026) expects Indian prices up 10–15% in Q4.
8. **El Niño attribution for neighbours.** USDA gives numbers, not causes. Pull the USDA GAIN reports for Thailand, Viet Nam and Myanmar for 2023 and 2026, or the FAO GIEWS briefs, to say what El Niño did.
9. **The World Bank's "20%".** Is it rice-specific (Kontan) or a general food figure (Detik)? Read the speech or report.
10. **R-K1 without a model.** Is a side-by-side view (world price in rupiah, domestic prices, dated policy steps) acceptable to the owner as the replacement for the failed split?
11. **Unverified dates.** Confirm the 2022–2025 Indian duty dates (parboiled duty from August 2023; the cut to nil on 22 October 2024 or 27 September 2024; the broken rice ban lifted in 2025) against DGFT and Ministry of Finance notifications.

---

## 5. Sources and verbatim quotes

Each entry gives publisher, title, date, URL and tag, then the exact quote. Quotes from PDFs have their whitespace normalised.

**S1** [V] World Bank, *World Bank Commodity Price Data (The Pink Sheet)*, monthly workbook, updated 2 October 2026.
URL: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
- Sheet "Monthly Prices": "Updated on October 02, 2026".
- Column headers: "Rice, Thai 5% " ($/mt) and "Rice, Viet Namese 5%" ($/mt).
- Cells: 2023M07 = 547, 2023M08 = 635, 2024M01 = 660, 2025M10 = 356, 2026M03 = 381, 2026M06 = 494, 2026M09 = 482.
- Viet 5%: 2023M12 = 632.9, 2026M09 = 418.5.

**S2** [V] World Bank, *Pink Sheet*, October 2026 (dated 2 October 2026).
URL: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Pink-Sheet-October-2026.pdf
- "Rice, Thailand 5% $/mt b/ 553.7 588.4 407.8 380.3 382.7 399.3 445.7 473.3 467.0 471.0 482.0"
- "Rice, Vietnam 5% $/mt 523.7 557.5 380.0 373.6 359.1 348.7 373.5 408.5 396.1 410.9 418.5"
- "Crude oil, Brent $/bbl a/ 82.6 80.7 69.0 69.0 63.7 80.5 104.4 97.1 83.4 90.9 116.8"
- Columns: annual 2023, 2024, 2025; quarters Q3-25, Q4-25, Q1-26, Q2-26, Q3-26; months July, August, September 2026.
- Definition: "Rice (Thailand), 5% broken, white rice (WR), milled, indicative price based on weekly surveys of export transactions, government standard, f.o.b. Bangkok."

**S3** [V] World Bank, *Commodity Markets Outlook*, April 2026, Table 1.
URL: https://thedocs.worldbank.org/en/doc/f3138644a1e8e2bb631399ae11d6c408-0050012026/related/CMO-April-2026-Forecasts.pdf
- "Rice, Thailand, 5% $/mt 588 408 401 413 -1.7 3.0 0 4"
- Columns: 2024, 2025, 2026f, 2027f; % change 2026f and 2027f; difference from the October 2025 forecasts.

**S4** [V] BPS WebAPI variable 295, "Rata-rata Harga Beras di Tingkat Perdagangan Besar (Grosir) Indonesia", last update 2026-10-01.
URL: `https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/295/th/{118..126}/key/<KEY>/`
- Note: "Rata-rata harga beras adalah rata-rata harga beras per kilogram di tingkat pedagang besar (dalam satuan rupiah)"
- Cells: 2020 Desember = 12184.52; 2021 Januari = 10474; 2022 Desember = 11363; 2024 Februari = 14397; 2025 September = 14290; 2026 September = 14992.
- Tahunan: 2023 = 12465.72, 2024 = 13717, 2025 = 13975.

**S5** [V] BPS WebAPI variable 500, "Rata-Rata Harga Beras Bulanan di Tingkat Penggilingan Menurut Kualitas", last update 2024-10-16.
Same URL pattern, var 500.
- Cells: Medium 2022 Desember = 10371; Premium 2022 Desember = 10954; Medium 2023 September = 12685.

**S6** [V] BPS WebAPI variable 2277, the same title with a trailing "_", last update 2026-01-05.
- Note: "Mulai Januari 2024 menggunakan Peraturan Badan Pangan Nasional No. 2 Tahun 2023 dengan 4 kualitas"
- Cells: Medium 2024 Februari = 14162; Premium 2024 Februari = 14525.

**S7** [V] BPS, Berita Resmi Statistik No. 96/10/Th. XXIX, "Perkembangan Nilai Tukar Petani Bulan September 2026", 1 October 2026 (brs_id 171095, from the WebAPI press-release list).
- "Pada September 2026, rata-rata harga beras kualitas premium di penggilingan sebesar Rp15.185 per kg, naik sebesar 0,81 persen dibandingkan bulan sebelumnya, sedangkan beras kualitas medium di penggilingan sebesar Rp14.018 per kg atau naik sebesar 0,87 persen."
- "Dibandingkan dengan September 2025, rata-rata harga beras di penggilingan pada September 2026 untuk kualitas premium dan medium masing-masing naik sebesar 10,52 persen dan 4,72 persen."
- "Mulai tahun 2026, Survei Harga Produsen Beras di Penggilingan (SHPBG) dihentikan dan pengumpulan data harga beras diintegrasikan ke dalam Survei Harga Produsen (SHP)."

**S8** [V] BPS, BRS No. 94/10/Th. XXIX, "Perkembangan Indeks Harga Konsumen September 2026", 1 October 2026 (brs_id 170312).
- Press-release title in the BPS API list: "Inflasi year-on-year (y-on-y) pada September 2026 sebesar 3,28 persen."
- "beras sebesar 0,15 persen" (y-on-y contribution, in the food group paragraph)
- "beras sebesar 0,03 persen" (m-to-m)

**S9** [V] BPS, BRS No. 95/10/Th. XXIX, "Perkembangan Indeks Harga Perdagangan Besar", 1 October 2026 (brs_id 168713).
- "Beberapa komoditas yang mengalami kenaikan harga tahun ke tahun (y-on-y) pada September 2026 antara lain: solar industri, elpiji non subsidi, beras biasa, minyak pelumas, dan solar transportasi."

**S10** [V] BPS static table 1043, "Impor Beras Menurut Negara Asal Utama, 2021-2025", updated 2026-08-05.
WebAPI: `view/model/statictable/lang/ind/domain/0000/id/1043`
- "Jumlah | 407.741,4 | 429.207,3 | 3.062.857,6 | 4.519.420,6 | 450.734,0"
- "Thailand | 69.360,0 | 80.182,5 | 1.381.921,2 | 1.364.232,8 | 101.041,0"
- "Myanmar | 3.790,0 | 3.830,0 | 141.204,0 | 831.379,0 | 206.444,0"
- Cell separators were added by our HTML-to-text step.

**S11** [V, OCR] Peraturan Badan Pangan Nasional No. 7/2023, *Harga Eceran Tertinggi Beras*. Signed "pada tanggal 30 Maret 2023"; promulgated 31 March 2023.
URL: https://peraturan.go.id/files/peraturan-bapanas-no-7-tahun-2023.pdf
- The annex table is an image. OCR of page 5 reads row 1 "10.900 13.900", row 2 "11.500 14.400", rows 7–8 "11.800 14.800".
- Check by eye before quoting.

**S12** [V] Peraturan Badan Pangan Nasional No. 5/2024, amending 7/2023. "Ditetapkan di Jakarta pada tanggal 3 Juni 2024".
URL: https://peraturan.go.id/files/peraturan-bapanas-no-5-tahun-2024.pdf
- Annex rows: "Kalimantan 13.100 15.400"; "Maluku 13.500 15.800".
- Row 1 wraps over three lines: "Jawa, Lampung dan", then "1 12.500 14.900", then "Sumatera Selatan".

**S13** [V] Peraturan Badan Pangan Nasional No. 4/2024, amending 6/2023 (HPP and quality-based price cuts). "Ditetapkan di Jakarta pada tanggal 3 Juni 2024".
URL: https://peraturan.go.id/files/peraturan-bapanas-no-4-tahun-2024.pdf
- "Gabah Kering Panen Maks 25 Maks 10 6.000", with "(GKP) di Petani" on the next line.
- "Gabah Kering Panen Maks 25 Maks 10 6.100", with "(GKP) di Penggilingan" on the next line.
- The rice row "95 14 20 2 11.000" sits between "Beras di gudang" and "Perum BULOG".

**S14** [F] Jawa Pos, "Bapanas resmi naikkan HET beras medium jadi Rp 13.500/kg", 28 August 2025.
URL: https://www.jawapos.com/bisnis/2508270441/bapanas-resmi-naikkan-het-beras-medium-jadi-rp-13500kg
- "Keputusan Kepala Badan Pangan Nasional Republik Indonesia Nomor 299 Tahun 2025 tanggal 22 Agustus 2025"
- "Dalam keputusan itu telah ditetapkan HET beras medium di wilayah Jawa, Lampung, dan Sumatera Selatan sebesar Rp 13.500/kg."
- "Sedangkan untuk di wilayah Papua dan Maluku HET beras medium ditetapkan sebesar Rp 15.500/kg."

**S15** [V] EmitenNews, "Stok Beras Bulog 2026 Capai 5,4 Juta Ton, Tertinggi Sepanjang Sejarah". Event of Thursday 8 October 2026; the article date is not in the metadata.
URL: https://emitennews.com/news/stok-beras-bulog-2026-capai-54-juta-ton-tertinggi-sepanjang-sejarah
- "“Alhamdulillah, pada tahun ini, kami laporkan puncaknya stok Bulog itu adalah 5,4 juta ton. Tertinggi sepanjang sejarah Indonesia merdeka,”"
- "Stok beras tersebut merupakan langkah antisipasi Bulog untuk menghadapi kondisi iklim, seperti fenomena El Nino, dan krisis iklim lainnya."
- "“Perum Bulog menyerap gabah petani dengan kondisi any quality harganya adalah Rp6.500,” ucap Rizal."

**S16** [V] Fortune Indonesia, "Proyeksi Stok Beras RI, Bisa 16 Juta Ton pada Akhir 2026", 13 October 2026.
URL: https://www.fortuneidn.com/news/proyeksi-stok-beras-ri-16-juta-ton-pada-akhir-2026-d7w02-00-lflgw-9ymqvd
- "Stok beras Bulog per 7 Oktober 2026 mencapai sekitar 4,5 juta ton, mencakup Cadangan Pangan Pemerintah (CPP) dan persediaan komersial."
- "Pada 2026, stok awal beras diperkirakan sebesar 12,4 juta ton, dengan produksi 34,7 juta ton dan kebutuhan konsumsi sekitar 31,2 juta ton."
- "Hingga 8 Oktober 2026, realisasi penyerapan mencapai 4,11 juta ton atau sekitar 102 persen dari target sebesar 4 juta ton pada 2026."

**S17** [F] FAO Newsroom, "FAO Food Price Index declines in August", 8 September 2023.
URL: https://www.fao.org/newsroom/detail/fao-food-price-index-declines-in-august/en
- "In stark contrast, the FAO All Rice Price Index rose by 9.8 percent from July to reach a 15-year nominal high, reflecting trade disruptions in the aftermath of a ban on Indica white rice exports by India, the world's largest rice exporter."
- "Uncertainty about the ban's duration and concerns over export restrictions caused supply-chain actors to hold-on to stocks, re-negotiate contracts or stop making price offers, thereby limiting most trade to small volumes and previously concluded sales."
- "…if protracted and if El Niño induces production constraints in other Asian exporters, they could keep the predicted recovery in 2024 trade in rice modest, FAO said."

**S18** [F] FAO, *FAO Food Price Index*, release of 2 October 2026.
URL: https://www.fao.org/worldfoodsituation/foodpricesindex/en/
- "The FAO All Rice Price Index increased by 1.4 percent in September 2026, as Indica quotations rose amid weather concerns and seasonally tighter supplies."
- The page changes monthly; archive it.

**S19** [V] Deccan Herald (agency report), "Government lifts curb on non-basmati white rice exports, removes floor price", 23 October 2024.
URL: https://www.deccanherald.com/amp/story/india%2Fgovernment-lifts-curb-on-non-basmati-white-rice-exports-removes-floor-price-3245381
- "New Delhi: The Centre on Wednesday removed the minimum export price (MEP) of $490 per tonne on non-basmati white rice."
- `"The requirement of MEP for the export of non-basmati white rice has been lifted with immediate effect," the Directorate General of Foreign Trade (DGFT) said in a notification.`
- "On September 28, the government withdrew the blanket ban on overseas shipments of non-basmati white rice and imposed the floor price."
- "The government had imposed a ban on non-basmati rice exports on July 20, 2023."

**S20** [V] USDA Foreign Agricultural Service, *Grain: World Markets and Trade*, October 2026.
URL: https://apps.fas.usda.gov/psdonline/circulars/grain.pdf
- "Global rice production is forecast down compared to the prior month reflecting reductions to the Philippines, Pakistan, and Russia."
- "Global trade is revised down this month, and no longer a record, on weaker exports from India amid rising prices."
- "Thai quotes dropped $24 to $466/ton on weak sales to major markets."
- "Vietnamese quotes decreased by $8 to $415/ton reflecting weaker demand, particularly from the Philippines, its leading export market."
- "Indian quotes continue to increase, rising $10 to $384/ton reflecting limited availability."
- Trade changes in 2026: the row reads "Indonesia Imports 500 400 -100". Its reason wraps over two lines: "High import tariff continues to" and "constrain buying".
- Tables "World Rice Trade" (p. 21) and "World Rice Production, Consumption, and Stocks" (p. 22). For example, India milled production "135,755 137,825 150,184 154,024 147,000 147,000" and the world total "516,927 523,604 542,157 545,653 533,852 533,083".
- "TY=Trade Year, see Endnotes. Note about dates: 2016/17 is calendar year 2017, 2017/18 is calendar year 2018, and so on."

**S21** [V] Reuters, republished by Aaj English TV: "Hot weather hurts Asian crops as powerful El Nino takes shape", 4 June 2026.
URL: https://english.aaj.tv/news/330459855
- "Rice prices at major Southeast Asian export hubs have climbed around 15% over the past month on rising production costs and fears of tighter supplies."
- "El Niño-driven dryness is a double blow for farmers already grappling with fertiliser and diesel shortages caused by the Iran war."
- "Rice prices are edging up even though India, which accounts for 40% of global exports, is sitting on ample supplies after years of near-record harvests."
- "Thailand and the Philippines plant their main rice crops in June-July, while Vietnam and Indonesia are now sowing their second-season crops."

**S22** [V] UkrAgroConsult, "India's rice production to decline by 7 mln tons amid weakest monsoon in nearly 20 years", 14 October 2026. It cites USDA FAS.
URL: https://ukragroconsult.com/en/news/indias-rice-production-to-decline-by-7-mln-tons-amid-weakest-monsoon-in-nearly-20-years/
- "In 2026, rainfall was approximately 15% below normal due to the impact of El Niño."
- "However, substantial government stocks are currently allowing the country to maintain export shipments."

**S23** [V] Fahmid, I. M., Fahmid, M. M. and Badrani, A. G., "Impact of Indonesian Rice Policy: Production, Price, Import and Farmer's Welfare (2004-2024)", *Jurnal Sosial Ekonomi Pertanian* 21(3): 65–87, published 10 December 2025.
URL: https://journal.unhas.ac.id/index.php/jsep/article/view/48040
- "The study also identified asymmetric price transmission—domestic prices respond more quickly to global price increases than decreases—and widening marketing margins."

**S24** [V] Valera, H. G. A., Mishra, A. K., Pede, V. O., Yamano, T. and Dawe, D. (2024), "Domestic and international impacts of rice export restrictions: The recent case of Indian non-basmati rice", *Global Food Security* 41. The DOI 10.1016/j.gfs.2024.100754 comes from a snippet; verify it.
URL: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11215516/
- "The findings suggest that export restrictions are not a sufficient condition to lower domestic prices."
- "Rice exporters appear to be the most susceptible as domestic prices increase in these countries."
- "World rice prices rose substantially within the next four weeks after July 20, 2023, when India restricted non-basmati (non-parboiled) rice exports."

**S25** [V] Kontan, "Bank Dunia: Harga Beras Indonesia Lebih Tinggi 20% dari Harga di Pasar Global", 20 September 2024.
URL: https://nasional.kontan.co.id/news/bank-dunia-harga-beras-indonesia-lebih-tinggi-20-dari-harga-di-pasar-global
- "Bank Dunia mengungkapkan harga beras di Indonesia 20% lebih tinggi daripada harga beras di pasar global. Bahkan saat ini harga beras dalam negeri konsisten tertinggi di kawasan ASEAN."
- "…kebijakan pemerintah terkait pembatasan impor dan kenaikan biaya produksi hingga pengetatan tata niaga melalui non tarif."

**S26** [V] Katadata Insights, "World Bank Concerns about Rice Prices in Indonesia", 21 December 2022. It reports on the World Bank's *Indonesia Economic Prospects*, December 2022.
URL: https://dinsights.katadata.co.id/read/2022/12/21/heres-why-indonesias-rice-price-most-expensive-in-southeast-asia
- "The global lender said Indonesia's rice is 28 percent more expensive than that of the Philippines and twice as expensive as Vietnam, Cambodia, and Myanmar."

**S27** [V] openstudy.id, El Niño and rice case, check G-K5, `demo-lab/cases/el-nino-rice/web/src/data/checks.json`.
- Values: `"elasticity_parity": 0.0431`; `"months_within_band": 2` of `"test_months": 24`.
- Split: `"actual_pct": 23.2`, `"world_pct": 1.28`, `"domestic_pct": 0.03`, `"unexplained_pct": 21.6`.

**Headlines and snippets only ([T] or [S]; open them before using):**
- FAS GAIN, "Indonesia: El Nino Conditions Compel Indonesia to Import Additional 2 MMT of Rice" (2023). https://fas.usda.gov/data/indonesia-el-nino-conditions-compel-indonesia-import-additional-2-mmt-rice (refused our fetch).
- Bisnis, "Tok! Aturan Terbit, HPP Gabah Naik Rp500 per Kg Mulai 15 Januari", 13 January 2025. https://ekonomi.bisnis.com/read/20250113/12/1831012/tok-aturan-terbit-hpp-gabah-naik-rp500-per-kg-mulai-15-januari (refused our fetch).
- Bisnis, "Stok Beras Bulog Capai 3,36 Juta Ton, Bapanas Pastikan Tak Perlu Impor", 13 January 2026. https://ekonomi.bisnis.com/read/20260113/12/1943924/stok-beras-bulog-capai-336-juta-ton-bapanas-pastikan-tak-perlu-impor
- The Jakarta Post, "Indonesia sets sights on rice exports this year", 8 January 2026. https://www.thejakartapost.com/business/2026/01/08/indonesia-sets-sights-on-rice-exports-this-year.html
- Kabar Bursa, "Relaksasi HET diterapkan ke beras medium jadi Rp12.500/kg". https://www.kabarbursa.com/market-hari-ini/relaksasi-het-diterapkan-ke-beras-medium-jadi-rp12-500-kg
- Republika, "Bapanas klaim harga beras premium di PIBC masih wajar", 30 September 2026. https://ekonomi.republika.co.id/berita/tm6990349/bapanas-klaim-harga-beras-premium-di-pibc-masih-wajar
- S&P Global, "India rice export opportunities in focus amid El Niño concerns as BIRC 2026 approaches", 16 October 2026. https://www.spglobal.com/energy/en/news-research/latest-news/agriculture/101626-india-rice-export-opportunities-in-focus-amid-el-nio-concerns-as-birc-2026-approaches (refused our fetch; the snippet says Indian rice prices could rise 10–15% in Q4 2026).
- LiveLaw, "DGFT Amends Export Policy Of Non-Basmati White Rice" (Notification 20/2023, 20 July 2023). https://livelaw.in/tax-cases/dgft-amends-export-policy-non-basmati-white-rice-235904
- *Foods* (2024), "Bilateral Trade Welfare Impacts of India's Export Ban of Non-Basmati Rice Using the Global Partial Equilibrium Simulation Model (GSIM)". https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11482592/ (snippet: a global net welfare loss of USD 1.7 billion).
- Tempo, "Govt Differs World Bank Report, Claiming Indonesia's Rice is ASEAN's 2nd Cheapest". https://en.tempo.co/amp/1670682/govt-differs-world-bank-report-claiming-indonesias-rice-is-aseans-2nd-cheapest
- CIPS, "A record harvest, so why aren't rice prices falling". https://www.cips-indonesia.org/post/a-record-harvest-so-why-aren-t-rice-prices-falling
- Warr (2005), AJARE. https://ageconsearch.umn.edu/record/118588/files/j.1467-8489.2005.00312.x.pdf (snippet: domestic price 31.7% above the c.i.f. import price).
- Hidayat (2012), IPB thesis. https://repository.ipb.ac.id/handle/123456789/58754
