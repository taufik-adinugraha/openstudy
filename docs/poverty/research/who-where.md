# Who and where: research for the poverty revamp (questions 3, 5 and 6)

Track "who-where", researched 29 October 2026, for the rebuild of `cases/poverty-map` (/poverty/). It covers
question 3 (where the poor are), question 5 (who is poor), question 6 (how many live just above the line) and the
related welfare outcomes by regency (human development, stunting, electricity). The sibling report
`docs/poverty/research/measurement.md` covers how the line is set, the World Bank's lines and the long series; this
report points to it instead of repeating it.

How to read this file:

- Every outside figure has a source number (S1, S2 …). Section 6 lists each source with its URL, the file saved in
  the scratch folder and the exact quotes. Quotes keep the source's language and spelling, typos included (*sic*).
- Tags: **[V]** copied from a saved copy and confirmed by the check script; **[S]** a search snippet only;
  **[T]** a headline only. Nothing here rests on a fetch summary ([F]).
- Check script: `scripts/check_quotes.py` in the scratch folder
  `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/who-where/`.
  Result on this file: **243 [V] quotes, 243 passed, 0 failed**; 3 [S] snippets (section 6 ends with the run).
  The scratch folder belongs to this session and may be cleared; the URLs in section 6 let anyone re-fetch. BPS PDF
  links carry short-lived tokens, so re-fetch them through the WebAPI publication and press-release lists.
- The BPS key sits in `REPO/.env` as `BPS_API_KEY` and appears below only as `{KEY}`. No saved file contains it
  (checked by script).
- Blind rule kept: no trend, ranking, share, correlation or model score was computed. Every number below is a
  published figure, a count of rows returned by an API probe, or a record this repo already published.
- "Regency" means kabupaten/kota (514 of them). "The line" means BPS's poverty line (garis kemiskinan, GK).

---

## Summary: the answers first

1. **Where.** Most poor people live where poverty rates are moderate, and the highest rates are where few poor people
   live. In March 2026 Maluku–Papua had the highest rate (18.06%) but 1.44 million poor; Java had 7.60% and 12.02
   million of the 22.93 million poor (S9). Regency figures exist for all 514 regencies every March 2016–2025, and back
   to 2004 for the regencies that existed then (415 in 2004, 497 in 2010). The old case used only 2016–2025, the first
   page of BPS's paginated year list.
2. **Papua's new provinces.** Four provinces were created by law in 2022. BPS publishes province figures for them only
   from 2024 (S1). Its regency table is re-keyed to the new province codes for every year. BPS and the home affairs
   ministry (Kemendagri) use different two-digit codes for all six Papua provinces (S2, S38), so a join on codes
   silently mixes provinces.
3. **Regency numbers are softer than they look.** BPS publishes no standard error for a regency's rate. Each year's
   regency line is tied to last year's line and to the province's change (S17). Regency weights come from 2015-based
   projections (S17). Before 2015 the regency series used other survey designs: the 2014 figures pool four quarters and
   represent September (S18).
4. **Who (March 2025 households, S16).** Poor households are larger (4.72 against 3.73 people) and their heads have
   less schooling (6.73 against 9.03 years; 62.72% primary school or less). 45.67% of poor households live mainly off
   farming (63.04% in rural areas), and 62.29% of poor heads work informally. Households headed by women are less often
   poor (6.01% against 6.92% of households), but children in them are more often poor (S19). Children: 11.80% poor in
   2022 (S19).
5. **Village or city depends on the line.** On BPS's line most poor people are rural: 12.10 million against 10.83
   million urban in March 2026 (S9). On the World Bank's international lines a slight majority was urban by 2022 (S25).
6. **Just above the line.** BPS put 24.42% of people (68.51 million) between 1.0 and 1.5 times the line in September
   2024 (S8). It reported 24.23% for 2024 against 20.56% in 2019 (S21). For children, a line 20% higher nearly doubles
   the count: 21.06% against 11.80% in 2022 (S19). No published figure for the whole population at 1.1 or 1.2 times the
   line was found; section 3 proposes a calibrated method using the World Bank's PIP.
7. **Rice.** Rice is the single largest item in the line: 20.52% of the urban line and 24.60% of the rural line in
   March 2026 (S9), against 25.45% and 32.81% in March 2011 (S22). Food is 74.70% of the line (S9). The studies found
   all point the same way: most households buy more rice than they grow, so higher rice prices raise poverty; how much
   depends on the model (S26, S27). One estimate: a 20% rice price rise adds 1.36 points to the headcount (S26).
8. **Related outcomes.** SSGI 2024 gives stunting for all 514 regencies with 95% intervals: 19.8% nationally, 29.8% in
   the poorest asset fifth against 12.1% in the richest (S32, S33). For the human development index, use BPS variable
   2205 (2020–2025, new life-expectancy basis), not 413 (old basis, to 2024). Electricity: BPS variable 2832, households
   using electricity by regency, 2020–2025; the night-lights case already uses it (S42).
9. **Licences.** BPS's website content may be reused, commercially or not, with citation (S20). BPS books forbid only
   commercial reproduction without permission (S16). BPS's API is free for non-commercial use, and every view must say
   so (S43). The World Bank Poverty Assessment allows non-commercial reproduction with attribution (S25). SMERU is CC
   BY-NC 4.0 and link-only for its PDFs (S36). Kemenkes states no licence.
10. **Owner's decisions** are at the end (section 7). The biggest: which March anchors the page, whether to show the
    pre-2015 regency series, whether to accept the PIP method for the near-poor, and how the "find your regency" tool
    labels a change.

---

## 1. What is known

### 1.1 Where the poor are (question 3)

**Rate and count point to different places, in BPS's own words.** The March 2026 release says the highest rate is in
Maluku and Papua (18.06%), the lowest in Kalimantan (4.94%), "but by number, most of the poor are still in Java
(12.02 million people)" (S9, [V]). The island table gives Maluku–Papua 1.44 million poor and Indonesia 22.93 million
(S9). The same sentence appears in September 2025 (18.22%; 12.32 million in Java) and March 2025 (18.90%; 12.56
million) (S10, S11).

**Provinces.** In March 2026 the two highest provincial rates were Papua Tengah (30.41%) and Papua Pegunungan (26.34%)
(S9, table 8, [V] rows). These provinces exist in BPS's figures only from 2024 (see "Papua's new provinces" below).

**Regencies.** BPS's 2025 regency book (DIKK 2025, S17):
- "245 of 514 regencies have a poverty rate below the national figure" and "269 of 514 … above it" (S17, [V]).
- Its figure 1 names the lowest and highest regency on each island ([V], figure labels and table rows):

  | Island | Highest rate | Lowest rate |
  |---|---|---|
  | Sumatra | Nias Barat 22.47% | Kota Sawahlunto 2.72% |
  | Java | Sampang 20.61% | Kota Depok 2.31% |
  | Kalimantan | Melawi 10.51% | Kota Balikpapan 1.97% |
  | Sulawesi | Boalemo 16.37% | Kota Kendari 4.18% |
  | Bali–Nusa Tenggara | Sumba Tengah 29.23% | Badung 1.90% |
  | Maluku–Papua | Supiori 42.56% | Kota Ternate 3.34% |
- Table 2.1 rows show the two stories side by side ([V] rows):
  - Supiori: 9.47 thousand poor at 42.56%.
  - Sampang: 213.98 thousand at 20.61%.
  - Kabupaten Bogor: 401.86 thousand at 6.26%.
  - Malang: 235.63 thousand at 8.78%. Jember: 216.76 thousand at 8.67%.

**The World Bank's view (international lines, 2022, S25).** Java–Bali and Sumatera "hold 76 percent of Indonesia's
poor in 2022", while the lagging regions (Nusa Tenggara, Maluku–Papua) "were home to only 12 percent of the poor"
([V]). The report adds that extreme poverty has become more concentrated in those regions.

**Rates in different places are measured against different lines.** BPS sets its line for each province, separately
for urban and rural areas, and derives one for each regency. The World Bank argues that this "erodes comparability,
especially between provinces and when comparing urban to rural areas" ([V], S25). It also says the lines in Eastern
Indonesia rose faster than elsewhere, "obscuring the convergence of these regions" ([V], S25). This repo's old case
recorded that in 2025 the regency lines ran from Rp344,125 to Rp1,253,343 a month (3.64 times), with a median spread
of 1.62 times inside a province (S39, [V]). A regency's rate is therefore "the share below its own local line".

**How much of the regency spread is between provinces.** The old case's records put the between-province share of
the 2025 regency variance at 0.7155 (S39, [V]). Only 2025 was published.

**Below the regency.** SMERU states that BPS's poverty data "at best provides reliable data down to the kota /
kabupaten (city/district) level" ([V], S36). SMERU built village-level poverty maps for 2000, 2010 and 2015 (the 2015
map uses 65 provincial urban/rural models) under CC BY-NC 4.0 (S36). The old case's own kecamatan map was not
published because its deciding check failed (REPO `cases/poverty-map/web/src/data/operational.json`).

**Papua's new provinces.**
- Laws: Papua Selatan, Papua Tengah and Papua Pegunungan by UU 14, 15 and 16 of 2022 (25 July 2022); Papua Barat
  Daya by UU 29 of 2022 (8 December 2022) (S38, [V]).
- BPS's province tables: "Figures for Papua Barat and Papua before 2024 are the provinces' figures before the new
  autonomous regions were split off" ([V], S1). So a province series for "Papua" before 2024 covers what are now
  four provinces, and "Papua Barat" covers two.
- BPS's regency table (variable 621) lists every regency under its current province code in every year, 2004
  included (probes p05, p06). Codes: 91 Papua Barat, 92 Papua Barat Daya, 94 Papua, 95 Papua Selatan, 96 Papua
  Tengah, 97 Papua Pegunungan (S2, [V]).
- Kemendagri's codes differ for all six: 91 Papua, 92 Papua Barat, 93 Papua Selatan, 94 Papua Tengah, 95 Papua
  Pegunungan, 96 Papua Barat Daya (S38, [V]). Code 94 means Papua to BPS and Papua Tengah to Kemendagri.
- The regencies BPS lists under each Papua code (7, 6, 9, 4, 8 and 8) match the counts in Kemendagri's table for the
  same provinces (probe p05 against S38).
