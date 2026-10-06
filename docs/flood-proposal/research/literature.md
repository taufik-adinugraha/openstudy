# ASEAN Flood Early Warning and Prevention: evidence check

Checked 6 October 2026. For every entry, the bibliographic details were confirmed against the Crossref record or the publisher page. Every quote was confirmed against one of four sources: the publisher page, the abstract deposited with Crossref, a repository copy of the published version, or an open index record (DOAJ, Europe PMC, OpenAlex). Each entry says which one was used. Every DOI below resolved in the DOI handle system (doi.org API) on 6 October 2026. Some publisher pages refused automated access, and no bot check was bypassed.

Quotes are verbatim, with three exceptions: in-text reference numbers are dropped, superscripts and subscripts are written as plain text, and "…" marks an omission.

Each entry gives: **Reference** (APA 7, with DOI or URL), **Finding** (one plain sentence), **Quote**, and **Checked** (where it was verified, and any conflicts found).

---

## 1. Machine learning for river flow and flood forecasting

### 1.1 Nearing et al. (2024), Google's global AI flood model
- **Reference:** Nearing, G., Cohen, D., Dube, V., Gauch, M., Gilon, O., Harrigan, S., Hassidim, A., Klotz, D., Kratzert, F., Metzger, A., Nevo, S., Pappenberger, F., Prudhomme, C., Shalev, G., Shenzis, S., Tekalign, T. Y., Weitzner, D., & Matias, Y. (2024). Global prediction of extreme floods in ungauged watersheds. *Nature*, *627*(8004), 559–563. https://doi.org/10.1038/s41586-024-07145-1
- **Finding:** On gauges it was not trained on, the AI model forecast extreme river flows five days ahead about as reliably as GloFAS describes the same day. Its absolute skill stayed modest, though. Its edge over GloFAS shrank for the rarest floods, it did worse in large basins, and in Asia it was not significantly better than GloFAS for 5- and 10-year floods (see 2.4).
- **Quote (skill):** "Here we show that artificial intelligence-based forecasting achieves reliability in predicting extreme riverine events in ungauged watersheds at up to a five-day lead time that is similar to or better than the reliability of nowcasts (zero-day lead time) from a current state-of-the-art global modelling system (the Copernicus Emergency Management Service Global Flood Awareness System). In addition, we achieve accuracies over five-year return period events that are similar to or better than current accuracies over one-year return period events."
- **Quote (largest floods):** "The AI model improved over (was at least equivalent to) GloFAS version 4 in 64% (65%), 70% (73%), 60% (73%) and 49% (76%) of gauges for return period events of 1 year (…), 2 years (…), 5 years (…) and 10 years (…)."
- **Quote (modest absolute skill, 5-year events):** "The AI model also has a 54% difference between mean F1 scores in the lowest-scoring continent (South America, F1 = 0.21) and the highest-scoring continent (Southwest Pacific: F1 = 0.46)…"
- **Quote (basin size):** "The AI model is more correlated with basin size (drainage area) and generally performs better in smaller basins." The paper goes on to suggest improvements "…by focusing training or fine-tuning on larger basins, or by implementing an explicit routing or graph model…"
- **Quote (data-poor regions):** "There is a strong correlation between national gross domestic product and the total publicly available streamflow observation data record in a given country (Extended Data Fig. 1 shows this log–log correlation), which means that high-quality forecasts are especially challenging in areas that are most vulnerable to the human impacts of flooding."
- **Checked:** Crossref record (18 authors, volume, issue, pages; online 20 March 2024); the abstract on nature.com; and the full text of the published version in Europe PMC (PMC10954541, CC BY). The weak spot is large basins, not small ones, so do not cite this paper for "small basins are a weakness".

### 1.2 Kratzert et al. (2019), LSTM in ungauged basins, and the original 2018 LSTM paper
- **Reference:** Kratzert, F., Klotz, D., Herrnegger, M., Sampson, A. K., Hochreiter, S., & Nearing, G. S. (2019). Toward improved predictions in ungauged basins: Exploiting the power of machine learning. *Water Resources Research*, *55*(12), 11344–11354. https://doi.org/10.1029/2019WR026065
- **The method was introduced in:** Kratzert, F., Klotz, D., Brenner, C., Schulz, K., & Herrnegger, M. (2018). Rainfall–runoff modelling using Long Short-Term Memory (LSTM) networks. *Hydrology and Earth System Sciences*, *22*(11), 6005–6022. https://doi.org/10.5194/hess-22-6005-2018
- **Finding:** An LSTM trained on 531 US catchments predicted river flow in catchments it had never seen better than a conventional model calibrated on each catchment, and better than the US National Water Model. The evidence comes from data-rich US basins of 4–2,000 km².
- **Quote:** "The out-of-sample LSTM had higher median Nash-Sutcliffe Efficiencies across the 531 basins (0.69) than either the calibrated SAC-SMA (0.64) or the National Water Model (0.58)." On the test set: "The training and test data set included ∼30 years of daily rainfall-runoff data from catchments in the United States ranging in size from 4 to 2,000 km2…" From the 2018 paper: "Using this approach, we were able to achieve better model performance as the SAC-SMA + Snow-17, which underlines the potential of the LSTM for hydrological modelling applications."
- **Checked:** Crossref records for both papers, with abstracts deposited by AGU/Wiley and Copernicus. The Wiley page refused automated access.

### 1.3 Frame et al. (2022), ML on extreme events
- **Reference:** Frame, J. M., Kratzert, F., Klotz, D., Gauch, M., Shalev, G., Gilon, O., Qualls, L. M., Gupta, H. V., & Nearing, G. S. (2022). Deep learning rainfall–runoff predictions of extreme events. *Hydrology and Earth System Sciences*, *26*(13), 3377–3392. https://doi.org/10.5194/hess-26-3377-2022
- **Finding:** This paper tested the worry that ML fails on extremes directly. LSTMs predicted high-return-period peaks more accurately than conceptual and process-based models, even when those extremes were left out of training, and adding mass-balance constraints made the extremes worse. The test used only US basins.
- **Quote:** "There is a concern among hydrologists that the predictive accuracy of data-driven models based on deep learning may not be reliable in extrapolation or for predicting extreme events. … The LSTM network (and the mass-conserving LSTM variant) remained relatively accurate in predicting extreme (high-return-period) events compared with both a conceptual model (the Sacramento Model) and a process-based model (the US National Water Model), even when extreme events were not included in the training period. Adding mass balance constraints to the data-driven model (LSTM) reduced model skill during extreme events."
- **Checked:** Crossref record and the open-access HESS article page, whose Table 2 reports "Median performance metrics across 498 basins". The paper does not test tropical or data-poor regions.

---

## 2. How global systems perform in Southeast Asia

