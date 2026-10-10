"""Facts re-checked on 2026-10-10 for revise_2026_10_10b.py: each with its source and a quote.

The starting evidence was the instrument research's `inventory_contradictions` and `research_notes`
(../atlas/instruments.json). Every item below was re-read at its source on 2026-10-10 before it was
used; where a source and the inventory disagree only because they date different events, the record
says which event the inventory's date is (`finding`) and nothing is changed.

FACTS        corrections and confirmations: `set` changes inventory fields (a path such as
             "sensors[HSCAT].swath_km" names a sensor by the start of its name), `lines` replaces
             reader lines, `finding` says what was decided. The quote is stored on the entry
             (verification.revision_2026_10_10b), so check_reader.py can trace new dates and numbers.
NEW_ENTRIES  satellites added under the inclusion rule (README.md), with their reader lines.
UNEXCLUDE    entries of the excluded list that the new entries replace.
"""

AS_OF = "2026-10-10"

CT = "https://celestrak.org/NORAD/elements/gp.php?CATNR={}&FORMAT=json"
SATCAT = "https://celestrak.org/pub/satcat.csv"
OSPO_GOES = "https://www.ospo.noaa.gov/operations/goes/status.html"
EUM_SCHED = "https://user.eumetsat.int/resources/user-guides/metop-sg-in-operations"
EUM_SCHED_API = "https://user.eumetsat.int/strapi/api/user-guides?filters%5Bslug%5D=metop-sg-in-operations"
EUM_IASING_NEWS = "https://user.eumetsat.int/news-events/news/pre-operational-release-of-metop-sga-1-iasi-ng-l1c-global-data"
EUM_IASING_API = "https://user.eumetsat.int/strapi/api/news?filters%5Bslug%5D=pre-operational-release-of-metop-sga-1-iasi-ng-l1c-global-data"
EUM_0442 = "https://api.eumetsat.int/data/browse/1.0.0/collections/EO%3AEUM%3ADAT%3A0442?format=json"
EUM_COLLS = "https://api.eumetsat.int/data/browse/1.0.0/collections?format=json"
NSMC_GEO = "https://data.nsmc.org.cn/DataPortal/v1/data/overview/products?satelliteTypeCode=1"
NSMC_LEO = "https://data.nsmc.org.cn/DataPortal/v1/data/overview/products?satelliteTypeCode=0"

_IASING_QUOTE = (
    "EUMETSAT news (7 October 2026): 'Metop-SGA1 IASI-NG level 1c global data are being released pre-operationally on "
    "7 October 2026.' 'The netCDF data are provided under Collection EO:EUM:DAT:0442 - Global IAS Level 1C RAD - "
    "Metop-SG. The BUFR data are provided under Collection EO:EUM:DAT:0892 - BUFR Format Products - Metop-SG. Note: The "
    "BUFR collection only contains one month of rolling archive.' 'The EUMETSAT Metop-SGA1 satellite is under "
    "commissioning and its data are preliminary and undergoing testing.' Release table (status as of 7 October 2026): "
    "'IASI-NG L1C | Pre-operational (all users): 7 October 2026 Operational: Q2 2027'. Data Store, read 10 October 2026: "
    "collection EO:EUM:DAT:0442 'Global IASI-NG Level 1c Spectral Radiance (netCDF) - Metop-SG', rights 'NoConditions', "
    "date '2026-10-07/', 2,943 products, the newest from 2026-10-09T23:54:37Z.")

_SCHED_QUOTE = (
    "EUMETSAT, 'Metop-SG in operations', Table 4, 'Release dates of Metop-SG A global data. Status as of 7 October 2026': "
    "'RO L1B | Pre-operational (all users): February 2026 Operational: 5 May 2026 | MWS L1B | Pre-operational (all users): "
    "11 June 2026 Operational: 27 August 2026 | METimage L1B | Pre-operational (all users): 27 August 2026 Operational: Q2 "
    "2027 | 3MI L1B | Pre-operational: 7 October 2026 Operational: Q2 2027 | 3MI L1C | Pre-operational: 22 October 2026 "
    "Operational: Q2 2027 | IASI-NG L1C | Pre-operational (all users): 7 October 2026 Operational: Q2 2027 | Sentinel-5 L1 "
    "| Pre-operational: April 2027'.")

_DMSP_COMMON = (
    "NASA GPM (30 July 2025): 'Department of Defense officials have reached an agreement to continue sharing DMSP SSMIS "
    "data until the sensor fails, or until the program formally ends (currently planned for September 2026).' Read on "
    "10 October 2026, sorted by date: ")
_DMSP_SRC = ("https://gpm.nasa.gov/data/news ; https://cmr.earthdata.nasa.gov/search/granules.json?collection_concept_id={}"
             "&sort_key=-start_date&page_size=2")