- The DIKK confirms 514 regencies in 38 provinces "since 2024" (S17, [V]); its sentence drops a word ("Provinsi
  Selatan", *sic*, for Papua Selatan).
- The old case reconciled the 2020 boundary file to BPS: 488 regencies matched on code, "26 are recoded by name",
  mostly "the Papua splits, 91xx/94xx → 92xx and 95xx–97xx" (S39, [V]).

**How BPS builds a regency figure (DIKK 2025, S17).** The province method cannot be used for regencies because of
"limited samples for the reference population at regency level" and because regency estimates "cannot be split into
urban and rural" ([V]). BPS instead:
1. inflates last year's regency line by regency inflation, scaled by the province's ratio of line growth to inflation;
2. sets a provisional rate by "multiplying the province's P0 growth from t−1 to t by the regency's P0 in t−1" ([V]);
3. "sets the line where the provisional line and the provisional P0 meet" ([V]);
4. computes the FGT measures (P0, P1, P2) at that line.
Each regency's figure is therefore anchored to its own past and to its province's change. The old case found the 2024
rate predicts the 2025 rate with R² 0.978 (S39); part of that persistence is built in by this method.

**The long regency series.** BPS has published regency figures "since 2002" (S17, [V]). Earlier regency figures came
from the Susenas core survey (the 2008 figures from the consumption module) ([V], S18). From 2011 the consumption
survey ran every quarter, with about 75,000 households a quarter ([V], S18). The 2014 figures pooled the
first three quarters of 2014 and the fourth of 2013, about 300,000 households, adjusted "to represent conditions in
September 2014" ([V], S18). From 2015 the regency figures come from the March survey. In 2015 Nduga had no survey and
"uses the 2014 figure" ([V], S1). The sibling report covers the national breaks (measurement.md §1.8).

### 1.2 Who is poor (question 5)

**Households, March 2025 (BPS, *Penghitungan dan Analisis Kemiskinan Makro di Indonesia 2025*, S16, chapter 4).**

| Characteristic | Poor households | Non-poor households | Where in S16 |
|---|---|---|---|
| Average household size | 4.72 | 3.73 | executive summary and table 4.1 ([V]) |
| Share headed by a woman | 10.49% | 11.99% | table 4.1 ([V]) |
| Head's average age | 50.40 years | 50.13 years | section 4.1 ([V]) |
| Head's average schooling | 6.73 years | 9.03 years | section 4.1 ([V]) |
| Head finished primary school or less | 62.72% | — | chapter 4 summary ([V]) |
| Head cannot read or write | 7.72% | 2.92% | section 4.2 ([V]) |
| Main income from farming | 45.67% (rural 63.04%, urban 25.90%) | 29.32% | section 4.3 and table 4.5 ([V]) |
| Head works informally | 62.29% | — (40.52% of non-poor heads work formally) | section 4.3 ([V]) |
| Floor space under 7.2 m² per person | 16.00% | 4.56% | section 4.4.1 ([V]) |

BPS also gives headcounts by household type in chapter 4. These are shares of households, not of persons:
- Households headed by a woman: 6.01% are poor; headed by a man: 6.92% ([V], S16). BPS concludes that
  female-headed households "tend to be poor less often" ([V]).
- By the head's main income source: farming 10.22%, industry 6.48%, not working 6.32%, services 4.40% ([V], S16).
- By the head's work status: casual workers (pekerja bebas) 10.83%, family or unpaid workers 8.56% ([V], S16).

Housing note for the gentengisasi questions (7 and 8, another track): BPS writes that roof type "is not sensitive in
telling poor from non-poor households" ([V], S16). Households under concrete, tile or shingle roofs had a headcount of
6.61%, and under zinc or asbestos 6.89% ([V], S16, section 4.4.3).

**The same table back to 2013.** BPS WebAPI variable 207, "Karakteristik Rumah Tangga Menurut Status Kemisikinan"
(*sic*), holds these characteristics for poor and non-poor households nationally. Rows: household size, share headed
by a woman, head's age, head's schooling (years and five levels), and main income source (not working, farming,
industry, other). Years 2013–2025; for 2025 only March is filled (probes p07, p08). Values were not read (blind rule).

**Children.**
- BPS variable 1539 gives the poverty rate for people under 18 and for those 18 and over, March and September,
  2015–2025 (probes p09, p10). Values were not read.
- BPS–UNICEF (2023), *Kesejahteraan Anak Indonesia: Analisis Kemiskinan Anak Moneter 2022* (S19): "In 2022 child
  poverty in Indonesia reached 11.80 percent … back to the 2019 level, when it was 11.76 percent" ([V]). Its executive
  summary gives 9.54% instead; that is the overall rate for March 2022, so quote the body text ([V] for both).
- The same report finds that child poverty is higher in households headed by a woman ([V], S19), the opposite of the
  household result above. The two results count different things (children against households), so both can hold.

**Village or city.** On BPS's line, March 2026: 10.83 million poor in urban areas (6.34%) and 12.10 million in rural
areas (10.67%) (S9). On the World Bank's deflated international lines, "by 2022 a slight majority of the poor were
residing in urban areas" ([V], S25). The World Bank also notes that urban growth "is partly driven by a
re-classification of rural settlements becoming urban" ([V], S25). A village reclassified as urban moves its poor
into the urban count.

**By regency (DIKK 2025, S17).** For every regency, BPS publishes these profiles of the poor:
- schooling of poor people aged 15+ (below primary, primary or junior secondary, senior secondary or more);
- school attendance of poor children aged 7–12 and 13–15;
- work status of the poor aged 15+ (not working, informal, formal);
- sector (farming, non-farming);
- food share of spending, for the poor and the non-poor;
- access to safe water and to a toilet.

Cells are shown as "NA" when "the relative standard error (RSE) is above 50 percent" ([V]).

**Stunting by household type (SSGI 2024, S33).** Stunting is 29.8% in the poorest asset fifth and 12.1% in the
richest ([V] rows). By the head's work it is 26.0% for farmers and farm labourers and 28.4% for fishers ([V] rows). It
is 22.7% in rural and 17.8% in urban areas ([V] rows). The survey's "economic status" is "computed from household asset
ownership" ([V]), not from spending.

### 1.3 How many live just above the line (question 6)

**BPS's bands above the line.**
- BPS (news 702, 2 May 2025, S8): "Above the poor are the vulnerable (1.0–1.5 × GK), the aspiring middle class
  (1.5–3.5 GK), the middle class (3.5–17 × GK) and the upper class (17 × GK)". For September 2024 it gives: poor 8.57%
  (24.06 million); vulnerable 24.42% (68.51 million); aspiring middle class 49.29% (138.31 million); middle class
  17.25% (48.41 million); upper class 0.46% (1.29 million) ([V]).
- In the same piece BPS warns that people "above the poverty line are not automatically well off" (paraphrase of the
  [V] sentence).
- BPS to the DPR's Commission XI, 28 August 2024, as reported by CNBC Indonesia (S21): the vulnerable group "swelled
  from 54.97 million people or 20.56% in 2019 to 67.69 million or 24.23% of the population in 2024" ([V]). CNBC gives
  the band in rupiah as Rp582.93 to Rp874.39 thousand, 1 to 1.5 times the national average line ([V]).
- BPS's acting head Amalia Adininggar Widyasanti said at the same hearing: "we have identified that there is still a
  scarring effect of the Covid-19 pandemic on the resilience of the middle class" ([V], S21).
- No BPS table or publication with these bands was found (publication searches p23 and p24, variable search p27).

**The World Bank (S25).**
- Measure: "economic insecurity", the chance of being poor next year.
- Size: "In 2019, 40 percent of Indonesians were economically insecure. Most of these households are non-poor but can
  fall into poverty when exposed to a shock" ([V]).
- Lines: the earlier vulnerability line "was IDR 530,000 in 2016, equivalent to 1.5 times the poverty line" ([V]).
  The 40% uses "the deflated international poverty lines" ([V]), so it cannot be compared with BPS's 24%.

**Older research on vulnerability and churn.**
- Pritchett, Suryahadi & Sumarto (2000, World Bank Policy Research Working Paper 2437, S28): "if the poverty line is
  set so that the headcount poverty rate is twenty percent, the proportion of households vulnerable to poverty is
  roughly 30-50 percent" ([V]).
- Astuti, Asra & Ilmma (2012, Susenas panel 2008–2010, S29): 23.2% were poor at least once in 2008–2010, against
  13.3% on the static 2010 count ([V]).
- Akita & Dariwardani (2013, same panel, S29): 11% of rural and 7% of urban people were chronically poor, with "a
  large number of transiently poor people" ([V]).
- Sugiharti et al. (2022, IFLS 2007 and 2014, S30): "the largest component of poverty among households was chronic
  (77%)" ([V]).
- No newer public panel exists: the national survey panel "is currently not made available" ([V], S25).

**How the count moves with the line.**
- Children (BPS–UNICEF, S19): "When the poverty threshold is raised to 1.2 GK, the share of poor children nearly
  doubles … raised to 2 GK, more than half of Indonesia's children are classed as poor" ([V]). Its figure 4.2
  (March 2019–2022) gives 11.76%, 12.23%, 12.64% and 11.80% at the line; 20.59%, 21.35%, 21.82% and 21.06% at 1.2
  times; and 55.00% to 58.87% at 2 times ([V] rows).
- The whole population: no published share for 1.1 or 1.2 times the line was found. BPS publishes only the 1.0–1.5
  band above (S8, S21).
- The World Bank simulated that a combined 2022 price shock (food, fuel, electricity and transport) could "push an
  additional 6.6 million Indonesians (or 2.4 percent of the population) into poverty" if not offset ([V], S25).

**The political framing, in officials' words.**
- Budiman Sudjatmiko, head of the poverty alleviation agency BP Taskin, to The Jakarta Post (published 9 February
  2026): the line was set "very low" and therefore risked "statistical invisibility" for people "just 'one shock away'"
  from extreme poverty ([V], S24).
- The government's plans for a new line, and the BPS–World Bank statement of 10 September 2026, are covered in
  measurement.md §1.5 and §1.7.

**Food in the line, and the weight of rice.**
- Food share of the line, March 2026: 74.70% overall (S9, [V]); 73.91% urban and 76.06% rural ([V]).
- Rice's share of the line, from BPS's releases ([V] unless marked):

  | Period | Urban line | Rural line | Source |
  |---|---|---|---|
  | Mar 2011 | 25.45% | 32.81% | Kontan, quoting BPS (S22) |
  | Sep 2022 | 18.98% | 22.96% | S14 |
  | Mar 2023 | 19.35% | 23.73% | S13 |
  | Mar 2024 | 21.84% | 25.93% | S12; also quoted by Bapanas's head (S23) |
  | Mar 2025 | 21.06% | 24.91% | S11 |
  | Sep 2025 | 21.10% | 24.62% | S10 |
  | Mar 2026 | 20.52% | 24.60% | S9 |

- Kretek filter cigarettes are second (10.83% urban, 10.18% rural, March 2026; [V], S9).
- In the consumer price index, rice weighs 3.43% (SBH 2022 basket), according to a Bisnis.com opinion piece seen
  only as a search snippet ([S], S45). The page should not use that figure until BPS's own table is found.
- The World Bank: the bottom 40% spend "63 percent" of their consumption on food ([V], S25).
- The line per poor household: Rp3,091,866 a month in March 2026 (4.62 people on average) ([V], S9). In September
  2024 it was Rp2,803,590 (4.71 people) ([V], S8).

**The line itself moves.** BPS's line rose 4.5% from March 2024 to March 2025 ([V], S16) and 9.86% from March 2025 to
March 2026 ([V], S9). The line is re-estimated from what a reference group above the line buys, so it can rise faster
than consumer prices. The World Bank notes the national line "nearly tripled due to prices and changes in diet" over
20 years ([V], S25). Any change in method is the measurement track's question (measurement.md §1.7).

**Rice prices and poverty: what studies find.**
- McCulloch (2008, *BIES*, S26): "only around a quarter of all households plant rice. A large majority of the
  population, including in rural areas, consume more rice than they produce and most are therefore harmed by higher
  rice prices" ([V]).
- Warr & Yusuf (2013, *AJARE*, S26): the 2007–08 world price spikes "worsened poverty incidence in Indonesia … but only
  by small amounts". Import restrictions shielded the domestic market "only by imposing large and permanent increases
  in both domestic rice prices and poverty incidence" ([V]).
- Faharuddin et al. (2022, Susenas 2013 data, S26): "The 20% increase in the price of each food group causes an
  increase in the headcount ratio by 1.360 points (rice)" ([V]). They state they ignore gains to food producers ([V]).
- Dartanto (2010, CGE model, S26): a 60% rise in the world rice price "raises the head count index by 0.81 per cent
  which is equivalent to an increase in the number of poor by 1, 687, 270" ([V]).
- World Bank (2006, S27): poverty rose "somewhat in 2006 largely driven by hefty rice price increases in late 2005 and
  early 2006" ([V]).
- World Bank (2023, S25): "Only about 15 percent of households were net producers" of food ([V]).
- Ikhsan (2005), as summarised in a search snippet: each 10% rise in the rice price adds about 1% to the poor
  population ([S], S47).

**Rice and poverty in BPS's own releases.**
- September 2022: BPS lists among the factors that "retail prices of several staples rose, among them rice (1.46
  percent)" ([V], S14). In 2026 it attributes the September 2022 rise in poverty to "the increase in fuel prices"
  ([V], S9).
- March 2024: BPS lists the farmers' terms of trade (up 7.70%) and the aid programmes, "among them Bantuan Pangan
  Beras" (rice aid) ([V], S12).
- Bapanas's head Arief Prasetyo Adi, 16 July 2024 (Katadata, published 17 July 2024): "BPS in July 2024 recorded that
  the food aid programme affects the poverty rate…" ([V], S23). This is a claim about a programme; question 7 measures
  it.

**Links to the other cases.**
- GDP case, `REPO/docs/gdp/research/distribution.md`:
  - §2.3: the World Bank's class bands; "Vulnerable | 1–1.5×" ([V], S40).
  - §2.4: BPS's and LPEM's middle-class counts. LPEM used regency lines, BPS's rupiah bands one national line.
  - §2.7: PIP headcounts at $3.00, $4.20 and $8.30, and the PIP query ([V], S40).
- El Niño case, `REPO/docs/elnino-rice/research/prices.md`:
  - BPS wholesale rice prices (variable 295) and mill prices (variables 500 and 2277).
  - Retail rice "rose 23.2%" from December 2022 to February 2024 ([V], S41).
  - The world-price elasticity was only 0.043 ([V], S41). Indonesia's rice price is set at home: floor price, Bulog's
    stocks, import decisions.
  - PIHPS retail prices may be used and cited but not republished.

### 1.4 Related welfare outcomes by regency

**Human development index (BPS).**
- Variable 413, "[Metode Baru] Indeks Pembangunan Manusia (IPM)", covers regencies 2010–2024, last updated 15 May
  2025 (probes p12, p13).
- Variable 2205, "[Metode Baru] Indeks Pembangunan Manusia (Umur Harapan Hidup Hasil Long Form SP2020)", covers
  2020–2025 (probes p14, p15). Its life expectancy comes from the 2020 census long form ([V], S4).
- The national figure for 2022 moved from 72.91 (2022 release) to 73.77 (2023 release) ([V], S7). The revision lines
  up with the switch to 2020-census life expectancy (var 2205 starts in 2020); BPS's own note on the switch was not
  found. The 2025 figure is 75.90 ([V], S15).
- Use variable 2205 for any year from 2020. Note that the index includes adjusted spending per person, which comes from
  the same Susenas as poverty.

**Stunting (Kemenkes).**

| Survey | National stunting | Regency coverage | Source |
|---|---|---|---|
| SSGI 2021 | 24.4% | not checked | S34 ([V]) |
| SSGI 2022 | 21.6% | 486 regencies in 33 provinces (footnote not in the text layer) | S34 ([V]) |
| SKI 2023 | 21.5% | representative for regencies, weighted by BPS | S35 ([V]) |
| SSGI 2024 | 19.8% | 38 provinces, 514 regencies; 34,500 census blocks, 10 households with a toddler each | S32, S33 ([V]) |

- SSGI 2024's regency tables give stunting, underweight, severe wasting, wasting and overweight, each with a 95%
  interval (S33). They list regency names, not codes. One row has a reversed interval (Aceh Barat Daya overweight
  "1,7 1,7 - 0,9", [V]).
- The book is a Google Drive PDF linked from BKPK's page. The repository record says "Full text not available from
  this repository" (S33).
- Health minister Budi Gunadi Sadikin, at the release on Monday 26 May 2025: "50% of stunted children are in these
  six regions" ([V], S32). The six, by number of stunted toddlers: West Java (638,000), Central Java (485,893), East
  Java (430,780), North Sumatra (316,456), East Nusa Tenggara (214,143) and Banten (209,600) ([V]). It is the stunting
  version of rate against count.