### 2.1 MacLeod et al. (2021), GloFAS in Myanmar and the Philippines
- **Reference:** MacLeod, D., Easton-Calabria, E., Coughlan de Perez, E., & Jaime, C. (2021). Verification of forecasts for extreme rainfall, tropical cyclones, flood and storm surge over Myanmar and the Philippines. *Weather and Climate Extremes*, *33*, 100325. https://doi.org/10.1016/j.wace.2021.100325
- **Finding:** In Myanmar and the Philippines, both GloFAS and Deltares' GLOFFIS struggled to reproduce flows at or above the 2-year return period, with GloFAS doing better. Where Myanmar had observations, GloFAS probabilities were significantly overconfident.
- **Quote:** "…a comparison of the Global Flood Awareness System (GloFAS, …) with the Global Flood Forecasting Information System (GLOFFIS, produced by Deltares) demonstrates that both GloFAS and GLOFFIS have difficulty simulating 1 in 2 year return period flows or higher, although GloFAS performance is better than GLOFFIS. GloFAS reforecasts show significantly overconfident probabilities over Myanmar where discharge observations are available, whilst the lack of a GLOFFIS reforecast prevents evaluation of this forecast system directly."
- **Checked:** Bibliographic details from Crossref. The abstract came from the DOAJ record and is identical in OpenAlex; the Semantic Scholar copy has a typo ("availabel"). ScienceDirect and a Cardiff repository copy refused automated access. Crossref splits the third author's name as "de Perez, Erin Coughlan", while DOAJ gives "Erin Coughlan de Perez".

### 2.2 Harrigan et al. (2020), GloFAS-ERA5 global skill with Southeast Asian detail
- **Reference:** Harrigan, S., Zsoter, E., Alfieri, L., Prudhomme, C., Salamon, P., Wetterhall, F., Barnard, C., Cloke, H., & Pappenberger, F. (2020). GloFAS-ERA5 operational global river discharge reanalysis 1979–present. *Earth System Science Data*, *12*(3), 2043–2060. https://doi.org/10.5194/essd-12-2043-2020
- **Finding:** GloFAS river-flow simulations were skilful in 86% of 1,801 gauged catchments worldwide. Skill was negative in patches that include Thailand and weakest in catchments under 10,000 km², and Asian gauges were sparse.
- **Quote:** "GloFAS-ERA5 reanalysis performance is poor (i.e. KGESS <0) in many catchments in Africa and the North American Great Plains extending into Mexico with notable patches in eastern Brazil, Thailand, and southern Spain." Also: "In general, skill is lowest for catchments in the three categories <10 000 km2 with median KGESS = 0.21 (n = 39), 0.4 (n = 41), and 0.42 (n = 53), respectively." And: "Care must be taken in spatial representativeness of the following evaluation results as the observation network is sparse in some regions of the world, particularly in large parts of Africa and Asia."
- **Checked:** The ESSD article page and Crossref. This paper evaluates the reanalysis (the model driven by ERA5 weather data), not the forecasts.

### 2.3 Bhandari et al. (2023), Cambodia: the evaluation data themselves are a problem
- **Reference:** Bhandari, B., Markert, K., Mishra, V., Markert, A., & Griffin, R. (2023). Investigation of data-driven rating curve (DDRC) approach. *Water*, *15*(3), 604. https://doi.org/10.3390/w15030604
- **Finding:** In Cambodia, the rating curves that convert water level to discharge are out of date, which makes it hard even to check how well GloFAS performs. The authors rebuilt the curves for 15 stations from time series.
- **Quote:** "This research focuses on Cambodia, where data scarcity is prevalent, as in many developing countries. Thus, the rating curve has not been updated, making it difficult to effectively evaluate the performance of the global streamflow services, such as the Global Flood Awareness System (GloFAS) and Streamflow Prediction Tool (SPT), whose longer lead time can benefit the country in taking early action."
- **Checked:** Crossref, with the abstract deposited by MDPI. The MDPI page refused automated access.

### 2.4 Google's model in Southeast Asia
I found no peer-reviewed evaluation of Google's flood model specific to Southeast Asia. I searched Crossref and OpenAlex for GloFAS or Google combined with each ASEAN country. The only regional evidence is the continental breakdown in Nearing et al. (2024), entry 1.1: "The AI model has higher scores in all continents and return periods (P < 1 × 10−2, 0.10 < d < 0.68) with three exceptions where there is no statistical difference: Africa over 1-year return period events (P = 0.07, d = 0.03) and Asia over 5-year (P = 0.04, d = 0.12) and 10-year (P = 0.18, d = 0.12) return period events." The paper does not list which countries make up its "Asia" and "Southwest Pacific" groups.

---

## 3. Radar (Sentinel-1) flood mapping

### 3.1 Bonafilia et al. (2020), the Sen1Floods11 benchmark
- **Reference:** Bonafilia, D., Tellman, B., Anderson, T., & Issenberg, E. (2020). Sen1Floods11: A georeferenced dataset to train and test deep learning flood algorithms for Sentinel-1. In *2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)* (pp. 835–845). IEEE. https://doi.org/10.1109/CVPRW50498.2020.00113
- **Finding:** This is the standard open benchmark for Sentinel-1 flood mapping: 4,831 image chips from 11 floods on six continents, 446 of them hand-labelled. Deep learning beat simple backscatter thresholding for floodwater. The authors left urban floods out of their validation set because Sentinel-1 methods struggle there.
- **Quote:** "SAR (Synthetic Aperture Radar) sensors can be important for flood detection due to their ability to detect through clouds." Also: "Inundated vegetation and flooding in urban areas may present an increase in backscatter during flood events due to a “double bounce” effect". And: "Our validation dataset does not include any urban flood events, in part because Sentinel-1 algorithms often struggle to map floods in urban areas." On results: "Our results suggest deep learning models for flood detection of radar data can outperform threshold based remote sensing algorithms, and perform better with training labels that include flood water specifically, not just permanent surface water."
- **Checked:** Crossref (IEEE), plus the CVF open-access page and PDF. **Conflict:** IEEE Xplore and Crossref give pages 835–845, but the CVF open-access version lists "pp. 210-211". This is a benchmark dataset paper. For the accuracy of an operational service, cite 3.2.

### 3.2 Wagner et al. (2026), Copernicus Global Flood Monitoring (GFM) after several years in operation
- **Reference:** Wagner, W., Bauer-Marschallinger, B., Roth, F., Raiger-Stachl, T., Reimer, C., McCormick, N., Matgen, P., Chini, M., Li, Y., Martinis, S., Wieland, M., Kraft, F., Festa, D., Hassaan, M., Tupas, M. E., Zhao, J., Seewald, M., Riffler, M., Molini, L., … Salamon, P. (2026). The fully-automatic Sentinel-1 Global Flood Monitoring service: Scientific challenges and future directions. *Remote Sensing of Environment*, *333*, 115108. https://doi.org/10.1016/j.rse.2025.115108
- **Finding:** GFM maps floods automatically from every Sentinel-1 image, usually within five hours. Accuracy is good for large floods in temperate and tropical regions and lower for small floods and dry regions. Many floods are missed because no satellite passes over at the right time.
- **Quote:** "Our performance analysis shows that GFM typically delivers flood maps within five hours of image acquisition. However, a significant percentage of floods may go undetected due to coverage gaps. Initial evaluation results show that good accuracies are achieved for larger-scale floods and regions in the temperate and tropical zones, while accuracies are lower for smaller-scale floods and arid environments." Also: "The service also offers a novel flood-likelihood layer and contextual information to highlight areas where flood mapping is unreliable or not feasible."
- **Checked:** Crossref (22 authors, volume 333, article 115108, CC BY, January 2026 issue; online 4 November 2025 per OpenAlex). The abstract was checked through the OpenAlex record because ScienceDirect refused automated access.