FACTS = [
    # ── status and list placement ───────────────────────────────────────────────────────────
    dict(id="goes-16", source=OSPO_GOES,
         quote="NOAA OSPO (last updated September 3, 2026): 'GOES-16 | On-Orbit Storage | BLUE | GOES-17 | On-Orbit "
               "Storage | BLUE'; GOES-16 'Spacecraft Location: 104.7 West (location as of June 2025) | Operational Status: "
               "On-Orbit Storage | Notes: GOES-16 has replaced GOES-17 and GOES-14 (tandem) as the \"GOES-BACKUP\" satellite "
               "should GOES-18 or -19 need replacement on June 12, 2025.'",
         finding="Stays in the list of satellites that no longer send data: it is NOAA's backup in on-orbit storage and "
                 "sends no data. Its label stays 'standby' and its line already calls it the working backup."),
    dict(id="goes-17", source=OSPO_GOES,
         quote="NOAA OSPO (last updated September 3, 2026): 'GOES-16 | On-Orbit Storage | BLUE | GOES-17 | On-Orbit "
               "Storage | BLUE'; GOES-17 'Operational Status: On-Orbit Storage | Notes: GOES-17 will be moved to 89.5W "
               "after GOES-16 relieves its position at 104.7W in July 2025'; its ABI 'YELLOW' (Operational with "
               "Limitation). GOES-16: 'GOES-16 has replaced GOES-17 and GOES-14 (tandem) as the \"GOES-BACKUP\" satellite "
               "should GOES-18 or -19 need replacement on June 12, 2025' (12 June 2025). GOES-18: 'GOES-18 became GOES-WEST "
               "at 1800Z on January 4, 2023, replacing GOES-17' (4 January 2023).",
         set={"status": "GOES-West from 12 Feb 2019 until GOES-18 replaced it on 4 Jan 2023; since then in on-orbit storage, "
                        "sending no data (moved to 89.5 W after GOES-16 took 104.7 W). On 12 Jun 2025 GOES-16 replaced it and "
                        "GOES-14 as NOAA's 'GOES-BACKUP' satellite (OSPO). OSPO flags its ABI yellow ('operational with "
                        "limitation'); OSCAR says degraded."},
         lines={"status_label": "",
                "status_line": "Replaced by GOES-18 as GOES-West on 4 January 2023 and kept in on-orbit storage, sending no "
                               "data; GOES-16 replaced it as NOAA's backup in June 2025. Its main imager works only with "
                               "limitations."},
         from_extra={"status_line": ["status"]},
         finding="Stays in the list of satellites that no longer send data. It is in on-orbit storage but no longer the "
                 "backup (GOES-16 is), so the line no longer calls it one and the 'standby' label is dropped: its data "
                 "stopped and no end has been announced."),
    dict(id="himawari-8", source="https://ds.data.jma.go.jp/mscweb/en/oper/status.html",
         quote="JMA: 'Himawari-8 Position: 140.7°E lon. Observation Status: Standby DCS Status: Standby Himawari-9 Position: "
               "140.7°E lon. Observation Status: Operational'.",
         finding="Stays in the list of satellites that no longer send data, labelled 'standby', as JMA says. Its stand-in "
                 "of 2025 starts on 12 October in JMA's notice (13:00 UTC); the open AWS bucket starts at 23:20 UTC on 11 "
                 "October, which is the 11 October the instrument research gives. No change."),
    dict(id="mtg-i2", source="https://www.eumetsat.int/our-satellites/meteosat-series ; " + EUM_COLLS,
         quote="EUMETSAT: 'MTG-I2 (to be renamed Meteosat-14 after commissioning) Launched 27 August 2026'. Data Store, read "
               "10 October 2026: no MTG-I2 collection, no release notice, and the newest products of the FCI Level 1c "
               "collection (EO:EUM:DAT:0662) come from platform 'MTI1' (Meteosat-12).",
         finding="Launched but its data are not public, so it stays in the list 'Launched, with data not yet public' "
                 "(README: launched, not yet public). Its line already gives the launch and the testing."),
    dict(id="fy-4c", source="https://www.nsmc.org.cn/nsmc/en/satellite/FY4C.html ; " + SATCAT + " ; " + NSMC_GEO,
         quote="NSMC: 'FY-4C, the third of its series, was launched on December 27th, 2025, aiming to serve as a operational "
               "satellite.' CelesTrak SATCAT: 'FENGYUN 4C,2025-312A,67246,PAY,+,PRC,2025-12-26,XICLF'. NSMC's public "
               "catalogue of geostationary products (read 10 October 2026) lists FY2C to FY2H, FY4A, FY4B and others, but no "
               "FY4C product.",
         finding="Launched but its data are not public (samples only, on approved application), so it stays in the list "
                 "'Launched, with data not yet public'. The launch date stays 2025-12-26, the UTC date CelesTrak gives; "
                 "NSMC's 27 December is a day later, consistent with a launch just after midnight Beijing time (reported "
                 "from Xinhua as 00:07 Beijing time, 16:07 UTC on 26 December)."),
    dict(id="sentinel-3c",
         source="https://sentiwiki.copernicus.eu/web/s3-mission ; https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
                "?$filter=startswith(Name,'S3C_')",
         quote="SentiWiki: 'A third satellite, Sentinel-3C, was launched on 15th of September 2026 ... and will initially "
               "operate alongside both satellites before eventually taking over from Sentinel-3A. Information on the various "
               "activities planned during the commissioning phase can be found on the dedicated Launch of Sentinel-3C "
               "page.' Copernicus Data Space catalogue, 10 October 2026: no product whose name starts 'S3C_' (the same query "
               "for 'S3B_OL_1_EFR' returns products of 7 October 2026).",
         finding="Launched 15 September 2026 and commissioning, with no public product, so it stays in the list 'Launched, "
                 "with data not yet public'. No change."),
    dict(id="flex", source="https://www.esa.int/Applications/Observing_the_Earth/FutureEO/FLEX",
         quote="ESA: 'The launch Date: 15 September 2026 Site: Kourou, French Guiana Rocket: Vega-C 814 Km altitude 3.5 yrs "
               "mission life 27-day repeat cycle'. Copernicus Data Space catalogue, 10 October 2026: no FLEX product.",
         finding="Launched with Sentinel-3C on 15 September 2026; only test products for authorised users exist, so it "
                 "stays in the list 'Launched, with data not yet public'. No change."),
    dict(id="clarreo-pathfinder",
         source="https://cmr.earthdata.nasa.gov/search/collections.json?keyword=CLARREO&page_size=10",
         quote="NASA's catalogue (CMR), 10 October 2026: a keyword search for 'CLARREO' returns no CLARREO Pathfinder "
               "collection. NASA (10 July 2026, in the entry): the mission 'is currently in its first phase of "
               "commissioning'.",
         finding="Still commissioning with no public data, so it stays in the list 'Launched, with data not yet public'. "
                 "No change."),
    dict(id="microcarb", source="https://cnes.fr/en/projects/microcarb",
         quote="CNES (read 10 October 2026): 'Lifetime | 5 years | Status | In operation'.",
         finding="In operation, but no data are public (partial products are planned for the first quarter of 2027), so it "
                 "stays in the list 'Launched, with data not yet public' with the label 'operating', as the README's rule "
                 "for a launched satellite without public data requires. No change."),
    dict(id="iasi-ng", source=EUM_IASING_NEWS + " ; " + EUM_IASING_API + " ; " + EUM_0442 + " ; " + EUM_SCHED,
         quote=_IASING_QUOTE,
         set={"list": "operating",
              "status": "Public since 7 Oct 2026: EUMETSAT released its Level 1c spectra pre-operationally ('Metop-SGA1 "
                        "IASI-NG level 1c global data are being released pre-operationally on 7 October 2026') in Data Store "
                        "collection EO:EUM:DAT:0442 (netCDF, labelled 'NoConditions'; on 10 Oct 2026 its newest file was from "
                        "9 Oct 2026) and in the BUFR collection EO:EUM:DAT:0892 (one month rolling). Operational release "
                        "planned for Q2 2027. Metop-SGA1 itself is still in commissioning.",
              "for": "Measures temperature and humidity through the atmosphere and gases such as ozone, methane and carbon "
                     "monoxide, mainly for weather forecasts.",
              "data": {"portal": "EUMETSAT Data Store https://data.eumetsat.int/product/EO:EUM:DAT:0442 (Global IASI-NG Level "
                                 "1c Spectral Radiance, netCDF); BUFR in EO:EUM:DAT:0892 (one-month rolling archive); "
                                 "EUMETCast",
                       "terms": "Data Store labels collection EO:EUM:DAT:0442 'NoConditions' (EUMETSAT 'Core' data: free, CC "
                                "BY 4.0, attribution)",
                       "policy": None, "registration": "Free EUMETSAT user-portal account", "note": None},
              "access_quote": "Data Store collection EO:EUM:DAT:0442 'Global IASI-NG Level 1c Spectral Radiance (netCDF) - "
                              "Metop-SG': rights 'NoConditions'. EUMETSAT Data Policy, Art. 4, puts IASI-NG among the Core "
                              "Metop-SG instruments: 'Access to Core Data and Products is granted to all users world-wide on "
                              "a Free and Unrestricted basis under a CC-BY-4.0 licence'; the Data Store needs a User Portal "
                              "account.",
              "access_source": EUM_0442},
         add_sources=[EUM_IASING_NEWS, EUM_0442],
         lines={"status_label": "commissioning",
                "status_line": "Its calibrated spectra have been public since 7 October 2026, in a pre-operational release; "
                               "routine data are planned from the second quarter of 2027.",
                "for_line": "Measures temperature and humidity through the atmosphere and gases such as ozone, methane and "
                            "carbon monoxide, mainly for weather forecasts.",
                "access_line": ""},
         from_extra={"status_line": ["status"], "for_line": ["for"]},
         finding="Moves from 'Launched, with data not yet public' to the operating list: its Level 1c data have been free "
                 "to all users since 7 October 2026 in an archive EUMETSAT keeps adding to (the inclusion rule). It shares "
                 "Metop-SGA1's catalogue number, so it is drawn as a part of Metop-SGA1."),
    dict(id="metop-sga1", source=EUM_IASING_NEWS + " ; " + EUM_SCHED_API + " ; " + EUM_0442,
         quote=_IASING_QUOTE + " " + _SCHED_QUOTE,
         set={"status": "In commissioning, with data being released instrument by instrument. Public so far: GRAS-2 radio "
                        "occultation (pre-operational February 2026, operational 5 May 2026), MWS microwave sounder "
                        "(pre-operational 11 June 2026, operational 27 August 2026), METimage imager (pre-operational 27 "
                        "August 2026) and IASI-NG infrared sounder Level 1c (pre-operational 7 October 2026). An MWS 183 GHz "
                        "receiver anomaly since March 2026 leaves humidity channels 19-23 out of specification. 3MI and "
                        "Sentinel-5 data are not yet public.",
              "instrument": "METimage, a 20-band wide-view imager (released); IASI-NG infrared sounder (released "
                            "pre-operationally on 7 Oct 2026); MWS microwave sounder and GRAS-2 radio occultation (released); "
                            "Sentinel-5 spectrometer and 3MI multi-angle imager (not yet released)",
              "for": "Europe's new morning weather satellite: its microwave sounder and radio-occultation receiver deliver "
                     "operational data for forecasts, its imager and advanced infrared sounder are in pre-operational "
                     "releases, and its air-pollution spectrometer is still being checked.",
              "data.portal": "EUMETSAT Data Store https://data.eumetsat.int/ (collections EO:EUM:DAT:0464, 0450, 0452, 0442, "
                             "0892); EUMETCast"},
         add_sources=[EUM_IASING_NEWS],
         lines={"status_line": "In commissioning, with data released instrument by instrument: the radio-occultation "
                               "receiver has been operational since 5 May 2026 and the microwave sounder since 27 August 2026, "
                               "while the imager and, since 7 October 2026, the infrared sounder are out in pre-operational "
                               "releases. The microwave sounder's humidity channels 19 to 23 have been out of specification "
                               "since March 2026."},
         from_extra={"status_line": ["status"]},
         finding="Its line now includes the infrared sounder released on 7 October 2026."),
    dict(id="3mi", source=EUM_SCHED + " ; " + EUM_SCHED_API + " ; " + EUM_COLLS,
         quote=_SCHED_QUOTE + " EUMETSAT's news feed (read 10 October 2026) has no 3MI release notice after 'EPS-SG 3MI L1B "
               "and L1C test data' (21 July 2025), and none of the 191 public Data Store collections is a 3MI collection.",
         set={"status": "Not yet public on 10 Oct 2026. EUMETSAT's release table (status as of 7 October 2026) gives '3MI L1B "
                        "| Pre-operational: 7 October 2026 Operational: Q2 2027 | 3MI L1C | Pre-operational: 22 October 2026'; "
                        "no release notice and no 3MI collection among the 191 public Data Store collections on 10 Oct 2026. "
                        "Will be licensed ('Recommended')."},
         lines={"status_line": "Not yet public: a first release, planned for 7 October 2026, has not appeared. A second "
                               "product is due from 22 October 2026, and routine data from the second quarter of 2027."},
         from_extra={"status_line": ["status"]},
         finding="Stays in 'Launched, with data not yet public': the release scheduled for 7 October 2026 has not appeared."),
    dict(id="dmsp-f16",
         source=_DMSP_SRC.format("C4054954066-GES_DISC") + " ; https://cmr.earthdata.nasa.gov/search/granules.json?"
                "collection_concept_id=C1996546500-GHRC_DAAC&sort_key=-start_date&page_size=2",
         quote=_DMSP_COMMON + "the newest GPM Level 1C F16 SSMIS granule is '1C.F16.SSMIS.XCAL2021-V.20260930-S160950-E175141."
               "118438.V08A.nc' (ending 2026-09-30T17:51:42Z, posted 2026-10-05), and the newest RSS daily F16 file at NASA "
               "GHRC is 'f16_ssmis_20260930v7.nc' (30 September 2026, posted 2026-10-02); nothing later.",
         set={"status": "Sent SSMIS data until at least 30 Sep 2026, although OSCAR lists it inactive and CelesTrak lists it as "
                        "backup. The DoD's commitment to share SSMIS data ran 'through September 2026'; on 10 Oct 2026 the "
                        "newest public files in both NASA routes (GPM Level 1C V08 at GES DISC, last granule ending "
                        "2026-09-30T17:51 UTC; RSS daily files at NASA GHRC) are from 30 Sep 2026, with nothing later. NOAA "
                        "planned to receive its data directly from FNMOC from 1 October 2026."},
         lines={"status_line": "A backup. The military's pledge to share its microwave data ran through September 2026. The "
                               "newest public data are from 30 September 2026."},
         from_extra={"status_line": ["status", "continuity"]},
         finding="Stays in the operating list for now: no agency has announced an end of public data, but none newer than "
                 "30 September 2026 had appeared by 10 October. If none appears, it moves to the list of satellites that no "
                 "longer send data, with data stopped 30 September 2026."),
    dict(id="dmsp-f17",
         source=_DMSP_SRC.format("C4054954498-GES_DISC") + " ; https://cmr.earthdata.nasa.gov/search/granules.json?"
                "collection_concept_id=C1996546695-GHRC_DAAC&sort_key=-start_date&page_size=2",
         quote=_DMSP_COMMON + "the newest GPM Level 1C F17 SSMIS granule is '1C.F17.SSMIS.XCAL2021-V.20260930-S135806-E153954."
               "102733.V08A.nc' (ending 2026-09-30T15:39:55Z, posted 2026-10-05), and the newest RSS daily F17 file at NASA "
               "GHRC is 'f17_ssmis_20260930v7.nc' (30 September 2026, posted 2026-10-02); nothing later.",
         set={"status": "Operating; OSCAR says it became the primary satellite after DMSP F19 was lost in February 2016. SSMIS "
                        "channels 54.4 and 53.596 GHz have failed. The DoD's commitment to share SSMIS data ran 'through "
                        "September 2026'; on 10 Oct 2026 the newest public files (GPM Level 1C V08 at GES DISC, last granule "
                        "ending 2026-09-30T15:39 UTC; RSS daily files at NASA GHRC) are from 30 Sep 2026, with nothing later."},
         lines={"status_line": "The primary DMSP satellite since F19 was lost in February 2016, though two of its microwave "
                               "channels have failed. The military's pledge to share these data ran through September 2026. "
                               "The newest public data are from 30 September 2026."},
         from_extra={"status_line": ["status", "continuity"]},
         finding="As DMSP F16: stays operating for now; the newest public data are from 30 September 2026."),
    dict(id="dmsp-f18", source=_DMSP_SRC.format("C4054954449-GES_DISC"),
         quote=_DMSP_COMMON + "the newest GPM Level 1C F18 SSMIS granule is '1C.F18.SSMIS.XCAL2021-V.20260930-S132449-E150638."
               "087449.V08A.nc' (ending 2026-09-30T15:06:39Z, posted 2026-10-05); nothing later.",
         set={"status": "Operating; SSMIS degraded (150 GHz failed February 2014; since 28 July 2015 only 10 channels work). "
                        "The DoD's commitment to share SSMIS data ran 'through September 2026'; on 10 Oct 2026 the newest "
                        "public files (GPM Level 1C V08 at GES DISC, last granule ending 2026-09-30T15:06 UTC) are from 30 Sep "
                        "2026, with nothing later."},
         lines={"status_line": "Working, but its microwave sensor is degraded: only 10 channels have worked since 28 July "
                               "2015. The military's pledge to share these data ran through September 2026. The newest "
                               "public data are from 30 September 2026."},
         from_extra={"status_line": ["status", "continuity"]},
         finding="As DMSP F16: stays operating for now; the newest public data are from 30 September 2026."),

    # ── the dates data stopped: which event each one is ──────────────────────────────────────
    dict(id="fy-3a", source="https://www.nsmc.org.cn/nsmc/en/satellite/FY3A.html ; " + NSMC_LEO,
         quote="NSMC: 'Launch | 2008-05-27 | End of service | 2018-02-11'. NSMC's public catalogue (read 10 October 2026): "
               "'FY-3A VIRR L1 Data (1000M)' 2008-10-20 to 2018-03-06; 'FY-3A TOU L1 Data' 2008-10-19 to 2018-03-06; 'FY-3A "
               "MERSI L1 Data (1000M)' 2008-10-01 to 2018-02-11; MWRI L1 to 2010-05-18, MWTS L1 to 2013-05-06, IRAS L1 to "
               "2013-09-16, MWHS L1 to 2014-05-04.",
         lines={"status_line": "China's satellite centre ended its service on 11 February 2018, but the public archive has "
                               "imager and ozone data until early March 2018; several instruments had stopped years earlier."},
         from_extra={"status_line": ["status"]},
         finding="Data stopped 2018-03-06 is the last Level 1 data in NSMC's public catalogue (its VIRR imager and TOU ozone "
                 "instrument); 2018-02-11 is NSMC's 'End of service', which is also where MERSI's data end. The date stays; "
                 "the line now says why the archive runs past the end of service."),
    dict(id="fy-4a",
         source="https://www.nsmc.org.cn/nsmc/en/satellite/FY4A.html ; https://www.nsmc.org.cn/nsmc/en/operation/status.html ; "
                "https://www.nsmc.org.cn/nsmc/en/news/index.html (notice of 2025-01-20) ; " + NSMC_GEO,
         quote="NSMC satellite page: 'Launch | 2016-12-11 | End of service | 2024-03-05'. NSMC status page: 'Position | 104.7°E "
               "(before 2024-03-05), 86.5°E (from 2024-05-01 to 2025-01-21), 123.5°E (after 2025-02-18)'. NSMC notice of 20 "
               "January 2025: 'FY-4A will move to 123.5E from January 21 to February 18, 2025(UTC). FY-4A data transmission "
               "stops and real-time data service unavailable from ground system from 06:00 January 20, 2025(UTC).' NSMC's "
               "public catalogue (read 10 October 2026): 'FY-4A AGRI L1 data (Full Disk/4KM)' 2018-03-12 to 2024-03-04, 'FY-4A "
               "GIIRS L1 data (Infrared/Regional)' 2019-01-24 to 2024-03-04, 'LMI Event In One Minute' 2018-03-12 to "
               "2024-03-04 (58 FY-4A products end on 2024-03-04); 'FY-4A AGRI L1 data (Regional/4KM)' and nine other regional "
               "AGRI products 2024-05-01 to 2025-01-19. FY-4B took over the main role.",
         set={"status": "Backup at 123.5 E. NSMC's 'End of service 2024-03-05' marks the end of its main service at 104.7 E, "
                        "when FY-4B took over: in NSMC's catalogue its full-disc AGRI, GIIRS and LMI data end on 2024-03-04. "
                        "From 2024-05-01 it sent regional AGRI images from 86.5 E, to 2025-01-19 in the catalogue; its data "
                        "transmission and real-time service stopped at 06:00 UTC on 20 January 2025 for its move to 123.5 E "
                        "(NSMC notice). NSMC's status page still lists its instruments as operational, and CMA says FY-4C "
                        "will replace it."},
         lines={"status_line": "Its main service ended on 5 March 2024, when FY-4B took over. From May 2024 it sent only "
                               "regional images, from 86.5° E, until its data service stopped for its move to 123.5° E in "
                               "January 2025; NSMC still lists its instruments as operational.",
                "for_line": "Its public archive holds full-disc images, soundings and lightning maps until March 2024, and "
                            "regional images until January 2025."},
         from_extra={"status_line": ["status"], "for_line": ["status"]},
         finding="NSMC gives two dates. Data stopped stays 2025-01-19: the newest data in NSMC's public catalogue, just "
                 "before the data transmission stop its own notice dates to 06:00 UTC on 20 January 2025. NSMC's 'End of "
                 "service 2024-03-05' is the end of its main, full-disc service at 104.7° E, when FY-4B took over; its "
                 "full-disc, sounder and lightning data end on 2024-03-04, and only regional images followed, from 86.5° E."),
    dict(id="aquarius-sac-d",
         source="https://science.nasa.gov/mission/aquarius/ ; https://cmr.earthdata.nasa.gov/search/granules.json?"
                "short_name=AQUARIUS_L2_SSS_V5&sort_key=-end_date&page_size=1",
         quote="NASA: 'The joint U.S./Argentinian Aquarius/Satélite de Aplicaciones Científicas (SAC)-D mission was launched "
               "June 10, 2011, and ended on June 8, 2015, when an essential part of the power and attitude control system for "
               "the spacecraft stopped operating.' The page header: 'Decommissioned June 8, 2015'. Newest AQUARIUS_L2_SSS_V5 "
               "granule: 'Q2015158111300.L2_SCI_V5.0', ending 2015-06-07T12:50:59Z.",
         finding="Data stopped 2015-06-07 is when the failure stopped its data (the last Level 2 file ends at 12:50 UTC "
                 "that day); 8 June 2015 is the date NASA and CONAE give for the end of the mission. The date stays."),
    dict(id="tropics-03",
         source="https://www.nasa.gov/blogs/smallsatellites/2025/11/25/nasas-tropics-completes-storm-studying-mission/ ; "
                "https://cmr.earthdata.nasa.gov/search/granules.json?short_name=TROPICS03BRTTL1B&version=1.0&sort_key=-end_date",
         quote="NASA (25 November 2025): 'A NASA mission that studied the interior of hurricanes collected its final data on "
               "Nov. 12, as the last two CubeSats in its fleet were powered down prior to re-entering Earth's atmosphere.' "
               "Read 10 October 2026: every TROPICS03 collection in NASA's catalogue ends on 2025-11-11; the newest L1B "
               "granule ends 2025-11-11T19:37:54Z.",
         finding="Data stopped 2025-11-11 is the newest data in NASA's public archive; 12 November 2025 is the power-down, "
                 "when NASA says the final data were collected, and the status line gives it. The date stays."),
    dict(id="tropics-05",
         source="https://www.nasa.gov/blogs/smallsatellites/2025/11/25/nasas-tropics-completes-storm-studying-mission/ ; "
                "https://cmr.earthdata.nasa.gov/search/granules.json?short_name=TROPICS05BRTTL1B&version=0.2&sort_key=-end_date",
         quote="NASA (25 November 2025): 'A NASA mission that studied the interior of hurricanes collected its final data on "
               "Nov. 12, as the last two CubeSats in its fleet were powered down prior to re-entering Earth's atmosphere.' "
               "Read 10 October 2026: TROPICS05 L1A, L1B, L1C and L2 collections end on 2025-11-05 (newest L1B granule ends "
               "2025-11-05T04:11:55Z).",
         finding="Data stopped 2025-11-05 is the newest data in NASA's public archive, a week before the power-down of 12 "
                 "November 2025 that the status line gives. The date stays."),
    dict(id="calipso",
         source="https://assets.science.nasa.gov/content/dam/science/missions/calipso/CALIPSO-Final-Report-NASA_TP%E2%80%93"
                "2026000771.pdf ; https://cmr.earthdata.nasa.gov/search/granules.json?short_name=CAL_LID_L1-Standard-V4-51"
                "&sort_key=-end_date&page_size=1",
         quote="CALIPSO Final Report: 'The backup laser continued to produce valuable measurements until the end of the "
               "science phase when it was deactivated on 21 June 2023.' 'The primary laser was restarted on 28 June 2023 to "
               "assess how it performed after being powered-off for 14 years'; 'The payload operations ended on 1 July 2023 "
               "and all systems were powered off.' Newest CAL_LID_L1-Standard-V4-51 granule: "
               "'CAL_LID_L1-Standard-V4-51.2023-06-30T21-39-53ZD.hdf', ending 2023-06-30T22:32:39Z.",
         finding="Data stopped 2023-06-30 is the last lidar file in NASA's archive, from the test of its first laser (28-30 "
                 "June 2023); routine science data ended when the backup laser was switched off on 21 June 2023, and "
                 "payload operations ended on 1 July 2023. The date stays."),
    dict(id="aeolus",
         source="https://earth.esa.int/eogateway/catalog/aeolus-eol-products ; https://earth.esa.int/eogateway/missions/aeolus",
         quote="ESA: 'The Aeolus End-of-Life (EOL) is the phase during which satellite and instrument tests were performed, "
               "following the end of the nominal Aeolus mission (1 May 2023 to 5 July 2023) and prior to the satellite "
               "re-entry on 28 July 2023.' ESA: 'Aeolus, was launched into space on 22 August 2018 and was retired on 30 April "
               "2023.'",
         lines={"status_line": "Retired on 30 April 2023. End-of-life tests, whose data are also public, ran until July, and it "
                               "was then guided down in the first assisted re-entry of its kind, re-entering above Antarctica "
                               "on 28 July 2023."},
         from_extra={"status_line": ["status", "verification.post_review"]},
         finding="Data stopped 2023-07-05 is the end of the public end-of-life test data; 30 April 2023 is its retirement, "
                 "the end of the nominal mission, and 28 July 2023 its re-entry. The date stays; the line now says the tests "
                 "ran on after the retirement."),
    dict(id="jason-1",
         source="https://cnes.fr/en/projects/jason ; https://www.aviso.altimetry.fr/en/missions/past-missions/jason-1.html",
         quote="CNES: '1 July 2013: End of Jason-1 mission'. AVISO: 'Contact was lost with the Jason-1 spacecraft on 21 June "
               "2013.' NASA's catalogue (in the entry): the last geodetic-orbit data end 2013-06-21T00:56:55Z.",
         finding="Data stopped 2013-06-21 is when contact was lost and its data ended; 1 July 2013 is CNES's end of mission, "
                 "its passivation and decommissioning, which the status line gives. The date stays."),
    dict(id="ostm-jason-2",
         source="https://cnes.fr/en/projects/jason ; https://cmr.earthdata.nasa.gov/search/collections.umm_json?"
                "concept_id=C2089393287-NOAA_NCEI ; https://www.aviso.altimetry.fr/en/missions/past-missions/jason-2.html",
         quote="CNES: '10 October 2019: End of Jason-2 mission'. AVISO: 'End Date | 10/10/2019'. NOAA NCEI's OSTM/Jason-2 GDR "
               "collection: 'EndingDateTime': '2019-10-01T00:00:00.000Z'. PO.DAAC (in the entry): science data stopped at "
               "06:48 UTC on 1 October 2019.",
         finding="Data stopped 2019-10-01 is when it stopped collecting science data; 10 October 2019 is the formal end of "
                 "the mission, which the status line gives. The date stays."),
    dict(id="ers-2",
         source="https://earth.esa.int/eogateway/missions/ers/description ; https://earth.esa.int/eogateway/instruments/ra-ers",
         quote="ESA phase table: 'B | Ice/3-day | 10/03/2011 22:35:12 | 04/07/2011 11:29:19' (its last phase ends on 4 July "
               "2011). 'ERS-2 received its final command at 13:16:38 GMT on 5 September 2011, instructing it to deactivate "
               "its onboard instruments.' ESA: 'ERS-2 was launched on 21 April 1995 and retired on 5 September 2011.'",
         finding="Data stopped 2011-07-04 is the end of its last observing phase; 5 September 2011, ESA's retirement date, "
                 "is the final command that switched its instruments off after the orbit had been lowered, which the status "
                 "line gives. The date stays."),
    dict(id="orsted",
         source="https://oersted.cnes.fr/en/mission-17 ; ftp://ftp.space.dtu.dk/data/magnetic-satellites/Oersted/mag-f/",
         quote="CNES: '22 juin 2013 : Arrêt des mesures du champ magnétique terrestre' (22 June 2013: end of the "
               "measurements of Earth's magnetic field); 'Le satellite est toujours en vol mais ne reçoit plus de données'. "
               "DTU Space's archive, read 10 October 2026: full-size daily files mf130622 to mf130625 (2,497,011 bytes for "
               "mf130625.cdf); mf130625.txt.gz holds 1 Hz scalar data to '2013-06-25 86399.000' (23:59:59 UTC on 25 June "
               "2013), dated 04-Jul-2013.",
         set={"for": "Mapped Earth's magnetic field from 1999 to 2013, filling the gap in satellite magnetic measurements left "
                     "after NASA's Magsat (1979-80); from about 2005 it could measure only the field's strength, not its "
                     "direction.",
              "status": "Measured the magnetic field from 1999. Its star camera stopped giving attitude data at the end of 2005 "
                        "(OSCAR: not functional since 2006), so from then on it measured only the field's strength, not its "
                        "direction. Its magnetic-field measurements ended in June 2013: CNES dates the end to 22 June 2013, "
                        "while DTU Space's public archive holds full daily files to 2013-06-25. Regular operations were "
                        "halted in January 2014, with occasional contact until November 2014 (eoPortal; OSCAR also gives "
                        "January 2014, CEOS 2014-06-30). It is still in orbit (CelesTrak, 627 x 812 km)."},
         lines={"for_line": "Mapped Earth's magnetic field from 1999 to 2013, filling the gap left after NASA's Magsat of "
                            "1979-80; from about 2005 it could measure only the field's strength, not its direction.",
                "status_line": "Its magnetic-field measurements ended in June 2013; regular operations stopped in January "
                               "2014, with occasional contact until November 2014, and it is still in orbit."},
         from_extra={"for_line": ["for"], "status_line": ["status"]},
         finding="Data stopped 2013-06-25 is the last full day of measurements in DTU Space's public archive; CNES's 22 June "
                 "2013 is its own date for the end of the field measurements, three days earlier than the archive shows. The "
                 "date stays (the archive is the data); the lines now say the measurements ended in June 2013, not in early "
                 "2014, when regular operations stopped."),

    # ── freshness lines, re-read so they hold on the new as_of ───────────────────────────────
    dict(id="tanager-1",
         source="https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?platforms=tan&datetime=2026-09-05T00:00:00Z/"
                "2026-10-10T00:00:00Z",
         quote="Carbon Mapper plume catalogue, read 10 October 2026: Tanager plume scenes dated 2026-09-05 to 2026-09-09 (the "
               "newest 'tan20260909t194216c08s4001-A', scene time 2026-09-09T19:42:16Z, platform 'Planet Tanager 1'); none "
               "dated 10 September 2026 or later.",
         set={"status": "Operating (CEOS: operational, nominal, end of life Dec 2029; OSCAR '>=2029'). Carbon Mapper's public "
                        "plume catalogue: newest Tanager detections dated 2026-09-09 (read 10 Oct 2026), published 30 days "
                        "after detection."},
         lines={"status_line": "The newest public plume detections are from 9 September 2026; Carbon Mapper publishes them 30 "
                               "days after detection."},
         from_extra={"status_line": ["status", "verification.post_review"]},
         finding="Freshness date moved from 2 to 9 September 2026 for the new as_of."),
    dict(id="prefire-1",
         source="https://cmr.earthdata.nasa.gov/search/granules.json?short_name=PREFIRE_SAT1_1B-RAD&sort_key=-end_date&page_size=1",
         quote="NASA's catalogue, read 10 October 2026: newest PREFIRE_SAT1_1B-RAD granule "
               "'PREFIRE_SAT1_1B-RAD_R01_P00_20260929123414_12848.nc' ends 2026-09-29T14:08:45Z; newest PREFIRE_SAT1_2B-FLX "
               "granule ends 2026-08-29T01:57:06Z.",
         set={"status": "Operating, extended mission ('through at least September 2026', NASA, 15 Aug 2025). In NASA's catalogue "
                        "on 10 Oct 2026: Level 1B radiances to 2026-09-29 and Level 2B fluxes to 2026-08-29. No "
                        "station-keeping, so altitude is falling from ~531 km after launch. In NASA's 2026 Senior Review for "
                        "FY2027-2029 (results not published)."},
         lines={"status_line": ""},
         finding="Its radiances now reach 29 September 2026, so 'The newest processed data are from 29 August 2026' no "
                 "longer holds; a lag of under two weeks does not need the freshness wording, so the line is removed."),
    dict(id="prefire-2",
         source="https://cmr.earthdata.nasa.gov/search/granules.json?short_name=PREFIRE_SAT2_1B-RAD&sort_key=-end_date&page_size=1",
         quote="NASA's catalogue, read 10 October 2026: newest PREFIRE_SAT2_1B-RAD granule "
               "'PREFIRE_SAT2_1B-RAD_R01_P00_20260929121412_12999.nc' ends 2026-09-29T13:48:53Z; newest PREFIRE_SAT2_2B-FLX "
               "granule ends 2026-08-29T01:47:43Z.",
         set={"status": "Operating, extended mission ('through at least September 2026', NASA, 15 Aug 2025). In NASA's catalogue "
                        "on 10 Oct 2026: Level 1B radiances to 2026-09-29 and Level 2B fluxes to 2026-08-29. No "
                        "station-keeping, so altitude is falling from ~531 km after launch. In NASA's 2026 Senior Review for "
                        "FY2027-2029 (results not published)."},
         lines={"status_line": ""},
         finding="As PREFIRE-1: the freshness line is removed."),

    # ── numbers the pages show ───────────────────────────────────────────────────────────────
    dict(id="fy-3f", source="http://www.nsmc.org.cn/nsmc/en/instrument/MERSI-3.html",
         quote="NSMC, MERSI-III: '| Satellite | FY-3F , FY-3H | Number of Channels | 25 | Spatial Resolution | 250m / 1000m | "
               "Swath Width | 2800km'.",
         set={"swath_km": 2800, "sensors[MERSI-III].swath_km": 2800},
         finding="The drawn strip is MERSI-III's: 2,800 km, not 2,900 (MERSI-II's)."),
    dict(id="fy-3h", source="http://www.nsmc.org.cn/nsmc/en/instrument/MERSI-3.html",
         quote="NSMC, MERSI-III: '| Satellite | FY-3F , FY-3H | Number of Channels | 25 | Spatial Resolution | 250m / 1000m | "
               "Swath Width | 2800km'.",
         set={"swath_km": 2800, "sensors[MERSI-III].swath_km": 2800},
         finding="The drawn strip is MERSI-III's: 2,800 km, not 2,900 (MERSI-II's)."),
    dict(id="emit", source="https://lpdaac.usgs.gov/documents/1569/EMITL2ARFL_User_Guide_v1.pdf",
         quote="EMIT L2A Reflectance User Guide (LP DAAC): 'Spatial Resolution Swath Width Map Projection 60 m* 75 km* "
               "Nonorthocorrected, latitude and longitude tagged (WGS-84) ... * Nominal at equator'.",
         set={"swath_km": 75, "sensors[EMIT].swath_km": 75},
         finding="The drawn strip is 75 km, the product guide's nominal swath at the equator, not 72."),
    dict(id="hy-2b", source="http://www.nsoas.org.cn/eng/item/206.html",
         quote="NSOAS, HY-2B scatterometer: 'Frequency: 13.256GHz Bandwidth (1dB): 1MHz Polarization Mode: HH, VV Spatial "
               "resolution: 25km Swath width: H Polarization: 1350km; V Polarization: 1700km'.",
         set={"swath_km": 1350, "sensors[HSCAT].swath_km": 1350,
              "sensors[HSCAT].swath_note": "1350 km in H polarisation (inner beam, seen by both beams); 1700 km in V "
                                           "polarisation (outer beam) (NSOAS)"},
         finding="The drawn strip is 1,350 km, the width both beams cover (as for EOS-06's 1,400 km); the outer beam alone "
                 "spans 1,700 km."),
    dict(id="hy-2c", source="http://www.nsoas.org.cn/eng/item/253.html",
         quote="NSOAS, HY-2C scatterometer: 'Frequency: 13.256GHz Bandwidth (1dB): 1MHz Polarization Mode: HH, VV Spatial "
               "resolution: 25km Swath width: H Polarization: 1350km; V Polarization: 1700km'.",
         set={"swath_km": 1350, "sensors[HSCAT].swath_km": 1350,
              "sensors[HSCAT].swath_note": "1350 km in H polarisation (inner beam, seen by both beams); 1700 km in V "
                                           "polarisation (outer beam) (NSOAS)"},
         finding="As HY-2B: the drawn strip is 1,350 km."),
    dict(id="swarm-c", source="https://earth.esa.int/eogateway/documents/20142/37627/swarm-scalar-mapping.pdf",
         quote="ESA/DTU, 'Mapping of Swarm Magnetic Field Intensity from Alpha to Charlie' (SW-TN-DTU-GS-017, 4 July 2016): "
               "'The Absolute Scalar Magnetometer (ASM) instrument on Swarm Charlie stopped providing measurements on 5th "
               "November 2014 hence the magnetic scalar reference data for the VFM calibration and disturbance model "
               "characterisation are not available from the ASM on Charlie after this date. Consequently an alternative "
               "method for generating scalar reference data for Swarm Charlie has been developed' (5 November 2014).",
         set={"status": "Extended mission, operating: magnetometer Level-1b files run to 2026-09-27 on ESA's Swarm server. ESA "
                        "(10 Jul 2026): 'A mission extension until 2028 has recently been approved, and further extensions "
                        "are being considered'; OSCAR lists end of life as 2026 or later. Swarm A and C are the low pair: "
                        "ESA flight dynamics (2025-10-06) predicted their re-entry in 2027, 2028 or 2034 depending on solar "
                        "activity; ESA then raised both by about 5 km in late July 2026. Swarm C's absolute scalar "
                        "magnetometer stopped providing measurements on 5 November 2014 (ESA/DTU), so its field-strength "
                        "reference is mapped from Swarm A; its vector magnetometer works.",
              "sensors[ASM].note": "Stopped providing measurements on 5 November 2014; scalar reference data for Swarm C are "
                                   "mapped from Swarm A (ESA/DTU, SW-TN-DTU-GS-017)"},
         lines={"status_line": "Its absolute scalar magnetometer stopped on 5 November 2014, so the field-strength reference "
                               "it needs is mapped from Swarm A. ESA raised Swarm A and C by about 5 km in July 2026 to lower "
                               "the risk of their falling out of orbit early."},
         from_extra={"status_line": ["status"]},
         finding="The line now dates the magnetometer's stop and says how its role is covered."),
]