- BKPK's head Asnawi Abdullah, same event: stunting is "far higher" in the very-low-income group ([V], S32).
- No SSGI 2025 results were found as of 29 October 2026 ([S], S46).

**Electricity.**
- BPS variable 2832, "Persentase Rumah Tangga yang menggunakan Listrik (PLN/Non PLN)", by regency, 2020–2025, last
  updated 29 August 2026 (probes p17, p19, [V]). The night-lights case uses the 2025 values. Its check C-R1 ("people in
  the dark follow the household survey", Spearman ρ ≥ 0.40) passed with ρ 0.563 ([V], S42).
- The energy ministry's household electrification ratio was 99.83% at the end of 2024 (S42, [V]). That includes 0.39%
  of households counted through solar lamp kits, most of which "are estimated to no longer work" ([V], S42).
- HREA settlement-level electricity access (University of Michigan) covers 2013–2020 under CC BY 4.0 (S42, [V]).

**BPS's own reliability rule for regency indices.** BPS's stunting-handling index by regency (variable 1950) is not
shown where a component "has a Relative Standard Error above 25 percent" ([V], S6). The poverty profiles use 50% (S17).

---

## 2. The data

### 2.1 Sources, coverage, access, licence

| Source | Coverage | Access | Limits | Licence: compute / quote / republish | Questions |
|---|---|---|---|---|---|
| BPS WebAPI var 621 (P0), 619 (poor, thousands), 622 (P1), 623 (P2), 624 (line, Rp/person/month) by regency | 514 regencies, March, 2016–2025; 2004–2015 for regencies then existing (415 in 2004, 497 in 2010); 552 rows per year incl. 38 province headers; last update 28 Aug 2026 | Free key; `list/model/data/lang/ind/domain/0000/var/{var}/th/{year-1900}/key/{KEY}/` | No standard errors; method anchors to last year (§1.1); 2014 and earlier on other designs; 2026 regency figures not yet out (DIKK appears each late November) | BPS website terms: free, commercial and non-commercial, copy and modify, cite title, date accessed and link (S20). API terms: non-commercial, show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" (S43) | 3, 4 |
| BPS var 185 (count), 192 (P0), 195 (line), 503/504 (P1/P2), 505/506 (food/non-food line) by province and area | 38 provinces from 2024; 34 before (North Kalimantan merged with East Kalimantan in 2013–2014, S1); March and September | API | New Papua provinces only from 2024 (S1); no September 2023 round (S1) | As above | 3, 4, 6 |
| BPS var 207, characteristics of poor and non-poor households | National, 2013–2025 | API | National only; "other" income source lumps services | As above | 5 |
| BPS var 1538 (by sex), 1539 (under 18 / 18+) | National, March and September, 2015–2025 | API | National only | As above | 5 |
| BPS var 413 and 2205 (HDI by regency) | 2010–2024 (old basis); 2020–2025 (2020-census life expectancy) | API | Break between them | As above | related |
| BPS var 2832 (households using electricity) | Regencies, 2020–2025 | API | Near-universal; counts any electricity | As above | related |
| BPS, *Data dan Informasi Kemiskinan Kabupaten/Kota 2025* (S17) | All 514 regencies, March 2025: count, P0, P1, P2, line, and profiles of the poor | PDF via API publication list (26 MB) | NA where RSE > 50%; no regency standard errors | Book: no commercial reproduction without written permission (same imprint as S16); non-commercial use with citation | 3, 5 |
| BPS, *Penghitungan dan Analisis Kemiskinan Makro di Indonesia 2025* (S16) | National and province, March 2025; household profiles; province sampling errors (appendices 3–5) | PDF (21 MB) | 2026 edition due about November 2026 | "Dilarang … untuk tujuan komersial tanpa izin tertulis" (S16) | 5, 6 |
| BPS releases (BRS) "Profil Kemiskinan di Indonesia", Sep 2022–Mar 2026 (S9–S14) | Island, province, urban/rural; line composition incl. rice | PDF via API | Rice share appears only in the PDFs, not in the API | BPS terms | 3, 6 |
| BPS–UNICEF, child monetary poverty 2022 (S19) | National and province, 2019–2022, several multiples of the line | PDF (2.6 MB) | Executive summary gives 9.54% (the overall March 2022 rate) where the body gives the child rate, 11.80% | BPS imprint (non-commercial) | 5, 6 |
| BPS, *Statistik Kesejahteraan Rakyat 2026* (released 5 Oct 2026) | Province tables from Susenas March 2026 | PDF (17 MB) | A text search found no table by poverty status or expenditure group | BPS imprint | 5 (little) |
| World Bank PIP API | Indonesia to 2025 (release 22 Sep 2026); headcount at any line; `popshare` returns the line for a given share (probe p34) | Open | Welfare deflated by a regency-level spatial deflator (measurement.md §1.7); March only | CC BY 4.0 (S40) | 6 |
| World Bank, *Indonesia Poverty Assessment 2023* (S25) | Profiles, insecurity, price-shock simulations | PDF | International lines | "may be reproduced … for noncommercial purposes as long as full attribution" (S25) | 3, 5, 6 |
| Kemenkes BKPK, SSGI 2024 *Dalam Angka* (S33); SSGI 2022 *Buku Saku* (S34); SKI 2023 (S35) | Stunting by regency (2024: 514 with 95% intervals; 2022: 486) | PDF (Google Drive for 2024) | Names, not codes; table errors; designs differ by year | No licence stated; the download page carries only "© Badan Kebijakan Pembangunan Kesehatan" (S44). UU 28/2014 art. 43(b) and 44(1)(a) (S37) allow attributed, non-commercial use of government works unless stated otherwise (our reading, not legal advice) | related |
| SMERU poverty maps 2000, 2010, 2015 (S36) | Village and kecamatan poverty estimates | Website; data behind registration (old case) | 2015 is the latest | CC BY-NC 4.0; PDFs link-only (S36) | 3 (below regency) |
| Night-lights case records (S42) | ESDM ratio 2024; HREA 2013–2020; var 2832 use | In repo | — | ESDM: cited, no licence; HREA CC BY 4.0 | related |
| Old poverty case records (S39) | 2025 regency P0 (in `plain.json`), line geography, variance split | In repo | 2025 only; values already published | Our own | 3 |
| Susenas microdata (not bought) | Households, March each year | Application through BPS's Silastik service, fee-based (S40) | Would allow our own near-poor counts and regency errors | Usage agreement, no redistribution (S40) | 5, 6 (not used) |

### 2.2 What the BPS WebAPI looks like (from the probes)

- Subjects: 23 "Kemiskinan dan Ketimpangan" holds 23 variables; 26 "Indeks Pembangunan Manusia" holds 12 (p01, p02,
  p11).
- The year list for var 621 and var 619 has 22 entries, 2004–2025. Page 1 of the paginated list holds 10 entries,
  2016–2025, which is the range the old case used.
- Data responses carry `vervar` (552 rows: 514 regencies plus 38 province headers coded PP00 with `<b>` labels),
  `tahun`, `turvar`, `turtahun` and `datacontent` keyed `{vervar}{var}{turvar}{th}{turtahun}` (p05, p06; as the old
  case documented).
- var 207 rows: household size, share of female heads, head's age, head's schooling (years; five levels), main income
  source (not working, farming, industry, other). Columns: "Rumah Tangga Miskin" and "Rumah Tangga Tidak Miskin". Three
  periods: Semester 1 (Maret), Semester 2 (September), Tahunan (p08).
- var 1539 rows: "Kurang dari 18 Tahun" and "Lebih dari sama dengan 18 Tahun", March and September (p10).
- No variable was found for the vulnerable bands, extreme poverty, or stunting prevalence (p20, p27, p31). BPS does
  have the stunting-handling index (var 1949 by province, 1950 by regency).
- The `view/model/var` endpoint returned HTTP 500 (p16); variable metadata comes from the list endpoints.
- A descriptive User-Agent ("openstudy.id research (non-commercial; https://openstudy.id)") was accepted. The old case
  had used a browser User-Agent because the firewall then refused curl.

### 2.3 What a "find your regency" tool can show under BPS's terms

**What exists for each regency:**
- **Poverty, every March:** P0, number of poor, P1, P2 and the regency's own line. 2015–2025 is one design; 2004–2014
  is earlier designs.
- **Profiles of the poor, 2025:** schooling, school attendance, work status, sector, food share, water and sanitation
  (DIKK; NA where unreliable).
- **Human development index:** 2020–2025 (var 2205).
- **Households using electricity:** 2020–2025 (var 2832).
- **Stunting:** 2024 with a 95% interval (SSGI); 2022 for 486 regencies; 2023 (SKI) only if its regency tables are
  obtained (not checked here).
- **The province's figures:** rate, line per household and household size (BRS tables 7–10).

**What the terms allow:**
- **BPS website content:** free, worldwide and non-exclusive use, including commercial use, copying, distribution
  and modification ([V], S20). Conditions: cite "the title of the content, accessed date, the author (if applicable),
  and a direct link" ([V]), and make no "false endorsements" ([V]).
- **BPS's API:** non-commercial. Each view must say "Layanan ini menggunakan API Badan Pusat Statistik (BPS)". No
  selling or sublicensing (S43, quoting the December 2022 API terms; not re-read here). A static site built from a
  snapshot avoids serving the API live, but the citation still applies.
- **BPS books:** no commercial reproduction without written permission ([V], S16). Non-commercial use is open.
  openstudy.id is non-commercial.
- **Kemenkes stunting tables:** no licence stated. Show them as quoted figures with attribution and a link, or ask
  BKPK first.

---

## 3. Proposed measures and candidate checks

Each check states its data, pass mark, the reason for the mark, and what makes it fail or undecidable. The spec should
fix these before any value is computed. "Latest March" means March 2025 for regencies now; rerun on March 2026 when
BPS publishes regency figures (expected with DIKK 2026, about late November 2026).

### Question 3: where

**W-1. Rate and count point to different regencies.**
- Data: var 621 and var 619, latest March, 514 regencies.
- Measures:
  - (a) overlap: how many of the 51 regencies with the highest rates are also among the 51 with the most poor people;
  - (b) the share of all poor people living in each list.
- Pass: overlap ≤ 12 of 51, **and** the most-poor-people list holds at least twice as many poor as the highest-rate
  list.
- Reason: 12 is under a quarter, so most highest-rate regencies would not be among those with the most poor people.
  A twofold gap means aiming by rate would reach less than half the people that aiming by count reaches, with the
  same number of regencies. That is the page's claim: "the places where poverty is most common are not where most poor
  people live".
- Fail: overlap above 12 or a gap under 2×. The page then says the two lists largely coincide.
- Undecidable: either variable missing for more than 5 regencies in that year.
- Also report, without a pass mark, Spearman ρ between rate and count.

**W-2. How concentrated the poor are (measure only).**
- Measure: the smallest number of regencies that together hold half of all poor people, and their share of the
  population.
- Population: compute it as count ÷ P0 × 100 for each regency, so it uses BPS's own weights (see trap 8).
- No pass mark: this is a description, not a claim.

**W-3. Province or regency?**
- Measure: the share of the variance in regency P0 that lies between provinces, each March 2016–2025, using the 38
  current provinces.
- Pass: the share is at least 0.6 in every year.
- Reason: the page would say "which province you live in explains most of the gaps between regencies". A majority
  needs at least 0.5; 0.6 leaves a margin for survey noise.
- Disclose: 2025 (0.7155) is already published by the old case. Part of the province effect comes from different
  lines (trap 1).
- Fail: any year below 0.6. Undecidable: fewer than 8 of the 10 years available.
- Sensitivity: rerun with the 34 pre-2022 provinces, to show what the Papua split does.

**W-4. Do regency counts add up to province counts?**
- Data: var 619 summed by province against var 185, each March 2016–2025. Before 2024, compare the six new Papua
  codes against the old Papua and Papua Barat totals.
- Pass: the gap is within ±2% for every province-year.
- Reason: rounding regency counts to tens of people explains under 0.1%. BPS estimates regencies with a separate
  method (§1.1), so small gaps are possible. Beyond 2%, a reader comparing a regency sum with a province total on the
  same page would notice.
- Fail: the tool must not present regency sums as province totals, and the page says the two are separate estimates.
- Undecidable: province counts missing for a year.

**W-5. When the tool may say a regency "rose" or "fell" (reporting rule).**
- Rule: call a change between two Marches a rise or fall only if |ΔP0| ≥ the largest of 1.0 point, 15% of the earlier
  rate, and twice the regency's own noise floor.
- Noise floor: the RMSE of the regency's rates around a quadratic trend over 2015–2025, computed once and frozen. This
  is the old case's measure; its national value was 0.41 points (S39).
- Otherwise the tool says "about the same".
- Reason: BPS publishes no regency standard errors. In PAKMI's appendix 3 (urban areas), the province rows read run
  from a relative standard error of 3.90% (Jawa Tengah) to 16.50% (Bangka Belitung), and the table also holds a value
  of 20.54 ([V], S16). Regency samples are smaller still. The method's anchoring to last year makes the noise floor
  understate sampling error, hence the factor of two and the floors.
- The 15% is a judgement for the owner to confirm.

**W-6. The long regency series (reporting rule).** Show 2004–2014 only with a marked break. For each year, state its
design: the core survey up to 2010 (the consumption module in 2008); the quarterly consumption survey from 2011, with
the 2014 figures pooling four quarters and representing September (S18). Read the 2011–2013 editions for their exact
designs before showing those years. State that the number of regencies changes (415 in 2004, 497 in 2010, 514 from
2014). Calculate no trend across the break.

### Question 5: who

**H-1. Poor households are bigger, every year.**
- Data: var 207, 2013–2025.
- Pass: poor households are larger than non-poor households by at least 0.5 people in every year.
- Reason: the page says "poor households are bigger". Half a person (one more member in every second household) is a
  difference a reader can picture. Every year must pass, so one year's artefact cannot carry the claim.
- Disclose: 2025 is already seen (4.72 against 3.73).
- Undecidable: fewer than 10 years available.

**H-2. Households headed by women.**
- Data: var 207, share of poor and of non-poor households headed by a woman.
- Pass: the share among poor households is lower than among non-poor households in at least 10 of the 13 years.
- Reason: a stable pattern is needed before the page says female-headed households are less often poor. Allowing 3
  of 13 years to flip tolerates years where the two shares sit within sampling error.
- Required beside it: the BPS–UNICEF finding that children in female-headed households are more often poor (S19), with
  the unit named.
- Fail: the page says the pattern changes from year to year.

**H-3. Children more often poor than adults.**
- Data: var 1539, each March 2015–2025.
- Pass: the under-18 rate exceeds the 18-and-over rate by at least 1 point in every March.
- Reason: 1 point is visible on a chart. The spec should confirm from PAKMI's appendix that it is several times the
  national standard error before freezing it.
- Undecidable: fewer than 8 March values.

**H-4. Farming as the largest livelihood of poor households.**
- Data: var 207, main income source of poor households, 2013–2025.
- Pass: farming is the largest of the four categories (not working, farming, industry, other) in every year.
- Reason: the page may say "the largest group of poor households lives off farming". It may not say "most": 45.67% in
  2025 is under half.
- Fail: the page names the years where it does not hold.

**H-5. Village or city (wording rule).**
- Say "on BPS's line, most poor people live in rural areas" only for years where the rural count exceeds the urban
  count (var 183 or the BRS).
- Add the World Bank's international-line result (a slight urban majority by 2022) and the reclassification caveat
  (S25).

**H-6. Regency profiles in the tool (rule).**
- Show a DIKK profile cell only when it is not "NA".
- Drop an indicator from the tool if it is NA for more than 20% of regencies.
- Reason: comparisons across regencies break down if a fifth of them are missing.

### Question 6: just above the line

**V-1. BPS's published bands (measure).** Show BPS's own figures with their dates and the definition: September
2024 24.42% (S8); 2019 20.56% and 2024 24.23% (S21). No pass mark.

**V-2. The near-poor within 10% and 20% of the line, from PIP calibrated to BPS.**
- Method, fixed in advance:
  1. For each PIP year t (2019, 2022, 2024, 2025), query `popshare = P0_BPS(March t)/100` to get the PIP line z* that
     reproduces BPS's headcount.
  2. Query the headcount H at 1.1·z*, 1.2·z* and 1.5·z*.
  3. Near-poor within 10% = H(1.1z*) − H(z*); within 20% = H(1.2z*) − H(z*).
  4. People = share × PIP's reporting population.
- **V-2a (validation).** Pass if PIP's band H(1.5z*) − H(z*) for 2024 is within ±4 points of BPS's 24.23% for 2024
  (S21).
  - Reason: BPS uses area lines and PIP a regency spatial deflator. If both rank households alike near the line, the
    bands should be close. Four points, about a sixth of the band, is the most a stand-in can miss.
  - Fail: the page shows only BPS's published bands, and V-2b is not used.
  - Undecidable: PIP has no 2024 row, or `popshare` is refused for Indonesia.
- **V-2b (measure, only if V-2a passes).** The shares and millions within 10% and 20% above the line, 2025.
- **V-2c (claim check, only if V-2a passes).** Pass if H(1.2z*) ≥ 1.5 × H(z*).
  - Reason: if a line one-fifth higher adds at least half as many people again, small shifts in prices or in where the
    line is drawn move millions. That is the sentence the page wants.
  - Fail: the page says the count is less sensitive to the line than often assumed.

**V-3. Churn (context, no check).** Quote the panel studies with their years: 2008–2010 Susenas panel; IFLS 2007 and
2014. State that no newer public panel exists (S25). Do not present them as current.

### Rice

**R-1. Rice's weight in the line (measure).** Collect rice's share of the urban and rural lines from every March
release, 2015–2026 (the PDFs; the API does not carry it). Show it as published.

**R-2. What rice prices did to the line (arithmetic, no causal claim).**
- Method: for consecutive Marches, rice's contribution to the change in the food line ≈ rice's share of the line in
  the earlier March × the % change in BPS's wholesale rice price (var 295, El Niño case) between the two Marches.
- Report it beside BPS's actual change in the line.
- Rule: the page may say "rice prices added about X% to the line" from this arithmetic. It may not say "rice prices
  pushed N people into poverty" unless quoting a published model with its data year (R-3).
- Reason: BPS's line moves with the reference group's whole basket, so rice can explain only part of it. The El Niño
  case showed that rice prices are set at home.

**R-3. Published simulations (rule).** Quote only with their model and data year: Faharuddin et al. (2013 data);
Dartanto (2007–2010); World Bank 2006 (2005–06) and 2023 (2022 shock).

### Related outcomes by regency

**O-1. Stunting and poverty by regency.**
- Data: SSGI 2024 regency stunting against BPS P0 for March 2024 (same year), matched by name through a reviewed
  crosswalk.
- Pass: Spearman ρ ≥ 0.30 across matched regencies, **and** the median within-province ρ (provinces with at least 8
  regencies) ≥ 0.20.
- Reason: SSGI's household gradient (29.8% to 12.1% across asset fifths) predicts a positive link. 0.30 is the usual
  floor for a moderate association. The within-province mark stops a pure Papua/NTT-against-Java contrast from carrying
  the result.
- Pass wording: "regencies with more poverty tend to have more stunting, also within provinces".
- Fail: the page says the two maps differ and shows both.
- Undecidable: fewer than 480 regencies matched, or a median 95% interval wider than 15 points.
- Disclose: regency-level association, not household-level (ecological fallacy). SSGI's economic status is
  asset-based.

**O-2. Human development (measure only).** Report ρ between P0 and var 2205 for 2025. No pass mark: the index includes
spending per person from the same survey, so a strong negative link is partly built in.

**O-3. Electricity (measure only).** List the regencies where under 90% of households use electricity (var 2832, 2025)
with their P0. No correlation is claimed: near-universal access leaves the result to a few Papua regencies. The
night-lights case already tested var 2832 against dark population (C-R1 passed); this case does not repeat that test.

### The "find your regency" tool (rules)

- **T-1. Sources.** BPS figures only, with "title, accessed date, author, direct link". If the API is called live,
  show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)".