### 3.3 Shen et al. (2019), review of what radar can and cannot map
- **Reference:** Shen, X., Wang, D., Mao, K., Anagnostou, E., & Hong, Y. (2019). Inundation extent mapping by synthetic aperture radar: A review. *Remote Sensing*, *11*(7), 879. https://doi.org/10.3390/rs11070879
- **Finding:** Radar mapping of open floodwater is automated, acceptably accurate and not stopped by cloud. Detecting floods under vegetation and in cities is not yet reliable.
- **Quote:** "Unlike optical sensors, synthetic aperture radar (SAR) provides valid measurements through cloud cover with high resolution and increasing sampling frequency from multiple missions. … We find that the automation and robustness of non-obstructed inundation mapping have been achieved in this era of big earth observation (EO) data with acceptable accuracy. They are not yet satisfactory, however, for the detection of beneath-vegetation flood mapping using L-band or multi-polarized (dual or fully) SAR data or for urban flood detection using fine-resolution SAR and ancillary building and topographic data."
- **Checked:** Crossref, with the abstract deposited by MDPI. The MDPI page refused automated access.

---

## 4. Satellite rainfall accuracy in Southeast Asia

### 4.1 Ramadhan et al. (2022), IMERG against Indonesian gauges
- **Reference:** Ramadhan, R., Yusnaini, H., Marzuki, M., Muharsyah, R., Suryanto, W., Sholihun, S., Vonnisa, M., Harmadi, H., Ningsih, A. P., Battaglia, A., Hashiguchi, H., & Tokay, A. (2022). Evaluation of GPM IMERG performance using gauge data over Indonesian Maritime Continent at different time scales. *Remote Sensing*, *14*(5), 1172. https://doi.org/10.3390/rs14051172
- **Finding:** Against Indonesian gauges for 2016–2020, IMERG was good at monthly scale, middling daily and poor hourly. It generally overestimated rain and got worse with altitude. The faster Early and Late runs were only slightly worse than the delayed Final run.
- **Quote:** "For the daily assessment, the CC value was in the range of 0.39 to 0.44 and about 40% of stations had a correlation of 0.5–0.7." Also: "For hourly data, IMERG’s performance was still poor with CC around 0.03–0.28. For all assessments, IMERG generally overestimated rainfall in comparison with rain gauge." And: "The CC value decreased with higher altitude, but with slight difference for each IMERG type."
- **Checked:** Crossref, with the abstract deposited by MDPI.

### 4.2 Da Silva et al. (2021), IMERG extremes in Malaysia and the Philippines
- **Reference:** Da Silva, N. A., Webber, B. G. M., Matthews, A. J., Feist, M. M., Stein, T. H. M., Holloway, C. E., & Abdullah, M. F. A. B. (2021). Validation of GPM IMERG extreme precipitation in the Maritime Continent by station and radar data. *Earth and Space Science*, *8*(7), e2021EA001738. https://doi.org/10.1029/2021EA001738
- **Finding:** In Malaysia and the Philippines, IMERG matched station daily rainfall up to the 95th percentile and overestimated above it. Comparing one grid box with one gauge carries large sampling error, and sub-daily rain rates diverge at the most extreme percentiles.
- **Quote:** "We find that the high intragrid spatial variability of precipitation extremes results in large spatial sampling errors when each IMERG grid box is compared with individual co-located precipitation measurements…" Also: "Overall, IMERG daily precipitation is similar to station precipitation between the 85th and 95th percentile, but tends to overestimate above the 95th." And: "…the analysis suggests that the 95th percentile is still suitable for NWP evaluation of extreme sub-daily precipitation, but that the rainfall rates diverge at higher percentiles."
- **Checked:** Crossref, with the abstract deposited by AGU/Wiley.

### 4.3 Aryastana et al. (2022), near-real-time products during Philippine typhoons
- **Reference:** Aryastana, P., Liu, C.-Y., Jou, B. J.-D., Cayanan, E., Punay, J. P., & Chen, Y.-N. (2022). Assessment of satellite precipitation data sets for high variability and rapid evolution of typhoon precipitation events in the Philippines. *Earth and Space Science*, *9*(9), e2022EA002382. https://doi.org/10.1029/2022EA002382
- **Finding:** During five typhoon rain events in the Philippines, the near-real-time products disagreed at the peaks. GSMaP overestimated peak rainfall, while IMERG and PERSIANN considerably underestimated it.
- **Quote:** "This study performed sub-daily assessments of near-real-time and high resolution SPDs (i.e., IMERG, GSMaP, and PERSIANN data sets) during five typhoon-related heavy precipitation events in the Philippines…" Also: "The GSMaP data set overestimated the gauge observations during peak rainfall, while the IMERG and PERSIANN data sets considerably underestimated rainfall."
- **Checked:** Crossref, with the abstract deposited by AGU/Wiley. Crossref records the third author's family name as "Jong-Dao Jou" with the given name "Ben"; I have written it as Jou, B. J.-D.

---

## 5. Deforestation, land use and floods

### 5a. The global debate

#### 5.1 Bradshaw et al. (2007)
- **Reference:** Bradshaw, C. J. A., Sodhi, N. S., Peh, K. S.-H., & Brook, B. W. (2007). Global evidence that deforestation amplifies flood risk and severity in the developing world. *Global Change Biology*, *13*(11), 2379–2395. https://doi.org/10.1111/j.1365-2486.2007.01446.x
- **Finding:** Across 56 developing countries in 1990–2000, countries with less natural forest and more forest loss reported more floods, after controlling for rainfall, slope and degraded land.
- **Quote:** "…flood frequency is negatively correlated with the amount of remaining natural forest and positively correlated with natural forest area loss (after controlling for rainfall, slope and degraded landscape area)." Also: "Based on an arbitrary decrease in natural forest area of 10%, the model-averaged prediction of flood frequency increased between 4% and 28% among the countries modeled."
- **Checked:** Crossref, with the abstract deposited by Wiley.

#### 5.2 van Dijk et al. (2009), the critique
- **Reference:** van Dijk, A. I. J. M., van Noordwijk, M., Calder, I. R., Bruijnzeel, S. L. A., Schellekens, J., & Chappell, N. A. (2009). Forest–flood relation still tenuous – comment on ‘Global evidence that deforestation amplifies flood risk and severity in the developing world’ by C. J. A. Bradshaw, N.S. Sodi, K. S.-H. Peh and B.W. Brook. *Global Change Biology*, *15*(1), 110–115. https://doi.org/10.1111/j.1365-2486.2008.01708.x
- **Finding:** Re-analysing the same country data, the critics found that population density alone explained up to 83% of reported flood occurrences, against under 10% for the forest variables. They judged Bradshaw's conclusion unsupported.
- **Quote:** "We review current knowledge, which suggests that the removal of trees does not affect large flood events, although associated landscape changes can under some circumstances. Reanalysis of the data analysed by Bradshaw and colleagues shows that population density alone already explains up to 83% of the variation in reported flood occurrences, considerably more than forest cover or deforestation (<10%)."
- **Checked:** Crossref. The published title misspells Sodhi as "Sodi", and the reference reproduces the title as published.