# ── satellites added under the inclusion rule ─────────────────────────────────────────────────
_ELEKTRO_SRC = ["https://electro.ntsomz.ru/electro/electrol3/", "https://electro.ntsomz.ru/electro/about/",
                "https://rg.ru/2026/08/06/roskosmos-sputnik-elektro-l-5-vveli-v-ekspluataciiu.html",
                "ftp://ntsomz.gptl.ru:2121/ELECTRO_L_3/ (the image archive linked from the page; shared login printed there)",
                "https://celestrak.org/satcat/records.php?CATNR=44903", CT.format(44903)]
_ELEKTRO_QUOTE = (
    "Roscosmos via RG (6 August 2026): 'В настоящее время на орбите штатно работают четыре аппарата серии \"Электро-Л\" - № 2, "
    "№ 3, № 4 и № 5.' 'Сейчас в точке 76 градусов восточной долготы одновременно функционируют спутники \"Электро-Л\" № 3 и "
    "№ 5. В дальнейшем может быть принято решение о переводе аппарата № 3 в точку 14,5 градуса западной долготы, где сегодня "
    "продолжает работу \"Электро-Л\" № 2' (No.3 and No.5 both work at 76 E; No.3 may later be moved to 14.5 W, where No.2 "
    "still works). NTs OMZ page for Elektro-L No.3, read 10 October 2026: images every 30 minutes from 09/09/2026 09:30 to "
    "10/09/2026 07:30 (UTC+3 Moscow), 'Скачать (11136x11136px ~5Mb) Скачать (1080x1080px ~150Kb)', 'Архив снимков "
    "(FTP-сервер)'. Its image archive holds folders ELECTRO_L_3/2023 (May, November, December) to 2026/September, whose "
    "newest day is 10 (10 September 2026, last slot 0730). CelesTrak SATCAT: 'ELEKTRO-L 3,2019-095A,44903,PAY,+,CIS,"
    "2019-12-24,TYMSC,,1448.38,0.05,36040,36014'; element set of 2026-10-09T05:39:40 UTC: mean motion 0.99421171, "
    "inclination 0.0524, giving a sub-satellite longitude of about 5.66 W and a westward drift of about 3.07 deg a day, "
    "about 240 km above geostationary height (the 9 October 2026 position).")