- **T-2. The line.** Show the regency's own line in rupiah. Give the line per household only at province level: BPS
  publishes household size by province (BRS table 10), not by regency.
- **T-3. Changes.** Apply W-5.
- **T-4. Long series.** Apply W-6.
- **T-5. Profiles and outcomes.** Apply H-6. Show stunting with its 95% interval. Name each source and its licence;
  Kemenkes figures go with attribution and a link.
- **T-6. Codes.** Key on BPS codes. Bring in other sources by name through one reviewed crosswalk. Never join Papua on
  Kemendagri codes.

---

## 4. Risks and traps

1. **Different places, different lines.** BPS sets a line per province and area, and derives one per regency (3.64×
   apart in 2025). A rate compares people with their local line, not with one national standard (S25, S39). Maps
   should say "share below the local line".
2. **Rate maps hide the count.** The darkest regencies hold few of the poor (S9, S17). Show both, or show count as
   symbol size.
3. **Papua codes.** BPS and Kemendagri codes collide for all six Papua provinces (S2, S38). Province series for the new
   provinces start in 2024; earlier "Papua" covers four of today's provinces (S1).
4. **Regency method.** Each year's regency figure is anchored to last year's and to the province's change (S17).
   Year-to-year regency moves are partly the province's move, and persistence is partly built in.
5. **No regency standard errors.** BPS publishes none for P0. Profile cells with RSE above 50% are NA (S17).
6. **Breaks in the regency series:** core survey (to 2010); the quarterly consumption survey (from 2011; the 2014
   figures pool four quarters and represent September); March (2015 on). Nduga 2015 repeats 2014 (S1, S18).
7. **Missing rounds and odd months.** There was no September 2023 round (S1). The "March" 2025 and 2026 rounds were
   fielded in February, because of Ramadan (S9). September rounds are smaller: 76,310 households against 345,000 in
   March 2024 (S8). Regency figures come from the March round only (S17).
8. **Population weights.** Poverty counts use 2015-based (SUPAS) projections (S16, S17). BPS's population tables use
   the 2020 census. Do not multiply a rate by a different population; use count ÷ rate.
9. **Households against persons.** PAKMI's headcounts by household type are shares of households (6.92%, 6.01%). P0
   is a share of persons (8.47%). Do not mix them.
10. **Sex of the head cuts both ways.** Households headed by women are less often poor (S16); children in them are more
    often poor (S19).
11. **Urban or rural depends on the line** (S9 against S25), and villages get reclassified as urban (S25).
12. **The line moves faster than prices.** It rose 9.86% in the year to March 2026 (S9). Do not read the line's growth
    as inflation. Check the measurement track for any method change before comparing lines across years.
13. **The vulnerable bands are not a table.** They come from a BPS news piece and a DPR presentation (S8, S21). CNBC's
    rupiah bands use the national average line. Whether BPS applied each area's own line is not stated, though the
    poor share matching the official rate suggests it did. Ask BPS before charting a series.
14. **International against national vulnerability.** The World Bank's 40% "economically insecure" (2019) uses
    deflated international lines and a probability model (S25). It cannot sit beside BPS's 24%.
15. **The HDI break.** Var 413 and var 2205 differ; 2022 was revised from 72.91 to 73.77 (S7).
16. **Stunting surveys are not one series.** SSGI 2022 covered 486 regencies, SKI 2023 was a different survey (the
    Survei Kesehatan Indonesia), and SSGI 2024 covers 514. The books list names, not codes. Some table cells are
    inconsistent (a reversed interval, S33). Validate every interval (low ≤ estimate ≤ high) on parsing.
17. **Ecological fallacy** in O-1 to O-3: regency associations say nothing about households.
18. **Electricity at 99.83%** includes solar lamp kits that mostly no longer work (S42). Var 2832 counts households
    using any electricity, not reliable supply.
19. **Aggregator sites** (Databoks, GoodStats) republish regency tables; read BPS directly.
20. **Slips in published books.** The BPS–UNICEF executive summary gives 9.54% (the overall rate) where the body
    gives the child rate as 11.80% (S19). DIKK writes "Provinsi Selatan" (S17). The var 207 title has a typo (S1).
    Quote the body.
21. **Rice prices help some poor households.** BPS's March 2024 factors list higher farmers' terms of trade beside rice
    aid (S12). Do not attribute a poverty change to rice prices beyond R-2's arithmetic.
22. **Political sensitivity.** BPS's figures are reported as what they measure. Officials' views are quoted with dates
    (S21, S23, S24). Programmes are measured (question 7), never judged in our voice.
23. **Licences.** Kemenkes states none. SMERU is non-commercial and link-only for PDFs. The BPS API needs its display
    sentence. No outside data here allows a commercial reuse that openstudy.id would need.
24. **BPS's welfare book is not a profile of the poor.** *Statistik Kesejahteraan Rakyat 2026* has province tables
    only; a text search found no breakdown by poverty status.

---

## 5. Seen

### 5.1 Probes run (29 October 2026; BPS base `https://webapi.bps.go.id/v1/api/`; key shown as `{KEY}`)

| Probe | Request | What came back |
|---|---|---|
| p01 | `list/model/subject/lang/ind/domain/0000/key/{KEY}/` | 200; 52 subjects; 23 = Kemiskinan dan Ketimpangan, 26 = IPM, 30 = Kesehatan |
| p02 | `list/model/var/…/subject/23/page/1–3/…` | 200; 23 variables with titles and notes (listed in §2.1) |
| p03 | `list/model/th/…/var/621/…` pages 1–3 | 200; 22 years, 2004–2025 |
| p04 | `list/model/th/…/var/619/…` | 200; 22 years (page 1 read: 2016–2025) |
| p05 | `list/model/data/…/var/621/th/110/…` (2010) | 200; 552 row labels (38 provinces, 514 regencies); 531 filled cells; 497 regencies filled; Papua row codes and labels read; **no values read** |
| p06 | same, th/104 (2004) | 200; 446 filled cells; 415 regencies filled; last update 2026-08-28; no values read |
| p07 | `list/model/th/…/var/207/…` | 200; 13 years (page 1: 2016–2025) |
| p08 | `list/model/data/…/var/207/th/125/…` | 200; 13 row labels, 2 columns (poor, non-poor), 3 period codes; 26 filled cells; no values read |
| p09 | `list/model/th/…/var/1539/…` | 200; 11 years (2015–2025) |
| p10 | `list/model/data/…/var/1539/th/125/…` | 200; 2 rows (<18, ≥18), March and September codes; 2 filled cells; no values read |
| p11 | `list/model/var/…/subject/26/page/1–2/…` | 200; 12 HDI variables |
| p12 | `list/model/th/…/var/413/…` | 200; 15 years (page 1: 2015–2024) |
| p13 | `list/model/data/…/var/413/th/124/…` | 200; 579 row labels; last update 2025-05-15; no values read |
| p14 | `list/model/var/…/keyword/pembangunan%20manusia/…` | 200; 10 variables incl. 2205 and 2207 |
| p15 | `list/model/th/…/var/2205/…` | 200; 6 years, 2020–2025 |
| p16 | `view/model/var/…/id/2832/…` | 500 (endpoint not served) |
| p17 | `list/model/th/…/var/2832/…` | 200; 6 years, 2020–2025 |
| p18 | `list/model/var/…/keyword/listrik/…` | 200; 30 hits, first page all CPI variables |
| p19 | `list/model/data/…/var/2832/th/125/…` | 200; title read; 579 row labels; last update 2026-08-29; no values read |
| p20 | `list/model/var/…/keyword/stunting/…` | 200; var 1949, 1950 (stunting-handling index) |
| p21 | `list/model/publication/…/keyword/kemiskinan/…` | 200; 186 publications; PDF links for DIKK 2025, PAKMI 2025, child poverty 2022 |
| p22 | `list/model/pressrelease/…/keyword/kemiskinan/…` | 200; 72 releases; PDF links for Mar 2026, Sep 2025, Mar 2025, IPM 2025 |
| p23, p24 | publication search "kelas menengah", "rentan" | 200; no publication on the middle class or the vulnerable |
| p25 | `view/model/news/…/id/702/…` | 200; the full news text (S8) |
| p26 | PIP `pip?country=PHL&year=2021&povline=3&format=csv` (unrelated country) | 200; column list only (headcount, poverty_line, decile1–10, ppp, cpi, …) |
| p27, p31 | variable search "rentan", "ekstrem" | 200; "list-not-available" |
| p28 | variable search "kelompok pengeluaran" | 200; 18 SDG variables by expenditure group (not poverty) |
| p29 | press releases page 2 | 200; PDF links for Mar 2024, Mar 2023, Sep 2022; IPM titles (S7) |
| p30 | publication search "Data dan Informasi Kemiskinan" | 200; 96 hits; DIKK editions 2011–2025 |
| p32 | publication search "Statistik Kesejahteraan Rakyat" | 200; 48 hits; SKR 2026 released 2026-10-05 |
| p34 | PIP `pip?country=PHL&year=2021&popshare=0.2&format=csv` | 200; 2 rows with `poverty_line` and `headcount`; confirms the `popshare` parameter; values not read |