#### 5.3 Bathurst et al. (2020), why the two sides disagree
- **Reference:** Bathurst, J. C., Fahey, B., Iroumé, A., & Jones, J. (2020). Forests and floods: Using field evidence to reconcile analysis methods. *Hydrological Processes*, *34*(15), 3295–3310. https://doi.org/10.1002/hyp.13802
- **Finding:** Field data from four small catchments (0.34–3.1 km²) show the disagreement partly comes from method. Comparing peak sizes says forests do not reduce large floods, while comparing how often floods happen says they reduce floods of all sizes. The two converge at the highest flows, and roads and drainage ditches can raise peaks for events of all sizes.
- **Quote:** "…peak flow magnitude comparisons for paired catchments have suggested that forests do not mitigate large floods, whereas flood frequency comparisons have shown that forests mitigate frequencies over all magnitudes of flood." Also: "Both can show a convergence of response between forested and grassland/logged states at the highest recorded flows but the associated return periods may be quite variable and are subject to estimation uncertainty." And: "The effect purely of change in vegetation cover may be modified by additional forestry interventions, such as road networks and drainage ditches which, by effectively increasing the drainage density, may increase peak flows for all event magnitudes."
- **Checked:** Crossref, with the abstract deposited by Wiley.

### 5b. Evidence from Southeast Asia

#### 5.4 Tan-Soo et al. (2016), Peninsular Malaysia
- **Reference:** Tan-Soo, J.-S., Adnan, N., Ahmad, I., Pattanayak, S. K., & Vincent, J. R. (2016). Econometric evidence on forest ecosystem services: Deforestation and flooding in Malaysia. *Environmental and Resource Economics*, *63*(1), 25–44. https://doi.org/10.1007/s10640-014-9834-4
- **Finding:** In 31 river basins of Peninsular Malaysia over 1984–2000, converting inland forest to oil palm and rubber significantly increased the number of days flooded in the wettest months.
- **Quote:** "Floods are the most common natural disaster in tropical regions, but the ability of tropical forests to mitigate large-scale floods associated with heavy rainfall events remains disputed. We find that the conversion of inland tropical forests to oil palm and rubber plantations significantly increased the number of days flooded during the wettest months of the year."
- **Checked:** The Springer article page (abstract, volume, pages, dates) and Crossref. The article was published online on 7 October 2014 and in the January 2016 issue, so it is cited as 2016.

#### 5.5 Tarigan et al. (2018), Jambi, Sumatra
- **Reference:** Tarigan, S., Wiegand, K., Sunarti, & Slamet, B. (2018). Minimum forest cover required for sustainable water flow regulation of a watershed: A case study in Jambi Province, Indonesia. *Hydrology and Earth System Sciences*, *22*(1), 581–594. https://doi.org/10.5194/hess-22-581-2018
- **Finding:** In Jambi watersheds, more forest meant less rain turning into quick runoff and more baseflow, and oil palm and rubber did the opposite. The authors suggest keeping at least 30% forest cover in that area.
- **Quote:** "We found that the percentage of forest cover in a watershed was significantly negatively correlated with C and significantly positively correlated with BFI, whereas the rubber and oil palm plantation cover showed the opposite pattern. Our findings also suggested that at least 30 % of the forest cover was required in the study area for sustainable ecosystem services." (C is the direct runoff coefficient and BFI the baseflow index.)
- **Checked:** The HESS article page, which lists a single-name author, Sunarti, and Crossref, which leaves that author's name fields empty.

#### 5.6 FAO and CIFOR (2005), regional policy synthesis (not peer-reviewed)
- **Reference:** FAO & CIFOR. (2005). *Forests and floods: Drowning in fiction or thriving on facts?* (RAP Publication 2005/03; Forest Perspectives 2). Center for International Forestry Research; Food and Agriculture Organization of the United Nations. https://www.cifor-icraf.org/knowledge/publication/1738/
- **Finding:** For Asia, the booklet concludes that forests have only limited influence on major downstream floods, and that land-use effects on flooding have been seen only in relatively small basins.
- **Quote:** "Contrary to popular belief, forests have only a limited influence on major downstream flooding, especially large-scale events." Also: "A review of past research indicates that land-use effects on flooding were observable only in relatively small basins (Table 1). In basins larger than 50,000 hectares, the effects of flooding tend to be averaged out across the different sub-basins as storms pass over."
- **Checked:** The CIFOR library record and the English PDF (ISBN 979-3361-64-6; © 2005 FAO & CIFOR).

### 5c. Urbanisation and soil compaction

#### 5.7 Blum et al. (2020), impervious cover
- **Reference:** Blum, A. G., Ferraro, P. J., Archfield, S. A., & Ryberg, K. R. (2020). Causal effect of impervious cover on annual flood magnitude for the United States. *Geophysical Research Letters*, *47*(5), e2019GL086480. https://doi.org/10.1029/2019GL086480
- **Finding:** Across 280 US gauges and 39 years of data, each one-percentage-point increase in paved or built-over (impervious) cover raised annual flood peaks by about 3.3% on average.
- **Quote:** "With 39 years of data from 280 U.S. streamgages, we estimate that a one percentage point increase in impervious basin cover causes a 3.3% increase in annual flood magnitude (95%CI: 1.9%, 4.7%) on average."
- **Checked:** Crossref, with the abstract deposited by AGU/Wiley. The data are from the US only.

#### 5.8 Tarigan et al. (2020), soil compaction under oil palm, Jambi
- **Reference:** Tarigan, S., Stiegler, C., Wiegand, K., Knohl, A., & Murtilaksono, K. (2020). Relative contribution of evapotranspiration and soil compaction to the fluctuation of catchment discharge: Case study from a plantation landscape. *Hydrological Sciences Journal*, *65*(7), 1239–1248. https://doi.org/10.1080/02626667.2020.1739287
- **Finding:** Water soaked into the compacted soil between oil palm rows at about 2.6 cm per hour, against 28 cm per hour under agroforest. Modelling linked compaction to more erratic catchment discharge, but the effect the paper quantifies is on how often flows run low, not on flood peaks.
- **Quote:** "Infiltration rate in active interrows of oil palm, rubber plantations, agroforest, oil palm frond pile is 2.6 ± 1.7, 16.3 ± 6.8, 28.0 ± 3.9, 58.2 ± 21.8 cm h−1, respectively. We found that increased evapotranspiration and soil compaction increased the frequency of low discharge by 30%, with increased evapotranspiration contributing 10% and increased soil compaction contributing 20%."
- **Checked:** Bibliographic details from Crossref. The abstract text comes from the OpenAlex and Semantic Scholar records, which agree with each other; the Taylor & Francis page refused automated access.

---

## 6. River channel change from satellites

### 6.1 Hackney et al. (2020), Mekong sand mining and bank instability (a field study)
- **Reference:** Hackney, C. R., Darby, S. E., Parsons, D. R., Leyland, J., Best, J. L., Aalto, R., Nicholas, A. P., & Houseago, R. C. (2020). River bank instability from unsustainable sand mining in the lower Mekong River. *Nature Sustainability*, *3*(3), 217–225. https://doi.org/10.1038/s41893-019-0455-3
- **Finding:** Sand extracted from the lower Mekong (about 50 Mt a year) far exceeds the natural sand supply (about 6 Mt a year). That is enough to lower the river bed and destabilise the banks.
- **Quote:** "Even when considering suspended sand (6 ± 2 Mt yr−1), the total sand flux entering the Mekong delta (6.18 ± 2.01 Mt yr−1) is far less than current sand extraction rates (50 Mt yr−1). We show that at these current rates, river bed levels can be lowered sufficiently to induce river bank instability, potentially damaging housing and infrastructure and threatening lives."
- **Checked:** The nature.com article page (abstract; volume 3, issue 3, pages 217–225; online 13 January 2020, March 2020 issue) and Crossref. This is a field study, not a satellite study.

