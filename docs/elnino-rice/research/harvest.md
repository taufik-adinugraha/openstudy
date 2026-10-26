# Harvest, buffers and farmers: research for the El Niño and rice revamp

Questions Q3 (less rice, or later rice?), Q6 (do pumps, reserves and imports soften the blow?) and
Q7 (who loses?). Researched 26 October 2026. BPS monthly data run from January 2018 to November
2026; September to November 2026 are BPS "potential" estimates, not measurements. News and reports
run to 21 October 2026.

## How to read this

**Terms, defined once**

- **KSA** (*Kerangka Sampel Area*, area sampling frame): BPS's survey of harvested rice area, used since 2018.
  Field officers visit fixed sample plots every month.
- **GKG** (*gabah kering giling*): dry, unmilled paddy, BPS's unit for production. **Beras** is milled rice.
  In 2024, 53.14 Mt of GKG equalled 30.62 Mt of rice, a ratio of about 0.58.
- **Mt**: million tonnes. **kt**: thousand tonnes.
- **Subround I**: January to April, the main harvest.
- **Crop year**: October to September, as in the case's config.
- **Bulog**: the state food logistics company.
- **CBP** (*cadangan beras pemerintah*): the government rice reserve that Bulog holds.
- **Bapanas**: the National Food Agency, which sets reserve and release policy.
- **SPHP** (*Stabilisasi Pasokan dan Harga Pangan*): market operations. Bulog sells reserve rice in 5 kg
  packs at a capped price.
- **Bantuan pangan**: free rice aid to poor households.
- **Pompanisasi**: the Ministry of Agriculture's programme of river pumps for rice fields.
- **PAT** (*perluasan areal tanam*): the expansion of planted area.
- **Sawah**: a rice field.
  - **Tadah hujan**: rain-fed sawah.
  - **LBS** (*lahan baku sawah*): the official base area of rice fields.