Fetches of pages and PDFs are listed with dates, HTTP codes and sizes in `manifest.tsv` in the scratch folder. One host
did not resolve (`jurnalekonomi.lipi.go.id`). Bisnis.com returned 403. The World Bank data catalogue returned 429. PIP's
terms page served no text. None of these was retried.

### 5.2 Published figures that bear directly on a question

Question 3:
- Island rates and counts, March 2026: Maluku–Papua 18.06% and 1.44 million; Java 7.60% and 12.02 million;
  Kalimantan 4.94% and 0.87 million; Indonesia 8.07% and 22.93 million (S9).
- September 2025: Maluku–Papua 18.22%; Java 12.32 million (S10). March 2025: 18.90%; 12.56 million (S11).
- Province rates, March 2026, for the six Papua provinces: Papua Barat 18.68%, Papua Barat Daya 16.49%, Papua 18.39%,
  Papua Selatan 18.54%, Papua Tengah 30.41%, Papua Pegunungan 26.34% (S9, table 8).
- DIKK 2025: 245 regencies below and 269 above the national rate. The lowest and highest regency on each island, with
  rates (§1.1). Rows for Supiori, Sumba Tengah, Sampang, Kabupaten Bogor, Malang, Jember, Kota Depok, Badung, Melawi,
  Kota Balikpapan, Kota Kendari, Kota Ternate, Kota Sawahlunto, Nias Barat (S17).
- World Bank: 76% of the poor in Java–Bali and Sumatera, 12% in the lagging regions (2022, international lines) (S25).
- Old case: between-province share 0.7155 (2025); regency lines 3.64× apart; regency rate persistence R² 0.978 (S39).

Question 5:
- PAKMI 2025 chapter 4 tables 4.1–4.8 (household profiles; §1.2) (S16).
- Child poverty 2019–2022 at 0.8, 1, 1.2, 1.6 and 2 times the line, and the female-head finding (S19).
- Urban and rural poor, March 2025 to March 2026 (S9).
- SSGI 2024 stunting by asset fifth, head's work, head's schooling and urban/rural (S33).

Question 6:
- BPS bands, September 2024 and 2019/2024 (S8, S21).
- World Bank 40% economically insecure (2019) (S25). Pritchett et al. 10–30% (S28). Astuti et al. 23.2% against
  13.3% (S29). Sugiharti et al. 77% chronic (S30).
- Rice's share of the line, 2011 and September 2022 to March 2026 (§1.3). Food share 74.70% (S9). Line per household
  Rp3,091,866 (S9).
- Line growth 4.5% (2024–25) and 9.86% (2025–26) (S16, S9).
- Price-shock simulations: Faharuddin, Dartanto, World Bank 2006 and 2023 (S25–S27).

Related:
- National stunting 24.4%, 21.6%, 21.5%, 19.8% (S32–S35).
- HDI 75.90 (2025) and the 2022 revision (S7, S15).
- Electrification 99.83% (S42). Night-lights C-R1 ρ 0.563 (S42).

### 5.3 Other values glimpsed while reading table layouts (disclosed so the spec can judge)

- DIKK 2025: the first rows (Aceh) of tables 2.1, 3.1, 3.2, 4.1, 4.2 and 5.1, and some North Sumatra rows of
  table 6.1.
- SSGI 2024: regency stunting rows for Aceh and North Sumatra.
- PAKMI 2025 appendix 3: urban sampling errors for the provinces from Aceh to Kalimantan Timur.
- BRS March 2026 tables 7–10: rows for Aceh to Riau, Bangka Belitung, Kepulauan Riau, Maluku and Maluku Utara.

No value was combined, ranked or correlated.

---

## 6. Sources and quotes (machine-checked)

### S1. BPS WebAPI, variables in subject 23 (Kemiskinan dan Ketimpangan), probes p02 pages 1–3
- URL: https://webapi.bps.go.id/v1/api/list/model/var/lang/ind/domain/0000/subject/23/page/1/key/{KEY}/ (pages 1–3), read 29 Oct 2026
- Saved: probes/p02_vars_sub23_p1.clean.txt; probes/p02_vars_sub23_p2.clean.txt; probes/p02_vars_sub23_p3.clean.txt
- [V] "Angka Provinsi Papua Barat dan Papua sebelum tahun 2024 merupakan angka provinsi sebelum mengalami pemekaran Daerah Otonom Baru (DOB)"
- [V] "Tidak ada data Susenas Maret 2015 di Kabupaten Nduga, Provinsi Papua.Angka kemiskinan Kab Nduga tahun 2015 memakai angka tahun 2014"
- [V] "Pada tahun 2023, tidak dilakukan Survei Sosial Ekonomi Nasional September"
- [V] "Data Provinsi Kalimantan Utara pada tahun 2013 dan 2014 masih bergabung dengan Provinsi Kalimantan Timur"
- [V] ""var_id": 207, "title": "Karakteristik Rumah Tangga Menurut Status Kemisikinan""
- [V] ""var_id": 619, "title": "Jumlah Penduduk Miskin (Ribu Jiwa) Menurut Kabupaten/Kota"
- [V] ""var_id": 1539, "title": "Persentase Penduduk Yang Hidup di Bawah Garis Kemiskinan Nasional, Menurut Kelompok Umur""

### S2. BPS WebAPI, regency poverty rate (var 621) for 2010, shape probe p05
- URL: https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/621/th/110/key/{KEY}/
- Saved: probes/p05_data_621_th110_shape.clean.txt
- [V] ""val": 9100, "label": "PAPUA BARAT""
- [V] ""val": 9200, "label": "PAPUA BARAT DAYA""
- [V] ""val": 9400, "label": "PAPUA""
- [V] ""val": 9500, "label": "PAPUA SELATAN""
- [V] ""val": 9600, "label": "PAPUA TENGAH""
- [V] ""val": 9700, "label": "PAPUA PEGUNUNGAN""
- [V] ""last_update": "2026-08-28 03:32:27""

### S3. BPS WebAPI, household characteristics by poverty status (var 207), 2025, shape probe p08
- URL: https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/207/th/125/key/{KEY}/
- Saved: probes/p08_data_207_th125_shape.clean.txt
- [V] ""label": "Rumah Tangga Miskin""
- [V] ""label": "Sumber penghasilan utama rumah tangga (%)""
- [V] ""label": "d. Lainnya""

### S4. BPS WebAPI, variable search "pembangunan manusia", probe p14
- URL: https://webapi.bps.go.id/v1/api/list/model/var/lang/ind/domain/0000/keyword/pembangunan%20manusia/key/{KEY}/
- Saved: probes/p14_varsearch_ipm.clean.txt
- [V] ""var_id": 2205, "title": "[Metode Baru] Indeks Pembangunan Manusia (Umur Harapan Hidup Hasil Long Form SP2020)""
- [V] "Umur Harapan Hidup (UHH) menggunakan hasil Long Form Sensus Penduduk 2020 (SP2020)"

### S5. BPS WebAPI, households using electricity by regency (var 2832), 2025, shape probe p19
- URL: https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/2832/th/125/key/{KEY}/
- Saved: probes/p19_data_2832_th125_shape.clean.txt
- [V] ""val": 2832, "label": "Persentase Rumah Tangga yang menggunakan Listrik (PLN/Non PLN)""
- [V] ""last_update": "2026-08-29 08:15:47""

### S6. BPS WebAPI, variable search "stunting", probe p20
- URL: https://webapi.bps.go.id/v1/api/list/model/var/lang/ind/domain/0000/keyword/stunting/key/{KEY}/
- Saved: probes/p20_varsearch_stunting.clean.txt
- [V] "Kabupaten/Kota yang tidak ditampilkan nilai Indeks Khusus Penanganan Stunting (IKPS) adalah wilayah yang memiliki indikator penyusun IKPS dengan Relative Standard Error di atas 25 persen."

### S7. BPS WebAPI, press releases on poverty, page 2, probe p29
- URL: https://webapi.bps.go.id/v1/api/list/model/pressrelease/lang/ind/domain/0000/keyword/kemiskinan/page/2/key/{KEY}/
- Saved: probes/p29_brs_kemiskinan_p2.clean.txt
- [V] "Indeks Pembangunan Manusia (IPM) Indonesia tahun 2022 mencapai 72,91, meningkat 0,62 poin (0,86 persen) dibandingkan tahun sebelumnya (72,29)"
- [V] "dibandingkan tahun sebelumnya (73,77)"
- [V] "Persentase Penduduk Miskin Maret 2022 turun menjadi 9,54 persen"

### S8. BPS news 702, "Memahami Perbedaan Angka Kemiskinan versi Bank Dunia dan BPS", 2 May 2025
- URL: https://webapi.bps.go.id/v1/api/view/model/news/lang/ind/domain/0000/id/702/key/{KEY}/ (web: https://www.bps.go.id/id/news/2025/05/02/702/memahami-perbedaan-angka-kemiskinan-versi-bank-dunia-dan-bps.html)
- Saved: probes/p25_news_702.txt
- [V] "Di atas kelompok miskin, terdapat kelompok rentan miskin (1,0-1,5 x GK), kelompok menuju kelas menengah (1,5-3,5 GK), kelas menengah (3,5-17 x GK), dan kelas atas (17 x GK)."
- [V] "Kondisi September 2024, persentase kelompok miskin adalah 8,57 persen (24,06 juta jiwa), kelompok rentan miskin adalah 24,42 persen (68,51 juta jiwa); kelompok menuju kelas menengah 49,29 persen (138,31 juta jiwa), kelas menengah 17,25 persen (48,41 juta jiwa), dan kelas atas 0,46 persen (1,29 juta jiwa)."
- [V] "penduduk yang berada di atas garis kemiskinan (GK) belum tentu otomatis tergolong sejahtera atau kaya"
- [V] "Tahun 2024, Susenas dilaksanakan pada bulan Maret dengan cakupan 345.000 rumah tangga di seluruh Indonesia, dan pada bulan September dengan cakupan 76.310 rumah tangga."
- [V] "Rata-rata rumah tangga miskin terdiri dari 4,71 anggota rumah tangga, sehingga garis kemiskinan untuk satu rumah tangga secara rata-rata nasional adalah Rp2.803.590 per bulan."