### 6.2 Hackney et al. (2021), monitoring sand mining from satellite imagery
- **Reference:** Hackney, C. R., Vasilopoulos, G., Heng, S., Darbari, V., Walker, S., & Parsons, D. R. (2021). Sand mining far outpaces natural supply in a large alluvial river. *Earth Surface Dynamics*, *9*(5), 1323–1334. https://doi.org/10.5194/esurf-9-1323-2021
- **Finding:** By counting sand barges on monthly 5 m PlanetScope images, the authors found that extraction on the Cambodian Mekong rose from 24 Mt in 2016 to 59 Mt in 2020. The bed lowering this caused was measured by surveys from boats, not by satellite.
- **Quote:** "We use monthly composite images from PlanetScope imagery (5 m resolution) to estimate sand extraction volumes over the period 2016–2020 through tracking sand barges. We show that rates of extraction have increased on a yearly basis from 24 Mt (17 to 32 Mt) in 2016 to 59 Mt (41 to 75 Mt) in 2020…" Also: "Furthermore, we combined satellite image analysis and targeted bathymetric surveys to highlight the morphological impact of ongoing sand mining in the LMR." On cloud: "This product was chosen to ensure that cloud cover effects were minimised throughout the monsoon periods (June–October), and we thus avoid seasonal bias in our extraction estimates…"
- **Checked:** The open-access ESurf article page and Crossref.

### 6.3 Allen and Pavelsky (2018), river widths from Landsat (GRWL), with their 2015 North American dataset
- **Reference:** Allen, G. H., & Pavelsky, T. M. (2018). Global extent of rivers and streams. *Science*, *361*(6402), 585–588. https://doi.org/10.1126/science.aat0636
- **Supporting reference:** Allen, G. H., & Pavelsky, T. M. (2015). Patterns of river width and surface area revealed by the satellite-derived North American River Width data set. *Geophysical Research Letters*, *42*(2), 395–402. https://doi.org/10.1002/2014GL062764
- **Finding:** Using a global database of river widths measured from Landsat imagery (GRWL) plus a statistical approach, the authors put the world's river and stream area at about 773,000 km², 44% more than earlier estimates. Their earlier North American dataset measured only rivers wider than 30 m and extrapolated to narrower streams.
- **Quote (2018):** "We used a global database of planform river hydromorphology and a statistical approach to show that global river and stream surface area at mean annual discharge is 773,000 ± 79,000 square kilometers (0.58 ± 0.06%) of Earth's nonglaciated land surface, an area 44 ± 15% larger than previous spatial estimates."
- **Quote (2015):** "NARWidth contains measurements of >2.4 × 10^5 km of rivers wider than 30 m at mean annual discharge." Also: "…we extrapolate the strong observed relationship between river width and total surface area at different river widths (r2 > 0.99 for 100–2000 m widths) to narrower rivers and streams."
- **Checked:** For 2018, Crossref and the PubMed abstract (via Europe PMC), plus the GRWL dataset record on Zenodo (doi:10.5281/zenodo.1297434, raster "Resolution: 30 m"). For 2015, Crossref. I could not open the 2018 Science full text: the publisher refused automated access and the UNC repository copy was unreachable. GRWL's own stated minimum width is therefore not quoted here. Entry 6.4 gives its accuracy limit below 90 m.

### 6.4 Boothroyd et al. (2021), mapping channel change and its resolution limits
- **Reference:** Boothroyd, R. J., Williams, R. D., Hoey, T. B., Barrett, B., & Prasojo, O. A. (2021). Applications of Google Earth Engine in fluvial geomorphology for detecting river channel change. *WIREs Water*, *8*(1), e21496. https://doi.org/10.1002/wat2.1496
- **Finding:** Cloud computing on the Landsat and Sentinel archives now makes it practical to map decades of channel migration, sand bars and vegetation; the paper demonstrates this on the Cagayan River in the Philippines. Rivers narrower than about 100 m are poorly resolved, however, and GRWL widths under 90 m are less accurate and incomplete.
- **Quote:** "We share a demonstration workflow to extract active river channel masks from a section of the Cagayan River (Luzon, Philippines) then quantify centerline migration rates from multitemporal data." Also: "For medium-resolution satellite imagery (i.e., Landsat and Sentinel collections), analysis of small- to medium-sized rivers (<100 m wide) is generally limited in application (Gilvear & Bryant, 2016; Legleiter & Fonstad, 2012). This is exemplified where river widths <90 m (three Landsat pixels) were found to be less accurate and more incomplete in the GRWL database (Allen & Pavelsky, 2018)."
- **Checked:** Crossref (abstract) and the published CC BY PDF in the Brunel University repository; the Wiley page refused automated access. Crossref and the PDF both give the article number e21496. The article went online in December 2020 and is in the 2021 issue 8(1).

### 6.5 Janssens et al. (2022), water hyacinth on the Saigon River from Sentinel-2
- **Reference:** Janssens, N., Schreyers, L., Biermann, L., van der Ploeg, M., Bui, T.-K. L., & van Emmerik, T. (2022). Rivers running green: Water hyacinth invasion monitored from space. *Environmental Research Letters*, *17*(4), 044069. https://doi.org/10.1088/1748-9326/ac52ca
- **Finding:** Free Sentinel-2 imagery mapped floating water hyacinth on the Saigon River with 91% accuracy. Cover peaked in the dry season (February), at 14% of the river overall and 24% upstream.
- **Quote:** "Hyacinth patches are sufficiently large to be detectable in high-resolution satellite imagery, allowing for monitoring using freely available remote sensing data collected by platforms such as Sentinel-2." Also: "Using a Naïve Bayes classifier, hyacinth coverage was mapped in Sentinel-2 imagery with an accuracy of 91%." And: "The percentage of Saigon river covered by hyacinths over the entire study area peaked at 14% and reached as much as 24% for the upstream section."
- **Checked:** Crossref, with the abstract deposited by IOP.

---

## 7. SWOT satellite: early validation (2023–2026)

### 7.1 Fu et al. (2024), the mission's first results
- **Reference:** Fu, L.-L., Pavelsky, T., Cretaux, J.-F., Morrow, R., Farrar, J. T., Vaze, P., Sengenes, P., Vinogradova-Shiffer, N., Sylvestre-Baron, A., Picot, N., & Dibarboure, G. (2024). The Surface Water and Ocean Topography mission: A breakthrough in radar remote sensing of the ocean and land surface water. *Geophysical Research Letters*, *51*(4), e2023GL107652. https://doi.org/10.1029/2023GL107652
- **Finding:** Early evidence suggests SWOT meets or beats its requirements for rivers wider than 100 m and lakes larger than 250 × 250 m.
- **Quote:** "Based on preliminary evidence, SWOT has the capability to meet or exceed its science requirements for monitoring lakes and rivers (i.e., lakes larger than 250 × 250 m, and rivers wider than 100 m)."
- **Checked:** Crossref (abstract) and the published CC BY version deposited in HAL (hal-04631624). The Wiley page refused automated access.