ELEKTRO_L_3 = {
    "id": "elektro-l-no-3", "name": "Elektro-L No.3", "aka": [], "norad": 44903, "host": None, "list": "retired",
    "family": "light", "type": "geostationary weather satellite",
    "owner": "Russian Federation: Roscosmos and Roshydromet (OSCAR lists both); built by NPO Lavochkin",
    "operator": "Roscosmos (NTs OMZ, its Earth-remote-sensing operator, publishes imagery) and Roshydromet (SRC Planeta)",
    "launched": "2019-12-24", "stopped": "2026-09-10", "stopped_event": None,
    "status": "Its images stopped on 10 September 2026 (NTs OMZ page and image archive), after Elektro-L No.5 had joined it "
              "at 76 E: Roscosmos said on 6 August 2026 that No.3 and No.5 both work at 76 E and that No.3 may later be "
              "moved to 14.5 W, where Elektro-L No.2 still works. CelesTrak elements of 9 October 2026 put it at about 5.66 "
              "W, drifting west about 3.07 deg a day, about 240 km above geostationary height. No end has been announced.",
    "continuity": ["Elektro-L No.5 (launched 12 February 2026) took up service at 76 E in August 2026 (Roscosmos)."],
    "orbit": {"summary": "drifting west just above geostationary height (on 9 October 2026 at about 5.66 W, about 3.07 deg "
                         "a day)",
              "altitude_km": {"apogee": 36040, "perigee": 36014}, "inclination_deg": 0.05, "period_min": 1448.38,
              "repeat_days": None, "crossing": None, "lon_deg": None,
              "note": "computed from the CelesTrak element set of 2026-10-09T05:39:40 UTC (mean motion 0.99421171): "
                      "sub-satellite longitude about 5.66 W, drift -3.07 deg a day, about 240 km above geostationary height",
              "regime": "geostationary"},
    "end": {"date": None, "kind": "expected", "text": "No end announced; Roscosmos (6 August 2026) may move it to 14.5 W.",
            "declared": None, "source": "https://rg.ru/2026/08/06/roskosmos-sputnik-elektro-l-5-vveli-v-ekspluataciiu.html"},
    "instrument": "MSU-GS, a 10-channel visible/infrared imager; space-weather (GGAK-E) and data-collection payloads",
    "sensors": [{"name": "MSU-GS", "kind": "imager", "bands_or_frequency": "10 channels, 0.57-11.7 µm (3 visible/near-IR, "
                 "7 infrared)", "resolution_m": "1000 (below 5 µm), 4000 (above 5 µm)", "swath_km": None,
                 "coverage": "full disk every 30 min (NTs OMZ image slots)"}],
    "swath_km": None, "offset_km": None, "daylight_only": False, "geostationary": True, "revisit": None,
    "for": "Photographed the whole Earth disc below 76 E every 30 minutes for Russian weather services, until September 2026.",
    "applications": ["weather analysis and forecasting", "sea and ocean conditions", "aviation weather", "climate monitoring",
                     "emergencies"],
    "data": {"portal": "https://electro.ntsomz.ru/electro/electrol3/",
             "terms": "Roscosmos's Earth-monitoring operator NTs OMZ posts full-disc colour images (JPEG, 11136 x 11136 px "
                      "about 5 MB, or 1080 x 1080 px about 150 KB) for direct download with no account, plus an image "
                      "archive on an FTP server whose shared login is printed on the page. No licence text is shown. "
                      "Calibrated multichannel data are not posted there.",
             "policy": "images free to anyone", "registration": "None for website images; the FTP archive uses a shared "
                                                                 "login printed on the site.", "note": None},
    "data_products": [{"product": "Full-disc colour images", "level": "image (not calibrated data)", "format": "JPEG",
                       "typical_size": "about 5 MB at 11136 x 11136 px; about 150 KB at 1080 x 1080 px",
                       "where": "https://electro.ntsomz.ru/electro/electrol3/ and the NTs OMZ FTP archive (2023 to "
                                "10 September 2026)"}],
    "sources": _ELEKTRO_SRC,
    "confidence": {"level": "medium", "note": "Only images (JPEG) are public; calibrated data are not posted."},
    "domains": ["geo"], "decisions": [], "access": "partial",
    "access_quote": "The only downloads on the page are colour JPEG images: 'Скачать (11136x11136px ~5Mb) Скачать "
                    "(1080x1080px ~150Kb)' plus 'Архив снимков (FTP-сервер)', an image archive with a printed shared "
                    "login. No calibrated multichannel data are posted. Only images are free = partial.",
    "access_source": "https://electro.ntsomz.ru/electro/electrol3/",
    "look": None, "tasked": False, "stopped_date": "2026-09-10",
}
ELEKTRO_L_3_LINES = {
    "type_line": "Geostationary weather satellite",
    "owner_line": "Roscosmos and Roshydromet (Russia)",
    "operator_line": "Roscosmos and Roshydromet",
    "for_line": "Photographed the whole Earth disc below 76° E every 30 minutes for Russian weather services, until "
                "September 2026.",
    "uses": ["weather forecasting", "sea and ocean conditions", "aviation weather", "climate monitoring", "emergencies"],
    "status_label": "",
    "status_line": "Elektro-L No.5 joined it at 76° E in August 2026; Roscosmos said it may move Elektro-L No.3 to 14.5° W, "
                   "where Elektro-L No.2 still works.",
    "end_line": "",
    "access_line": "Only full-disc colour pictures, as JPEG files, including an image archive whose shared login is printed "
                   "on the page; the calibrated measurements are not posted.",
    "orbit_line": "Drifting west by about 3° a day, just above geostationary height, about 36,000 km up; on 9 October 2026 "
                  "it was over the equator at about 5.7° W.",
    "from": {"type_line": ["type"], "owner_line": ["owner"], "operator_line": ["operator"], "for_line": ["for"],
             "uses": ["applications", "for"], "status_label": ["status"],
             "status_line": ["status", "continuity", "verification.revision_2026_10_10b"],
             "end_line": ["end.text"], "access_line": ["access", "access_quote", "data.portal", "data.terms"],
             "orbit_line": ["orbit.summary", "orbit.note", "orbit.altitude_km"]},
}