### S9. BPS, BRS No. 80/08/Th. XXIX, "Profil Kemiskinan di Indonesia Maret 2026", 5 August 2026
- URL: BRS 167857, PDF link from the WebAPI press-release list (download.php token; re-fetch via the list)
- Saved: src/bps_brs_poverty_mar2026/bps_brs_poverty_mar2026.txt; src/bps_brs_poverty_mar2026/bps_brs_poverty_mar2026.layout.txt
- [V] "Terlihat bahwa persentase penduduk miskin terbesar berada di wilayah Pulau Maluku dan Papua, yaitu sebesar 18,06 persen. Sementara itu, persentase penduduk miskin terendah berada di Pulau Kalimantan, yaitu sebesar 4,94 persen. Namun demikian, dari sisi jumlah, sebagian besar penduduk miskin masih berada di Pulau Jawa (12,02 juta orang)"
- [V] "Maluku dan Papua 6,04 25,14 18,06 0,18 1,26 1,44"
- [V] "Indonesia 6,34 10,67 8,07 10,83 12,10 22,93"
- [V] "Beras masih memberi sumbangan terbesar, yakni sebesar 20,52 persen di perkotaan dan 24,60 persen di perdesaan."
- [V] "Besarnya sumbangan GKM terhadap GK pada Maret 2026 di perkotaan sebesar 73,91 persen dan di perdesaan sebesar 76,06 persen."
- [V] "Garis Kemiskinan pada Maret 2026 tercatat sebesar Rp669.235,00/kapita/bulan dengan komposisi Garis Kemiskinan Makanan sebesar Rp499.886,00 (74,70 persen)"
- [V] "Secara rata-rata, Garis Kemiskinan per rumah tangga miskin pada Maret 2026 adalah sebesar Rp3.091.866,00/bulan"
- [V] "Sementara jika dibandingkan Maret 2025, terjadi kenaikan sebesar 9,86 persen."
- [V] "Peningkatan jumlah dan persentase penduduk miskin pada September 2022 terjadi akibat kenaikan harga bahan bakar minyak."
- [V] "Adapun pendataan Susenas Maret 2026 dilakukan pada Februari 2026."
- [V] "Jawa 6,54 10,15 7,60 7,30 4,72 12,02"
- [V] "Kalimantan 4,02 5,91 4,94 0,36 0,51 0,87"
- [V] "Maret 2026 10,83 6,34"
- [V] "Maret 2026 12,10 10,67"
- [V] "Rokok kretek filter memberikan sumbangan terbesar kedua terhadap GK (10,83 persen di perkotaan dan 10,18 persen di perdesaan)."
- [V] "Papua Barat 9,60 8,14 24,32 23,71 19,58 18,68"
- [V] "Papua Barat Daya 7,27 7,48 30,77 30,18 17,50 16,49"
- [V] "Papua 5,85 6,09 38,00 38,19 17,82 18,39"
- [V] "Papua Selatan 4,93 4,00 27,79 25,77 19,26 18,54"
- [V] "Papua Tengah 6,54 4,18 39,14 39,37 29,45 30,41"
- [V] "Papua Pegunungan 13,06 16,72 30,25 27,95 27,21 26,34"

### S10. BPS, BRS No. 19/02/Th. XXIX, "Profil Kemiskinan di Indonesia September 2025", 5 February 2026
- URL: BRS 167822, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_poverty_sep2025/bps_brs_poverty_sep2025.txt; src/bps_brs_poverty_sep2025/bps_brs_poverty_sep2025.layout.txt
- [V] "Beras masih memberi sumbangan terbesar, yakni sebesar 21,10 persen di perkotaan dan 24,62 persen di perdesaan."
- [V] "persentase penduduk miskin terbesar berada di wilayah Pulau Maluku dan Papua, yaitu sebesar 18,22 persen."
- [V] "sebagian besar penduduk miskin masih berada di Pulau Jawa (12,32 juta orang)"

### S11. BPS, BRS No. 63/07/Th. XXVIII, "Profil Kemiskinan di Indonesia Maret 2025", 25 July 2025
- URL: BRS 149542, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_poverty_mar2025/bps_brs_poverty_mar2025.txt; src/bps_brs_poverty_mar2025/bps_brs_poverty_mar2025.layout.txt
- [V] "Beras masih memberi sumbangan terbesar, yakni sebesar 21,06 persen di perkotaan dan 24,91 persen di perdesaan."
- [V] "persentase penduduk miskin terbesar berada di wilayah Pulau Maluku dan Papua, yaitu sebesar 18,90 persen."
- [V] "sebagian besar penduduk miskin masih berada di Pulau Jawa (12,56 juta orang)"

### S12. BPS, BRS No. 50/07/Th. XXVII, "Profil Kemiskinan di Indonesia Maret 2024", 1 July 2024
- URL: BRS 67679, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_poverty_mar2024/bps_brs_poverty_mar2024.txt; src/bps_brs_poverty_mar2024/bps_brs_poverty_mar2024.layout.txt
- [V] "Beras 21,84 Beras 25,93"
- [V] "Nilai Tukar Petani (NTP) pada Maret 2024 sebesar 119,39, meningkat 7,70 persen"
- [V] "Berbagai program bansos disalurkan pada Januari–Maret 2024, antara lain Bantuan Pangan Beras, Bantuan Langsung Tunai (BLT) Mitigasi Risiko Pangan, Bantuan Pangan Non Tunai (BPNT), Program Keluarga Harapan (PKH) dan Program Indonesia Pintar (PIP)."

### S13. BPS, BRS No. 47/07/Th. XXVI, "Profil Kemiskinan di Indonesia Maret 2023", 17 July 2023
- URL: BRS 65907, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_poverty_mar2023/bps_brs_poverty_mar2023.layout.txt
- [V] "Beras 19,35 Beras 23,73"

### S14. BPS, BRS No. 07/01/Th. XXVI, "Profil Kemiskinan di Indonesia September 2022", 16 January 2023
- URL: BRS 63066, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_poverty_sep2022/bps_brs_poverty_sep2022.txt; src/bps_brs_poverty_sep2022/bps_brs_poverty_sep2022.layout.txt
- [V] "Beras 18,98 Beras 22,96"
- [V] "secara nasional harga eceran beberapa komoditas pokok mengalami kenaikan, antara lain beras (1,46 persen)"

### S15. BPS, BRS No. 104/11/Th. XXVIII, "Indeks Pembangunan Manusia (IPM) 2025", 5 November 2025
- URL: BRS 149620, PDF link from the WebAPI press-release list
- Saved: src/bps_brs_ipm_2025/bps_brs_ipm_2025.txt
- [V] "Indeks Pembangunan Manusia (IPM) Indonesia tahun 2025 mencapai 75,90, meningkat 0,88 poin atau 1,17 persen dibandingkan tahun sebelumnya yang sebesar 75,02."
- [V] "Umur Harapan Hidup saat Lahir dari hasil Long Form SP2020"

### S16. BPS, *Penghitungan dan Analisis Kemiskinan Makro di Indonesia Tahun 2025* (Vol. 17, cat. 3205022), November 2025
- URL: publication 69563c639b0a87bb38837064, PDF link from the WebAPI publication list (released 2025-11-28, 20.67 MB)
- Saved: src/bps_pakmi_2025/bps_pakmi_2025.txt; src/bps_pakmi_2025/bps_pakmi_2025.layout.txt
- [V] "Dilarang mengumumkan, mendistribusikan, mengkomunikasikan, dan/atau menggandakan sebagian atau seluruh isi buku ini untuk tujuan komersial tanpa izin tertulis dari Badan Pusat Statistik"
- [V] "Garis Kemiskinan pada Maret 2025 tercatat sebesar Rp609.160,00 per"
- [V] "meningkat 4,5 persen dibandingkan Maret 2024."
- [V] "Dengan rata-rata jumlah anggota rumah tangga miskin sebanyak 4,72 orang, nilai Garis Kemiskinan per rumah tangga setara dengan Rp2.875.235,00 per bulan."
- [V] "Pada Maret 2025, persentase penduduk miskin ekstrem yang mengacu pada garis kemiskinan ekstrem Bank Dunia sebesar US$2,15 (2017 PPP) per kapita per hari tercatat sebesar 0,85 persen atau sekitar 2,38 juta orang."
- [V] "kepala rumah tangga miskin rata-rata berusia 50,40 tahun, sedikit lebih tinggi daripada kepala rumah tangga yang tidak miskin, yang berusia rata-rata 50,13 tahun."
- [V] "yaitu 6,73 tahun, dibandingkan dengan 9,03 tahun pada kepala rumah tangga yang tidak miskin."
- [V] "Sebagian Besar Kepala Rumah Tangga Miskin Berpendidikan Rendah (Tidak Tamat SD/Sederajat atau Tamat SD/Sederajat) yakni sebesar 62,72 persen"
- [V] "nilai Head Count Index (HCI) untuk rumah tangga dengan kepala rumah tangga perempuan tercatat sebesar 6,01 persen."
- [V] "untuk rumah tangga dengan kepala laki-laki, yaitu sebesar 6,92 persen."
- [V] "cenderung lebih sedikit mengalami kemiskinan dibandingkan rumah tangga dengan"
- [V] "4,72 3,73"
- [V] "10,49 11,99"
- [V] "kepala rumah tangga yang tergolong buta huruf (tidak mampu membaca dan menulis dalam huruf Latin atau huruf lainnya) di rumah tangga miskin mencapai 7,72 persen, lebih tinggi daripada persentase kepala rumah tangga buta huruf di rumah tangga tidak miskin, yang sebesar 2,92 persen"
- [V] "Secara umum, rumah tangga miskin cenderung bergantung pada sektor pertanian sebagai sumber penghasilan utama, dengan persentase mencapai 45,67 persen."
- [V] "Pertanian 25,90 63,04 45,67 13,42 53,29 29,32 9,89 10,35 10,22"
- [V] "rumah tangga dengan penghasilan utama dari sektor pertanian memiliki HCI tertinggi, yaitu 10,22 persen"
- [V] "dengan HCI sebesar 6,48 persen. Sementara itu, HCI untuk rumah tangga yang kepala rumah tangganya tidak bekerja tercatat 6,32 persen"
- [V] "jasa sebesar 4,40 persen."
- [V] "sebagian besar kepala rumah tangga bekerja di sektor informal yaitu sebesar 62,29 persen."
- [V] "kepala rumah tangga tidak miskin umumnya bekerja di sektor formal yaitu sebesar 40,52"
- [V] "rumah tangga yang kepala rumah tangganya adalah pekerja bebas berada pada angka tertinggi, yaitu 10,83 persen"
- [V] "bekerja sebagai pekerja keluarga atau tidak dibayar sebesar 8,56 persen."
- [V] "mencapai 16,00 persen, jauh lebih tinggi dibandingkan dengan rumah tangga tidak miskin, yang hanya sebesar 4,56 persen."
- [V] "jenis atap ini kurang sensitif dalam membedakan antara rumah tangga miskin dan tidak miskin."
- [V] "memiliki HCI sebesar 6,61 persen dan 6,89 persen."
- [V] "Jawa Tengah 9,10 0,35 3,90"
- [V] "Bangka Belitung 3,89 0,64 16,50"
- [V] "20,54"
- [V] "data Susenas (weight) yang digunakan pada tahun 2025 merupakan penimbang proyeksi penduduk hasil Survei Penduduk Antar Sensus (SUPAS) 2015."
- [V] "Lampiran 3 Sampling Error Persentase Penduduk Miskin di Wilayah Perkotaan Menurut Provinsi, Maret 2025"

### S17. BPS, *Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2025* (Vol. 17), November 2025
- URL: publication f7534097ff9c717e794cd6e1, PDF link from the WebAPI publication list (released 2025-11-28, 26.19 MB)
- Saved: src/bps_dikk_2025/bps_dikk_2025.txt; src/bps_dikk_2025/bps_dikk_2025.layout.txt
- [V] "245 dari 514 Kabupaten/Kota memiliki persentase penduduk miskin kurang dari angka nasional"
- [V] "269 dari 514 Kabupaten/Kota memiliki persentase penduduk miskin lebih dari angka nasional"
- [V] "Penimbang yang digunakan dalam penghitungan kemiskinan kabupaten/ kota tahun 2025 ini menggunakan hasil proyeksi penduduk dari data Survei Penduduk Antar Sensus 2015 (SUPAS 2015)."
- [V] "Publikasi tahun 2025 ini menyajikan indikator kemiskinan yang mencakup seluruh 514 kabupaten/kota di Indonesia. Sejak 2024 cakupan tersebut tersebar pada 38 provinsi"
- [V] "4 provinsi baru yaitu Provinsi Papua Barat Daya, Provinsi Selatan, Papua Tengah, dan Papua Pegunungan."
- [V] "Keterbatasan jumlah sampel untuk populasi referensi di level kabupaten/kota."
- [V] "Estimasi di tingkat kabupaten/kota tidak dapat dibedakan berdasarkan perkotaan dan perdesaan."
- [V] "2. Menentukan P0 sementara kabupaten/kota ke-i di provinsi ke-j yaitu dengan cara mengalikan pertumbuhan P0 provinsi ke-j periode t ke t-1 dengan P0 kabupaten ke-i pada tahun t-1."
- [V] "3. Menetapkan Garis Kemiskinan dengan cara menarik titik potong antara GKS dan P0 sementara."
- [V] "Catatan: Not Applicable (NA) menunjukan bahwa data tidak dapat ditampilkan karena nilai relative standar error (RSE) lebih dari 50 persen"
- [V] "sejak tahun 2002 BPS telah menyajikan data dan informasi kemiskinan untuk tingkat kabupaten/kota."
- [V] "Sumber data yang digunakan untuk menghitung kemiskinan di tingkat kabupaten/kota tahun 2025 adalah data Susenas Modul Konsumsi dan Pengeluaran Maret 2025 (VSEN25.KP)."
- [V] "7 Supiori 9,47 42,56 12,241 4,955 618.030"
- [V] "16 Sumba Tengah 22,81 29,23 5,715 1,891 397.817"
- [V] "27 Sampang 213,98 20,61 2,059 0,325 504.557"
- [V] "1 Bogor 401,86 6,26 1,040 0,234 531.412"
- [V] "7 Malang 235,63 8,78 0,895 0,154 436.153"
- [V] "9 Jember 216,76 8,67 0,533 0,051 474.903"
- [V] "Nias Barat 22,47%"
- [V] "Sampang 20,61%"
- [V] "Melawi 10,51%"
- [V] "Boalemo 16,37%"
- [V] "Sumba 29,23%"
- [V] "Supiori 42,56"
- [V] "15 Kota Sawahlunto 1,79 2,72 0,331 0,122 545.725"
- [V] "Kota Depok 2,31%"
- [V] "8 Kota Balikpapan 12,88 1,97 0,343 0,095 836.374"
- [V] "16 Kota Kendari 18,38 4,18 0,554 0,113 554.111"
- [V] "Badung 1,90%"
- [V] "Kota Ternate 8,51 ww 3,34 0,225 0,023 753.052"