- **Puso**: a total crop loss, defined as at least 75% damage. It covers flood and pest losses as well as drought.
- **NTP** (*nilai tukar petani*, farmers' terms of trade): an index of the prices farmers receive divided by
  the prices they pay, with 2018 = 100. **NTPP** is NTP for food-crop farmers.
- **ZOM** (*zona musim*): BMKG's season zones. Indonesia has 699.
- **LAKIN** (*laporan kinerja*): a ministry's annual performance report.

**Quotes and checks**

- **Quote lines.** A line starting `> ` is an exact quote in the source's own language. A script can check it
  after removing HTML tags and collapsing whitespace. English glosses follow in brackets on the line before.
- **API lines.** A line starting `API:` is a BPS WebAPI value: the variable (`var`), the data key in its
  `datacontent`, and the value. The URL pattern is
  `https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/<var>/th/<year-1900>/key/<KEY>/`.
  - A key is the region code, then var, the sub-variable code, `th` and the month, joined with nothing
    between them. Month 13 is the year.
- **Our computations.** Figures marked *computed* are our sums or ratios of the quoted BPS values, not BPS
  statements.
- **UNVERIFIED** marks anything seen only in a search-engine summary. Its wording was not checked against the
  page, and it must not be published until it is fetched.

## 1. Summary

1. **Mostly later, partly less.**
   - In 2024, January–April paddy output fell 14.75% (−3.33 Mt GKG), but the calendar year fell only 1.55%.
     May–December made up about 75% of the gap.
   - After the dry 2019 season, January–April 2020 fell 15.9%, and the year was flat (+0.08%).
2. **The window decides the answer.**
   - On an October–September crop year, which is the case's unit, output fell 4.9% in 2023/24 and 3.2% in
     2019/20 (computed from BPS).
   - The losses were in harvested area. Yields held: 52.85 quintals per hectare in 2023 and 52.90 in 2024.
3. **A late season leaves a clear mark.** The national harvest peak moved from March to April in 2020 and
   2024. In 2018, 2019, 2021, 2022 and 2023 March was the largest month.
4. **Older El Niños hit harder, but their figures are weaker.**
   - In 1998, FAO put paddy output 3.6% below an already reduced 1997, with over 90% of the fall from planted area.
   - In 2015/16 about a quarter of the main crop was planted late, and the harvest slipped to April 2016.
   - Before 2018, BPS used "eye estimates". The 2018 KSA reform cut the 2018 production estimate from the
     ministry's 83.03 Mt claim to 56.54 Mt, so these years cannot be joined to the KSA series.
5. **2026 so far, and January–April 2027.**
   - January–August 2026 output is level with 2025 (+0.07%).
   - BPS's 1 October potential for September–November 2026 is 12.0% below 2025.
   - There is no official January–April 2027 figure. The first BPS estimate covering all four months
     should come in early March 2027 (inferred from BPS's release pattern).
   - Officials say the stocks last to May 2027. BMKG says El Niño lasts into early 2027, and the rains start
     late in 529 of 699 season zones.
6. **The reserves are three to four times the 2023 level.**
   - Bulog held 1.7 Mt in September 2023.
   - The government reserve reached 5.40 Mt in July 2026 (Indef).
   - Bulog bought more than 3.9 Mt rice-equivalent in 2026.
   - The 2026 market-operation target of 828 kt was 98% delivered by late September, and 997 kt of rice aid
     is assigned for October–December 2026.
7. **Imports by year.**
   - 2023: 3.06 Mt. 2024: 4.52 Mt, a seven-year high, mainly from Thailand, Viet Nam and Myanmar.
   - 2025: about 450 kt, mostly broken and special rice. The government says no consumption rice was imported.
   - 2026: the commodity balance allows no rice imports.
8. **Self-sufficiency is a claim with two readings.**
   - The government declared it on 7 January 2026 on three tests: no consumption imports, production above
     consumption, and Bulog stock above 3 Mt.
   - Critics point to the 364 kt that BPS still recorded as imports in January–October 2025, and to the
     consumption figure used.
   - For pumps, the ministry reports 27,548 pumps covering 275,480 ha. We found no independent evaluation,
     and in 2024 the President's staff office found pumps given to farms with almost no rice fields.
9. **Who is exposed.**
   - Rain-fed fields are 3.06 of 7.46 million ha (41%), by the ministry's count.
   - In 2024, Java's output fell 4.5% while the rest of Indonesia rose 2.2% (computed from BPS).
   - In 2026 the largest crop-loss areas reported are Central Java and Aceh, from a secondary source.
10. **Who gains and who loses.**
    - Food-crop farmers' terms of trade peaked at 120.30 in February 2024 and fell to 104.63 in May 2024,
      when the late harvest arrived. In September 2026 they stood at 119.24.
    - The last published count found about 65% of land-holding farm households and almost 90% of landless
      ones were net rice buyers. That count used 2003 data; no recent figure was found.

---

## 2. Q3: Less rice, or just later rice?

### 2.1 BPS KSA national production, 2018–2026

The figures are tonnes of GKG from BPS WebAPI var 2345, *Produksi Tanaman Pangan Nasional*. The variable was
last updated on 2026-10-01; sub-variable 1 is paddy (*Padi*). The January–April sum, the share and the peak
month are computed. Harvested area is from var 1498, with yield in quintals per hectare.

| Year | Jan–Apr (Mt) | Calendar year (Mt) | Jan–Apr share | Peak month | March (Mt) | April (Mt) | Area (Mha) | Yield (ku/ha) |
|---|---|---|---|---|---|---|---|---|
| 2018 | 25.80 | 59.20 | 43.6% | March | 9.68 | 7.60 | 11.38 | 52.03 |
| 2019 | 23.78 | 54.60 | 43.5% | March | 9.17 | 8.94 | 10.68 | 51.14 |
| 2020 | 19.99 | 54.65 | 36.6% | **April** | 6.30 | 9.77 | 10.66 | 51.28 |
| 2021 | 23.58 | 54.42 | 43.3% | March | 9.67 | 7.77 | 10.41 | 52.26 |
| 2022 | 23.82 | 54.75 | 43.5% | March | 9.54 | 7.74 | 10.45 | 52.38 |
| 2023 | 22.55 | 53.98 | 41.8% | March | 8.92 | 6.35 | 10.21 | 52.85 |
| 2024 | 19.22 | 53.14 | 36.2% | **April** | 5.96 | 9.34 | 10.05 | 52.90 |
| 2025 | 24.33 | 60.21 | 40.4% | March/April (9.08 v 9.09) | 9.08 | 9.09 | n/a in var 1498 | n/a |
| 2026 | 24.36 | Jan–Aug 43.89 | n/a | March | 8.71 | 7.63 | n/a | n/a |

**Crop years (October–September)**, computed from the same monthly values, in Mt GKG:

| 2018/19 | 2019/20 | 2020/21 | 2021/22 | 2022/23 | 2023/24 | 2024/25 |
|---|---|---|---|---|---|---|
| 54.95 | 53.21 (−3.2%) | 54.62 | 54.33 | 54.72 | 52.05 (−4.9%) | 59.50 (+14.3%) |

The headline 2024 values:

API: var=2345 key=1234501241 value=1516039.96
API: var=2345 key=1234501242 value=2409079.63
API: var=2345 key=1234501243 value=5955666.8
API: var=2345 key=1234501244 value=9340067.77
API: var=2345 key=12345012413 value=53142726.65
API: var=2345 key=12345012313 value=53980993.19

BPS's note to var 2345 calls January–August 2026 final:

> Data Produksi Padi dan Jagung Januari-Agustus 2026 adalah angka tetap

The province table, var 2506, says something different. **This is a conflict:** the same months are
"provisional" there.

> Produksi padi Januari-November adalah angka sementara

> Produksi padi September-November adalah angka potensi

**What the table shows**

- **2024.**
  - January–April fell 14.75% on 2023 (−3.33 Mt), and 17.6% below the 2021–23 average (computed).
  - May–December 2024 was 2.49 Mt (+7.9%) above May–December 2023. That made up 75% of the January–April gap.
  - The calendar year fell 1.55% (−0.84 Mt).
  - The ministry's 2024 performance report gives the same totals:
    > Produksi padi mengalami penurunan sebesar 1,55%, dari 53,98 juta ton pada 2023 menjadi 53,14 juta ton pada 2024

    > Jika produksi padi dikonversikan menjadi beras untuk konsumsi pangan penduduk, maka produksi padi sepanjang Januari hingga Desember 2024 setara dengan 30,62 juta ton beras, atau mengalami penurunan sebesar 480,04 ribu ton (1,54 persen) dibandingkan 2023 sebesar 31,10 juta ton.
  - Source: Kementerian Pertanian, *Laporan Kinerja Kementerian Pertanian 2024* (file dated 2025-02-28),
    https://ppid.pertanian.go.id/doc/1/LAKIN%20KEMENTERIAN%20PERTANIAN%202024-250228.pdf
- **2020.**
  - January–April fell 15.9% (−3.78 Mt).
  - May–December 2020 was 3.83 Mt above 2019, all of the gap and slightly more, so the calendar year was +0.08%.
  - In crop-year terms 2019/20 was −3.2%, because the October–December 2019 harvest was also low (7.67 Mt).
- **Yields held in both years; area fell.** National yield was 52.85 quintals per hectare in 2023 and 52.90
  in 2024, while harvested area fell from 10.21 to 10.05 Mha (var 1498).
- **2025** rebounded strongly (+13.29%). **2026's** January–April was level with 2025 (+0.12%), with an
  unusually early January–February.

### 2.2 2026 and the potential to November

- **Source:** BPS press release, 1 October 2026, brs_id 168537, read through the WebAPI `pressrelease` list.
- **August 2026 production:** 5.46 Mt GKG (−2.94%).
  > Produksi padi dalam bentuk Gabah Kering Giling (GKG) pada Agustus 2026 diperkirakan sebanyak 5,46 juta ton GKG, mengalami penurunan sebanyak 0,17 juta ton GKG atau 2,94 persen dibandingkan produksi padi GKG di Agustus 2025 yang sebanyak 5,63 juta ton GKG.
- **September–November 2026 potential** (var 2506, national code 9999): 12.24 Mt, against 13.90 Mt in 2025,
  so **−12.0%** (computed). By month: September −9.4%, October −15.6%, November −11.2%.
  - January–November 2026 is 56.13 Mt against 57.76 Mt, so −2.8% (computed).

  API: var=2506 key=9999250601269 (September 2026 potential, about 5,405,069 t)
  API: var=2506 key=99992506012610 (October 2026 potential, about 3,997,367 t)
  API: var=2506 key=99992506012611 (November 2026 potential, about 2,838,264 t)
- **The potential is being revised down as the season advances.**
  - On 3 August, BPS projected July–September 2026 at 16.25 Mt. Today's vintage gives 15.61 Mt (computed),
    a cut of 0.64 Mt.
  - Source: Investortrust, "Produksi Padi Januari–September Diproyeksikan 49,84 Juta Ton GKG", 3 August 2026,
    https://investortrust.id/macro/111576/produksi-padi-januariseptember-diproyeksikan-49-84-juta-ton-gkg
  > Potensi produksi padi Juli–September 2026 diperkirakan sebesar 16,25 juta ton GKG, turun 0,90% dibandingkan 16,40 juta ton pada periode sama tahun lalu.

  > Produksi padi Indonesia sepanjang Januari–September 2026 diperkirakan mencapai 49,84 juta ton gabah kering giling (GKG), relatif stabil dan hanya meningkat 0,01% dibandingkan periode yang sama tahun lalu.

### 2.3 January–April 2024 and earlier El Niño years

- **2023/24.**
  - In November 2023 Bapanas expected the 2024 main harvest to come two months late. It came in April, with
    May the second-largest month.
  - Source: AEC VCCI, a reprint of a regional news item, "Indonesia's rice harvest to be delayed next year:
    Bapanas", 18 November 2023,
    https://en.aecvcci.vn/tin-tuc-n12373/indonesia%E2%80%99s-rice-harvest-to-be-delayed-next-year-bapanas.htm
    It is secondary; the original Bapanas statement was not fetched.
  > Indonesia’s National Food Agency (Bapanas) is expecting a two-month delay in next year’s harvest due to a prolonged drought nationwide caused by El Nino.
- **2019** was a fading weak El Niño plus a strong positive Indian Ocean Dipole, so it is not a clean El Niño
  case.
  - The ministry counted 102,746 ha hit by drought and 9,358 ha of total loss in the 2019 dry season, by early
    July.
  - Source: JPNN, "Kementan: 100 Kabupaten/Kota Terdampak Kekeringan", 8 July 2019,
    https://www.jpnn.com/news/kementan-100-kabupatenkota-terdampak-kekeringan
  > Menurutnya, total luas kekeringan pada musim kemarau 2019 mencapai 102.746 hektare dan puso 9.358 hektare.
- **2015/16.**
  - About 25% of the main crop was unplanted at the end of December 2015, and at least 25% of the main harvest
    was expected two months late, in April 2016.
  - Source: ACAPS, *Scenarios – El Niño / La Niña Impact on Indonesia*, February 2016,
    https://www.acaps.org/fileadmin/Data_Product/Main_media/s-el-nino-la-nina-impact-on-indonesia-scenarios.pdf
  > Around 25% of the national total had not been planted by the end of December 2015 predominantly in Java, Sulawesi, and eastern Indonesia.

  > anticipated delay of at least 25% of the main rice harvest by two months, to April 2016.
  - BPS's 2015–16 production figures are eye estimates (see 2.5), so no reliable January–April comparison exists.
- **1997/98.** FAO GIEWS country briefs.
  - FAO, "Indonesia (16 February)", 1998, https://www.fao.org/4/w8029e/pays/ins9802e.htm
    > Planting of this crop which normally starts in October/November was delayed due to lack of moisture affecting much of the traditional rainfed rice areas.

    > Paddy production in 1997 is provisionally estimated to be some 2 million tonnes below the previous year
  - FAO, "Indonesia* (10 June)", 1998, https://www.fao.org/4/w9012e/pays/ins9806e.htm
    > This year's paddy production was provisionally forecast by the March 1998 FAO/WFP Mission at 47.5 million tonnes, some 3.6 percent below the 1997 reduced harvest.

    > Over 90 percent of the decrease is attributed to the reduction in planted area.
  - So **1997/98 was "less", not only "later"**. It came on top of the Asian financial crisis, which FAO notes
    in the same briefs, and the outcome rested on the dry-season crop. The final figure was not retrieved.

### 2.4 What published studies say

- **Naylor, Battisti, Vimont, Falcon and Burke (2007)**, "Assessing risks of climate variability and climate
  change for Indonesian rice agriculture", *PNAS* 104: 7752–7757.
  - Source: abstract read from Europe PMC, DOI 10.1073/pnas.0701825104,
    https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1073/pnas.0701825104&resultType=core&format=json
  > El Niño events typically lead to delayed rainfall and decreased rice planting in Indonesia's main rice-growing regions, thus prolonging the hungry season and increasing the risk of annual rice deficits.

  > We select a 30-day delay in monsoon onset as a threshold beyond which significant impact on the country's rice economy is likely to occur.
- **Naylor, Falcon, Rochberg and Wada (2001)**, "Using El Niño/Southern Oscillation Climate Data to Predict Rice
  Production in Indonesia", *Climatic Change* 50: 255–265 (citation checked on Crossref,
  https://doi.org/10.1023/A:1010662115348).
  - **UNVERIFIED content:** a search summary says shortfalls in strong El Niño years "are not made up later in
    the crop year" and that the links are strongest on Java. The abstract could not be retrieved, so fetch the
    paper before using this.
- **Falcon, Naylor and others (2004)**, on using climate models for Indonesian food security, was not
  retrieved. It is a gap.
- **No peer-reviewed study of 2023/24 was found.** That includes no satellite study of planting dates and no
  BPS-based study of the January–April 2024 shift. One search turned up only news and humanitarian
  bulletins, so it is not exhaustive.

### 2.5 Why the existing tests may not have confirmed either "less" or "later"

1. **The 2018 break.** Before 2018, harvested area came from local "eye estimates". These cannot be joined
   to the KSA series.
   - Source: Kompas, "Government corrects rice database", 23 October 2018,
     https://www.kompas.id/baca/utama/2018/10/23/government-corrects-rice-database
     > New figures announced include a reduction of paddy field area from 7.75 million hectares in 2013 to 7.1 million ha in 2018. Meanwhile, potential harvest area may reach 10.9 million ha and production may reach 56.54 million tons of dry paddy (GKG), or equal to 32.42 million tons of rice, in 2018.

     > Earlier this month, he claimed that potential harvest area might reach 15 million ha with a production of 83.03 million tons of dry paddy this year.
   - BPS's own note to var 2504 (WebAPI):
     > Data luas panen padi mulai tahun 2018 dihitung dengan metode Kerangka Sampel Area (KSA), menggantikan metode pengumpulan data luas panen padi yang sebelumnya yaitu metode eye estimate
   - As a result, the KSA record holds eight complete crop years, with one strong El Niño (2023/24) and one
     IOD-driven dry year (2019). Any regression across years rests on about two shocks.
2. **The window.** The same shock reads as −1.55% (calendar 2024), −4.9% (crop year 2023/24) or −14.75%
   (January–April). A test on one window can fail while another shows a loss.
   - October–December 2023 was itself 8% below October–December 2022, because the 2023 dry season hit the
     second crop. That loss falls in a different crop year from the January–April 2024 loss.
3. **Monthly resolution and the G-K2 threshold.** The pre-registered rule asks for a 2-week shift in the
   harvest centre, from config.py:
   > the 2023/24 main-season harvest centre is >= 2 weeks later than each regency's ENSO-neutral normal

   - KSA reports by month. A 2-week shift is half a reporting step, so regency-month data blur it. That may
     explain part of the G-K2 failure, though this is our hypothesis, not a finding.
   - At national level the March-to-April peak shift in 2020 and 2024 is a shift of about a month.
4. **Revisions.** Potentials change from release to release; July–September 2026 fell by 0.64 Mt between
   August and October. The API keeps only the latest vintage of the province tables.
   - Our pulls of vars 2504 and 2506 for 2018–2024 came back empty; only 2025 and 2026 are served.
   - The rice-asean case's snapshot script says the same in its docstring
     (`demo-lab/cases/rice-asean/pipeline/snapshot_bps.py`):
     > BPS's web API holds only the latest vintage of var 2504
   - Scoring G-K4 and G-K10 against a "first release" therefore needs vintages saved at release time.
5. **Responses targeted the hardest-hit places**: the Gernas programme, pumps and fertiliser (case proposal,
   section 1). They weaken any test of damage across regencies; see Q6.

### 2.6 The January–April 2027 harvest: what has been said, with dates

- **BPS has published no January–April 2027 figure.**
  - KSA potentials run three months ahead: the 1 October release goes to November.
  - On that pattern, the first full January–April potential should come in the release of about
    1 March 2027 (our inference). Last year's equivalent came on 2 March 2026; that comes from a Bisnis
    headline only, as the page refuses automated reads (UNVERIFIED).
- **Government, 23 June 2026: stocks enough to May 2027.** Agriculture Minister and Bapanas head Andi Amran
  Sulaiman.
  - Source: Metro TV, "Stok Beras RI Dipastikan Aman hingga Mei 2027", 24 June 2026, citing Antara,
    https://www.metrotvnews.com/read/bzGCeBO8-stok-beras-ri-dipastikan-aman-hingga-mei-2027
  > Stok kita sampai detik ini, itu 5,2 juta sampai 5,3 juta ton. Itu stok tertinggi sepanjang sejarah.

  > (Bahkan) beras kita sudah sampai Mei (2027) pun cukup.

  > Data itu berasal dari stok awal 2026 di 12,54 juta ton ditambah proyeksi produksi setahun 34,76 juta ton lalu dikurangi kebutuhan konsumsi setahun 31,1 juta ton.

  > Namun demikian, di Maret-April stok beras nasional akan semakin meningkat karena telah memasuki musim panen raya.
  - The last line expects the main harvest in March–April 2027, the normal timing. No official statement
    expecting a delay was found.
- **BMKG, 2 October 2026: El Niño very strong and lasting into early 2027; rains late.** Fachri Radjab,
  BMKG's director of climate change.
  - Source: InfoPublik, "Awal dan Puncak Musim Hujan 2026/2027 Berdekatan, BMKG Tekankan Kesiapsiagaan",
    October 2026,
    https://infopublik.id/kategori/nasional-sosial-budaya/991951/awal-dan-puncak-musim-hujan-20262027-berdekatan-bmkg-tekankan-kesiapsiagaan
  > Direktur Perubahan Iklim BMKG A. Fachri Radjab mengatakan, berdasarkan analisis kondisi atmosfer dan lautan hingga September 2026, fenomena El Nino masih aktif dengan intensitas sangat kuat dan diprediksi bertahan hingga awal 2027.

  > Pasalnya, awal musim hujan diprediksi datang lebih lambat dari kondisi normal, sementara periode antara awal musim hujan dan puncaknya diperkirakan berlangsung berdekatan di sebagian besar wilayah Indonesia.
- **National Economic Council (DEN), 21 October 2026: a risk to production into the first quarter of 2027.**
  - Source: Fortune Indonesia, "DEN Ingatkan Prabowo Soal El Nino Dapat Berlanjut hingga 2027", 21 October
    2026, https://www.fortuneidn.com/news/den-ingatkan-prabowo-soal-el-nino-dapat-berlanjut-hingga-2027-00-my5jv-7rrdhc
  > BMKG memproyeksikan musim hujan 2026 mundur di 529 zona musim; DEN mendorong kecukupan cadangan beras dan intervensi pasar bila harga pangan bergejolak.

  > Sementara itu, indeks El Niño Southern Oscillation (ENSO) pada periode Juni–Agustus 2026 mencapai +2,20, yang menunjukkan fase El Niño sangat kuat.
- **USDA's April 2026 Grain and Feed Annual (UNVERIFIED).** A search summary says USDA forecast lower paddy
  harvested area in 2025/26 and 2026/27, as farmers switch to maize under El Niño.
  - fas.usda.gov refused our requests (HTTP 403), so the number was not seen.
  - Page: https://www.fas.usda.gov/data/indonesia-grain-and-feed-annual-9
- **FAO, June 2026 (UNVERIFIED).** Search summaries of Indonesian news (CNN Indonesia, 19 June 2026) say FAO
  forecast world rice output in 2026/27 down 1.6%, to 552.4 Mt.
- **Reference arithmetic.** These are not forecasts, and the case publishes scenarios instead of a forecast.
  - Repeat 2024's January–April fall (−14.75%) on 2026's January–April (24.36 Mt GKG) and you get 20.76 Mt.
  - Repeat 2020's fall (−15.9%) and you get 20.48 Mt.

---

## 3. Q6: Do pumps, Bulog's reserves and imports soften the blow?

### 3.1 The 2024 pumping programme (pompanisasi)

- **Scale and where.** The ministry's own 2024 report.
  - Source: Kementerian Pertanian, *Laporan Kinerja 2024* (URL in 2.1).
  - About 3.06 Mha of rain-fed sawah, of which 2.15 Mha could be pumped, and 208,244 ha were already served:
    > dari total luas Lahan Baku Sawah seluas 7.463.948 Ha, hasil identifikasi dan inventarisasi lapangan oleh Badan Standardisasi Instrumen Pertanian (BSIP) terdapat areal sawah tadah hujan seluas 3.055.487 Ha, dari luasan tersebut yang berpotensi dioptimalkan melalui dukungan pompanisasi seluas 2.154.291 Ha, dengan luas yang sudah terlayani pompanisasi seluas 208.244 Ha, sehingga masih terdapat potensi lahan seluas 1.946.047 Ha.
  - 27,548 pumps distributed, covering 275,480 ha:
    > Untuk mendukung perluasan areal tanam, pemerintah telah mendistribusikan 27.548 unit pompa air yang mencakup irigasi 275.480 ha, tetapi masih diperlukan tambahan pompa.
  - Extra budget of Rp 1.74 trillion:
    > Kementerian Pertanian pada TA 2024 mengajukan usulan Anggaran Belanja Tambahan (ABT) kepada Kementerian Keuangan untuk Pompanisasi Air Sungai Peningkatan Produksi Padi dan mendapatkan alokasi tambahan sebesar Rp1.742.369.900.000,00.
- **The President's staff office (KSP), 5 August 2024: pumps went to places with almost no sawah.**
  - Source: Kontan, "Kantor Staf Presiden Temukan Penyaluran Pompanisasi Tak Tepat Sasaran", 5 August 2024,
    https://nasional.kontan.co.id/news/kantor-staf-presiden-temukan-penyaluran-pompanisasi-tak-tepat-sasaran
  > Waktu kami ke Temanggung itu dataran tinggi, di situ hampir tidak ada sawah

  > Adapun anggaran untuk pengadaan pompa tersebut sekitar Rp 7 triliun.

  > Jika pengadaan sudah selesai, 25.000 pompa air sawah akan terpasang di sentra-sentra produksi beras untuk memitigasi kekeringan.
- **Ministry claims, UNVERIFIED.** These come from search summaries of ministry pages, with no source page
  identified:
  - 62,378 pump units and 9,904 pump-irrigation units were allocated in 2024.
  - By 12–13 September 2024, planted-area expansion reached 1,338,888 ha (74.90% of target), of which
    1,048,930 ha came through pumps.
  - **These conflict with the performance report's 27,548 pumps and 275,480 ha.** The figures may count
    allocation against distribution, or come from different dates. Resolve this before publishing any of them.
- **Published evaluations: none found.** A Kontan Insight headline, "Program Pompanisasi Dinilai Tidak Sesuai
  Ketentuan", sits behind a paywall and was not read.
  - No BPK (audit board) finding specific to pumps was found.
  - No pump allocation by regency was found in public. G-K8 may have to fall back to province level, as its
    rule allows.

### 3.2 Bulog's government rice reserve (CBP), 2023–2026

| Date | Level | Who said it | Source |
|---|---|---|---|
| 27 Sep 2023 | 1.7 Mt (all Bulog rice stock) | Bulog, M. Suyamto | Investortrust, https://investortrust.id/macro/17362/bulog-cadangan-pasokan-beras-aman-hingga-panen-raya-2024 |
| 18 Nov 2023 | 1.4 Mt, with 1.5 Mt of imports authorised | Bapanas, via regional reprint | AEC VCCI (URL in 2.3) |
| 20 Dec 2023 | 1.26 Mt plus 494 kt in transit | UNVERIFIED (search summary) | n/a |
| Jan 2025 | 1.9 Mt; about 2.2 Mt in March 2025, "highest in seven years" | UNVERIFIED (search summary) | n/a |
| Start of 2026 | CBP 3.248 Mt, inside a national stock of 12.529 Mt | Bapanas | Republika, 6 Jan 2026, https://ekonomi.republika.co.id/berita/t8fbn3451/indonesia-raih-swasembada-beras-2025-stok-awal-2026-tertinggi-sepanjang-sejarah |
| Feb → Jul 2026 | 3.53 → 4.50 (Apr) → 5.33 (Jun) → 5.40 Mt (Jul) | Indef monitoring report | Kompas.com, 18 Aug 2026, https://money.kompas.com/read/2026/08/18/174150526/stok-beras-54-juta-ton-tapi-el-nino-menguji-ketahanan-pangan |
| 17 Mar 2026 | more than 4 Mt | Bulog CEO Ahmad Rizal Ramdhani | Investortrust, https://investortrust.id/business/97569/bos-bulog-pastikan-stok-beras-aman-jelang-lebaran-cadangan-capai-4-juta-ton |
| 23 Jun 2026 | 5.2–5.3 Mt | Minister Amran | Metro TV (URL in 2.6) |
| to ~23 Sep 2026 | bought more than 3.9 Mt rice-equivalent in 2026 (99% of the 4 Mt target) | Bulog | Bernas, 23 Sep 2026, https://bernas.id/nasional/news/bulog-serap-39-juta-ton-beras-di-tengah-ancaman-el-nino-2026-09-23 |

The quotes behind the table:

> jumlah stok beras yang dikuasai BULOG saat ini sebanyak 1,7 juta ton.

> Bulog currently has 1.4 million tonnes of rice in stock and has been authorised to import 1.5 million tonnes.

> Angka fantastis tersebut mencakup Cadangan Beras Pemerintah (CBP) di Perum Bulog sebesar 3,248 juta ton, sementara sisanya tersebar merata di masyarakat, pedagang, hingga distributor.

> CBP meningkat dari 3,53 juta ton pada Februari 2026 menjadi 4,50 juta ton pada April, kemudian 5,33 juta ton pada Juni dan mencapai 5,40 juta ton pada Juli.

> Stok cukup melimpah dan sampai dengan hari ini stok beras kita di gudang lebih dari 4 juta ton

> Perum Bulog menyerap lebih dari 3,9 juta ton setara beras atau 99 persen dari target penugasan pemerintah sebesar 4 juta ton.

> Serapan tersebut berasal dari 7,7 juta ton gabah kering panen dan 35,8 ribu ton beras.

**Gaps and conflicts**

- No official end-of-year CBP series was found. Bulog and Bapanas give stock in statements only.
- One article (Investortrust, 15 September 2026) dates a "5.2 million metric tons" briefing to 18 June 2026,
  which does not match its own publication date. Not used.

### 3.3 Market operations (SPHP) and rice aid

- **2023.** About 800 kt of market-operation rice by 27 September 2023.
  - Source: Investortrust, 27 September 2023 (URL in 3.2).
  > Sampai dengan pagi ini kami sudah menggelontorkan beras operasi pasar di seluruh Indonesia dengan jumlah total sebanyak 800 ribu ton
- **2023 and 2024 full years, UNVERIFIED.** A search summary quotes Bisnis (22 July 2025, which refuses
  automated reads):
  - 2023: 1.196 Mt, 110.30% of a 1.085 Mt target.
  - 2024: 1.401 Mt, 100.12% of a 1.4 Mt target.
- **2025.** Slow at first: 438,500 t by 4 October 2025, then 817.2 kt by 15 January 2026, after the
  programme was extended.
  - Investortrust, 6 October 2025,
    https://investortrust.id/business/81236/penyaluran-beras-sphp-baru-29-24-bapanas-soroti-masalah-persaingan-harga
    > Kami sampaikan juga realisasi penyaluran SPHP Beras Tahun 2025 sampai dengan tanggal 4 Oktober 2025 dengan total penyaluran sebesar 438.500 ton atau setara 29,24% dari total target
  - Investortrust, 17 January 2026,
    https://investortrust.id/business/91580/program-beras-sphp-dilanjutkan-warga-bisa-beli-5-pack-mulai-februari
    > Berdasarkan data Bapanas, realisasi penjualan beras SPHP tahun 2025 sampai 15 Januari 2026, totalnya telah mencapai 817,2 ribu ton.
- **2026.**
  - Target 828 kt: 388.3 kt by end-April, and more than 810 kt (98%) by about 23 September.
  - Price cap Rp 12,500/kg in zone 1, which covers Java, Lampung, South Sumatra, Bali, NTB and Sulawesi.
  - Rice aid: 662 kt in February–March, with 997 kt assigned for October–December.
  - Source: Metro TV, 30 April 2026,
    https://www.metrotvnews.com/read/bzGCeMMV-bulog-salurkan-3883-ribu-ton-beras-sphp-pemerintah-jaga-stabilitas-harga
    > Dengan demikian, total beras yang telah disalurkan sejak awal tahun mencapai 388,3 ribu ton.

    > Sepanjang 2026, Bulog mendapat penugasan untuk menyalurkan total 828 ribu ton beras SPHP.

    > Harga jualnya mengikuti Harga Eceran Tertinggi (HET), yakni Rp12.500 per kg untuk Zona 1 yang meliputi Jawa, Lampung, Sumatra Selatan, Bali, NTB, dan Sulawesi.
  - Source: Bernas, 23 September 2026 (URL in 3.2).
    > Di sisi penyaluran, Bulog menyalurkan lebih dari 810 ribu ton beras melalui program SPHP atau 98 persen dari target 828 ribu ton.

    > program Bantuan Pangan periode Februari-Maret 2026 dituntaskan dengan tingkat penerimaan 99,7 persen, mencakup 662 ribu ton beras dan 133 ribu liter minyak goreng.

    > Untuk periode Oktober-Desember 2026, pemerintah menugaskan penyaluran 997 ribu ton beras.
- **Prices despite the buffer.** Rice inflation climbed through the first half of 2026.
  - Source: Kompas.com, 18 August 2026 (URL in 3.2).
  > Inflasi harga beras tercatat 3,44 persen secara tahunan pada Januari 2026, kemudian naik menjadi 3,61 persen pada Februari, 3,71 persen pada Maret, 4,36 persen pada April, hingga mencapai 4,55 persen pada Mei.

### 3.4 Rice imports, 2023–2026

- **2023: 3.06 Mt. 2024: 4.52 Mt**, the highest in seven years. BPS, as reported.
  - Source: CNBC Indonesia, "Impor Beras RI Sepanjang 2024 Tembus 4,52 Juta Ton, Ini Pemasoknya!", 16 January
    2025, https://www.cnbcindonesia.com/news/20250116085359-4-603570/impor-beras-ri-sepanjang-2024-tembus-452-juta-ton-ini-pemasoknya
  > Indonesia mengimpor sebanyak 4,52 juta ton beras sepanjang 2024. Jumlah impor beras tersebut naik sekitar 47,38% dari catatan pada 2023 yang sebanyak 3,06 juta ton.

  > Adapun untuk negara asal impor beras tersebut, paling banyak dari Thailand sebesar 1,36 juta ton atau setara 30,19% dari total impor beras. Urutan kedua berasal dari Vietnam dengan volume impor sebesar 1,25 juta ton atau setara 27,62%.

  > Lalu, berasal dari beras dengan golongan barang HS 10064090 berupa broken rice, other than of a kind used for animal feed sebanyak 510,01 ribu ton.
  - Myanmar was third in 2024:
    - Source: RMOL opinion column, 30 October 2025,
      https://rmol.id/publika/read/2025/10/30/685005/isapan-jempol-swasembada-beras-amran-sulaiman
    > Negara asal utama impor dan persentasenya, yaitu Thailand: 1,36 juta ton (30,19 persen), Vietnam: 1,25 juta ton (27,62 persen) dan Myanmar: 831.380 ton (18,4 persen).
  - **Earlier years, from the same CNBC article:** 2.25 Mt (2018) and 444.51 kt (2019). The sentence labels
    two different years "2022", so the 2020–22 values need BPS's own table before use.
- **Timing.** In November 2023 Bulog had 1.4 Mt and permission to import 1.5 Mt (3.2). A USDA report titled
  "El Nino Conditions Compel Indonesia to Import Additional 2 MMT of Rice" exists, but its date was not read
  (UNVERIFIED):
  https://fas.usda.gov/data/indonesia-el-nino-conditions-compel-indonesia-import-additional-2-mmt-rice
  - **Monthly imports by country (BPS HS 1006) were not pulled.** They are needed to show when imports
    landed against the January–April 2024 gap.
- **2025: about 450 kt**, mostly broken and special rice.
  - GoodStats citing BPS, "Indonesia Impor 450 Ribu Ton Beras pada 2025, Terbanyak dari Myanmar", 27 April 2026,
    https://data.goodstats.id/statistic/indonesia-impor-450-ribu-ton-beras-pada-2025-terbanyak-dari-myanmar-evTAL
    > Menurut Badan Pusat Statistik (BPS), Indonesia mengimpor 450 ribu ton beras sepanjang 2025, turun drastis dibanding tahun 2024 yang mencapai 4,52 juta ton.

    > Dari total tersebut, Myanmar menjadi pemasok terbesar dengan kontribusi mencapai 206,4 ribu ton senilai US$77,7 juta, atau hampir setengah dari keseluruhan impor.

    > Sementara itu, India berada di urutan ketiga dengan volume impor sebesar 52,5 ribu ton, diikuti Pakistan sebanyak 49,3 ribu ton dan Vietnam sebesar 41,3 ribu ton.
  - Kontan, "Pemerintah Klaim Tidak Ada Impor Beras, tapi Data BPS Berkata Lain", 1 December 2025,
    https://nasional.kontan.co.id/news/pemerintah-klaim-tidak-ada-impor-beras-tapi-data-bps-berkata-lain
    > Secara kumulatif, sepanjang Januari–Oktober 2025, total impor beras Indonesia mencapai 364.300 ton, dengan nilai US$ 178,5 juta.

    > Deputi Bidang Statistik Distribusi dan Jasa BPS Pudji Ismartini menjelaskan bahwa impor beras Oktober 2025 didominasi oleh beras pecah sebanyak 37.160 ton, diikuti beras basmati 1.360 ton, serta beras japonica.
- **2026: no consumption rice imports planned.**
  - Source: Metro TV, "Pemerintah Pastikan Beras-Gula Konsumsi Tak Akan Impor di 2026", 1 January 2026,
    https://www.metrotvnews.com/read/kWDCzPrM-pemerintah-pastikan-beras-gula-konsumsi-tak-akan-impor-di-2026
  > Dalam pembahasan Neraca Komoditas (NK) Tahun 2026 yang dipimpin oleh Kementerian Koordinator Bidang Pangan (Kemenko Pangan), kesepakatan yang dibuat lebih mengutamakan pasokan dari produksi dalam negeri.
  - **UNVERIFIED:** an industry request to import 380,952 t in 2026 was refused.
  - **BPS's actual 2026 imports were not pulled.** They are a gap.

### 3.5 Self-sufficiency (swasembada) in 2025–26: each side in its own words

**The government**

- **President Prabowo, 7 January 2026, Karawang.**
  - Source: Kontan, "Resmi Umumkan Swasembada Beras, Prabowo: Target 4 Tahun Bisa dilakukan 1 Tahun",
    7 January 2026,
    https://nasional.kontan.co.id/news/resmi-umumkan-swasembada-beras-prabowo-target-4-tahun-bisa-dilakukan-1-tahun
  > Kita sudah swasembada 1 tahun, kita sudah berdiri di atas kaki sendiri 1 tahun, kita tidak tergantung bangsa lain
- **Bapanas, 6 January 2026: the three tests, and an FAO yardstick.** The speaker is named in the article
  only as "Ketut".
  - Source: Republika (URL in 3.2).
  > Ketut merinci ketiga indikator tersebut: pertama, Indonesia sama sekali tidak melakukan impor beras konsumsi sepanjang tahun 2025; kedua, angka produksi nasional melampaui tingkat konsumsi; dan ketiga, stok di gudang Bulog sangat kuat, yakni menembus angka lebih dari 3 juta ton pada akhir tahun.

  > Ia menjelaskan bahwa pencapaian ini melampaui standar Organisasi Pangan dan Pertanian Dunia (FAO), yang menyebut suatu negara tetap dikategorikan swasembada meski mengimpor, asalkan jumlahnya di bawah 10 persen dari total kebutuhan nasional.
  - The "10% of needs" rule is attributed to FAO by Bapanas. We did not find it in an FAO text (UNVERIFIED).

**Critics**

- **Kontan, 1 December 2025** (URL in 3.4).
  > Nyatanya, Indonesia tetap impor beras tahun 2025. Namun, beras impor tersebut bukanlah beras medium.

  > Di sisi lain, pemerintah menyatakan tidak pernah menerbitkan izin impor beras sepanjang tahun 2025.
- **RMOL opinion column, 30 October 2025** (URL in 3.4).
  - The author, Defiyan Cori, is named by search results; we did not confirm it on the page.
  - The column argues that BPS's consumption figure is too low, against USDA's.
  > Artinya, swasembada beras apalagi pangan yang digaungkan oleh Mentan Amran Sulaiman hanya isapan jempol belaka!
- **Indef, August 2026: reserves do not remove the production risk.**
  - Source: Kompas.com (URL in 3.2).
  > Namun, besarnya cadangan beras belum serta-merta menghilangkan risiko ketahanan pangan, terutama ketika ancaman terhadap produksi mulai muncul pada semester II 2026.

**What the data say**

- 2025 output rose 13.29% to 60.21 Mt GKG (var 2345, computed). The government converts this to 34.69 Mt of
  rice; BPS's 2025 rice figure was not pulled from BPS directly.
  - Source: an Investortrust headline seen on its site.
  > Indonesia Swasembada Beras 2025: Produksi Lampaui Kebutuhan Hingga 34,69 Juta Ton
- BPS did record about 450 kt of rice imports in 2025, mainly broken and special rice. That matches the
  government's narrower claim of "no consumption rice".
- 2026 output so far is flat on 2025, and the September–November potential is 12% lower (2.2). Whether
  self-sufficiency holds through the El Niño is still open.
- **How much of the 2025–26 stock came from the 2024 imports** is disputed. A search summary attributes to
  Bisnis (22 June 2026) the claim that 3.18 Mt of a 5.2 Mt stock came from domestic production (UNVERIFIED).

---

## 4. Q7: Who loses: which farmers and which regions?

### 4.1 Rain-fed against irrigated rice

- **National.**
  - LBS (the official rice-field base) is 7,463,948 ha, of which 3,055,487 ha (41%, computed) is rain-fed sawah.
  - Source: Kementerian Pertanian, *Laporan Kinerja 2024*, quoted in 3.1.
  - An older summary line in the same report:
    > Dari potensi lahan tadah hujan sekitar 3 juta ha, hasil overlay dengan sungai-sungai besar dan kecil menunjukkan bahwa 2,1 juta ha lahan potensial dapat dikembangkan dengan pompanisasi untuk mendukung peningkatan luas tanam dan indeks pertanaman (IP).
- **By province: no current table found.**
  - BPS WebAPI var 179 (*Luas Lahan Sawah*) is empty for 2018–2025, and a static-table search for "irigasi"
    returns nothing.
  - The case already uses the ministry's Satu Data workbooks (regency level, to 2019) for Java, Bali and
    nearby provinces. Its own caveat, from `demo-lab/cases/el-nino-rice/pipeline/irrigation.py`:
    > How much of each regency's paddy is irrigated: Kementan Satu Data, 2019.
  - The same docstring warns that "irrigated" there means inside an irrigation scheme, not that water arrives.
- **Java holds the largest irrigated areas.** Source: Katadata Databoks, "Three Provinces in Java Have the
  Largest Irrigation Areas", 4 October 2016,
  https://databoks.katadata.co.id/en/utilities/statistics/33891292f65a4a6/three-provinces-in-java-have-the-largest-irrigation-areas
  > According to 2015 statistics from the Ministry of Public Works and Public Housing, the irrigated area in these three provinces comprises 31 percent of the national total.

### 4.2 Farmers' terms of trade for food crops (NTPP), 2022–2026

The source is BPS WebAPI var 1718, the food-crop NTP with 2018 = 100. In it, sub-variable 24 is NTPP,
sub-variable 2 is the index of prices received for paddy (*IT padi*), and 1390 is the index level. Annual
values are BPS's month 13. The 2026 average is computed.

| | 2022 | 2023 | 2024 | 2025 | 2026 (Jan–Sep avg) |
|---|---|---|---|---|---|
| NTPP | 98.82 | 107.63 | 110.45 | 110.92 | 114.65 |

**Monthly turning points**

- NTPP 116.16 (January 2024), **120.30 (February 2024)**, 114.28 (March), 105.54 (April), **104.63 (May 2024)**.
- 119.24 in September 2026.
- The paddy price index was 146.08 in February 2024, 127.71 in May 2024 and 155.61 in September 2026.

API: var=1718 key=24171813901242 value=120.3
API: var=1718 key=24171813901245 value=104.63
API: var=1718 key=241718139012313 value=107.63
API: var=1718 key=241718139012413 value=110.45
API: var=1718 key=24171813901269 value=119.24
API: var=1718 key=2171813901242 value=146.08
API: var=1718 key=2171813901269 value=155.61

**Reading (ours)**

- In 2024 the price peak came when there was least grain to sell. January–February 2024 production was the
  lowest of the KSA record: 1.52 and 2.41 Mt GKG.
- The bulk of the delayed harvest, 9.34 Mt in April and 6.44 Mt in May, sold after the index had fallen
  about 13% from its peak.
- NTP measures prices, not quantities. A farmer whose crop failed gains nothing from a high NTP, which is
  why G-K6 used a revenue measure.

**BPS's latest release.** Source: BPS press release, 1 October 2026, brs_id 171095, read through the WebAPI
`pressrelease` list.

> NTP nasional September 2026 sebesar 131,11 atau naik 1,49 persen dibanding NTP bulan sebelumnya.

> Pada September 2026, rata-rata harga beras kualitas premium di penggilingan sebesar Rp15.185 per kg, naik sebesar 0,81 persen dibandingkan bulan sebelumnya, sedangkan beras kualitas medium di penggilingan sebesar Rp14.018 per kg atau naik sebesar 0,87 persen.

**Old series, do not use.** Vars 14 and 266 (NTPP, 2012 base) return no data for 2023–2026.

### 4.3 Net buyers and net sellers among farm households

- **Dartanto, "Volatility of world rice prices, import tariffs and poverty in Indonesia: a
  CGE-microsimulation analysis".** *Economics and Finance in Indonesia* 52(3): 335–364; MPRA paper 31451,
  posted 12 June 2011, https://mpra.ub.uni-muenchen.de/31451/1/MPRA_paper_31451.pdf
  - Its farm data are from the 2003 Agricultural Census, so they are over 20 years old.
  > Moreover, approximately 65 per cent of agricultural households holding land and almost 90 per cent of landless agricultural households are net buyers.

  > Net Producer (Seller) is a household whose rice production (harvest sharing) equals to or greater than its rice consumption.

  > According to the 2003 Agricultural Census, approximately 56 per cent of agricultural household only own less than 0.5 hectares of land, meaning that many of them are small and subsistence farmers.
- **Warr (2005), "Food policy and poverty in Indonesia: a general equilibrium analysis".** *Australian
  Journal of Agricultural and Resource Economics* 49: 429–451,
  https://ageconsearch.umn.edu/record/118588/files/j.1467-8489.2005.00312.x.pdf
  > This group also includes many farmers who produce some rice but who purchase additional rice with the proceeds from other sales.
- **Warr and Yusuf (2014), "World food prices and poverty in Indonesia".** *AJARE* 58: 1–21,
  https://ageconsearch.umn.edu/record/260064/files/ajar12015.pdf
  > Gains to poor farmers were outweighed by the losses incurred by the large number of rural poor who are net buyers of food, and the fact that food represents a large share of their total budgets, even larger on average than for the urban poor.
- **Agricultural Census 2023 (ST2023):** 28.42 million farm households, all crops, not rice alone.
  - Source: BPS press release, 4 December 2023, brs_id 66473, read through the WebAPI.
  > Jumlah Rumah Tangga Usaha Pertanian (RTUP) sebanyak 28.419.398 rumah tangga, naik 8,74 persen dari tahun 2013 yang sebanyak 26.135.469 rumah tangga.
  - **UNVERIFIED:** 16.89 million of them are smallholders on less than 0.5 ha, up 18.54% since 2013. The
    source is a Bisnis article (4 December 2023) that refuses automated reads.
- **Gap.** No post-2018 published share of rice net sellers was found. Computing one needs household
  production and consumption together. Options:
  - the ST2023 follow-up surveys;
  - BPS's farm-cost survey;
  - Susenas, the household survey, which records consumption only, linked to the census.
  All are microdata, available from BPS on request.

### 4.4 Regional exposure to drought

- **2024 by province** (var 1498, computed from production in tonnes of GKG):
  - Java fell 4.5% (30.16 → 28.79 Mt). The rest of Indonesia rose 2.2% (23.82 → 24.35 Mt).
  - Falls, 2023 → 2024: DI Yogyakarta −15.2%, West Sumatra −8.5%, Banten −8.1%, East Nusa Tenggara −7.7%,
    Central Sulawesi −7.2%, Bali −5.7%, West Java −5.6%, West Nusa Tenggara −5.5%, East Java −4.5%,
    Central Java −2.1%, South Sulawesi −1.2%.
  - Rises: Aceh +18.2%, South Kalimantan +17.6%, Southeast Sulawesi +15.9%, North Sumatra +5.6%.
  - Keys follow the pattern `<province code>1498<1193 = production><th>0`. For example:
  API: var=1498 key=3200149811931240 (West Java production 2024, about 8,626,880 t)
- **2026.**
  - Source: Jakarta Post, "Crop failures threaten Indonesia as dry season drags on", 27 July 2026,
    https://www.thejakartapost.com/indonesia/2026/07/27/crop-failures-threaten-indonesia-as-dry-season-drags-on
    > In recent weeks, many farmers across Java, West Nusa Tenggara (NTB), East Nusa Tenggara (NTT) and parts of Sumatra Island have suffered water shortages, according to the Indonesian Farmers Union (SPI).
  - Total-loss area by province, from a weak source: GoodStats, "5 Daerah dengan Sawah Puso Terluas pada
    2026", 10 September 2026,
    https://goodstats.id/article/5-daerah-ini-alami-puso-terluas-pada-2026-provinsi-mana-saja-yEMxa
    - The page cites itself ("Hasil Riset GoodStats"), and puso can include floods. Aceh's 10,031 ha may be
      flood damage, which is unverified.
    > Jawa Tengah menjadi peringkat pertama dengan luas puso 15.860 hektare. Di urutan kedua ada Aceh dengan luas puso 10.031 hektare.
  - **UNVERIFIED** (search summary, ministry, mid-September 2026): drought-hit sawah grew from about 30,000 ha
    in early September to 50,000 ha by mid-September, "mostly upland without an irrigation network".
- **2019, for comparison**, by province. Source: JPNN, 8 July 2019 (URL in 2.3).
  > Jawa Timur menjadi provinsi dengan wilayah paling luas terdampak kekeringan mencapai 34.006 hektare dengan puso 5.069 hektare.

  > Kemudian disusul Jawa Tengah dengan luas kekeringan mencapai 32.809 hektare dengan puso 1.893 hektare, Jawa Barat 25.416 hektare dan puso 624 hektare.

---

## 5. Data we could use

**BPS WebAPI series**

The key is in `.env` as BPS_API_KEY. The `th` value is the year minus 1900; month 13 is the year. BPS
publishes free public data with a request to cite BPS; we have not checked a formal licence.

| Dataset | Publisher | Coverage | Access | Licence / terms |
|---|---|---|---|---|
| National monthly paddy and maize production (var 2345) | BPS | Monthly 2018–Aug 2026, GKG t; sub-variable 1 paddy, 2 maize | WebAPI | as above |
| Harvested area by province, monthly (var 2504) | BPS | **Latest vintage only: 2025–2026**, with 3 months of potential | WebAPI; save each vintage (see `rice-asean/pipeline/snapshot_bps.py`) | as above |
| Production by province, monthly (var 2506) | BPS | as var 2504 | WebAPI | as above |
| Area, yield and production by province, annual (var 1498) | BPS | 2018–2024 (2025 not yet in this var) | WebAPI; codes 1191 area, 1192 yield, 1193 production | as above |
| Food-crop terms of trade and components (var 1718) | BPS | Monthly 2018=100, to Sep 2026; 24 NTPP, 2 IT padi, 4 IB | WebAPI | as above |
| NTPP, 2012 base (vars 14, 266) | BPS | **Empty for 2023–2026: do not use** | WebAPI | n/a |
| Rice-field area (var 179) | BPS | **Empty for 2018–2025** | WebAPI | n/a |
| Press-release abstracts (`list/model/pressrelease`) | BPS | Monthly rice and NTP releases; ST2023 | WebAPI, keyword search | as above |

**Other sources**

| Dataset | Publisher | Coverage | Access | Licence / terms |
|---|---|---|---|---|
| Rice imports by HS 1006, country and month | BPS (export–import) | Monthly | bps.go.id export–import tables; **not pulled** | as above |
| Pump programme, rain-fed and LBS areas | Kementerian Pertanian, *Laporan Kinerja 2024* | 2024, national | PDF, 16.4 MB, public | public report; no stated licence |
| Irrigated and total sawah by regency | Kementerian Pertanian Satu Data | 1993–2019 workbooks | satudata.pertanian.go.id, which blocks cloud networks | not stated |
| Reserve (CBP), SPHP and rice aid | Bulog, Bapanas | Statements only; no open series found | press releases and Bapanas's food balance projections | not stated |
| Market-year forecasts (PSD; GAIN reports) | USDA FAS | Annual, with forecasts | psd online / fas.usda.gov; **refused our requests (403)** | US government work, public domain |
| 1998 country briefs (GIEWS) | FAO | 1997–98 | fao.org/4/... HTML | FAO copyright; check terms before reuse |
| Census and survey microdata (ST2023, Susenas, farm-cost survey) | BPS | Household level | Request to BPS | BPS microdata terms |

---

## 6. Open questions

1. **January–April 2027.**
   - No official estimate exists before about 1 March 2027 (our inference).
   - Should the case freeze BPS's monthly potentials as they appear, from November 2026, to score its
     scenarios? The API keeps only the latest vintage.
2. **Which window answers "less or later"?** Calendar year (−1.55%), crop year (−4.9%) or January–April
   (−14.75%) give different answers for 2024. The page should say which it uses, and why.
3. **Notes conflict on the status of 2026.** Var 2345 calls January–August "final"; var 2506 calls
   January–November "provisional". Ask BPS, or cite both.
4. **Pump figures conflict.** The performance report's 27,548 pumps over 275,480 ha disagree with the
   ministry's 62,378 units and 1.05 Mha (unverified). Regency allocations for G-K8 were not found.
5. **CBP at year-end** for 2023, 2024 and 2025 from an official source, and how much of the 2025–26 stock
   came from the 2024 imports.
6. **SPHP full-year totals** for 2023 (1.196 Mt) and 2024 (1.401 Mt) are unverified. Bisnis refuses
   automated reads; find a Bapanas or Bulog document.
7. **Monthly import arrivals in 2023–24** (BPS HS 1006): did imports land before or after the January–April
   2024 gap?
8. **Rain-fed share by province** after 2019. Only the national 41% is current.
9. **Net sellers today.** The only figure found (65% of land-holding farm households are net buyers) uses
   2003 data.
10. **2026 crop losses.** The GoodStats provincial ranking cites itself, and Aceh's 10,031 ha may be flood.
    The ministry's own data are needed.
11. **Literature.** Fetch Naylor et al. 2001 and Falcon et al. 2004 for their January–April results, and
    search for any peer-reviewed study of 2023/24.
12. **The 1998 outcome.** FAO's June 1998 brief depends on the August secondary crop. The final 1998 figure
    was not retrieved.

## Cached copies (temporary)

Pages, PDFs and API responses used here were saved under
`/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/rice-research/harvest/`.
That folder holds `bps/` (WebAPI JSON), `press/` (press releases), `lit/` (abstracts) and `pages2/`–`pages8/`
(HTML and PDF). It is session scratch, not kept; re-fetch from the URLs above to re-check.
