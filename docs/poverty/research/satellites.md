# Q8 · Can satellites and AI map poverty, and can they be fooled?

Research note for the poverty revamp of openstudy.id. Track: SATELLITES. Compiled 2026-10-29.
Research only: nothing here was computed against BPS poverty figures, and no model was trained
or scored. The checks in section 3 are proposals for the spec, written before any result.

## Summary

1. **The old case already answered the first half of Q8 once, and the spec must list that answer
   as seen.** Holding out one whole province at a time, its satellite model scored R² 0.395 on the
   2025 regency poverty rates; a random split of the same rows scored 0.653. Night lights alone
   scored 0.394. Inside a province the model ordered regencies at Spearman ρ 0.50 (averaged over 37
   provinces). Its own review found that 57% of the squared error is a constant offset per province.
2. **Published work agrees that held-out regions cost a lot.** Forest biomass fell from R² 0.53 to
   0.14 when space was held out (Ploton et al.). Sri Lanka's poverty model held up better (R² 0.45
   to 0.56 into unseen Divisional Secretariats; Engstrom et al.). Meta's wealth map was trained with
   a spatially stratified split because a random split "can substantially over-estimate performance"
   (Chi et al.). A 2026 Sri Lanka study found random splits raise the recall of the poorest areas by
   4.1 points against held-out districts.
3. **The newest Indonesia study did not hold space out.** The Asian Development Bank's December 2025
   map of Indonesia (built with BPS) reports that image features alone explain 29% of village poverty
   rates and 52% with other variables. It does not say these scores come from held-out places; the
   only split it describes is a random 80/20 split for its image network, and its map is calibrated
   to official totals.
4. **Newer data exist and are open, but they are big.** AlphaEarth Foundations embeddings (Google
   DeepMind, CC BY 4.0) cover 2017–2025 at 10 m and can be read without Earth Engine from a public
   bucket; one year over Indonesia is about 1.2 TB (846 files) at full resolution. Open Buildings
   2.5D Temporal (CC BY 4.0 or ODbL) gives yearly building presence and height for 2016–2023, about
   0.5 TB a year over Indonesia. Meta's wealth index for Indonesia is still the April 2021 file
   (CC BY-NC 4.0). No published study has tested AlphaEarth on Indonesian poverty; early tests
   elsewhere are modest (R² 0.30 for socio-economic labels across regions in China; about 0.55 for
   asset wealth across African countries).
5. **Roofs are a real wealth signal, and programs that change roofs have fooled satellite proxies
   before.** In Kenya, households in a cash-transfer trial upgraded to tin roofs beyond what their
   wealth alone predicted, which "biases estimates of wealth" for any method that reads roofs (Huang
   et al.). An electrification study dropped night lights for the same reason (Ratledge et al.). The
   sign of the roof signal changes by place: clay roofs went with more poverty than grey roofs in Sri
   Lanka, but with upper-class houses in Kigali.
6. **Gentengisasi is real, recent and still small.** It was announced on 2 February 2026. The only
   finished pilot is a dense Jakarta kampung (Menteng Tenggulun, 52 to 152 houses, fully renovated,
   due 15 June 2026). Majalengka and Purwakarta are mainly where the tiles are made; the roofs go
   onto houses under the housing-aid program (BSPS), for example 3,235 houses spread over 196
   villages in Bandung regency. On the announced dates, most roofs will be laid from November 2026
   into 2027 (our reading).
7. **A 10 m satellite can probably not see one village's new roofs.** Sentinel-2 can detect roof
   material fractions by unmixing, but clay roofs look like clay soil, and even 3 m PlanetScope
   separated asbestos from tile roofs with only 68% accuracy in North Bandung. At the program's
   2026 scale, a regency or kecamatan model would hardly move. The spec should therefore test
   visibility first, then the model, then a scaled "what if 30% of roofs changed" stress test.
8. **Main traps:** papers mix two different "R²"; calibrating to province totals leaks the held-out
   province; asset indices are not consumption poverty; AlphaEarth's catalogue page and its bucket
   disagree on the years; the program's house lists are not public; and the roof signal's direction
   is unknown, so every roof test must be two-sided.

## How to read this note

- Quotes sit between French quotation marks.
- Tags: **[V]** the words were copied from a saved copy and a script checked them; **[F]** from a
  fetch summary; **[S]** from a search snippet; **[T]** a title only.
  Each [V] line names its source in braces, such as {ploton2020}. The Sources list at the end gives
  each source's URL and the path of its saved copy.
- "R²" here means 1 − (squared error ÷ total variance), the definition the old case used. Several
  papers report r², the squared correlation, under the same name (see trap 4.1).
- "LOPO" means leave-one-province-out: train on 37 provinces, predict the 38th, repeat.
- "Already seen" means a result anyone writing the new spec has looked at. A check whose answer is
  already seen cannot be a pre-registered test; it can only be a reference line.

---

## 1. What is known

### 1.1 The old case (cases/poverty-map, /poverty/): what it did and found

**What it did.** It trained LightGBM on 31 satellite features per regency (Google Open Buildings v3
footprints at confidence ≥ 0.70, WorldPop, NASA Black Marble night lights, ESA WorldCover 2021)
against BPS's regency poverty rate P0, 2016–2025, scored it by leaving one province out, then
pushed the estimates down to kecamatan, benchmarked so they add back to each official regency rate.
The target was fixed as the official rate, never wealth:

> [V] {old-spec} «Scope rule (load-bearing): the target is the BPS poverty rate (P0, % below the official line) — never asset wealth, never consumption.»

Its "roof" features were footprint size and count, not roof material or colour (`features.py`:
`roof_mean_m2`, `roof_share_lt40`, `bld_per_km2` and so on), with a confidence cut:

> [V] {old-config} «OB_MIN_CONFIDENCE = 0.70»

**What it found.** The deciding check (G-F1: R² ≥ 0.50, ρ ≥ 0.70, RMSE ≤ 4.0 points) failed and the
page published no map of its own:

> [V] {old-operational} «The deciding check failed — skill measured by holding out one whole province at a time.» «the model's own map is deliberately not published»

The review (`pipeline/review.py`, records in `web/src/data/article.json`) found four things that
changed the page:

> [V] {old-readme} «Handing the model the official poverty line under the identical folds moves R² 0.3952» «A random fold on these same rows gives R² 0.653» «Remove the offsets and the model still orders regencies inside their province at ρ 0.50 across 37 provinces.»
>
> [V] {old-readme} «which is the coverage diagnosis that replaces the price-level one» «Input coverage: 372 kecamatan have no building footprint above the 0.70 confidence cut»

One sentence in the README's closing paragraph still blames the nominal poverty line for the
province offsets, while the same README's finding 1 shows the line explains those offsets at R²
0.014. The new page should not repeat that sentence (see trap 4.14):

> [V] {old-readme} «A satellite measures roofs and light;» «The province offsets are explained by the line at R²»

**What the new spec must list as already seen** (all from `cases/poverty-map/web/src/data/article.json`,
vintage 2026-09-26, and the README; year 2025 unless stated):

| Result | Value | Record key |
|---|---|---|
| LOPO skill, 31 features | R² 0.3952 · ρ 0.5463 · Pearson 0.6629 · RMSE 5.38 pp · MAE 3.94 | `skill.lopo` |
| Same rows, random 10-fold | R² 0.6526 · ρ 0.6993 · RMSE 4.08 | `skill.random` |
| 200 km spatial blocks | R² 0.5766 · ρ 0.6142 | `skill.block` |
| Ridge baseline, LOPO | R² 0.1852 · ρ 0.5956 | `skill.lopo_ridge` |
| Java / off-Java | R² 0.357 / 0.381; RMSE 2.80 / 5.94 | `skill.lopo_java`, `skill.lopo_offjava` |
| Kota / kabupaten | R² −0.599 / 0.365 | `skill.lopo_kota`, `skill.lopo_kabupaten` |
| Panel LOPO, 5,140 regency-years | R² 0.4046 · ρ 0.5495 | `panel` |
| Temporal hold-out (train ≤ 2023) | ρ 0.985 (2024), 0.977 (2025); strict (province also held out) ρ 0.548 / 0.538 | `skill.temporal_*` |
| Night lights alone | R² 0.394 · ρ 0.416 | `testA` |
| Population + lights (9 features) | R² 0.412 · ρ 0.420 | `testA` |
| Buildings alone | R² 0.049 · ρ 0.494 | `testA` |
| Land cover alone | R² 0.304 · ρ 0.428 | `testA` |
| Adding the regency poverty line | R² 0.3952 → 0.4094 | `testB` |
| Poverty line as the target | R² 0.378 (log) · ρ 0.620 | `testC` |
| Within-province | R² 0.077 · ρ 0.502 (per-province ρ averaged with regency weights, 37 provinces with ≥ 5 regencies); median ρ 0.573 over the 28 provinces with ≥ 8 regencies | `decomposition`, `withinProvince`, `rwi.g5.within` |
| Share of squared error that is a province offset | 0.566 | `decomposition.offset_share_of_sse` |
| Between-province share of variance in P0 | 0.716 | `variance.between_share` |
| Province offsets explained by the poverty line / by the province's own level | R² 0.014 / 0.357 | `offsetExplained` |
| Province → regency disaggregation | MAE 2.49 vs 2.69 pp for the flat province rate; wins on 54.1% of 514 | `testD` |
| Persistence: last year's official rate | R² 0.978 (lag 1), 0.755 (lag 9) | `testE` |
| Survey noise about a quadratic trend | 0.41 pp | `surveyNoise` |
| Error by building density quintile | MAE 6.97 pp (emptiest) … 2.30 pp (densest) | `coverageQuintiles` |
| Calibration of LOPO predictions | slope 0.77, r² 0.4395 | `calibration` |
| Meta RWI vs BPS P0, regency ranks (G-F5) | ρ_RWI 0.416 (2025), 0.433 (2019) vs ρ_model 0.546; difference +0.131 (95% CI 0.052 to 0.207) | `rwi.g5` |
| Kecamatan pattern vs RWI (G-F6) | median within-regency ρ 0.330 over 447 regencies | `rwi.g6` |
| In-sample gain shares | land cover 0.49, buildings 0.39, lights 0.07 | `families` |