_FM3_SRC = ["https://data.cosmic.ucar.edu/gnss-ro/cosmic2/nrt/level2/",
            "https://space.oscar.wmo.int/satellites/view/cosmic_2",
            "https://www.cosmic.ucar.edu/what-we-do/cosmic-2/data",
            "https://celestrak.org/satcat/records.php?CATNR=44343", CT.format(44343)]
_FM3_QUOTE = (
    "UCAR's open archive of COSMIC-2 profiles (data.cosmic.ucar.edu/gnss-ro/cosmic2/nrt/level2/, daily avnPrf bundles "
    "downloaded without login on 10 October 2026), profiles per satellite (C2E3 is FM3): 2019 day 300: C2E3 896; 2020 day "
    "100: 961; 2025 day 140 (20 May): 1219; day 146 (26 May): 1299; day 147 (27 May 2025): 118, the newest "
    "'avnPrf_C2E3.2025.147.02.11...' (02:11 UTC); none on days 148, 150, 152, 200, 250 and 300 of 2025 or on 30 September "
    "2026, while C2E1, C2E2, C2E4, C2E5 and C2E6 deliver every day. WMO OSCAR (updated 2026-08-27): 'FM3 has been in safe "
    "mode since May 2025 with TGRS off'. CelesTrak SATCAT: 'FORMOSAT 7-3,2019-036E,44343,PAY,+,ROC,2019-06-25,AFETR,,95.33,"
    "24.00,535,534'.")