### 7.2 Andreadis et al. (2025), first look at SWOT river discharge
- **Reference:** Andreadis, K. M., Coss, S. P., Durand, M., Gleason, C. J., Simmons, T. T., Tebaldi, N., Bjerklie, D. M., Brinkerhoff, C., Dudley, R. W., Gejadze, I., Larnier, K., Malaterre, P.-O., Oubanas, H., Allen, G. H., Bates, P. D., David, C. H., Domeneghetti, A., Elmi, O., Fenoglio Marc, L., … Yadav, B. (2025). A first look at river discharge estimation from SWOT satellite observations. *Geophysical Research Letters*, *52*(9), e2024GL114185. https://doi.org/10.1029/2024GL114185
- **Finding:** In the mission's first 15 months, discharge estimated from SWOT alone tracked the rise and fall of flow at 65 gauged reaches (median correlation 0.73). The amount of flow was often wrong, with a median bias of 50%.
- **Quote:** "SWOT estimates track discharge dynamics without relying on any gauge information: median correlation is 0.73, with a correlation interquartile range of 0.51–0.89. SWOT estimates capture discharge magnitude correctly in some cases but are biased (median bias is 50%) in others." On the size limit: "…it is required to measure rivers wider than 100 m, with a goal of measuring rivers as narrow as 50 m (JPL, 2018)."
- **Checked:** Crossref (abstract; 42 authors) and the published version in the NOAA Institutional Repository (author order and the requirement sentence). Crossref splits the 19th author's name as "Marc, Luciana Fenoglio", while the article prints "Luciana Fenoglio Marc".

### 7.3 Patidar et al. (2025), SWOT water levels across India (a monsoon analogue)
- **Reference:** Patidar, G., Indu, J., & Karmakar, S. (2025). Performance assessment of Surface Water and Ocean Topography (SWOT) mission for WSE measurement across India. *Geophysical Research Letters*, *52*(10), e2025GL115804. https://doi.org/10.1029/2025GL115804
- **Finding:** Against 419 gauges in India from April 2023 to December 2024, SWOT water levels were accurate to about 18 cm on rivers wider than 100 m and about 26 cm on narrower rivers.
- **Quote:** "Our findings indicate that SWOT performs well for rivers wider than 100 m, with a Spearman's correlation (ρs) exceeding 0.88 for the 68th percent of stations with a relative error (RE) in WSE of 18 cm. Even for narrower rivers, SWOT achieves accuracies exceeding expectations (RE of 25.78 cm)."
- **Checked:** Crossref, with the abstract deposited by AGU/Wiley.

### 7.4 Sharma et al. (2026), SWOT over irrigation canals in Asia, including Myanmar, the Philippines and the Mekong delta
- **Reference:** Sharma, M., Hossain, F., Suresh, S., Pavelsky, T., Minocha, S., & Khan, S. (2026). How well can the Surface Water and Ocean Topography (SWOT) satellite mission observe irrigation canals? *Geophysical Research Letters*, *53*(19), e2026GL124090. https://doi.org/10.1029/2026GL124090
- **Finding:** Across about 795,000 km of canals in 22 Asian countries, SWOT could observe 37.5% with high confidence and 46.9% with moderate confidence. Observability was among the highest in parts of Myanmar, the Philippines and the Mekong delta, and gauges confirmed that higher confidence meant smaller water-level errors.
- **Quote:** "Validation against in situ gauge observations showed that higher CL corresponds to significantly lower water-level retrieval error. Of approximately 795,110 km of canals analyzed, 37.5% (297,799 km) show high confidence, 46.9% (373,035 km) moderate confidence, and 15.6% (124,276 km) low confidence of observability. Observability is highest in the Indus Basin, Indo-Gangetic Plain, Bangladesh delta, North China Plain, and parts of Myanmar, the Philippines, Nepal, and the Mekong delta, and lowest across parts of Central Asia."
- **Checked:** Crossref (published online 30 September 2026, issue 53(19)). The paper is very recent and has no independent follow-up yet.

---

## 8. Warnings, lead time and impact-based forecasting

### 8.1 Pappenberger et al. (2015), monetary benefit of flood warnings in Europe
- **Reference:** Pappenberger, F., Cloke, H. L., Parker, D. J., Wetterhall, F., Richardson, D. S., & Thielen, J. (2015). The monetary benefit of early flood warnings in Europe. *Environmental Science & Policy*, *51*, 278–291. https://doi.org/10.1016/j.envsci.2015.04.016
- **Finding:** The flood damage avoided thanks to Europe's continental flood alerts (EFAS) was estimated at about 400 euros per euro invested. That estimate assumes every alert was acted on. The paper also notes that published avoided-damage rates for 48-hour warnings range from 4% to 40%.
- **Quote:** "The benefits are of the order of 400 Euro for every 1 Euro invested." Also: "Other estimates of potential avoided flood damages for flood warnings 48 h ahead, range from 4 to 40% (Carsell et al., 2004; Chatterton and Farrell, 1977; Day, 1970; Parker, 1991), although these figures also incorporate other factors such as coverage of flood warning service, service effectiveness and availability (Parker et al., 2005)." And: "In this study, it is assumed that all EFAS warnings have been treated as operational messages by national authorities and at the EU level."
- **Checked:** Crossref and the published CC BY version in the University of Reading repository (CentAUR 40264).

### 8.2 Jagnani and Pande (2024), a randomized trial of flood alerts in Bihar, India (working paper)
- **Reference:** Jagnani, M., & Pande, R. (2024). *Forecasting fate: Experimental evaluation of a flood early warning system* [Working paper, April 3, 2024]. Yale University. https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2024/04/Google_Floods-bcdf49042e23059a.pdf
- **Finding:** In a randomized evaluation covering about 3.6 million people in Bihar, alerts based on Google's flood forecasts and passed on by community volunteers made alerts more accurate and more trusted, improved preparedness and cut household medical costs by 30%. The outcomes reported are preparedness, health and costs, not deaths.
- **Quote:** "Household surveys indicate treatment communities received more flood alerts but also more false positives, yet with fewer missed floods, overall alert accuracy improved. This fostered greater trust in alerts and led to better preparedness and health outcomes, with treatment households exhibiting higher adaptation and health scores and a 30% reduction in medical costs compared to control communities."
- **Checked:** The working-paper PDF, dated 3 April 2024. The trial is registered in the AEA RCT Registry (Crossref DOI 10.1257/rct.4947). No journal version was found in Crossref or OpenAlex, so this is not yet peer-reviewed.