### S18. BPS, *Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2014* (released 2016-05-10)
- URL: publication c293b21cb730b9fc035f090d, PDF link from the WebAPI publication list
- Saved: src/bps_dikk_2014/bps_dikk_2014.txt
- [V] "menyajikan data dan informasi kemiskinan untuk tingkat kabupaten/kota dengan menggunakan data Susenas Kor (tahun 2008 menggunakan susenas modul konsumsi)."
- [V] "Sumber data yang digunakan untuk menghitung kemiskinan di tingkat kabupaten/kota adalah data Susenas Modul Konsumsi Triwulan I,II,III tahun 2014 dan triwulan IV tahun 2013. Keempat set data dilakukan penggabungan sehingga jumlah sampel sekitar 300.000 rumah tangga."
- [V] "Data Susenas modul konsumsi gabungan di olah menjadi data yang mewakili kondisi bulan September 2014 (triwulan III)."
- [V] "Mulai tahun 2011, Susenas modul konsumsi dilakukan setiap triwulan dengan jumlah sampel sekitar 75.000 rumah tangga per triwulannya."

### S19. BPS and UNICEF, *Kesejahteraan Anak Indonesia: Analisis Kemiskinan Anak Moneter 2022* (released 2023-12-22)
- URL: publication ffcab19c6d3899bf71112a7f, PDF link from the WebAPI publication list
- Saved: src/bps_child_poverty_2022/bps_child_poverty_2022.txt; src/bps_child_poverty_2022/bps_child_poverty_2022.layout.txt
- [V] "Pada tahun 2022, tingkat kemiskinan anak di Indonesia mencapai 11,80 persen atau menurun sebesar 0,84 persen poin dan kembali ke level yang sama dengan tahun 2019 (sebelum pandemi) dan saat itu angka kemiskinan anak tercatat sebesar 11,76 persen."
- [V] "Situasi pandemi yang mulai mereda terlihat juga berpengaruh terhadap penurunan persentase anak miskin menjadi 9,54 persen pada tahun"
- [V] "Ketika batasan kemiskinan ditingkatkan menjadi 1,2 GK, persentase anak miskin meningkat hampir dua kali lipat. Hal tersebut menunjukkan jika banyak anak yang rawan miskin atau memiliki perekonomian yang sangat dekat dengan kemiskinan. Lebih jauh lagi ketika batasan kemiskinan ditingkatkan menjadi 2 GK, maka lebih dari separuh anak di Indonesia dikategorikan miskin."
- [V] "11,76 12,23 12,64 11,80"
- [V] "20,59 21,35 21,82 21,06"
- [V] "56,43 57,23 58,87"
- [V] "persentase anak miskin di rumah tangga dengan KRT perempuan lebih tinggi daripada KRT laki-laki."

### S20. BPS-Statistics Indonesia, "Term of Use" (website), read 29 Oct 2026
- URL: https://www.bps.go.id/en/term-of-use
- Saved: src/bps_terms_en/page.txt
- [V] "The content available on this website is provided to you free of charge, worldwide, on a continuous and non-exclusive basis for the purposes of: (i) using the data for both commercial and non-commercial purposes; (ii) copying, distributing, and/or transmitting the content; and (iii) utilizing the content and/or services for development, modification, or extraction for any third party by any means."
- [V] "The citation should include the title of the content, accessed date, the author (if applicable), and a direct link to the original content on the Website."
- [V] "not making any false endorsements or associations that imply BPS-Statistics Indonesia endorses, sponsors, or is associated with your personal or business activities"

### S21. CNBC Indonesia, "10 Tahun Era Jokowi, 67,69 Juta Warga Kelas Menengah RI Nyaris Miskin", 28 August 2024
- URL: https://www.cnbcindonesia.com/news/20240828145845-4-567135/10-tahun-era-jokowi-6769-juta-warga-kelas-menengah-ri-nyaris-miskin
- Saved: src/cnbc_rentan_2024/page.txt
- [V] "Demikian juga dengan angka kelompok masyarakat rentan miskin yang ikut membengkak dari 2019 sebanyak 54,97 juta orang atau 20,56%, menjadi 67,69 juta orang atau 24,23% dari total penduduk pada 2024."
- [V] "Rentan miskin ialah 1-1,5 kali garis kemiskinan atau Rp 582,93 ribu sampai dengan Rp 874,39 ribu."
- [V] "Bahwa memang kami identifikasi masih ada scarring effect dari Pandemi Covid-19 terhadap ketahanan dari kelas menengah," ucap Plt Kepala BPS Amalia Adininggar Widyasanti saat rapat kerja dengan Komisi XI DPR terkait RAPBN 2025, Jakarta, Rabu (28/8/2024)."

### S22. Kontan, "BPS mengklaim angka kemiskinan periode Maret 2011 turun 3,2%", 2011
- URL: https://nasional.kontan.co.id/news/bps-mengklaim-angka-kemiskinan-periode-maret-2011-turun-32--1
- Saved: src/kontan_2011_rice/page.txt
- [V] "beras memberikan sumbangan sebesar 25,45% untuk penduduk di perkotaan dan 32,81% di pedesaan."

### S23. Katadata, "Bapanas Klaim Bantuan Pangan Beras Punya Andil Menurunkan Kemiskinan", 17 July 2024
- URL: https://katadata.co.id/amp/berita/industri/6697475f879ae/bapanas-klaim-bantuan-pangan-beras-punya-andil-menurunkan-kemiskinan
- Saved: src/katadata_bapanas_rice_aid/page.txt
- [V] "17/7/2024, 11.23 WIB"
- [V] "BPS pada Juli 2024 mencatat, program banpang (bantuan pangan) ini berpengaruh terhadap tingkat kemiskinan di mana persentase penduduk miskin pada Maret 2024 sebesar 9,03%, menurun 0,33% terhadap Maret 2023, dan menurun 0,54% terhadap September 2022," kata Arief di Jakarta, Selasa."
- [V] "kontribusi beras terhadap kemiskinan cukup tinggi, terutama di wilayah pedesaan yang mencapai 25,93%. Sedangkan di wilayah perkotaan, kontribusi mencapai 21,84%."

### S24. The Jakarta Post (Deni Ghifari), "Poverty at record low as govt seeks to redefine threshold", 9 February 2026
- URL: https://www.thejakartapost.com/business/2026/02/09/poverty-at-record-low-as-govt-seeks-to-redefine-threshold
- Saved: src/jakpost_feb2026_threshold/page.txt
- [V] "Published on Feb. 9, 2026"
- [V] "Poverty Alleviation Acceleration Agency (BP Taskin) head Budiman Sudjatmiko told The Jakarta Post on Monday that current poverty line was set "very low" and therefore risked "statistical invisibility" as the population vulnerable to poverty is out of the equation even though they are just "one shock away" from falling into extreme poverty."

### S25. World Bank (2023), *Indonesia Poverty Assessment: Pathways Towards Economic Security*
- URL: https://documents1.worldbank.org/curated/en/099041923101015385/pdf/P17567409bd69f01809b940840b40608e56.pdf
- Saved: src/wb_poverty_assessment_2023/wb_pa_2023.txt
- [V] "this work may be reproduced, in whole or in part, for noncommercial purposes as long as full attribution to this work is given."
- [V] "In 2019, 40 percent of Indonesians were economically insecure. Most of these households are non-poor but can fall into poverty when exposed to a shock."
- [V] "This consumption level was IDR 530,000 in 2016, equivalent to 1.5 times the poverty line."
- [V] "Note that references cited within the Box applied Indonesia's official poverty line while here the deflated international poverty lines are used."
- [V] "moving the poverty lines annually as well as independently across provinces and urban/rural erodes comparability, especially between provinces and when comparing urban to rural areas."
- [V] "In practice, the minimum standard of living represented by lines in Eastern Indonesia and other initially poorer regions increased by more than in initially richer regions, obscuring the convergence of these regions."
- [V] "For example, the US$ 3.20 2011 PPP poverty line has doubled over the last 20 years due to prices, while the national poverty line nearly tripled due to prices and changes in diet."
- [V] "so that by 2022 a slight majority of the poor were residing in urban areas"
- [V] "urbanization is partly driven by a re-classification of rural settlements becoming urban"
- [V] "Combined, they hold 76 percent of Indonesia's poor in 2022. The lagging regions, in contrast, were home to only 12 percent of the poor."
- [V] "became more concentrated in lagging regions"
- [V] "Only about 15 percent of households were net producers."
- [V] "(63 percent for the bottom 40 percent)."
- [V] "push an additional 6.6 million Indonesians (or 2.4 percent of the population) into poverty"
- [V] "while the panel information for national surveys is currently not made available."

### S26. OpenAlex abstracts: McCulloch (2008); Warr & Yusuf (2013); Faharuddin et al. (2022); Dartanto (2010)
- URL: https://api.openalex.org/works?search=rice%20prices%20and%20poverty%20in%20Indonesia (DOIs: 10.1080/00074910802001579; 10.1111/1467-8489.12015; 10.1108/jabes-06-2021-0066; Dartanto, RePEc mpra 31451)
- Saved: src/openalex_mcculloch2008/abstracts.txt
- [V] "I show that only around a quarter of all households plant rice. A large majority of the population, including in rural areas, consume more rice than they produce and most are therefore harmed by higher rice prices."
- [V] "Spikes in international food prices in 2007–2008 worsened poverty incidence in Indonesia, both rural and urban, but only by small amounts."
- [V] "But it did this only by imposing large and permanent increases in both domestic rice prices and poverty incidence."
- [V] "The 20% increase in the price of each food group causes an increase in the headcount ratio by 1.360 points (rice), 0.737 points (vegetables) and 0.636 points (fish)."
- [V] "This paper does not consider the positive impact of rising food prices on food-producing households."
- [V] "The simulation result showed that a 60 per cent increase in world rice price raises the head count index by 0.81 per cent which is equivalent to an increase in the number of poor by 1, 687, 270."

### S27. OpenAlex abstract: World Bank (2006), *Making the New Indonesia Work for the Poor*
- URL: https://api.openalex.org/works?search=Making%20the%20New%20Indonesia%20Work%20for%20the%20Poor (DOI 10.1596/8172)
- Saved: src/openalex_wb2006/abstracts.txt
- [V] "poverty rates that increased by over one-third during the crisis fell back to pre-crisis levels in 2005, despite rising somewhat in 2006 largely driven by hefty rice price increases in late 2005 and early 2006."

### S28. OpenAlex abstract: Pritchett, Suryahadi & Sumarto (2000), "Quantifying Vulnerability to Poverty", World Bank PRWP 2437
- URL: https://api.openalex.org/works?search=Quantifying%20vulnerability%20to%20poverty%20a%20proposed%20measure%20applied%20to%20Indonesia (DOI 10.1596/1813-9450-2437)
- Saved: src/openalex_pritchett2000/abstracts.txt
- [V] "First they show that if the poverty line is set so that the headcount poverty rate is twenty percent, the proportion of households vulnerable to poverty is roughly 30-50 percent. In addition to the twenty percent currently poor, an additional 10-30 percent of the population is at substantial risk of poverty."

### S29. OpenAlex abstracts: Astuti, Asra & Ilmma (2012), RIEBS; Akita & Dariwardani (2013), IUJ working paper
- URL: https://api.openalex.org/works?search=poverty%20dynamics%20in%20Indonesia%202008-2010
- Saved: src/openalex_astuti2012/abstracts.txt
- [V] "The matrix indicates that the incidence of transient and chronic poverty for the period 2008–2010 was 23.2 per cent, much higher than the figure of 13.3 per cent derived by using the static poverty approach in 2010."
- [V] "We found that while 11% of rural people and 7% of urban people are chronically poor, there are a large number of transiently poor people in Indonesia."

### S30. OpenAlex abstracts: Sugiharti et al. (2022); TNP2K (2013)
- URL: https://api.openalex.org/works?search=vulnerability%20to%20poverty%20Indonesia%20Suryahadi (DOI 10.25133/jpssv302022.025)
- Saved: src/openalex_vulnerability/abstracts.txt
- [V] "The results indicate that the largest component of poverty among households was chronic (77%)."
- [V] "Results show that about 80% of households with a 100% vulnerability index in 2000 were poor in 2007."

### S31. OpenAlex abstracts: Warr & Yusuf (2010); Pratikto, Ikhsan & Mahi (2015)
- URL: https://api.openalex.org/works?search=Ikhsan%20rice%20price%20adjustment%20poor
- Saved: src/openalex_ikhsan2005/abstracts.txt
- [V] "The import ban shielded Indonesia's internal rice market from the temporary world price increases from 2007 to 2008, but did so at the expense of permanently increasing both rice prices and poverty incidence."
- [V] "In general, the results show that food inflation has the major adverse impact on the poor."

### S32. Kemenkes BKPK, "SSGI 2024: Prevalensi Stunting Nasional Turun Menjadi 19,8%", 27 May 2025
- URL: https://www.badankebijakan.kemkes.go.id/ssgi-2024-prevalensi-stunting-nasional-turun-menjadi-198/
- Saved: src/kemkes_ssgi2024_news/page.txt
- [V] "Survei nasional yang menjadi rujukan utama dalam upaya percepatan penurunan stunting ini mencatat penurunan prevalensi stunting nasional, dari 21,5% pada 2023 menjadi 19,8% pada 2024."
- [V] "Senin (26/5/2025)"
- [V] "Menteri Kesehatan RI, Budi Gunadi Sadikin"
- [V] "terutama di enam provinsi dengan jumlah balita stunting terbesar, yaitu Jawa Barat (638.000 balita), Jawa Tengah (485.893 balita), Jawa Timur (430.780 balita), Sumatera Utara (316.456 balita), Nusa Tenggara Timur (214.143 balita), dan Banten (209.600 balita)."
- [V] "Kalau enam provinsi ini bisa kita turunkan 10%, maka secara nasional kita bisa turun 4–5%. Karena 50% anak stunting ada di enam daerah ini,"
- [V] "Kepala BKPK Kemenkes RI, Prof. Asnawi Abdullah"
- [V] "Prevalensi stunting sangat bervariasi. Misalnya, pada kelompok pendapatan sangat rendah, angkanya jauh lebih tinggi dibandingkan kelompok pendapatan tinggi."
- [V] "SSGI 2024 dilaksanakan di 38 provinsi dan 514 kabupaten/kota"