COSMIC2_FM3 = {
    "id": "cosmic-2-formosat-7-fm3", "name": "COSMIC-2 / FORMOSAT-7 FM3", "aka": [], "norad": 44343, "host": None,
    "list": "retired", "family": "gravity", "type": "GNSS radio-occultation weather satellite (one of six)",
    "owner": "Taiwan (Taiwan Space Agency, TASA, formerly NSPO) and the United States (NOAA, with the US Air Force), jointly",
    "operator": "NOAA and TASA (both listed as lead agencies by CEOS); UCAR's COSMIC Data Analysis and Archive Center "
                "processes the data",
    "launched": "2019-06-25", "stopped": "2025-05-27", "stopped_event": None,
    "status": "No profiles since 02:11 UTC on 27 May 2025 in UCAR's open archive, while the other five COSMIC-2 satellites "
              "deliver data every day; OSCAR: 'FM3 has been in safe mode since May 2025 with TGRS off'. No end has been "
              "announced; it is still in orbit (CelesTrak 534 x 535 km).",
    "continuity": [],
    "orbit": {"summary": "inclined, not sun-synchronous, ~535 km, 24 deg", "altitude_km": {"apogee": 535, "perigee": 534},
              "inclination_deg": 24.0, "period_min": 95.33, "repeat_days": None, "crossing": "drifts (not sun-synchronous)",
              "lon_deg": None, "note": "CelesTrak SATCAT and the element set of 2026-10-09T19:39:37 UTC",
              "regime": "low Earth orbit"},
    "end": {"date": None, "kind": "expected", "text": "No end announced.", "declared": None,
            "source": "https://space.oscar.wmo.int/satellites/view/cosmic_2"},
    "instrument": "TGRS (TriG), a GNSS radio-occultation receiver built by NASA JPL that tracks GPS and GLONASS signals as "
                  "they bend through the atmosphere; also an ion velocity meter and a radio beacon for space weather",
    "sensors": [{"name": "TGRS (TriG GNSS Radio-occultation System)", "kind": "GNSS receiver (radio occultation)",
                 "bands_or_frequency": "GNSS L-band signals (GPS, GLONASS)", "resolution_m": None, "swath_km": None,
                 "note": "off since May 2025 (OSCAR)"},
                {"name": "IVM", "kind": "ion velocity meter (space weather)", "bands_or_frequency": None,
                 "resolution_m": None, "swath_km": None},
                {"name": "RF beacon", "kind": "radio beacon (ionosphere)", "bands_or_frequency": None, "resolution_m": None,
                 "swath_km": None}],
    "swath_km": None, "offset_km": None, "daylight_only": False, "geostationary": False, "revisit": None,
    "for": "Measured temperature and humidity profiles through the atmosphere from how GPS signals bend, and tracked the "
           "ionosphere for space weather, from 2019 to 2025.",
    "applications": ["temperature and humidity profiles for weather forecasts", "tropical weather and cyclones",
                     "ionosphere electron density and space weather", "climate records of the upper atmosphere"],
    "data": {"portal": "https://data.cosmic.ucar.edu/gnss-ro/cosmic2/ (UCAR CDAAC); also Taiwan's TACC",
             "terms": "Openly downloadable (no login needed); UCAR asks users to cite DOI 10.5065/t353-c093",
             "policy": None, "registration": "None needed for the UCAR file server", "note": None},
    "data_products": [{"name": "atmPrf, wetPf2, bfrPrf and avnPrf profile bundles (all six satellites in daily .tar.gz)",
                       "level": "L2", "format": "netCDF / BUFR", "typical_file_size": None,
                       "where": "https://data.cosmic.ucar.edu/gnss-ro/cosmic2/nrt/ and /postProc/ (FM3 files are C2E3)"}],
    "sources": _FM3_SRC,
    "confidence": {"level": "high", "note": "Delivery per satellite counted from the C2En file names in UCAR's avnPrf "
                                            "bundles; C2E3 is FM3, as CelesTrak's 'FORMOSAT 7-3' is."},
    "domains": ["radar_water"], "decisions": [], "access": "open",
    "access_quote": "COSMIC-2 data processed operationally in near real time are published daily by 0200 UTC the following "
                    "day at https://data.cosmic.ucar.edu/gnss-ro/cosmic2/nrt/ (bundles downloaded with no login)",
    "access_source": "https://www.cosmic.ucar.edu/what-we-do/cosmic-2/data",
    "look": None, "tasked": False, "stopped_date": "2025-05-27",
}
COSMIC2_FM3_LINES = {
    "type_line": "Radio-occultation weather satellite, one of six in the COSMIC-2 constellation",
    "owner_line": "Taiwan Space Agency and NOAA, with the US Air Force",
    "operator_line": "NOAA and the Taiwan Space Agency; UCAR processes the data",
    "for_line": "Measured temperature and humidity profiles through the atmosphere from how GPS signals bend, and tracked "
                "the ionosphere for space weather, from 2019 to 2025.",
    "uses": ["temperature and humidity profiles for forecasts", "tropical weather and cyclones", "ionosphere and space "
             "weather", "climate records of the upper atmosphere"],
    "status_label": "",
    "status_line": "In safe mode with its radio-occultation receiver off, while the other five COSMIC-2 satellites still "
                   "deliver data; no end has been announced, and it is still in orbit.",
    "end_line": "",
    "access_line": "",
    "orbit_line": "About 535 km up, in a low orbit tilted 24° to the equator that is not sun-synchronous.",
    "from": {"type_line": ["type", "name"], "owner_line": ["owner"], "operator_line": ["operator"], "for_line": ["for"],
             "uses": ["applications", "for"], "status_label": ["status"], "status_line": ["status"],
             "end_line": ["end"], "access_line": ["access", "access_quote", "data.portal", "data.registration"],
             "orbit_line": ["orbit.summary", "orbit.altitude_km", "orbit.inclination_deg"]},
}