### 8.3 Merz et al. (2020), impact-based forecasting
- **Reference:** Merz, B., Kuhlicke, C., Kunz, M., Pittore, M., Babeyko, A., Bresch, D. N., Domeisen, D. I. V., Feser, F., Koszalka, I., Kreibich, H., Pantillon, F., Parolai, S., Pinto, J. G., Punge, H. J., Rivalta, E., Schröter, K., Strehlow, K., Weisse, R., & Wurpts, A. (2020). Impact forecasting to support emergency management of natural hazards. *Reviews of Geophysics*, *58*(4), e2020RG000704. https://doi.org/10.1029/2020RG000704
- **Finding:** Most warning systems forecast the hazard (how big, where, when) but rarely its impact (damage, people affected, services lost). The review sets out what impact-based warnings add and where they go wrong.
- **Quote:** "While early warning systems are frequently used to predict the magnitude, location, and timing of potentially damaging events, these systems rarely provide impact estimates, such as the expected amount and distribution of physical damage, human consequences, disruption of services, or financial loss." Also: "We outline the added value of impact-based warnings compared to hazard forecasting for the emergency phase, indicate challenges and pitfalls, and synthesize the review results across hazard types most relevant for Europe."
- **Checked:** Crossref, with the abstract deposited by AGU/Wiley.

### 8.4 UNDRR and WMO (2022), a cross-country association, not proof of cause
- **Reference:** UNDRR & WMO. (2022). *Global status of multi-hazard early warning systems: Target G*. United Nations Office for Disaster Risk Reduction. https://www.undrr.org/publication/global-status-multi-hazard-early-warning-systems-target-g
- **Finding:** Countries that reported limited-to-moderate early warning coverage had nearly eight times the disaster mortality of countries with substantial-to-comprehensive coverage: 4.62 against 0.60 deaths per 100,000 people over 2005–2021. This is an association in self-reported data and does not show that warnings caused the difference.
- **Quote:** "…higher MHEWS coverage corresponds to a lower reported mortality ratio – countries with limited to moderate MHEWS coverage have nearly eight times the mortality ratio compared to that in the countries with substantial to comprehensive coverage"
- **Checked:** The report PDF (via the ReliefWeb attachment). The report's own citation line reads: UNDRR and WMO (2022) “Global status of multi-hazard early warning systems: Target G”.

### 8.5 Claim check: "24 hours' notice can cut the ensuing damage by 30%"
- **Wording in current use:** World Meteorological Organization. (2023, March 21). *Early Warnings For All Initiative scaled up into action on the ground* [Press release]. https://wmo.int/news/media-centre/early-warnings-all-initiative-scaled-action-ground. It says: "Just 24 hours’ notice of an impending hazardous event can cut the ensuing damage by 30 per cent." The text of the release names no source for this sentence.
- **Earlier wording:** Global Commission on Adaptation. (2019). *Adapt now: A global call for leadership on climate resilience*. World Resources Institute. https://doi.org/10.1596/32362. Page 13 reads: "Just 24 hours warning of a coming storm or heat wave can cut the ensuing damage by 30 percent, and spending $800 million on such systems in developing countries would avoid $3–16 billion per year in losses." The same claim appears in Box ES.1. No endnote is attached in either place; I checked the page-13 layout and the box.
- **Nearest documented source:** Hallegatte, S. (2012). *A cost effective solution to reduce disaster losses in developing countries: Hydro-meteorological services, early warning, and evacuation* (Policy Research Working Paper No. 6058). World Bank. https://doi.org/10.1596/1813-9450-6058. It says: "This is confirmed by earlier findings by Day (1970), who found that avoided losses grow to near 35% when lead time exceeds 36 hours (see Figure 1). According to Carsell et al. (2004), a warning emitted 48 hours before a flood enables the overall damage to be reduced by more than 50%." The figure caption reads: "Day’s curve for damage mitigation as a function of the forecast lead times. Source: Day et al., 1970." I checked the HAL copy (hal-00802045) of WPS6058.
- **Original:** Day, H. J. (1970). *Flood warning benefit evaluation—Susquehanna River Basin (urban residences)* (ESSA Technical Memorandum WBTM Hydro-10). National Weather Service. This is cited as given in Hallegatte (2012). **Not opened:** the National Weather Service copy returned HTTP 403, and I did not try to get around it.
- **Independent trace:** Stephens, L. (2023, May 9). *Are we stating the facts? Tracing the origins of early warning statistics*. Anticipation Hub. https://www.anticipation-hub.org/news/are-we-stating-the-facts-tracing-the-origins-of-early-warning-statistics. It says: "…the figures of 30 per cent at 24 hours appear to have been read from here. Obviously, this statistic should be used with caution, as it is based solely on estimates for reduction in flood damage in one river basin in the USA, and from 50 years ago." Its verdict: "Don’t use this statistic: it is specific only to floods in one river basin in the USA, and it is also ancient."
- **Conclusion:** "30% at 24 hours" does not appear as a stated number in any source I could open. It appears to be a reading of Day's (1970) curve for urban homes in one US basin, which Hallegatte (2012) reproduces as a figure. The Global Commission on Adaptation (2019) widened it to storms and heat waves without a citation, and WMO (2023) widened it to any hazardous event. **Do not use it in the proposal.** If a lead-time figure is needed, cite Pappenberger et al. (2015) for the 4–40% range at 48 hours with its caveats. Alternatively, cite Day (1970) as reported in Hallegatte (2012), with its US flood context.

---

## 9. Flash floods in Southeast Asia

### 9.1 Hapuarachchi et al. (2011), why flash floods are hard to forecast
- **Reference:** Hapuarachchi, H. A. P., Wang, Q. J., & Pagano, T. C. (2011). A review of advances in flash flood forecasting. *Hydrological Processes*, *25*(18), 2771–2784. https://doi.org/10.1002/hyp.8040
- **Finding:** Better rainfall forecasts had stretched flash-flood lead times to about six hours, but unknown future rainfall remained the largest source of error. Comparing rainfall against thresholds ("flash flood guidance") was the most used method, and in 2011 no model forecast urban flash floods reliably.
- **Quote:** "Over the past decade flash flood forecast lead-time has expanded up to six hours due to improved rainfall forecasts. However the largest source of uncertainty of flash flood forecasts remains unknown future precipitation." Also: "…the rainfall comparison method (flash flood guidance) is most commonly used for flash flood forecasting as it is easily understood by the general public. Unfortunately, no existing model is capable of making reliable flash flood forecasts in urban watersheds even though the incidence of urban flash flooding is increasing due to increasing urbanisation."
- **Checked:** Crossref, with the abstract deposited by Wiley. The review dates from 2011.

### 9.2 Maqtan et al. (2022), flash floods in Malaysia
- **Reference:** Maqtan, R., Othman, F., Wan Jaafar, W. Z., Sherif, M., & El-Shafie, A. (2022). A scoping review of flash floods in Malaysia: Current status and the way forward. *Natural Hazards*, *114*(3), 2387–2416. https://doi.org/10.1007/s11069-022-05486-6
- **Finding:** Flash floods are now Malaysia's most frequent natural disaster. They leave too little time for effective warning, tropical terrain and weather make them hard to model, and the country lacks a comprehensive dataset of flash-flood events.
- **Quote:** "Flash floods occur within a very limited time, which is insufficient to enable effective warnings and preparedness. Flash floods have become, for many reasons, the most frequent form of natural disaster in Malaysia, considerably affecting humans, property, and the economy. Modeling flash flood phenomena in the tropics is challenging due to the high topographic and meteorological complexity of these regions." Also: "Accordingly, the creation of a comprehensive Malaysian flash flood dataset is recommended to advance flash flood studies, modeling, and forecasting."
- **Checked:** The Springer article page (abstract; volume 114, issue 3, pages 2387–2416; online 22 July 2022) and Crossref.