The old case also carried a literature table (`article.json` → `literature`, `pairs`,
`spatialPenalty`) with Putri et al. 2022 (East Java, in-sample, ρ 0.77), Sartirano et al. 2023, Jean
et al. 2016, Yeh et al. 2020, Chi et al. 2022, Steele et al. 2017 and Engstrom et al. 2022; and an
Indonesian small-area study (Feriyanto et al. 2024, West Java kecamatan, `sae`). Those values are
seen too.

### 1.2 How accurate are AI poverty maps when whole regions are held out?

**The general finding: random splits flatter, sometimes a lot.** Ploton et al. (2020) showed it on
forest biomass, the old case's comparison point:

> [V] {ploton2020} «leading to overoptimistic assessment of model predictive power»
>
> [V] {ploton2020} «This led to an estimated R2 of 0.53» «The spatial 44-fold CV led to a sharp decline in model R2 (R2 = 0.14, Fig. 4b)»

They define their R² as a squared correlation, which matters for comparisons (trap 4.1):

> [V] {ploton2020} «the squared Pearson's correlation between observed AGB values and AGB predictions (noted R2)»

**Poverty in Sri Lanka held up better.** Engstrom, Hersh and Newhouse (2022) predicted census-imputed
poverty rates for 1,291 villages (GN divisions) from very-high-resolution imagery, then left out one
Divisional Secretariat at a time:

> [V] {engstrom2022} «To assess how well a model “travels” to a different geographic area, the study fits a series of models, where in each model it excludes a single Divisional Secretariat (DS)»
>
> [V] {engstrom2022} «The study estimates R2 values that vary between 0.488 and 0.579, which are smaller in magnitude than its baseline estimates, but not substantially smaller.» «While these error rates imply predicting into adjacent areas may be too imprecise for producing welfare measures intended as official statistics, they may be sufficient for generating rank ordering of villages by poverty or income.»

Their table 13 gives 0.4498 (linear) and 0.5643 (random forest) for the lower poverty rate, and
0.0463 for night lights alone. The "truth" was a census-imputed estimate, not a survey (see trap
4.5), and the area was small:

> [V] {engstrom2022} «The analysis is restricted to a sample area of approximately 3,500 km2 in Sri Lanka.»

**Global wealth maps.** Yeh et al. (2020) held out whole African countries for an asset index:

> [V] {yeh2020} «Our model achieves a cross-validated r2 = 0.67 on pooled cluster-level observations in held-out countries»

Their asset index is not consumption:

> [V] {yeh2020} «the wealth index is highly correlated with log consumption expenditure (weighted r2 = 0.5»

Chi et al. (2022), who built Meta's Relative Wealth Index, used spatially stratified folds. Of the
usual random k-fold they wrote:

> [V] {chi2022} «This approach to cross-validation is used most frequently in prior work, but can substantially over-estimate performance»
>
> [V] {chi2022} «We find that models trained using data in one country are most accurate when applied to neighboring countries»
>
> [V] {chi2022} «The ML model explains 72% of the variation in household wealth across the 979 census units»

Rolf et al. (2021, MOSAIKS) measured the loss as the held-out area grows:

> [V] {rolf2021} «For income, road length, and housing price, performance falls moderately at small degrees of spatial extrapolation (19%, 33%, and 35% decline at»

Meyer and Pebesma (2022) add that a map should not show predictions where the inputs look unlike
anything in training:

> [V] {meyer2022} «global maps would need to gray out areas where predictor values are too different from values in the training data»

**Within cities and within villages it is harder.** Aiken, Rolf and Blumenstock (2023) used ten
countries, Indonesia among them:

> [V] {aiken2023} «satellite-based poverty maps are not as effective at differentiating wealth within rural and urban parts a country as they are at estimating wealth at a national scale»
>
> [V] {aiken2023} «in Honduras and Indonesia, there is no statistically significant difference in ranking between urban and rural areas»

**The newest evidence (2026).** A Sri Lanka study scored poverty maps by whether they find the
poorest areas:

> [V] {algama2026} «Random splitting raises recall by 4.1 percentage points relative to Divisional Secretariat Division (DSD)-grouped holdouts.» «recognising that agreement with an asset index does not establish consumption-poverty accuracy»
>
> [V] {algama2026} «Against a census-derived asset index (PC1), Random Forest achieves Recall@25% of 0.830, compared with 0.450 for nighttime lights.»

That model mixes phone records with satellite data, and the 0.83 is under district-grouped holdouts.
When whole provinces were left out, the recall of the poorest quarter swung widely:

> [V] {algama2026} «Western Province achieves the highest recall (Recall@25% = 0.944), followed by Southern (0.809) and Sabaragamuwa (0.793). Northern Province performs worst (0.461); North Central (0.588) and Uva (0.578) also underperform.»

A 2026 review put the point this way:

> [V] {review2026} «The effective resolution of a poverty map is determined not simply by the input data, but by the scale at which predictions remain accurate, transferable, and meaningful in relation to established poverty concepts.»

**How to score.** Corral, Henderson and Segovia (World Bank, 2023) built a synthetic census for
Mexico and showed the usual validation can mislead:

> [V] {corral2023} «it is invariant to locational shifts and influenced by the variance of the true poverty rates» «a better alternative is to validate poverty estimates using the mean squared error»

**A dissent worth stating.** Wadoux et al. (2021) argue that spatial cross-validation has no
theoretical footing for judging map accuracy, and that the sound route is a probability sample of
the mapped area:

> [V] {wadoux2021} «In our experiment, standard cross-validation (i.e., ignoring autocorrelation) led to smaller bias than spatial cross-validation.»

The same group's follow-up says blocked spatial CV is the closest when the map must extrapolate:

> [V] {debruin2022} «When the data points are spatially clustered, conventional cross-validation leads to optimistically biased estimates of map accuracy.» «For the strongly clustered design where large portions of the maps were predicted by extrapolation, blocked spatial cross-validation was closest to the reference map accuracy metrics, but still biased.»

What this means for Q8: BPS publishes every regency, so nothing in Indonesia is unsampled at regency
level. Q8 asks about provinces a model has never seen, which is extrapolation; for that question
LOPO is the right design. It is not the right measure of the other use, spreading a known province
rate over its regencies, which the old case measured separately (disaggregation, within-province ρ).

### 1.3 Indonesia-specific studies

- **ADB with BPS, December 2025** (CC BY 3.0 IGO). A 2.4 km grid map of Indonesia from Sentinel-2
  image features plus other geospatial data. The ground truth was SMERU's 2015 village estimates,
  rescaled to BPS's 2019 district rates. Its table is titled a "fit"; the report does not say the
  scores come from held-out villages. The only split it describes is random, for the image network,
  and the final map is calibrated:

  > [V] {adb2025} «Table 6: Fit of Different Models Using Different Datasets»
  >
  > [V] {adb2025} «While ridge regression can explain between 9.3% and 27.3% of the variation in village-level poverty rates, random forest explains between 29.1% and 52.1%.»
  >
  > [V] {adb2025} «The results presented are based on a data split, with 80% of the dataset used for training and the remaining 20% used for validation of the trained neural network.»
  >
  > [V] {adb2025} «Finally, estimates are calibrated using the imputed village-level estimates for 2019.» «summing up the poverty rate to the national level always leads to a poverty rate of 9.4%, the national-level benchmark»

  Its grid rates agree only loosely with Meta's wealth index:

  > [V] {adb2025} «There is no correlation for unweighted values, while weighted values have a relatively moderate negative correlation.»

  It also gives an example of light that is not local welfare:

  > [V] {adb2025} «Bonorejo is home to a major international oil company's processing facility.»
- **Sartirano et al. 2023.** Meta's RWI against a Susenas asset index across Indonesian regencies:

  > [V] {sartirano2023} «correlate well also with the SUSENAS index (ρ = 0.75, p < 0.001)» «The exclusion error in that case would be 32.82%.»
- **Putri et al. 2022** (East Java, 38 regencies, in-sample ρ 0.77) and **Feriyanto et al. 2024**
  (West Java kecamatan, small-area estimation) are in the old case's literature table. Neither held
  space out.
- **Aiken et al. 2023** included Indonesia's DHS (above).

We found no published study that held out Indonesian provinces for a satellite model of BPS's
consumption poverty rate, other than the old case itself.

### 1.4 AlphaEarth and other embeddings on poverty: early evidence

AlphaEarth's own paper evaluates land cover, crops and similar physical maps. A text search of the
saved paper finds no task on poverty, wealth or income.

> [V] {brown2025} «We have released a dataset of global, annual, analysis-ready embedding field layers from 2017 through 2024.»

Two preprints have tried it on welfare:

> [V] {pettersson2025} «Our experiments on 37 DHS datasets (2017–2023) show that incorporating graph structure slightly improves accuracy compared to “image-only” baselines» «Cross-validation was conducted across surveys to test generalization to unseen national contexts.»

(Their table 1 gives R² 0.546 for the image-only model and 0.569 at best, for an asset index in
Africa.)

> [V] {aefecon2026} «Used alone as a linear probe, AEF achieves R² values of only 0.301 for cross-region and 0.160 for cross-tier evaluation.»

### 1.5 Roofs as a wealth signal, and programs that change roofs

**Roofs carry welfare information, but the sign depends on the place.**

> [V] {engstrom2022} «built-up area and roof type strongly correlate with welfare» «The roofs in the sample are clay (36.5 percent), aluminum (14.08 percent), asbestos (7.8 percent), or gray concrete (41.6 percent).» «Clay and aluminum roofs, compared to grey roofs, are associated with greater levels of poverty.»
>
> [V] {braun2019} «The spatial distribution of clay roofs as an indicator for upper-class houses matches the reference data collected in the fields»

So in Sri Lanka clay roofs went with more poverty than grey roofs, while in Kigali clay roofs marked
upper-class houses. In Indonesia, asbestos roofs are most common in Jakarta and Bangka Belitung
(1.6). A model that learned to link asbestos roofs with everything else that marks Jakarta could
read new clay roofs there in either direction.

**A program that changed roofs has already biased a satellite welfare measure.** GiveDirectly's
Kenya trial used thatched roofs as its only eligibility rule:

> [V] {huang2021} «using as sole eligibility criterion whether the household lived under a thatched roof»
>
> [V] {huang2021} «An improvement of roofs among participating households beyond what would have been expected solely from wealth increases biases estimates of wealth when methods cannot exclude subsets of outcomes.»
>
> [V] {huang2021} «One can observe that treatment households owned more tin-roof buildings compared to control households with the same amount of wealth»
>
> [V] {huang2021} «we do not observe any program effects on night light»

The same logic made an electrification study drop night lights:

> [V] {ratledge2022} «we used only daytime satellite imagery rather than nighttime lights imagery as input to the CNN, as nighttime imagery directly can pick up the presence of local electrification»

and it warns that ordinary models squeeze their predictions toward the middle:

> [V] {ratledge2022} «generates a distribution of model-predicted values that is lower variance than the true distribution»

**Roofs in Indonesian targeting.** Indonesia's household-asset census for social assistance asks
about roofs, and the economists who tested it point to an old lesson about visible proxies:

> [V] {banerjee2020} «one on basic housing characteristics (e.g., type of roof material, type of floor material, etc.)»
>
> [V] {banerjee2020} «England and Scotland taxed windows as an easily observable proxy for the wealth of households, and this famously led to windows being boarded up»
>
> [V] {banerjee2020} «which originally targeted on the basis of whether a household had a thatched roof»
>
> [V] {bjorkegren2020} «But when consequential decisions are encoded in rules, individuals may strategically alter their behavior to achieve desired outcomes.»

Gentengisasi is not households gaming a rule; the state changes the roof. "Fooled" in Q8 means the
model misreads a change, not that anyone acted in bad faith.

**We found no study** that measured whether a roof or house-upgrading program shifted satellite-based
or proxy-based poverty estimates in Indonesia. The early GiveDirectly paper on picking villages from
imagery is Abelson, Varshney and Sun (2014), "Targeting direct cash transfers to the extremely poor"
[T]; a search summary says it used roof type as the proxy [S].

### 1.6 What BPS records about roofs

Susenas asks the household's main roof material. In the 2014 core file it has seven codes:

> [V] {ihsn-susenas2014} «National Socio-Economic Survey 2014, Pooled» «1 Beton 2 Genteng 3 Sirap 4 Seng 5 Asbes 6 Ijuk/rumbia 7 Lainnya»

A 2008 BPS household survey gives the BPS definitions. "Genteng" there is wider than clay tiles, and
"seng" includes metal sheet tiles; the enumerator records the type, not its condition:

> [V] {suseti2008} «Survei Sosial Ekonomi Rumah Tangga, BPS 2008» «Genteng adalah tanah liat yang dicetak dan dibakar. Termasuk pula genteng beton (genteng yang terbuat dari campuran semen dan pasir), genteng fiber cement, dan genteng keramik.» «petugas mewawancarai, dan mengamati jenisnya tanpa memperhatikan kondisi/kualitasnya»

BPS's first Statistik Perumahan (released 13 August 2026, from Susenas March 2025 and March 2026)
counts asbestos as not durable, and zinc as durable:

> [V] {katadata-asbes} «Berdasarkan hasil Survei Sosial Ekonomi Nasional (Susenas) 2026, sebanyak 9,34% rumah tangga masih menggunakan asbes sebagai bahan atap rumah.» «Data BPS menunjukkan penggunaan atap asbes paling tinggi terdapat di Kepulauan Bangka Belitung, yakni mencapai 56,70% rumah tangga. Posisi berikutnya ditempati DKI Jakarta dengan 54,59%.»
>
> [V] {katadata-asbes} «Sehingga asbes itu masuk kepada yang tidak layak.» «Dalam aspek ketahanan bangunan, BPS menyebut bahan atap yang memenuhi kriteria antara lain beton, genteng, seng, atau kayu sirap.»
>
> [V] {bps-perumahan2026} «Publikasi Statistik Perumahan 2026 disusun menggunakan data Susenas Maret 2025 dan Maret 2026»
>
> [V] {bps-perumahan2026} «Persentase rumah tangga yang menempati rumah dengan ketahanan bangunan meningkat dari 87,10 persen pada 2025 menjadi 87,52 persen pada 2026.» «Pada 2026, persentase rumah tangga yang memiliki akses terhadap rumah layak huni mencapai 70,30 persen»

So replacing asbestos with tiles can move a household into BPS's "durable building" count (if the
rest of the house already qualifies); replacing zinc with tiles cannot. That is a Q7 point; for Q8 it means BPS's housing tables (by province) are
an outside record of roof change that a satellite check can be compared with. The 2022 census
long-form table of households by roof type is published by province, urban and rural (probe 13).

The Home Affairs Minister gave national shares on 2 October 2026:

> [V] {kumparan-purwakarta} «terdapat sekitar 57 persen rumah di Indonesia telah menggunakan genteng, sementara sekitar 30 persen lainnya masih menggunakan seng dan asbes.» «Khusus di Jawa Barat, penggunaan genteng disebut sudah mencapai 87 persen dari total rumah.»

### 1.7 Gentengisasi: what, where, when, how big

**What.** Announced by President Prabowo on 2 February 2026:

> [V] {wiki-gentengisasi} «Gentengisasi merupakan program yang diumumkan oleh presiden ke-8 Indonesia, Prabowo pada 2 Februari 2026»
>
> [V] {cnbc-alasan} «Seng ini cepat berkarat, karat ini tidak baik untuk kesehatan.»

**Jakarta, Menteng Tenggulun (the pilot).** A full renovation of a dense kampung, of which the roof
is one part. The house count grew from 52 (24 February) to 80 more (27 February) to 152 (24 April):

> [V] {pkp-menteng} «Program ini menargetkan 52 rumah untuk direnovasi, di mana 23 di antaranya merupakan rumah pelaku UMKM» «Kami memperbaiki dari aspek sanitasi, pencahayaan, dan atap rumah.» «Pelaksanaan fisik akan dimulai setelah Lebaran 2026, dengan target penyelesaian bertahap mulai Juni hingga Juli 2026.»
>
> [V] {republika-menteng} «Kita akan merenovasi 80 rumah lagi, 30 (unit) dari Astra.»
>
> [V] {kompas-menteng} «Dari total 152 rumah, sebanyak 2 unit telah selesai direnovasi, sementara 101 rumah masih dalam tahap pengerjaan.» «akan rampung pada 15 Juni 2026»

A later ANTARA report quotes the Jakarta architects' chair saying the houses were finished and lived
in: «Mungkin sedang menunggu proses peresmian seremoni, tapi sekarang sudah selesai dan sudah dihuni
oleh mereka» [S] (antaranews.com, not fetched; see Sources). The completion date is not confirmed.

**Majalengka (Jatiwangi) and Purwakarta (Plered): tile centres.** The program buys tiles there.
Majalengka also re-roofs houses of its own:

> [V] {republika-majalengka} «Tahun 2026 kami akan melaksanakan program perbaikan rumah tidak layak huni sebanyak 1.715 unit dan diperkirakan belanja untuk kebutuhan genteng mencapai sekitar Rp 1,5 miliar» «direncanakan sebanyak 900 rumah di Kabupaten Majalengka akan diperbaiki» «Untuk tahap pertama tahun ini ada 250 unit rumah yang akan diperbaiki. Dengan kebutuhan genteng sekitar Rp 2 juta per rumah»
>
> [V] {liputan6-majalengka} «disepakati harga genteng sebesar Rp4.300 per unit, sudah termasuk pengiriman ke lokasi proyek.»
>
> [V] {kompas-plered} «Hari ini 500 ribu genteng, 125 truk.»
>
> [V] {indohousing-purwakarta} «alokasi BSPS di Purwakarta meningkat dari 317 unit pada 2025 menjadi 2.914 unit pada 2026» «peninjauan penerima bantuan Program Bantuan Stimulan Perumahan Swadaya (BSPS) di Desa Pamoyanan, Kecamatan Plered»
>
> [V] {investortrust-nov8} «mengundang Presiden Prabowo untuk menghadiri peluncuran gentengisasi di Majalengka pada 8 November 2026 mendatang» «Sebanyak 600 truk akan membawa jutaan genteng tersebut ke berbagai daerah di Jawa Barat.»

On the figures above, Rp 2 million per house at Rp 4,300 a tile buys about 465 tiles (our
arithmetic), which may be less than a whole roof; per-house scope must come from the program.

**Bandung regency: roofs through the housing aid.** The minister said on 15 April 2026 that
gentengisasi would start in Bandung regency through BSPS (Wikipedia, citing suara.com):

> [V] {wiki-gentengisasi} «berencana akan melaksanakan program gentengisasi diawali di Kabupaten Bandung melalui dana Bantuan Stimulan Perumahan Swadaya (BSPS)»

The aid is spread thin:

> [V] {metrotv-bandung} «Kabupaten Bandung memperoleh alokasi BSPS sebanyak 3.235 unit rumah pada 2026. Jumlah ini tersebar di 31 kecamatan dan 196 desa.»

**Scale and timing nationally.**

> [V] {bps-perumahan2026} «Pada 2025, capaian program Bedah Rumah tercatat sebanyak 45.073 unit. Sementara itu, pada semester I-2026 angka ini telah mencapai 88.635 unit»
>
> [V] {investortrust-jktbabel} «Kementerian PKP tengah mempercepat pelaksanaan Program Bedah Rumah Tahun Anggaran 2026 dengan target 400.000 unit.» «sebanyak 85.649 unit berada pada tahap 0-30%, 33.310 unit berada pada tahap 30% hingga kurang dari 100%, dan 23.741 unit telah selesai 100%.»

On 14 September 2026 the minister named Jakarta and Bangka Belitung, the two provinces with the most
asbestos roofs, as where replacing asbestos matters most:

> [V] {investortrust-jktbabel} «Yang paling tinggi itu, dari data BPS itu persentasenya, di Jakarta dan Bangka Belitung»
>
> [V] {investortrust-jktbabel} «sebanyak 336.130 unit telah selesai diverifikasi dan diinput ke GO-PKP»

What follows for a test (our reading, to be confirmed by the owner):
- Majalengka and Purwakarta are mostly **sources** of tiles. Their own villages already use tiles
  (West Java 87%), so little roof colour can change there.
- In Bandung regency about 16 houses per village (3,235 ÷ 196, our arithmetic) get aid in 2026,
  and not all of them get a new roof. That is far too few to change a village's average.
- The only place where many neighbouring roofs changed at once is the Menteng Tenggulun pilot, and
  that was a full renovation.
- On the announced dates, most roofs will be laid from November 2026 into 2027, so "after" images
  of West Java villages start with the 2027 dry season.
- The house lists sit in the ministry's system (GO-PKP, per the same report); they are not public.

### 1.8 Can Sentinel-2 at 10 m see a village's roofs change?

**Probably only where many neighbouring roofs change together.** One 10 m pixel covers 100 m², about
the roof of one small house (our estimate), so most pixels mix roof, yard, trees and road. Unmixing
can still find roof materials:

> [V] {braun2019} «Results indicate that both spatial and radiometric resolution are sufficient to detect even small fractions of roof materials, although a proper calibration and endmember optimization is required.» «Challenges remain regarding surfaces of similar spectral signatures, such as clay roofs and argillaceous soil, and surfaces which are strongly under-represented within pixels.»

Clay roofs that look like clay soil are a direct problem for clay tiles in Java's red soils. Even
at 3 m, an Indonesian test separated asbestos from tile roofs only moderately:

> [V] {fadhilah2025} «resolusi spasial 3 meter dan 8 saluran multisektral»
>
> [V] {fadhilah2025} «The results showed that the combination of all channels (fullband) with a spectral angle of 0.05 rad produced the highest accuracy of 68% with a kappa value of 0.63»

At sub-metre resolution (WorldView-2) a Polish study reached «The accuracy of the supervised
classification of WorldView-2 image achieved for asbestos-cement roofing materials was at the level
of 76–92%.» [S] (Osińska-Skotak & Ostrowski 2015; the site did not answer).

**Building products read from Sentinel-2 depend on roof colour.** Google's model that made the
temporal buildings dataset is itself colour-sensitive:

> [V] {sirko2023} «the model can be sensitive to roof color, in this example lighter colored roofs have higher confidence» «Particular risks for the kind of Sentinel-2 based analysis we describe include settlements consisting of very small buildings made of natural materials»

So a darker clay roof replacing a bright zinc or asbestos roof could lower the "building presence"
confidence in a future run, and a building count could fall where nothing was demolished.

**Imagery is there.** A metadata probe found eight Sentinel-2 L2A scenes over Jatiwangi in September
2026 from three satellites (probe 12). Sentinel-2 data are free to use with attribution:

> [V] {sirko2023} «The Sentinel-2 earth observation missions collect imagery globally every 2-5 days and depending on the band at up to 10 m ground resolution.»
>
> [V] {copernicus-legal} «users shall have a free, full and open access to Copernicus Sentinel Data»

Planet's tropical monthly mosaics, the usual sharper alternative, left the NICFI program:
«PlanetScope Tropical Mosaics will no longer be a part of the NICFI Satellite Data Program starting
on January 24, 2025 due to contract end.» [S]. They also need an account, which the rules forbid.

---

## 2. The data

| Source | Coverage | Access (tested) | Limits | Licence: compute / quote / republish | Answers |
|---|---|---|---|---|---|
| **AlphaEarth Foundations Satellite Embedding v1** (Google, Google DeepMind) | Annual 2017–2025, 10 m, 64 numbers per pixel, land and shallow water | Public bucket `gs://alphaearth_foundations`, anonymous listing and reads worked (probes 5–10); free mirror on Source Cooperative (AWS) | One year over Indonesia is 846 files, 1.21 TB (0.82 TB weighted by land share); 2025 layer published Feb 2026; Source Cooperative copies are "bottom-up" COGs; no poverty evaluation published | CC BY 4.0 with a fixed attribution line: all three allowed | Q8 strict test (new features); gentengisasi embedding shift |
| **Open Buildings 2.5D Temporal v1** (Google) | Yearly 2016–2023 (30 June), presence, fractional count, height; 4 m effective, 0.5 m rasters | Public bucket `open-buildings-temporal-data`, manifests + COGs with overviews (probes 1–4); the sinking-cities pipeline already reads it | About 0.53 TB a year over Indonesia; ends 2023; heights checked only outside the Global South; unstable year to year; colour-sensitive | CC BY 4.0 or ODbL (user's choice) | Q8 (building volume, change 2016–2023); not usable after 2026 unless Google runs new years |
| **Open Buildings v3 polygons** (Google) | One snapshot (about 2023), Indonesia | Already ingested by the old case (315 partitions, 14.4 GB) | Static; confidence uncalibrated | CC BY 4.0 or ODbL | Building masks for the roof test |
| **Meta Relative Wealth Index** (via HDX) | Indonesia file of 2021-04-08, 2.4 km tiles, inputs about 2018 | HDX download, md5 recorded by the old case | One vintage only; asset-based, trained on DHS including Indonesia | CC BY-NC 4.0: compute and quote with attribution; republish only non-commercially | Comparison only (never a feature) |
| **NASA Black Marble** (VNP46A4 / VJ146A4 annual, VNP46A3 / VJ146A3 monthly) | 2012 onward | Already held by the night-lights case (LAADS) | Suomi NPP deliveries end 2 Nov 2026, so 2026 onward must use NOAA-20 (VJ146); lights from industry and flares | CC0 unless marked; citation requested | Q8 features; "lights without welfare" check |
| **WorldPop R2025A** constrained 100 m | 2015–2030 annual | data.worldpop.org | Labelled an alpha that may change; 2026–2030 are projections | CC BY 4.0 | Weights for averaging embeddings; features |
| **GHSL R2023A** (JRC) | 1975–2030 in 5-year epochs, 100 m | JRC download | 2025 and 2030 are extrapolated, not observed | Free, reuse with acknowledgement (EU decision 2011/833) | Built-up surface and volume features (2020 epoch only) |
| **TESSERA** embeddings (Cambridge) | Global 2024 at 10 m; 2017–2025 only for some regions (US, Europe) | `geotessera` library | One year for Indonesia, so no before/after | CC0 (attribution requested) | Optional cross-check of AlphaEarth |
| **Sentinel-2 L2A** (Copernicus) | 2017 onward, 10 m (visible and near-infrared), revisit 2–5 days | Earth Search STAC, anonymous COGs (probe 12) | Clouds; mixed pixels; clay roof vs clay soil | Free, full and open; attribution line required | Gentengisasi visibility test |
| **BPS Statistik Perumahan 2026; census 2022 roof table** | Roof-type shares by province (2025, 2026); households by roof type, province, urban/rural (2022) | bps.go.id; sensus.bps.go.id (PDF) | Province level only in what we saw | BPS publication, cite BPS (terms not checked here) | Outside record of roof change |
| **Program records** (Ministry PKP, GO-PKP) | BSPS and gentengisasi houses | Not public | Needs a request | Unknown | Gentengisasi treated places |

Licence notes, with quotes:

> [V] {aef-readme} «This dataset is licensed under CC-BY 4.0 and requires the following attribution text» «It contains the annual embeddings for the years from 2017 to 2025, inclusive.» «As of July 2026, this bucket is set up as "provider pays".» «Each file is 8192x8192 pixels, with 64 channels.»
>
> [V] {aef-ee} «The dataset is available from 2017 to 2024 and is produced by Google and Google DeepMind.» «The embedding space is also consistent across years, and embeddings from different years can be used for condition change detection by considering the dot product or angle between two embedding vectors.» «The dataset covers terrestrial land surfaces and shallow waters»
>
> [V] {aef-sourcecoop} «This copy is not officially supported by Google.» «The COGs in this dataset are "bottom-up" where the origin of the image is the bottom-left corner»
>
> [V] {obt-site} «The data is shared under the Creative Commons Attribution (CC BY-4.0) license and the Open Data Commons Open Database License (ODbL) v1.0 license.» «The mean absolute error of building height prediction is 1.5 meters and was only evaluated in North America, Europe and Japan.» «Small touching buildings might not be resolved individually and may be shown as a single blob.»
>
> [V] {obt-site} «Temporal stability: Detections across time are not always stable, meaning the same building could be assigned different confidences or height over time.» «We can run inference for timestamps of interest or at higher than annual temporal frequency, so long as there are sufficient opaque-cloud-free images.»
>
> [V] {obt-site} «The effective spatial resolution is around 4 meters (rasters files are provided at 50 cm).» «fewer Sentinel-2 timeframes for years 2016-2017»
>
> [V] {obt-ee} «Data can be explored interactively via an Earth Engine app or downloaded directly from Google Cloud Storage.»
>
> [V] {hdx-rwi} «Creative Commons Attribution-Non Commercial 4.0 International (CC BY-NC 4.0)» «Indonesia_relative_wealth_index.csv» «2021-04-08T18:42:11.271144» «at 2.4km resolution»
>
> [V] {nasa-data-use} «Unless the content is marked with a use restriction or license, data provided from a NASA-led mission are licensed as Creative Commons Zero (CC0).»
>
> [V] {nasa-snpp} «Delivery of new Suomi NPP data ceases on Nov. 2, 2026.»
>
> [V] {worldpop} «The dataset currently represents an alpha version (R2025A) product and may change over the coming year as improvements are made.» «WorldPop datasets are licensed under the Creative Commons Attribution 4.0 International License» «Constrained estimates of 2015-2030 total number of people per grid square»
>
> [V] {ghsl2023} «The data in this data package are provided free-of-charge © European Union, 2023. Reuse is authorised, provided the source is acknowledged.» «or in the future epochs 2025 and 2030, the BU prediction it is solved by spatial-temporal interpolation or extrapolation» «GHS-BUILT-S R2023A - GHS built-up surface spatial raster dataset»
>
> [V] {tessera-gh} «Embeddings and model weights are released under the CC0 license» «We have generated embeddings for the whole globe at 10m resolution for 2024. Additionally, for regions such as the United States and Europe, embeddings are available from 2017 to 2025.»
>
> [V] {sinking-obt} «the three bands (fractional count, height, presence) averaged to 20 m in the site's UTM zone from the product's own overviews»

**Reading AlphaEarth without moving a terabyte.** Each file carries overviews down to one pixel, and
the readme says the overview pixels are proper means:

> [V] {aef-readme} «These overview layers are constructed so that each overview pixel is the mean of the highest-resolution pixels under that overview pixel»

A kecamatan average can be read from the 160 m overview, about 1/256 of the base pixels; a roof test
needs only small windows of the 10 m base. Both run on the research VM, not this laptop.

---

## 3. Proposed measures and candidate checks

All checks below are proposals. Each has a reason for its pass mark and the conditions that make
it fail or undecidable. Pre-registration must also fix: the BPS release year used as the target,
the feature sets, the model and its settings, the folds, the seeds, and the AlphaEarth version
(`DATASET_VERSION` 1.1) and year.

### 3.1 Part A · Can newer satellite data map provinces a model has never seen?

**Target and design.** BPS regency P0 for the latest March release available when the spec is
frozen, all 514 regencies, 38 LOPO folds (current province codes, as the old case). Predictions are
scored **before** any benchmarking to province or national totals. No coordinates, no province
identifiers, no province-level variables. Settings are fixed in advance or tuned inside each
training fold only.

**Feature sets** (fixed in the spec, none chosen after seeing scores):
- F0, the old 31 features (restored from the GCS archive for the run): reference, already seen
  (R² 0.395).
- F1, population + night lights: reference, already seen (R² 0.412).
- F2, AlphaEarth only: the 64-number embedding averaged over each regency, weighted by WorldPop
  population, for the target year.
- F3, new stack: F2 + Open Buildings Temporal 2023 (count, height, volume per person, change since
  2016) + Black Marble (NOAA-20 series) + WorldPop + GHSL 2020.
- F4 = F0 + F3.

**Measures** (each reported for every feature set): R² (1 − SSE/SST) and r² (squared correlation)
side by side; Spearman ρ; RMSE and MAE in points; within-province R² and within-province ρ (the old
definition: per-province ρ averaged with regency weights over provinces with ≥ 5 regencies; and the
G-F5 median over provinces with ≥ 8 regencies beside it); the share of squared error that is a
province offset; recall of the
poorest fifth (of the 103 regencies with the highest official P0, the share that the held-out
predictions also put in the top fifth); and, for disclosure, random 10-fold and 200 km block scores
on the same rows.

| Check | Measure | Pass mark | Why this mark | Fails / undecidable when |
|---|---|---|---|---|
| **S-1** Usable on unseen provinces | F3 (or the pre-named primary set) LOPO R², ρ, RMSE | R² ≥ 0.50 and ρ ≥ 0.70 and RMSE ≤ 4.0 pp | The old G-F1 bar, kept so the answer to "has anything changed?" is like for like. It sits between the old 0.395 and the best spatially held-out monetary result found (Engstrom RF 0.564 on a 3,500 km² area). | Fails if any one is missed. Undecidable if more than 5% of regencies lack a feature (the old case had 106 kecamatan with no light, 372 with no buildings above the cut). |
| **S-2** Newer data beat the old stack | ΔR² and Δρ, F3 − F0, same folds | ΔR² ≥ +0.05 with a 95% bootstrap interval above 0 (2,000 resamples of regencies, fixed seed) | 0.05 is about one eighth of the old score, larger than the differences between the old feature sets (lights+pop 0.412 vs all 0.395), and the interval guards against noise | Fails if ΔR² < 0.05 or the interval includes 0 |
| **S-3** Does the AI embedding add anything over lights and people? | ΔR², F2 − F1 | ≥ +0.05, interval above 0 | Lights + population is the cheap, readable baseline that already beat the full old stack | Fails otherwise; if F2 < F1, say so plainly |
| **S-4** Ordering inside a province | Within-province ρ, old definition (regency-weighted mean) | ≥ 0.60 | Spreading a known province rate is the real use; the old value was 0.502 (median version 0.573, also seen), and a gain of about 0.10 is the smallest that changes what the map can honestly be used for | Fails if < 0.60; provinces with < 5 regencies are reported, not counted |
| **S-5** Finding the poorest | Poorest-fifth recall, LOPO | ≥ 0.60 | Chance is 0.20; 0.60 means three of every five of the poorest regencies are flagged. In Sri Lanka, leaving whole provinces out gave 0.46 to 0.94 for the poorest quarter (asset index, phone plus satellite data); 0.60 sits near the weak end of that range, a fair mark for consumption poverty from satellites alone. Not computed by the old case, so not seen | Fails if < 0.60 |
| **S-6** How much a random split flatters (disclosed) | Random R² − LOPO R² | No mark | Already seen for F0 (0.6526 − 0.3952 = 0.257); shown so readers see the gap for the new data too | — |
| **S-7** Subgroups (disclosed) | Java / off-Java, kota / kabupaten, building-density fifths | No mark; any subgroup with R² < 0.35 is labelled "indicative", as G-F2 did | Keeps the old disclosure rule | — |
| **S-8** Change over time (disclosed) | Correlation of predicted and official change in P0 over the longest common span (2017–2023 with buildings; 2017–2025 without) | No mark | Official year-to-year noise is 0.41 pp and village-level satellite change prediction explains 15–17% at best (Yeh et al.), so a gate would mostly measure noise | Undecidable for regencies whose official change is within 3 × 0.41 pp |
| **S-9** Outside the training range (disclosed) | Share of held-out regencies whose features lie outside what the other 37 provinces cover (Meyer and Pebesma's "area of applicability") | No mark | Highland Papua and small island provinces may look unlike anything in training; their errors should be read with that flag | — |

**What would make Part A answer "no" even with a pass on S-2:** S-1 still failing. Then the page says
newer data help, but not enough to map unseen provinces.

### 3.2 Part B · Can gentengisasi make places look less poor (or poorer) to a model?

**What "fooled" means here.** The model's target is BPS's consumption poverty rate. A roof laid by a
program changes the house, not, in the first months, what the family spends. Any shift in the
model's estimate caused by the new roof alone is the model misreading a change. The test is
two-sided, because the sign of the roof signal is not known (1.5).

| Check | Question | Measure | Pass mark | Why | Fails / undecidable when |
|---|---|---|---|---|---|
| **G-0** Can the model see roofs at all? (desk check, before any imagery) | Which inputs could carry roof colour or material? | A list per feature set | No mark; disclosed | The old stack read only footprint size and count (blind to material, except through the 0.70 confidence cut). AlphaEarth and raw Sentinel-2 come from optical images and may carry colour | — |
| **G-1** Is the treated-place list good enough? | For each site: location (RW, desa or coordinates), houses re-roofed, old roof material, month finished | ≥ 10 sites, each with ≥ 20 re-roofed houses within 2 ha, finished ≥ 3 months before the "after" window | Ten sites give a placebo test some power. 2 ha is 200 pixels of 10 m; 20 new roofs of about one pixel each change about a tenth of them, which we judge the least that could show |  Undecidable if the list cannot be had or is too thin; the page then says the program's places are not public at the needed detail |
| **G-2** Does Sentinel-2 see the new roofs? | Change in a pre-named roof-colour index (for example (B4 − B2)/(B4 + B2), and B11/B8) over Open Buildings v3 roof pixels, dry-season median before vs after, treated sites vs ≥ 100 control sites matched on regency, building density and the index before | Visible if the treated change lies outside the 2.5–97.5 percentile band of 1,000 placebo draws of control sites | A permutation band needs no assumption about the index's distribution; two-sided because tile may be darker or redder than zinc or asbestos | Undecidable if fewer than 5 clear observations per pixel in either window, or G-1 fails. Before window: June–September 2025. After window: June–September 2026 for Menteng Tenggulun if finished by July 2026; June–September 2027 for West Java |
| **G-3** Does the AI's picture of the place move? | Cosine distance between AlphaEarth before and after embeddings over the same roof pixels, treated vs placebo | Same placebo band as G-2 | Same | Needs the after-year layer: 2026 (expected about February 2027) for Menteng Tenggulun; 2027 (about early 2028) for West Java |
| **G-4** Is the model fooled at the program's real scale? | Difference-in-differences of the frozen model's estimated P0 for treated units vs matched controls, at the unit where the model is applied (kecamatan, or the finest grid the spec uses) | "Not fooled" if \|DiD\| < 0.5 pp or inside the placebo band | 0.5 pp is about 1.2 times the official series' own year-to-year noise (0.41 pp); a shift that size would read as a real change on a time line | Expected to be near zero because only a few dozen roofs change per village; undecidable if G-1 fails |
| **G-5** Would it be fooled if the program were big? (stress test) | Take the measured per-pixel change from G-2 or G-3, apply it to 10%, 30% and 60% of building pixels in each kecamatan, run the frozen model | "Fooled at scale" if the 30% case moves estimated P0 by ≥ 0.5 pp either way | 30% is roughly the national share of zinc and asbestos roofs quoted by the minister; it asks what happens if gentengisasi reached all of them | Undecidable if G-2 and G-3 both find no measurable change (then the stress test has nothing to scale, which is itself the answer: the sensor does not see it) |
| **G-6** Do building products read new roofs as fewer buildings? (only if Google runs 2026–2027) | Change in Open Buildings Temporal presence or count at treated vs control sites | Same placebo band | The model behind the product is colour-sensitive (1.8) | Undecidable unless new years are produced (a request to Google) |

**Where to test.** Menteng Tenggulun now (the only finished cluster, but a full renovation, not
roofs only); West Java villages with BSPS roofs from 2027; and Jakarta or Bangka Belitung asbestos
areas if the program reaches them, because that is where the largest share of roofs could change.
Majalengka's and Purwakarta's own villages are likely poor test sites: they already have tile roofs.

**What would answer Q8's second half.** If G-2 says "not visible", a 10 m model cannot be fooled by
these roofs (nor credit them). If G-2 says "visible" and G-4 says "not fooled", the program is too
small to move the map. If G-5 says "fooled at scale", a large program would move a satellite poverty
map without moving poverty, and the page should say so.

### 3.3 Other ways a satellite map can misread Indonesia (disclosed, no marks)

- **Lights without local welfare:** oil, gas and smelter sites (the ADB report names Bonorejo).
  Report LOPO errors for regencies with large industrial light, listed in advance.
- **New housing estates:** subsidised housing adds roofs without changing who is poor:

  > [V] {bps-perumahan2026} «capaian FLPP yang merupakan skema pengembang perumahan ini tercatat sebesar 278.868 unit»
- **Product artefacts:** Open Buildings Temporal instability, and fewer images for 2016–2017.

---

## 4. Risks and traps

4.1 **Two different R².** The old case's R² is 1 − SSE/SST, which can be negative (kota −0.599).
Ploton et al. define R² as a squared correlation, which ignores bias and shifts; Corral et al. warn
the common version «is invariant to locational shifts». The old case's own squared correlation was
0.4395, not 0.395. Report both, and never compare a 1 − SSE/SST score with a published r² without
saying so.

4.2 **Calibration leaks the held-out province.** Scaling predictions to admin totals (as ADB does,
and as the old case's kecamatan layer does) uses the held-out province's own rate. Score before any
benchmarking.

4.3 **Random splits flatter.** Already seen: 0.653 vs 0.395 on the same rows. Literature: Ploton, Chi,
the 2026 Sri Lanka study.

4.4 **Choose the design for the question, and say which.** Wadoux et al. are right that spatial CV
is not a general map-accuracy measure. LOPO answers "a province never seen"; within-province ρ and
the disaggregation test answer "spreading a known rate". Do not let either stand for the other.

4.5 **Asset wealth is not consumption poverty.** Yeh's asset index correlates with log consumption at
r² 0.5; RWI and Sartirano's index are asset-based; the old record's pairs (Steele, Jean, Engstrom)
show the drop from asset to monetary targets. Engstrom's "truth" was census-imputed, which is easier
to predict than a survey.

4.6 **AlphaEarth facts disagree.** The catalogue page says 2017–2024, the bucket readme and listing
say 2017–2025. Pin `DATASET_VERSION` 1.1 and the year, and record checksums. The Source Cooperative
mirror is bottom-up and unofficial.

4.7 **Size.** About 1.2 TB per year of AlphaEarth and 0.5 TB per year of temporal buildings over
Indonesia. Read overviews and windows on the research VM; never download wholesale.

4.8 **Moving inputs.** WorldPop R2025A is an alpha; GHSL 2025 and 2030 are extrapolations; Suomi NPP
night lights stop on 2 November 2026, so 2026 needs the NOAA-20 series with a splice (the night-lights
case has one).

4.9 **RWI is not a satellite-only feature.** It was trained on DHS surveys, Indonesia's included,
and uses Facebook connectivity data. Use it only as a comparison, as the old case did (CC BY-NC):

> [V] {hdx-rwi} «The Relative Wealth Index predicts the relative standard of living within countries using de-identified connectivity data, satellite imagery and other nontraditional data sources.»
>
> [V] {sartirano2023} «The RWI map was initially trained on the 2002 DHS estimates»

4.10 **Feature selection and tuning on all regencies leak.** Any step that looks at P0 must sit
inside the training folds. Pre-name the primary feature set; report all others as secondary.

4.11 **BPS roof categories are not what a satellite sees.** BPS "genteng" includes concrete,
fibre-cement and ceramic tiles; "seng" includes metal sheet tiles. A red metal tile and a clay tile
can look alike from space, and clay tiles look like clay soil.

4.12 **Gentengisasi facts move.** House counts differ by date and outlet (52, 80, 152 in Menteng
Tenggulun). Completion is unconfirmed. Per-house tile budgets suggest some roofs are only partly
replaced. The program bundles roofs with sanitation, floors and walls, so a "roof effect" is
really a renovation effect. Record every figure with its date and source, and update before the
test.

4.13 **Timing.** West Java roofs go on from November 2026; the rainy season runs to about March; the
first clean "after" window is June–September 2027, and AlphaEarth's 2027 layer arrives about early
2028. The page may have to show the gentengisasi check as pending with a date.

4.14 **Do not repeat the old headline.** The old README's last paragraph blames the poverty line for
province offsets; its own review measured that at R² 0.014 and called the error a coverage problem.

4.15 **Wording.** The program and BPS's figures are measured, never judged. Officials are quoted
exactly with dates. "Fooled" is about the model, not about people. The window-tax story is history,
not an accusation.

4.16 **For the Q7 track (not checked here).** A better house could also change official consumption
if BPS counts an estimated rent for owner-occupied homes; we did not verify how Susenas treats it.
The targeting database records roof material, so gentengisasi can move a family's welfare ranking
on paper without any satellite involved.

---

## 5. Seen

### 5.1 Probes run for this note (shape and size only; nothing about poverty was computed)

| # | Probe | What it returned |
|---|---|---|
| 1 | GCS listing, `open-buildings-temporal-data/v1/manifests/` (2 pages) | 1,174 manifests across 73 UTM zones; 123–128 per year for 2016–2023 |
| 2 | One manifest, `2f_EPSG_32748_2023_06_30.json` | 1 tileset, 4,460 tiles of 25,000 × 25,000 px at 0.5 m; three float bands (fractional count, height, presence); no-data −99 |
| 3 | One tile header (HTTP range reads) | float32, deflate, overviews down to 1/12,500 |
| 4 | The 24 manifests for 2023 in Indonesia's 18 UTM zones (31 MB), intersected with the old case's ADM2 outline; 8 random folders listed | 18,032 tiles touching Indonesia's land in 825 folders; mean 29.2 MB a tile; about 0.53 TB a year (estimate) |
| 5 | GCS listing, `alphaearth_foundations/satellite_embedding/v1/annual/` | Year folders 2017–2025; index files (parquet 69.6 MB) updated 2026-02-27 |
| 6 | Zone 48S, year 2025 | 178 files, 233 GB, median 1.16 GB; all updated 2026-02-25 |
| 7 | Index parquet (downloaded, 69.6 MB) | 302,466 files; about 33,000–34,000 per year |
| 8 | Listings of Indonesia's 18 zones for 2025 | 7,528 files, 13.96 TB in those zones (all countries) |
| 9 | Index footprints intersected with Indonesia's outline | 846 files, 1.211 TB; 0.818 TB weighted by land share |
| 10 | One AlphaEarth file header | 8,192 × 8,192 px, 64 int8 bands, zstd, overviews ×2 to ×8,192, no-data −128 |
| 11 | HDX `package_show` for the Relative Wealth Index | CC BY-NC 4.0 text; Indonesia CSV last modified 2021-04-08, 4,090,609 bytes; dataset modified 2026-05-11 |
| 12 | Earth Search STAC, Sentinel-2 C1 L2A over Jatiwangi, September 2026 | 8 scenes (Sentinel-2A, 2B, 2C), tile 48MZT, scene cloud cover 9.7–42.5% |
| 13 | sensus.bps.go.id roof table 184 (two URL variants) | The same province-level PDF of households by roof type, urban and rural, 2022; no regency rows seen. The first rows (Aceh to Lampung) were read while checking the layout |
| 14 | Crossref record for Abelson et al. 2014 | Title and venue only |

### 5.2 Published figures that bear directly on a question

Q8, skill on held-out regions:
- The old case's results, all of section 1.1's table (seen in full).
- Engstrom et al. 2022: R² 0.4498 linear / 0.5643 random forest into unseen Divisional Secretariats;
  0.0463 night lights alone; 0.488–0.579 across targets.
- Ploton et al. 2020: 0.53 random vs 0.14 spatial.
- Yeh et al. 2020: r² 0.67 held-out countries (asset index); 15–17% of village changes.
- Rolf et al. 2021: income −19% at 4° of extrapolation.
- Aiken et al. 2023: Indonesia shows no significant urban/rural ranking bias.
- Algama et al. 2026 (Sri Lanka): random splits +4.1 points of recall; poorest-quarter recall 0.830
  under district-grouped holdouts; 0.461 to 0.944 by province when provinces are left out (phone
  and satellite data, asset index).
- ADB 2025 (Indonesia): village R² 0.291 (image features only) and 0.521 (all variables), with no
  held-out design stated; national uncalibrated rate 10.4% vs the 9.4% benchmark (their table 7);
  correlations of their grid rates with Meta's RWI between −0.56 and +0.36 by method and weighting
  (their table 10).
- Chi et al. 2022: RWI explains 72% of wealth across 979 census units in 15 countries.
- Sartirano et al. 2023: RWI vs Susenas asset index ρ 0.75 across Indonesian regencies.
- Pettersson & Daoud 2025: AlphaEarth, unseen surveys, R² 0.546–0.569 (asset index, Africa).
- AEF-Econ 2026: AlphaEarth linear probe R² 0.301 across regions (China, socio-economic labels).

Q7/Q8, roofs and the program:
- BPS 2026: 9.34% of households under asbestos; Bangka Belitung 56.70%, Jakarta 54.59%; durable
  building share 87.10% (2025) → 87.52% (2026); "layak huni" 70.30% (2026).
- Home Affairs Minister, 2 October 2026: about 57% tile, about 30% zinc and asbestos nationally;
  West Java 87% tile.
- BSPS: 45,073 units (2025); 88,635 (first half of 2026, BPS); 2026 target 400,000 with 23,741
  finished by 14 September 2026 (ministry).
- Bandung regency 3,235 BSPS units in 31 kecamatan and 196 villages; Purwakarta 2,914 (from 317);
  Majalengka 1,715 regency units + 900 BSPS + 250 provincial.
- Menteng Tenggulun: 52 → 80 more → 152 houses; 11.89% done on 24 April 2026; target 15 June 2026.

---

## 6. Decisions for the owner

1. **Bar for Part A:** keep the old G-F1 bar (S-1) as "usable", and add S-2 as "better than before"?
   Recommended: both.
2. **Research VM time** for AlphaEarth and temporal-building aggregation (reads of overviews and
   windows; the VM is switched on only for the run).
3. **Restore the old features from the GCS archive** for the like-for-like comparison (F0), at spec
   time, not now.
4. **Ask for the program's house lists?** A letter to the Housing Ministry (PKP) for treated sites
   with dates. Without it, G-1 is undecidable outside Menteng Tenggulun.
5. **Ask Google for new Open Buildings Temporal years (2026–2027)** at the test sites? Optional (G-6).
6. **Timing:** accept that the gentengisasi checks may be published as "pending" until the 2027 dry
   season and AlphaEarth's 2027 layer, or limit Part B to Menteng Tenggulun (G-2 only) for launch.
7. **Marks:** 0.5 pp for "fooled", the 10/30/60% stress levels, poorest-fifth recall ≥ 0.60 and
   within-province ρ ≥ 0.60 are proposals; confirm or change them before any result.
8. **RWI** again as a comparison only (CC BY-NC, non-commercial use confirmed on 2026-09-26).

---

## Sources

Each line gives the source, its URL and the full path of the saved copy (the check script reads
these lines). All fetched 2026-10-29.

Old case (repository records):
- {old-readme} cases/poverty-map/README.md · `~/Documents/MyWork/Demo/demo-lab/cases/poverty-map/README.md`
- {old-spec} docs/spec-poverty-map.html (Spec v1, 2026-08-30) · `~/Documents/MyWork/Demo/demo-lab/docs/spec-poverty-map.html`
- {old-config} cases/poverty-map/pipeline/config.py · `~/Documents/MyWork/Demo/demo-lab/cases/poverty-map/pipeline/config.py`
- {old-operational} cases/poverty-map/web/src/data/operational.json · `~/Documents/MyWork/Demo/demo-lab/cases/poverty-map/web/src/data/operational.json`
- {old-article} cases/poverty-map/web/src/data/article.json (vintage 2026-09-26) · `~/Documents/MyWork/Demo/demo-lab/cases/poverty-map/web/src/data/article.json`
- {sinking-obt} cases/sinking-cities/pipeline/open_buildings.py · `~/Documents/MyWork/Demo/demo-lab/cases/sinking-cities/pipeline/open_buildings.py`

Held-out accuracy and poverty maps:
- {ploton2020} Ploton et al. (2020), Nature Communications 11:4540, https://www.nature.com/articles/s41467-020-18321-y · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/ploton2020/page.html`
- {engstrom2022} Engstrom, Hersh & Newhouse (2022), World Bank Economic Review 36(2):382–412, World Bank repository text, https://openknowledge.worldbank.org/bitstreams/ec4a4124-9063-4329-9da8-5b2afcf18467/download · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/engstrom-okr-bitstream/paper.txt`
- {yeh2020} Yeh et al. (2020), Nature Communications 11:2583, https://www.nature.com/articles/s41467-020-16185-w · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/yeh2020/page.html`
- {chi2022} Chi, Fang, Chatterjee & Blumenstock (2022), PNAS 119(3), arXiv version, https://arxiv.org/pdf/2104.07761 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/chi2022-arxiv/paper.pdf`
- {rolf2021} Rolf et al. (2021), Nature Communications 12:4392, https://www.nature.com/articles/s41467-021-24638-z · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/rolf2021/page.html`
- {meyer2022} Meyer & Pebesma (2022), Nature Communications 13:2208, https://www.nature.com/articles/s41467-022-29838-9 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/meyer2022/page.html`
- {aiken2023} Aiken, Rolf & Blumenstock (2023), IJCAI, arXiv:2305.01783, https://arxiv.org/pdf/2305.01783 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/aiken2023/paper.pdf`
- {algama2026} Algama, Chandana, Dias & Amarasinghe (2026), Decision-Centered Evaluation of Machine Learning Poverty Maps, arXiv:2609.23805, https://arxiv.org/pdf/2609.23805 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/decision2026-povmap/paper.pdf`
- {review2026} Tan et al. (2026), Poverty Mapping: Data, Models and Applications, arXiv:2607.29457, https://arxiv.org/pdf/2607.29457 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/review2026-povmap/paper.pdf`
- {corral2023} Corral, Henderson & Segovia (2023), World Bank Policy Research Working Paper 10429, https://openknowledge.worldbank.org/bitstreams/d3554b80-f843-4fb0-8a03-001b8276f750/download · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/corral2023/paper.txt`
- {wadoux2021} Wadoux, Heuvelink, de Bruin & Brus (2021), Ecological Modelling 457:109692, author copy, https://alexandrewadoux.github.io/assets/pdf/Wadoux_et_al_2021.pdf · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/wadoux2021/paper.pdf`
- {debruin2022} de Bruin, Brus, Heuvelink, van Ebbenhorst Tengbergen & Wadoux (2022), Ecological Informatics 69:101665, https://edepot.wur.nl/569552 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/debruin2022/paper.pdf`
- {adb2025} Asian Development Bank (December 2025), Mapping the Spatial Distribution of Poverty Using Satellite Imagery and Other Geospatial Data in Indonesia, CC BY 3.0 IGO, https://www.adb.org/sites/default/files/publication/1107431/mapping-poverty-satellite-imagery-indonesia.pdf · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/adb-indonesia-map/report.pdf`
- {sartirano2023} Sartirano et al. (2023), Frontiers in Big Data 6:1054156, https://www.frontiersin.org/journals/big-data/articles/10.3389/fdata.2023.1054156/full · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/sartirano2023/page.html`

Embeddings and their evaluations:
- {brown2025} Brown et al. (2025), AlphaEarth Foundations, arXiv:2507.22291v2, https://arxiv.org/pdf/2507.22291 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/brown2025-aef/paper.pdf`
- {pettersson2025} Pettersson & Daoud (2025), arXiv:2511.01408, https://arxiv.org/pdf/2511.01408 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/pettersson2025/paper.pdf`
- {aefecon2026} Hou, Liu et al. (2026), AEF-Econ, arXiv:2606.20697, https://arxiv.org/pdf/2606.20697 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/aef-econ2026/paper.pdf`
- {aef-readme} Google Earth Engine, AlphaEarth Foundations GCS data (readme), https://developers.google.com/earth-engine/guides/aef_on_gcs_readme · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/aef-gcs-readme/page.html`
- {aef-ee} Earth Engine catalog, Satellite Embedding V1, https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/aef-ee-catalog/page.html`
- {aef-sourcecoop} Source Cooperative, AlphaEarth Foundations Satellite Embedding Dataset (Taylor Geospatial), https://source.coop/tge-labs/aef · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/sourcecoop-aef/page.html`
- {tessera-gh} TESSERA repository, https://github.com/ucam-eo/tessera · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/tessera-gh-html/page.html`

Buildings, lights, population, built-up, imagery:
- {obt-site} Google Research, Open Buildings 2.5D Temporal Dataset, https://sites.research.google/gr/open-buildings/temporal/ · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/obt-site/page.html`
- {obt-ee} Earth Engine catalog, Open Buildings Temporal V1, https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_Research_open-buildings-temporal_v1 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/obt-ee-catalog/page.html`
- {sirko2023} Sirko et al. (2023, v3 2024), High-Resolution Building and Road Detection from Sentinel-2, arXiv:2310.11622, https://arxiv.org/pdf/2310.11622 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/sirko2023/paper.pdf`
- {hdx-rwi} HDX CKAN API, package_show id=relative-wealth-index, https://data.humdata.org/api/3/action/package_show?id=relative-wealth-index · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/hdx-rwi-api/package_show.json`
- {nasa-data-use} NASA Earthdata, Data Use Guidance, https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-use-guidance · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/earthdata-data-use/page.html`
- {nasa-snpp} NASA Earthdata, Data Alert History (banner), https://www.earthdata.nasa.gov/data/alerts-outages/content/data-alert-history/21910 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/earthdata-snpp-alert/page.html`
- {worldpop} WorldPop, Population Counts 2015–2030, 100 m, R2025A v1, https://hub.worldpop.org/geodata/listing?id=135 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/worldpop-r2025a/page.html`
- {ghsl2023} JRC, GHSL Data Package 2023, https://human-settlement.emergency.copernicus.eu/documents/GHSL_Data_Package_2023.pdf · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/ghsl-dp2023/GHSL_Data_Package_2023.pdf`
- {copernicus-legal} European Commission, Legal notice on the use of Copernicus Sentinel Data, https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/sentinel-legal/notice.pdf`
- {braun2019} Braun, Warth, Bachofer & Hochschild (2019), JURSE 2019, DLR record, https://elib.dlr.de/128957/ · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/braun2019-dlr/page.html`
- {fadhilah2025} Fadhilah et al. (2025), Geomedia 23(1):44–52, https://journal.uny.ac.id/index.php/geomedia/article/download/82959/23740/244342 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/uny-asbes-planetscope/paper.pdf`

Roofs, programs and strategic behaviour:
- {huang2021} Huang, Hsiang & Gonzalez-Navarro (2021), arXiv:2104.11772, https://arxiv.org/pdf/2104.11772 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/huang2021/paper.pdf`
- {ratledge2022} Ratledge et al., arXiv:2109.02890 (published in Nature 2022), https://arxiv.org/pdf/2109.02890 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/ratledge2022/paper.pdf`
- {banerjee2020} Banerjee, Hanna, Olken & Sumarto (2020), Journal of Public Economics Plus, https://economics.mit.edu/sites/default/files/publications/1-s2.0-S2666551420300012-main.pdf · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/banerjee2020-jpep/paper.pdf`
- {bjorkegren2020} Björkegren, Blumenstock & Knight (2020), Manipulation-Proof Machine Learning, arXiv:2004.03865, https://arxiv.org/pdf/2004.03865 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/bjorkegren2020/paper.pdf`
- {abelson2014} Abelson, Varshney & Sun (2014), Targeting direct cash transfers to the extremely poor, KDD, doi:10.1145/2623330.2623335 [T], https://api.crossref.org/works/10.1145/2623330.2623335 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/abelson2014-crossref/record.json`

BPS and roofs:
- {ihsn-susenas2014} IHSN catalogue, National Socio-Economic Survey 2014, variable B6R5, https://catalog.ihsn.org/catalog/8650/variable/F5/V216?name=B6R5 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/ihsn-susenas-b6r5/page.html`
- {suseti2008} World Bank Microdata Library, Survei Sosial Ekonomi Rumah Tangga, BPS 2008, variable atapl, https://microdata.worldbank.org/catalog/1832/variable/F97/V1589?name=atapl · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/wb-microdata-atapl/page.html`
- {bps-perumahan2026} BPS (13 August 2026), BPS Rilis Perdana Statistik Perumahan 2026, https://www.bps.go.id/news/2026/08/22/937/bps-rilis-perdana-statistik-perumahan-2026--akses-rumah-layak-huni-meningkat.html · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/bps-statperumahan-2026/page.html`
- {katadata-asbes} Katadata, Atap Asbes Bikin Rumah Tak Masuk Kriteria Layak Huni BPS, https://katadata.co.id/berita/nasional/6a7dd41fcfee1/atap-asbes-bikin-rumah-tak-masuk-kriteria-layak-huni-bps · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/katadata-asbes/page.html`
- {sp2022-roof} BPS, Sensus Penduduk 2020 long form (2022) table 184, households by roof type, https://sensus.bps.go.id/topik/tabular/sp2022/184/1/2 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/sp2022-atap-184/table.pdf`

Gentengisasi:
- {wiki-gentengisasi} Wikipedia bahasa Indonesia, Gentengisasi (revision 29287842, 29 May 2026), https://id.wikipedia.org/wiki/Gentengisasi · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/wiki-gentengisasi/page.html`
- {cnbc-alasan} CNBC Indonesia (30 July 2026), Ini Alasan Prabowo Mau Jalankan Gentengisasi, https://www.cnbcindonesia.com/news/20260730132447-4-755082/ini-alasan-prabowo-mau-jalankan-gentengisasi · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/cnbc-jul30/page.html`
- {pkp-menteng} Kementerian PKP (24 February 2026), Program Gentengisasi Dimulai di Penataan Kawasan Padat Penduduk Menteng Tenggulun, https://pkp.go.id/berita/detail/program-gentengisasi-dimulai-di-penataan-kawasan-padat-penduduk-menteng-tenggulun · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/pkp-menteng-start/page.html`
- {republika-menteng} Republika (27 February 2026), Pemerintah Gandeng Swasta, 80 RTLH di Menteng Tenggulun Siap Direnovasi, https://ekonomi.republika.co.id/berita/tb4jcc368/pemerintah-gandeng-swasta-80-rtlh-di-menteng-tenggulun-siap-direnovasi · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/republika-menteng-80/page.html`
- {kompas-menteng} Kompas.com (25 April 2026), Atap Rumah Warga Menteng Tenggulun Direnovasi Pakai Genteng, https://www.kompas.com/properti/read/2026/04/25/053000021/atap-rumah-warga-menteng-tenggulun-direnovasi-pakai-genteng · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/kompas-menteng-apr/page.html`
- {antara-menteng} ANTARA, IAI Jakarta bantu bedah 50 rumah warga Menteng Tenggulun, https://www.antaranews.com/berita/5808223/iai-jakarta-bantu-bedah-50-rumah-warga-menteng-tenggulun (named only; not fetched, per the rules) [S]
- {republika-majalengka} Republika (12 March 2026), Program Gentengisasi Dimulai, UMKM Jatiwangi Terima Pesanan Rp 3 Miliar, https://ekonomi.republika.co.id/berita/tbrow0423/program-gentengisasi-dimulai-umkm-jatiwangi-terima-pesanan-rp-3-miliar · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/republika-majalengka/page.html`
- {liputan6-majalengka} Liputan6, Menteri Ara Genjot Gentengisasi, UMKM Majalengka Siap Pasok Proyek Perumahan, https://www.liputan6.com/bisnis/read/6287748/menteri-ara-genjot-gentengisasi-umkm-majalengka-siap-pasok-proyek-perumahan · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/liputan6-majalengka/page.html`
- {kumparan-purwakarta} kumparan (2 October 2026), Pemerintah Kirim 500 Ribu Genteng dari Purwakarta untuk Program Gentengisasi, https://kumparan.com/kumparanbisnis/pemerintah-kirim-500-ribu-genteng-dari-purwakarta-untuk-program-gentengisasi-28IoJ1kwGu3 · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/kumparan-purwakarta/page.html`
- {kompas-plered} Kompas.com (2 October 2026), 500.000 Genteng Dipesan untuk Program Gentengisasi Prabowo, https://bandung.kompas.com/read/2026/10/02/210121778/500000-genteng-dipesan-untuk-program-gentengisasi-prabowo-jadi-rekor-bagi?page=all · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/kompas-plered-oct2/page.html`
- {indohousing-purwakarta} Indonesia Housing (2 October 2026), BSPS Purwakarta Melonjak 819 Persen, https://indonesiahousing.id/bsps-purwakarta-melonjak-819-persen-2-914-rumah-dapat-bantuan-perbaikan/ · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/indohousing-bsps-purwakarta/page.html`
- {metrotv-bandung} Metro TV News (26 July 2026), Bedah Rumah Kabupaten Bandung jadi 3.235 Unit, https://www.metrotvnews.com/read/bw6C23Vg-bedah-rumah-kabupaten-bandung-jadi-3-235-unit · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/metrotv-bandung-bsps/page.html`
- {investortrust-jktbabel} investortrust.id (14 September 2026), Menteri Ara Dorong Gentingisasi di Jakarta-Bangka Belitung, https://www.investortrust.id/business/116168/menteri-ara-dorong-gentingisasi-di-jakarta-bangka-belitung-336176unit-masuk-program-bedah-rumah · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/investortrust-jkt-babel/page.html`
- {investortrust-nov8} investortrust.id (26 October 2026), Menteri Ara Undang Prabowo Luncurkan Gentengisasi di Majalengka 8 November, https://investortrust.id/national/120569/menteri-ara-undang-prabowo-luncurkan-gentengisasi-di-majalengka-8-november · `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/sources/investortrust-nov8/page.html`

Search-snippet and headline-only items (not checked against a saved copy):
- [S] Osińska-Skotak & Ostrowski (2015), Technical Sciences 18(4):283–298, https://uwm.edu.pl/wnt/technicalsc/tech_18_4/osinska.pdf (server did not answer).
- [S] Planet community forum on NICFI, https://community.planet.com/tropical-basemaps-85/nicfi-satellite-data-program-prolongs-public-access-to-high-resolution-rainforest-satellite-images-6020
- [S] ANTARA on Menteng Tenggulun completion (above).

## Quote check

Script: `/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/poverty-research/satellites/scripts/check_quotes.py`
(normalises Unicode, quotes, dashes and spacing; reads PDFs with pdftotext, HTML through
html2txt.py, JSON as text plus its strings).

Result of `python3 -I check_quotes.py docs/poverty/research/satellites.md`, run 2026-10-29 on this
file: **147 of 147 [V] quotes found in their saved copies (0 missing).** One of them (de Bruin et
al.) matched only with spaces ignored, because the PDF breaks "cross-validation" across a line. 58 of
the 61 registered sources carry [V] quotes; the other three are the old case's `article.json` (cited
by record key), the census roof table (a shape probe) and the Abelson et al. record (title only).