### S33. Kemenkes BKPK, *Survei Status Gizi Indonesia (SSGI) 2024 Dalam Angka* (352 pages; PDF created 15 Aug 2025)
- URL: https://www.badankebijakan.kemkes.go.id/survei-status-gizi-indonesia-ssgi-2024/ → https://drive.google.com/file/d/1FmhMtFsElv0l95YNGqsoKy5xJh-m-glM/view ; repository record https://www.badankebijakan.kemkes.go.id/repositori/id/eprint/5861/
- Saved: src/kemkes_ssgi2024_book/ssgi2024.txt; src/kemkes_ssgi2024_book/ssgi2024.layout.txt; src/kemkes_repo_ssgi2024/page.txt
- [V] "dari 34.500 Blok Sensus (BS) yang tersebar di 514 kabupaten/kota."
- [V] "status ekonomi yang dihitung dari kepemilikan aset di rumah tangga."
- [V] "Terbawah 29,8 29,1 - 30,5 24,0 23,5 - 24,6 1,8 1,7 - 2 7,8 7,4 - 8,1 2,3 2,1 - 2,5"
- [V] "Teratas 12,1 11,7 - 12,6 10,1 9,8 - 10,5 0,7 0,7 - 0,8 4,4 4,2 - 4,6 5,3 5,0 - 5,6"
- [V] "Perkotaan 17,8 17,4 - 18,1"
- [V] "Perdesaan 22,7 22,3 - 23,1"
- [V] "Petani/Buruh Tani 26,0 25,5 - 26,5"
- [V] "Nelayan 28,4 27,0 - 29,8"
- [V] "Aceh Barat Daya 36,2 28,8 - 43,6 24,2 17,0 - 31,3 1,6 0,0 - 3,2 7,1 4,7 - 9,5 1,7 1,7 - 0,9"
- [V] "Full text not available from this repository."

### S34. Kemenkes, *Buku Saku Hasil Survei Status Gizi Indonesia (SSGI) 2022*
- URL: https://repository.badankebijakan.kemkes.go.id/id/eprint/4855/3/Buku%20Saku%20SSGI%202022%20rev%20270123%20OK.pdf
- Saved: src/kemkes_ssgi2022_bukusaku/ssgi2022.txt
- [V] "Pengumpulan data di 486 Kabupaten/Kota pada 33 Provinsi di Indonesia*"
- [V] "Angka stunting SSGI turun dari 24.4% di 2021 menjadi 21.6% di 2022"

### S35. Kemenkes BKPK, "Hasil Utama SKI 2023" (frequently asked questions)
- URL: https://www.badankebijakan.kemkes.go.id/daftar-frequently-asked-questions-seputar-hasil-utama-ski-2023/hasil-utama-ski-2023/
- Saved: src/kemkes_ski2023_faq/page.txt
- [V] "SKI 2023 menghasilkan keterwakilan kabupaten/kota sehingga dalam perhitungan prevalensi stunting menggunakan pembobotan yang ditentukan oleh BPS pusat."
- [V] "Tren Balita stunting nasional 2023 turun menjadi 21,5%."

### S36. SMERU Research Institute, Indonesia Poverty Maps (home and "About the Map")
- URL: https://povertymap.smeru.or.id/ ; https://povertymap.smeru.or.id/content/about-map
- Saved: src/smeru_povertymap/page.txt; src/smeru_povertymap_about/page.txt
- [V] "This work is licensed under a Creative Commons Attribution- Noncommercial 4.0 International License."
- [V] "In the absence of institutional arrangements, PDF formats of SMERU's publications may not be uploaded online and online content may only be published via a link to SMERU's website."
- [V] "However, the official poverty information from Statistics Indonesia at best provides reliable data down to the kota / kabupaten (city/district) level."
- [V] "SMERU developed the Poverty Map of Indonesia 2000 ; the first poverty map of Indonesia which estimated poverty rates down to the village level."
- [V] "updated its 2005 poverty map by combining the latest 2010 Population Census with 2010 Susenas and 2011 Podes."
- [V] "The model used to estimate poverty rates in the Poverty and Livelihood Map of Indonesia 2015 is a provincial urban/rural model (totaled to 65 estimation models)."

### S37. Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta (Wikisource transcription)
- URL: https://id.wikisource.org/wiki/Undang-Undang_Republik_Indonesia_Nomor_28_Tahun_2014
- Saved: src/uu28_2014_wikisource/page.txt
- [V] "Pengumuman, Pendistribusian, Komunikasi, dan/atau Penggandaan segala sesuatu yang dilaksanakan oleh atau atas nama pemerintah, kecuali dinyatakan dilindungi oleh peraturan perundang-undangan, pernyataan pada Ciptaan tersebut, atau ketika terhadap Ciptaan tersebut dilakukan Pengumuman, Pendistribusian, Komunikasi, dan/atau Penggandaan;"
- [V] "pembuatan dan penyebarluasan konten Hak Cipta melalui media teknologi informasi dan komunikasi yang bersifat tidak komersial dan/atau menguntungkan Pencipta atau pihak terkait, atau Pencipta tersebut menyatakan tidak keberatan atas pembuatan dan penyebarluasan tersebut."
- [V] "Penggunaan, pengambilan, Penggandaan, dan/atau pengubahan suatu Ciptaan dan/atau produk Hak Terkait secara seluruh atau sebagian yang substansial tidak dianggap sebagai pelanggaran Hak Cipta jika sumbernya disebutkan atau dicantumkan secara lengkap untuk keperluan:"

### S38. cahyadsn/wilayah, README (Kemendagri region codes, Kepmendagri 100.1.1-6117/2022 and later)
- URL: https://raw.githubusercontent.com/cahyadsn/wilayah/master/README.md
- Saved: src/github_cahyadsn_wilayah/README.md
- [V] "| 91 | Papua* | 8 | 1 |"
- [V] "| 92 | Papua Barat | 7 | 0 |"
- [V] "| 93 | Papua Selatan | 4 | 0 |"
- [V] "| 94 | Papua Tengah | 8 | 0 |"
- [V] "| 95 | Papua Pegunungan | 8 | 0 |"
- [V] "| 96+ | Papua Barat Daya | 5 | 1 |"
- [V] "UU No 14 Tahun 2022 tentang Pembentukan Provinsi Papua Selatan (LN.2022/No.157, TLN No.6803, jdih.setneg.go.id: 15 hlm., 25 Juli 2022)"
- [V] "UU No 15 Tahun 2022 tentang Pembentukan Provinsi Papua Tengah (LN.2022/No.158, TLN No.6804, jdih.setneg.go.id: 14 hlm., 25 Juli 2022)"
- [V] "UU No 16 Tahun 2022 tentang Pembentukan Provinsi Papua Pegunungan (LN.2022/No.159, TLN No.6805, jdih.setneg.go.id: 14 hlm., 25 Juli 2022)"
- [V] "UU No 29 Tahun 2022 tentang Pembentukan Provinsi Papua Barat Daya (_LN.2022/No.223, TLN No.6831, jdih.setneg.go.id: 15 hlm., 08 Desember 2022_)"

### S39. This repo: the old poverty case (README and committed records)
- URL: REPO/cases/poverty-map/README.md ; REPO/cases/poverty-map/web/src/data/article.json
- Saved: REPO/cases/poverty-map/README.md; REPO/cases/poverty-map/web/src/data/article.json
- [V] "26 are recoded by name"
- [V] "the post-2020 pemekaran — the Papua splits, 91xx/94xx → 92xx and 95xx–97xx)"
- [V] ""adm2_min": 344125, "adm2_max": 1253343, "adm2_ratio": 3.642"
- [V] ""median_within_province_ratio": 1.617"
- [V] ""between_share": 0.7155"
- [V] ""rmse_about_quadratic_trend_pp": 0.4063"
- [V] ""r2": 0.9776"

### S40. This repo: GDP case research, `docs/gdp/research/distribution.md`
- Saved: REPO/docs/gdp/research/distribution.md
- [V] "| Vulnerable | 1–1.5× |"
- [V] "By application through BPS's microdata service (Silastik). Fee-based (PNBP), free for some users. Usage agreement; no redistribution."
- [V] "Query: `https://api.worldbank.org/pip/v1/pip?country=IDN&year=all&povline=3&fill_gaps=false&format=csv`"
- [V] "- Licence: CC BY 4.0."

### S41. This repo: El Niño case research, `docs/elnino-rice/research/prices.md`
- Saved: REPO/docs/elnino-rice/research/prices.md
- [V] "Across the split window (December 2022 → February 2024), retail rose 23.2%."
- [V] "The fitted elasticity to the world price is 0.043."

### S42. This repo: night-lights case records (`context.json`, revamp spec)
- Saved: REPO/cases/nightlights-pulse/web/src/data/context.json; REPO/cases/nightlights-pulse/spec/revamp-2026-10.md
- [V] "Rasio Elektrifikasi (RE) Nasional sebesar 99,83%, dengan rincian RE PLN sebesar 98,45%, RE Non PLN sebesar 0,98% dan RE LTSHE sebesar 0,39%."
- [V] "sehingga sebagian besar diperkirakan tidak lagi berfungsi"
- [V] "High Resolution Electricity Access by Brian Min is licensed under CC BY 4.0"
- [V] "Data are currently available at the annual level from 2013 to 2020"
- [V] "BPS's 2025 household survey (Susenas): the share of households using electricity, by regency (variable 2832); by province, PLN only (variable 87) and any electricity (variable 772)."
- [V] "C-R1 ρ 0.563 (0.543) and C-R2 ρ 0.808 (0.819), both passed both times."

### S43. This repo: energy-readiness research on BPS's API terms (December 2022 API terms, read by that track, not re-read here)
- Saved: REPO/docs/energy-readiness/research/open-village-data.md
- [V] "§7: "BPS berkomitmen pada akses gratis dan terbuka ke API BPS untuk tujuan non-komersial" (free, open access for non-commercial use)."
- [V] "§4B: every view must show "Layanan ini menggunakan API Badan Pusat Statistik (BPS)" (this service uses the BPS API)."
- [V] "§4E: no selling, renting or sublicensing, and no earning revenue from the API, without a cooperation agreement."

### S44. Kemenkes BKPK, "Survei Status Gizi Indonesia (SSGI) 2024" download page
- URL: https://www.badankebijakan.kemkes.go.id/survei-status-gizi-indonesia-ssgi-2024/
- Saved: src/kemkes_ssgi2024_page/page.txt
- [V] "Buku Hasil SSGI 2024 Dalam Angka"
- [V] "© Badan Kebijakan Pembangunan Kesehatan"

### S45. Bisnis.com opinion, "Inflasi Beras Nasional", 26 February 2024 (search snippet only; the site returned 403)
- URL: https://ekonomi.bisnis.com/read/20240226/9/1744015/opini-inflasi-beras-nasional
- [S] "rice carries a weight of 3.43%" in the SBH 2022 consumer price basket (search summary wording, not the article's)

### S46. Search for SSGI 2025 results, 29 October 2026
- [S] Searches for "hasil SSGI 2025" returned only the SSGI 2024 announcement; no 2025 results were found.

### S47. Ikhsan (2005), rice prices and the poor (search snippet only)
- [S] "each 10% increase in the price of rice will lead to a 1% increase in the poor population" (search summary of Ikhsan 2005; the paper was not opened)

### Check run

The script reads this section, takes every `- [V] "…"` line, and looks for the quote (whitespace-normalised) in the
files on its block's `Saved:` line. A self-test that altered two quotes reported both as failures. Final run, 29
October 2026, from the scratch folder:

```
$ python3 -I scripts/check_quotes.py REPO/docs/poverty/research/who-where.md
[V] quotes: 243  passed: 243  failed: 0
[F]: 0  [S]: 3  [T]: 0
```

---

## 7. Decisions for the owner

1. **Anchor year.** Build on March 2025 regency figures now, or wait for March 2026 regency figures (DIKK 2026,
   expected about late November 2026). Province and island figures for March 2026 are already out.
2. **Long regency series.** Show only 2015–latest (one design), or also 2004–2014 with breaks marked (W-6).
3. **Near-poor method.** Accept the PIP calibration (V-2, with its validation V-2a), or show only BPS's published 1.0–1.5
   band.
4. **Change labels in the tool.** Confirm W-5's floors (1 point, 15% of the earlier rate, twice the noise floor), or
   ask BPS's PST service for regency standard errors first.
5. **Stunting.** Use SSGI 2024 against March 2024 poverty (O-1) and its pass marks. Decide whether to show SSGI 2022 and
   SKI 2023 at all, given their different designs.
6. **Kemenkes reuse.** Show SSGI regency figures with attribution and a link, or write to BKPK for permission first (no
   licence is stated).
7. **SMERU's 2015 village map.** Link only, or skip; the old case's registration is still pending.
8. **Indicators in "find your regency".** Which to include among P0, count, P1, P2, the line, the DIKK profiles, HDI,
   stunting and electricity.