### 9.3 Chitwatkulsiri and Miyamoto (2023), urban flash floods in Southeast Asia
- **Reference:** Chitwatkulsiri, D., & Miyamoto, H. (2023). Real-time urban flood forecasting systems for Southeast Asia—A review of present modelling and its future prospects. *Water*, *15*(1), 178. https://doi.org/10.3390/w15010178
- **Finding:** Southeast Asian cities such as Bangkok face intense flash floods with too little drainage. A real-time system needs radar rainfall forecasting, drainage modelling and inundation mapping, and limited computing power and short lead times are the main obstacles to physics-based models.
- **Quote:** "In addition, urban Southeast Asia usually has inadequate capacities in drainage systems, complicated land use patterns, and a large vulnerable population in limited urban areas." Also: "The review indicated that an obstacle to using process-based hydraulic models was the limited computational resources and shorter lead time for real-time forecasting in many urban areas in tropical Southeast Asia."
- **Checked:** Crossref, with the abstract deposited by MDPI.

### 9.4 Georgakakos et al. (2022), the Flash Flood Guidance System (what works operationally), with the regional centre in Southeast Asia
- **Reference:** Georgakakos, K. P., Modrick, T. M., Shamir, E., Campbell, R., Cheng, Z., Jubach, R., Sperfslage, J. A., Spencer, C. R., & Banks, R. (2022). The Flash Flood Guidance System implementation worldwide: A successful multidecadal research-to-operations effort. *Bulletin of the American Meteorological Society*, *103*(3), E665–E679. https://doi.org/10.1175/BAMS-D-20-0241.1
- **Finding:** The Flash Flood Guidance System combines satellite, radar and gauge rainfall with land-surface modelling, and lets forecasters adjust its products using local information. It gives real-time guidance in more than 60 countries covering nearly 3 billion people.
- **Quote:** "Twenty-some years later, the Flash Flood Guidance System with global coverage provides real-time assessment and guidance products to more than 60 countries, serving nearly 3 billion people." Also: "It contains components and interfaces that allow real-time forecaster adjustments to products based on local last-minute field information and relevant forecaster experience. Assessments of utility for flash flood warning operations by national forecasting agencies worldwide are positive."
- **Checked:** Crossref (abstract); the AMS page refused automated access. Crossref lists all nine authors at the Hydrologic Research Center, San Diego. The abstract gives no verification statistics, so treat its positive assessment as the authors' own account.
- **Regional centre:** World Meteorological Organization. (2022, August 10). *Southeast Asia Flash Flood Guidance System launched* [News]. https://wmo.int/media/news/southeast-asia-flash-flood-guidance-system-launched. It says: "Under a new agreement, the SeAFFGS will be operated by the Viet Nam Meteorological and Hydrological Administration (VNMHA), which is providing effective flash flood guidance and forecasts within Viet Nam and will act as the regional center covering Cambodia, Lao PDR, and Thailand, providing forecast products, data, and training." It also says the global network "now covers 67 countries". Checked on the wmo.int news page. The proposal should build on this existing service rather than duplicate it.

---

## Closing note: what is established and what is contested

### Topic 5: deforestation, land use and floods

**Established**
- Paving and building over a catchment raises flood peaks. The cleanest causal estimate is from the US: about +3.3% in annual flood magnitude per percentage point of impervious cover (Blum et al., 2020).
- In small catchments and for small-to-moderate events, forest cover lowers quick runoff and peaks. Clearing raises them, especially with compacted soil, roads and drains (Bathurst et al., 2020; Tarigan et al., 2018, 2020). The critics agree: "associated landscape changes can under some circumstances" affect floods (van Dijk et al., 2009).
- In Peninsular Malaysia over 1984–2000, converting inland forest to oil palm and rubber increased the number of days flooded in the wettest months (Tan-Soo et al., 2016). This is the strongest statistical evidence from Southeast Asia found here, but it covers one region and one period.

**Contested**
- Whether deforestation raises the frequency or severity of large floods across whole basins. Bradshaw et al. (2007) say yes, from cross-country data. van Dijk et al. (2009) show that population density explains far more of the reported floods, and FAO and CIFOR (2005) say forests have only limited influence on major floods. Bathurst et al. (2020) show that part of the disagreement comes from method (comparing peak sizes against comparing how often floods occur) and that forested and cleared catchments behave alike at the highest flows.
- Forest-cover thresholds such as "at least 30%" (Tarigan et al., 2018) are model results for one site, not general rules.

**Implication for the proposal's wording:** present catchment deforestation as something that raises runoff and flash-flood and sediment risk in small and medium sub-catchments, and that is worth monitoring. Do not present it as a predictor of how big large river floods will be, and avoid the bare statement "deforestation causes floods".

### Topic 6: river channel change from satellites

**Established**
- Landsat (30 m) and Sentinel-2 (10 m) imagery reliably map how large rivers change shape over time: the wet channel, sand bars, vegetation and the migration of the centreline (Boothroyd et al., 2021, demonstrated on the Cagayan River, Philippines).
- Sand-mining activity can be monitored from space by counting barges on 5 m commercial imagery (Hackney et al., 2021). On the lower Mekong, extraction far exceeds the natural sand supply, which lowers the bed and destabilises the banks (Hackney et al., 2020, 2021).
- Floating water hyacinth is visible to free Sentinel-2 imagery, mapped with 91% accuracy on the Saigon River (Janssens et al., 2022).

**Limited or unproven**
- Rivers narrower than about 100 m are poorly resolved by Landsat and Sentinel imagery, and GRWL widths below 90 m are less accurate and incomplete (Boothroyd et al., 2021). The area of narrow streams is estimated statistically, not mapped (Allen & Pavelsky, 2015, 2018). Small urban drains, culverts and covered channels are far below these limits. That satellites therefore cannot check whether they are blocked is my inference from these limits. I found no study that does it.
- Sediment building up on, or scouring away, a river bed under water cannot be seen in optical or radar images. Hackney et al. (2021) needed surveys from boats to measure the bed lowering. No peer-reviewed study found in this search shows a satellite detecting a blocked channel.
- Cloud limits optical monitoring in the monsoon; Hackney et al. (2021) used monthly composite images to reduce it. SWOT (topic 7) measures water level and width only for rivers of about 100 m and wider (with a goal of 50 m), so it helps on large rivers only.

---

## Access limits and gaps (for the record)
- Publisher pages that refused automated access, which I did not try to get around: ScienceDirect, Wiley/AGU, MDPI, Taylor & Francis, Science, AMS journals, a Cardiff repository copy, and the National Weather Service copy of Day (1970). In each case the quote was checked against the Crossref or DOAJ abstract, Europe PMC, an OpenAlex record, or a repository copy of the published version, as stated in each entry.
- Abstract text checked only through open index records (OpenAlex, with Semantic Scholar where noted): Wagner et al. (2026) and Tarigan et al. (2020). Bibliographic details for both were confirmed in Crossref.
- Not found: a peer-reviewed evaluation of Google's flood model specific to Southeast Asia, and a peer-reviewed study of detecting blocked drains or channels from satellites.
- My web-search quota ran out near the end of the session. The last checks (repository copies and DOI resolution) used Crossref, OpenAlex, Europe PMC and direct page fetches.