NEW_ENTRIES = [
    (ELEKTRO_L_3, ELEKTRO_L_3_LINES, "https://electro.ntsomz.ru/electro/electrol3/ ; "
     "https://rg.ru/2026/08/06/roskosmos-sputnik-elektro-l-5-vveli-v-ekspluataciiu.html ; " + CT.format(44903), _ELEKTRO_QUOTE,
     "Added to the list of satellites that no longer send data: its images stopped on 10 September 2026, and NTs OMZ "
     "keeps them, with an image archive from 2023, free to download (JPEG images only, so 'Only some data free', as for "
     "Elektro-L No.2 and No.4). No label: its data stopped and no end has been announced; Roscosmos may move it to "
     "14.5° W. Listed, not drawn, as the list of satellites that no longer send data is."),
    (COSMIC2_FM3, COSMIC2_FM3_LINES, "https://data.cosmic.ucar.edu/gnss-ro/cosmic2/nrt/level2/ ; "
     "https://space.oscar.wmo.int/satellites/view/cosmic_2 ; " + CT.format(44343), _FM3_QUOTE,
     "Added to the list of satellites that no longer send data: UCAR's open archive keeps its profiles from 2019 to 27 "
     "May 2025 (access open, no login). No label: in safe mode, with no end announced. Listed, not drawn."),
]
# (name, norad) of the excluded-list entries the new entries replace
UNEXCLUDE = [("Elektro-L No.3", 44903), ("COSMIC-2 / FORMOSAT-7 FM3", None)]
