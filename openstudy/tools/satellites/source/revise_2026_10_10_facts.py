"""Facts re-checked on 2026-10-10 for revise_2026_10_10.py: each with its source and a quote.

FACTS      corrections: `set` changes inventory fields, `lines` replaces reader lines; the quote
           is stored on the entry, so check_reader.py can trace the new lines' dates and numbers.
LOOK       which way each radar and lidar looks, with the source (null: no single side).
TASKED     instruments that record only scenes or target areas they are commanded to.
DAYLIGHT   corrections to daylight_only (the instrument whose strip is drawn).
LINKS      the data link a page shows, where the first link in the portal text is not the
           route that matches the access badge, or is not one a reader can open.
STOPPED    the date data stopped, for retired entries whose `stopped` text does not begin
           with it.
EXCLUDED   stale or duplicate entries removed from the excluded list, with the reason.
"""

AS_OF = "2026-10-02"

CT = "https://celestrak.org/NORAD/elements/gp.php?CATNR={}&FORMAT=json"


def crossing(norad, epoch, raan, inc, node, time):
    return (f"CelesTrak element set, epoch {epoch} UTC: RA_OF_ASC_NODE {raan}, INCLINATION {inc}. The local mean "
            f"solar time of the {node} node from these elements (mean Sun, as in the 2026-10-02 inventory) is "
            f"{time}; the method gives NOAA-21 13:25, its published time.")


def cross_fix(eid, norad, epoch, raan, inc, node, now, line, also=()):
    return dict(id=eid, source=CT.format(norad), quote=crossing(norad, epoch, raan, inc, node, now),
                set={"orbit.crossing_now": f"about {now} {node}ing on {epoch[:10]} (from the CelesTrak element set of that day)"},
                lines={"orbit_line": line}, from_extra={"orbit_line": ["orbit.altitude_km", "orbit.crossing", *also]})


# ── crossing times: "planned X, now about Y" where the two differ by 10 minutes or more ──────────
FACTS = [
    cross_fix("suomi-npp", 37849, "2026-10-09T05:53:07", 222.379, 98.8047, "ascend", "13:38",
              "Sun-synchronous, about 824 km up, crossing the equator heading north: planned 13:25 local time, now about 13:38."),
    cross_fix("sentinel-5p", 42969, "2026-10-07T20:06:31", 222.2058, 98.8021, "ascend", "13:43",
              "Sun-synchronous, about 824 km up, crossing the equator heading north: planned 13:30 local time, now about 13:43."),
    cross_fix("fy-3h", 65815, "2026-10-09T03:00:18", 220.7131, 98.6857, "ascend", "13:32",
              "Sun-synchronous, about 836 km up, crossing the equator heading north: planned 14:00 local time, now about 13:32."),
    cross_fix("fy-3e", 49008, "2026-10-09T06:53:44", 284.4553, 98.7556, "descend", "05:46",
              "Sun-synchronous, about 831 km up, crossing the equator heading south: planned 05:30 local time, now about 05:46."),
    cross_fix("fy-3d", 43010, "2026-10-09T17:43:31", 259.3128, 99.0282, "ascend", "16:04",
              "Sun-synchronous, about 836 km up, crossing the equator heading north: planned 14:00 local time, now about 16:04."),
    cross_fix("gosat-gw", 64694, "2026-10-09T17:38:28", 218.2108, 98.0632, "ascend", "13:19",
              "Sun-synchronous, about 666 km up, crossing the equator heading north: planned 13:30 local time, now about 13:19."),
    cross_fix("dmsp-f18", 35951, "2026-10-09T06:35:00", 262.8734, 98.9187, "descend", "04:20",
              "Sun-synchronous, about 850 km up, and drifting: it now crosses the equator at about 04:20 local time, heading south.",
              also=("orbit.summary",)),
    cross_fix("resourcesat-2", 37387, "2026-10-09T05:59:31", 348.8338, 98.7529, "descend", "10:04",
              "Sun-synchronous, about 817 km up, crossing the equator heading south: planned 10:30 local time, now about 10:04."),
    cross_fix("cbers-4", 40336, "2026-10-09T06:40:22", 335.4535, 98.3412, "descend", "09:10",
              "Sun-synchronous, about 773 km up, crossing the equator heading south: planned 10:30 local time, now about 09:10.",
              also=("orbit.summary",)),
    cross_fix("aqua", 27424, "2026-10-09T06:37:08", 253.9264, 98.4436, "ascend", "15:44",
              "Sun-synchronous but drifting later, now about 686 km up (705 km as built), crossing the equator heading north: planned 13:30 local time, now about 15:44.",
              also=("orbit.summary",)),
    cross_fix("aura", 28376, "2026-10-09T06:13:10", 239.7421, 98.3564, "ascend", "14:47",
              "Sun-synchronous, now about 689 km up, crossing the equator heading north: planned about 13:45 local time, now about 14:47, and drifting later.",
              also=("orbit.summary", "verification.post_review")),
]
LOOK = {}
TASKED = {}
DAYLIGHT = {}
LINKS = {}
STOPPED = {}
_IN = "in the inventory itself, as {}: the excluded list is for satellites left out"
EXCLUDED = [
    ("NOAA-15", 25338, _IN.format("retired")), ("NOAA-18", 28654, _IN.format("retired")),
    ("NOAA-19", 33591, _IN.format("retired")), ("Metop-A", 29499, _IN.format("retired")),
    ("FY-3A", 32958, _IN.format("retired")), ("FY-3B", 37214, _IN.format("retired")),
    ("FY-3C", 39260, _IN.format("retired")), ("DMSP F15", 25991, _IN.format("retired")),
    ("TROPICS-03, -05, -06, -07 (NASA)", [56753, 56442, 56444, 56754], _IN.format("retired")),
    ("Landsat 7", 25682, _IN.format("retired")), ("VENµS", 42901, _IN.format("retired")),
    ("PROBA-V", 39159, _IN.format("retired")), ("Resourcesat-1 (IRS-P6)", 28051, _IN.format("retired")),
    ("CALIPSO", None, _IN.format("retired")), ("CloudSat", None, _IN.format("retired")),
    ("Aeolus", None, _IN.format("retired")),
    ("TROPICS-03, TROPICS-05, TROPICS-06, TROPICS-07, TROPICS Pathfinder", None, _IN.format("retired")),
    ("MethaneSAT", None, _IN.format("retired")), ("Odin", None, _IN.format("retired")),
    ("SORCE", None, _IN.format("retired")), ("LIS on ISS", None, _IN.format("retired")),
    ("Sentinel-1A", None, _IN.format("retired")), ("Sentinel-1B", None, _IN.format("retired")),
    ("ISS COWVR (Compact Ocean Wind Vector Radiometer)", None, _IN.format("retired")),
    ("WSF-M1 (Weather System Follow-on Microwave)", None,
     "stale: WSF-M1 is in the inventory as operating, with its NASA PPS near-real-time data as the free part"),
    ("Arktika-M N1 and N2 (Roshydromet)", None,
     "stale: both are in the inventory as operating, with their JPEG images as the free part"),
    ("HISUI (ISS)", 25544,
     "duplicate of the later HISUI entry, whose independent check found no free access; this one pointed to a "
     "retired entry that the inventory does not have"),
]
NEW_ENTRIES = []

# ── status, height and access facts re-checked on 2026-10-10 ─────────────────────────────────
HYDRO_SRC = ("https://www.esa.int/Applications/Observing_the_Earth/FutureEO/HydroGNSS/HydroGNSS_data_open_for_new_insights_into_Earth_s_water ; "
             "https://www.hydrognss.org/data-products/user-registration/ ; https://www.hydrognss.org/data-products/access-and-tools/")
HYDRO_QUOTE = ("ESA, 31/07/2026: 'The European Space Agency's two-satellite HydroGNSS Scout mission has completed commissioning and "
               "is now in full scientific operations. ... HydroGNSS data are now freely available to users worldwide'; 'the mission "
               "was developed for ESA by Surrey Satellite Technology Ltd (SSTL), which designed, built and now operates the two "
               "satellites.' hydrognss.org: 'Live Service Commences (31/07/2026)'; registration 'using an email address that is "
               "attributable to your institution or company'; 'I agree to the Privacy Notice and ESA Terms & Conditions, and confirm "
               "that: ... I will not share any data received through this programme outside my organisation.' 'Data produced from "
               "the HydroGNSS mission is owned by ESA but is administered by SSTL.'")
for _h in ("hydrognss-1", "hydrognss-2"):
    FACTS.append(dict(
        id=_h, source=HYDRO_SRC, quote=HYDRO_QUOTE,
        set={"list": "operating",
             "status": "In full scientific operations since commissioning ended; ESA released its data on 31 July 2026 "
                       "('HydroGNSS data are now freely available to users worldwide'), through hydrognss.org after registration.",
             "operator": "SSTL, which designed, built and operates the two satellites for ESA",
             "data": {"portal": "https://www.hydrognss.org/data-products/user-registration/ (HydroGNSS data portal: registration, "
                                "then download)",
                      "terms": "ESA Terms & Conditions; registration with an institution or company e-mail; no sharing outside "
                               "the user's organisation",
                      "registration": "Yes: an e-mail address attributable to your institution or company", "policy": None,
                      "note": None},
             "access_quote": "'I agree to the Privacy Notice and ESA Terms & Conditions, and confirm that: ... I will not share any "
                             "data received through this programme outside my organisation.'",
             "access_source": "https://www.hydrognss.org/data-products/user-registration/"},
        lines={"status_label": "operating",
               "status_line": "Commissioning ended, and its data have been public since 31 July 2026.",
               "operator_line": "SSTL, which built it and flies it for ESA",
               "for_line": "Maps soil moisture, flooded land and wetlands, frozen or thawed ground and forest biomass from GPS and "
                           "Galileo signals reflected off the surface; it also measures ocean wind speed and sea-ice extent.",
               "access_line": "Register with an e-mail address of your institution or company and accept ESA's terms; the data "
                              "may not be shared outside your organisation."},
        from_extra={"status_line": ["status"], "access_line": ["access_quote", "data.terms"]}))

FACTS += [
    dict(id="microcarb",
         source="https://cnes.fr/en/projects/microcarb ; https://ceos.org/document_management/Virtual_Constellations/AC-VC/Meetings/AC-VC-22/Presentations/AC-VC_6.8_Deniel-Microcarb.pdf",
         quote="CNES project page: 'Status In operation'. CNES (C. Deniel, CEOS AC-VC, Leiden, 4 June 2026), page 6: 'Q4 2025, "
               "Anomaly with recurrent Ice contamination on detectors which affect transmission & straylight ... => impact on the "
               "CALVAL schedule & release of products to the community'; timeline: 'Partial products / samples release' in Q1 2027 "
               "(the first quarter of 2027), 'Full products release' in Mid 2028. The AERIS portal's visualisation page reads "
               "'Waiting for data'.",
         set={"status": "In operation (CNES), but no data public: an anomaly with recurrent ice contamination on the detectors (Q4 "
                        "2025) delayed calibration and the release of products; CNES plans partial products and samples in Q1 2027 "
                        "and the full products release in mid-2028 (CEOS AC-VC, 4 June 2026)."},
         lines={"status_label": "operating",
                "status_line": "In operation, CNES says, but no data are public yet: ice on its detectors delayed calibration, and "
                               "CNES plans partial products and samples in the first quarter of 2027 and full products in mid-2028."}),
    dict(id="fy-4a",
         source="https://www.nsmc.org.cn/nsmc/en/news/index.html (notice of 2025-01-20) ; https://www.nsmc.org.cn/nsmc/en/operation/status.html ; https://sac347.nsmc.org.cn/nsmc/en/satellite/FY4A.html",
         quote="NSMC, 20 January 2025: 'FY-4A will move to 123.5E from January 21 to February 18, 2025(UTC). FY-4A data transmission "
               "stops and real-time data service unavailable from ground system from 06:00 January 20, 2025(UTC).' NSMC satellite "
               "page: 'End of service 2024-03-05'. NSMC's status page still lists its instruments as 'Operational' at '123.5°E (after "
               "2025-02-18)', but its public catalogue holds FY-4A data only to 19 January 2025 (checked 2026-10-02).",
         set={"list": "retired", "access": "conditions",
              "status": "Backup at 123.5 E. Its data transmission and real-time service stopped at 06:00 UTC on 20 January 2025 for "
                        "its move from 86.5 E (NSMC); NSMC's public catalogue holds FY-4A data only to 19 January 2025. NSMC's "
                        "status page still lists its instruments as operational at 123.5 E, and CMA says FY-4C will replace it."},
         lines={"status_label": "standby",
                "status_line": "A backup since FY-4B took over its main role on 5 March 2024. Its real-time data service stopped for "
                               "its move to 123.5° E in January 2025, and no newer data have reached the public archive, although "
                               "NSMC still lists its instruments as operational.",
                "end_line": "",
                "for_line": "Its public archive holds its cloud images, soundings and lightning maps from before its move in "
                            "January 2025.",
                "access_line": "The account needs real-name checks, which usually take up to 7 working days, and downloads are "
                               "capped at 30 GB a day."},
         from_extra={"status_line": ["status", "end.text"], "for_line": ["applications", "for"],
                     "access_line": ["access_quote", "data.terms"]}),
    dict(id="goes-19", source="https://www.nesdis.noaa.gov/our-satellites/currently-flying/geostationary-satellites",
         quote="NOAA NESDIS: 'GOES satellites orbit 22,236 miles above Earth's equator, at speeds equal to the Earth's rotation.' "
               "22,236 miles is 35,786 km, the nominal geostationary height; CelesTrak's 35,783 to 35,790 km is the current orbit.",
         set={"orbit.altitude_km": 35786, "orbit.altitude_now_km": {"apogee": 35790, "perigee": 35783}},
         lines={"orbit_line": "Fixed over the equator at 75.2° W, 35,786 km up."}),
    dict(id="goes-18", source="https://www.nesdis.noaa.gov/our-satellites/currently-flying/geostationary-satellites",
         quote="NOAA NESDIS: 'GOES satellites orbit 22,236 miles above Earth's equator, at speeds equal to the Earth's rotation.' "
               "22,236 miles is 35,786 km, the nominal geostationary height.",
         set={"orbit.altitude_km": 35786},
         lines={"orbit_line": "Fixed over the equator at 137° W, 35,786 km up."}),
    dict(id="goes-16", source="https://www.ospo.noaa.gov/operations/goes/status.html",
         quote="NOAA OSPO (last updated 3 September 2026): 'Spacecraft Location: 104.7 West (location as of June 2025) "
               "Operational Status: On-Orbit Storage Notes: GOES-16 has replaced GOES-17 and GOES-14 (tandem) as the "
               "\"GOES-BACKUP\" satellite should GOES-18 or -19 need replacement on June 12, 2025.' Instruments shown as "
               "'Functional (Off)'; the magnetometer yellow.",
         lines={"status_label": "standby",
                "status_line": "Replaced by GOES-19 as GOES-East; since June 2025 it has been NOAA's working backup in on-orbit "
                               "storage, ready to replace GOES-18 or GOES-19. Its propulsion and magnetometer work only with "
                               "limitations.",
                "end_line": ""},
         from_extra={"status_line": ["status"]}),
    dict(id="cbers-4a",
         source="https://www.gov.br/inpe/pt-br/programas/cbers/sobre-o-cbers-1/cbers-04a/orbita ; https://www.gov.br/inpe/pt-br/acesso-a-informacao/perguntas-frequentes/cbers ; " + CT.format(44883),
         quote="INPE: 'O CBERS 04A irá operar numa órbita sol-síncrona, recorrente e congelada, com os seguintes parâmetros nominais: "
               "Altitude: 628,6 km' (628.6 km). INPE FAQ: 'Vida útil projetado [anos] 2 3 5' (5 years for CBERS 04A; launched "
               "2019-12-20, so its design life ended in December 2024). CelesTrak element set, epoch 2026-10-09T07:15:30 UTC: "
               "RA_OF_ASC_NODE 349.7754, INCLINATION 98.0089; descending node about 10:07 local mean solar time.",
         set={"orbit.altitude_km": 628.6, "orbit.crossing_now": "about 10:07 descending on 2026-10-09 (from the CelesTrak element set of that day)"},
         lines={"status_line": "Working past its 5-year design life.",
                "orbit_line": "Sun-synchronous, about 629 km up, crossing the equator heading south: planned 10:30 local time, now "
                              "about 10:07."},
         from_extra={"orbit_line": ["orbit.altitude_km", "orbit.crossing"]}),
    dict(id="terra", source="https://terra.nasa.gov/ ; " + CT.format(25994),
         quote="NASA Terra (last updated 9 October 2026): 'Orbital Altitude 693 KM (Updated December 2025)'. CelesTrak element set, "
               "epoch 2026-10-09T07:30:04 UTC: RA_OF_ASC_NODE 327.2624, INCLINATION 97.9328; descending node about 08:37 local "
               "mean solar time.",
         set={"orbit.altitude_km": 693, "orbit.crossing_now": "about 08:37 descending on 2026-10-09 (from the CelesTrak element set of that day)"},
         lines={"orbit_line": "Sun-synchronous but drifting, now about 693 km up (705 km as built), crossing the equator heading "
                              "south: planned 10:30 local time, now about 08:37."},
         from_extra={"orbit_line": ["orbit.summary", "orbit.crossing"]}),
    dict(id="cowvr",
         source="https://cmr.earthdata.nasa.gov/search/granules.json?short_name=COWVR_STPH8_L1_TSDR_V11&sort_key=-end_date&page_size=1",
         quote="Newest granule in every COWVR collection (L1 TSDR and L2 EDR, versions 10.0 and 11, the latter reprocessed on "
               "2026-09-08): 2025-07-27T10:58:45 to 12:03:45 UTC. 28 August 2025 is the end of TEMPEST's record, not COWVR's.",
         lines={"status_label": "",
                "status_line": "No newer data have reached NASA's archive, and no end of the mission has been announced."},
         from_extra={"status_line": ["status"]}),
    dict(id="gedi", source="https://gedi.umd.edu/mission/technology/ ; https://cmr.earthdata.nasa.gov/search/granules.json?short_name=GEDI02_A&sort_key=-end_date&page_size=1",
         quote="GEDI: 'Each of the beams is optically dithered across-track to create a total of 8 ground tracks, with between-track "
               "spacing of ~600 m (~1969 ft), and a total across-track width of 4.2 km (~2.6 mi). ... footprint size averages 25 m'. "
               "So it samples eight lines of 25 m footprints, not a 4.2 km strip. Newest GEDI02_A granule: 2025-07-09T22:30:19Z to "
               "2025-07-10T00:03:08Z.",
         set={"swath_km": None, "tracks": "8 ground tracks about 600 m apart, footprints about 25 m (no continuous swath)"},
         lines={"status_line": "The newest public data are from 10 July 2025; newer observations are due in later releases."},
         from_extra={"status_line": ["status"]}),
    dict(id="wsf-m1", source="https://www.ospo.noaa.gov/data/messages/2026/08/MSG_20260831_2001.html ; https://gpm.nasa.gov/data/news/new-wsf-m1-mwi-nrt-files-available",
         quote="NOAA OSPO, 31 August 2026: 'Date/Time of Initial Impact: August 29, 2026 2219Z ... Date/Time of Expected End: TBD ... "
               "NOAA stopped receiving WSF-M data from FNMOC starting at 2219Z 08/29.' No later OSPO message mentions WSF-M "
               "(checked to 9 October 2026). NASA GPM (19 August 2026): 'Effective August 12, 2026 PPS made available NRT data from "
               "the DOD WSF-M1 MWI instrument.'",
         lines={"status_line": "NASA has offered public near-real-time data since 12 August 2026, but NOAA stopped receiving its "
                               "data on 29 August 2026, and no fix has been announced."},
         from_extra={"status_line": ["status"]}),
]

STOPPED.update({
    "meteosat-7": ("2017-04-04", "verification.note: the 57° climate record runs to 2017-04-04 (last slot 07:00 UTC on 4 April); "
                                 "31 March 2017 is the retirement date"),
    "fy-3b": ("2020-05-31", "end.text: 'global archive ends 2020-05-31'"),
    "proba-v": ("2021-10-31", "stopped: 'experimental phase until 2021-10-31', when its instruments were switched off"),
    "eo-1": ("2017-02", "stopped: 'ALI and Hyperion data stopped being added to the archive by the end of February 2017'"),
    "fy-4a": ("2025-01-19", "NSMC notice of 2025-01-20: data transmission stopped at 06:00 UTC on 20 January 2025; the public "
                            "catalogue holds data to 19 January 2025"),
    "cowvr": ("2025-07-27", "CMR: newest COWVR granule 2025-07-27T10:58:45 to 12:03:45 UTC"),
})

# ── instruments that record only what they are commanded to ──────────────────────────────────
TASKED.update({
    "prisma": (True, "inventory `revisit` (ASI, CEOS): 'images are acquired on request, within latitudes 70 S to 70 N'"),
    "enmap": (True, "inventory: data through 'https://planning.enmap.org (registration, tasking)'; enmap.org: revisit '4 days by "
                    "pointing up to 30 degrees off nadir'"),
    "phisat-2": (True, "inventory `revisit`: 'tasked; images of about 20 x 20 km collected over about 15 orbits a day'"),
    "tanager-1": (True, "https://investors.planet.com/news/news-details/2025/Planet-Announces-General-Availability-of-Tanager-Data-"
                        "Products-Anniversary-of-the-Satellites-First-Light-Imagery/default.aspx (23 September 2025): 'Tanager-1 is "
                        "now available to task core imagery products such as radiance and surface reflectance'"),
    "emit": (True, "https://earth.jpl.nasa.gov/emit/instrument/operations: 'The Operations team will send commands to EMIT to "
                   "measure portions of the Earth below the ISS that are EMIT targets.'"),
    "ecostress": (True, "https://ecostress.jpl.nasa.gov/mission: targets 'CONUS, twelve 1,000 x1,000 km key climate zones and "
                        "twenty-five Fluxnet sites for all opportunities'; 'On average 1 hour of science data per day'"),
})

# ── the drawn strip of Sentinel-3 is OLCI's 1,270 km, which needs daylight ───────────────────
_OLCI = ("https://sentiwiki.copernicus.eu/web/s3-olci-instrument: 'OLCI is designed to acquire data over the Earth whenever "
         "illumination conditions are suitable'; its 'field of view around nadir covers a swath width of 1 270 km' (the strip "
         "drawn). SLSTR also observes at night, on its own swath.")
DAYLIGHT.update({"sentinel-3a": (True, _OLCI), "sentinel-3b": (True, _OLCI), "sentinel-3c": (True, _OLCI)})

# ── data links a reader can open ─────────────────────────────────────────────────────────────
LINKS.update({
    "sage-iii-iss": ({"url": "https://www.earthdata.nasa.gov/data/catalog/larc-cloud-g3bssp-6", "label": "NASA Earthdata: SAGE III/ISS"},
                     "the portal text gives only a doi.org address; NASA's catalogue page for the solar-event profiles "
                     "(g3bssp version 6) answers HTTP 200 (2026-10-10)"),
    "prefire-1": ({"url": "https://www.earthdata.nasa.gov/data/catalog/larc-cloud-prefire-sat1-1b-rad-r01", "label": "NASA Earthdata: PREFIRE"},
                  "https://asdc.larc.nasa.gov/project/PREFIRE now redirects to a 404 page (2026-10-10); NASA's catalogue page "
                  "for PREFIRE-1 radiances (PREFIRE_SAT1_1B-RAD R01) answers HTTP 200"),
    "prefire-2": ({"url": "https://www.earthdata.nasa.gov/data/catalog/larc-cloud-prefire-sat2-1b-rad-r01", "label": "NASA Earthdata: PREFIRE"},
                  "https://asdc.larc.nasa.gov/project/PREFIRE now redirects to a 404 page (2026-10-10); NASA's catalogue page "
                  "for PREFIRE-2 radiances (PREFIRE_SAT2_1B-RAD R01) answers HTTP 200"),
})

# ── Arktika-M No.2: right catalogue number, but no element set to draw it by ───────────────────
FACTS.append(dict(
    id="arktika-m-no-2",
    source="https://celestrak.org/satcat/records.php?CATNR=58584&FORMAT=json ; " + CT.format(58584),
    quote="CelesTrak SATCAT, 2026-10-10: 'OBJECT_NAME ARKTIKA-M 2, OBJECT_ID 2023-198A, NORAD_CAT_ID 58584, OPS_STATUS_CODE +, "
          "LAUNCH_DATE 2023-12-16, PERIOD 717.87, INCLINATION 63.21, APOGEE 38509, PERIGEE 1850', so 58584 is the right number. "
          "The element-set query for 58584 answers HTTP 404, 'No GP data found', as the daily refresh has logged every day; it is "
          "in none of CelesTrak's groups, including 'active'. (Arktika-M No.1, 47719, does have elements: epoch "
          "2026-10-09T03:11:15 UTC.)",
    set={"orbit.no_elements": {"checked": "2026-10-10", "source": CT.format(58584), "answer": "HTTP 404 'No GP data found'"}}))

# ── which way each radar and lidar looks ─────────────────────────────────────────────────────
_S1 = ("https://sentiwiki.copernicus.eu/web/s1-products: 'The Sentinel-1 C-band radar antenna beam illuminates the ground to "
       "the right side of the satellite.' Sentinel-1 Product Definition S1-RS-MDA-52-7440, Table 3-1: 'Look direction Right'")
_ALT = ("ESA/CNES Radar Altimetry Tutorial (2018), https://eo4society.esa.int/wp-content/uploads/2025/01/Radar_Altimetry_Tutorial.pdf: "
        "a radar altimeter 'takes measurements only at the nadir'")
_ERS = ("https://earth.esa.int/eogateway/instruments/sar-ers/description: 'In Image Mode, the SAR obtained strips of "
        "high-resolution imagery, 100 km in width, to the right of the satellite track.'")
LOOK.update({
    "biomass": ("left", "https://earth.esa.int/eogateway/missions/biomass/description: 'The SAR will operate in a standard "
                        "stripmap left-looking imaging geometry.'"),
    "nisar": ("left", "https://nisar.jpl.nasa.gov/mission/quick-facts/: 'Look Direction: Left (south)'; "
                      "https://nisar-docs.asf.alaska.edu/nisar-intro: 'NISAR is a left-looking mission'"),
    "sentinel-1a": ("right", _S1), "sentinel-1b": ("right", _S1), "sentinel-1c": ("right", _S1), "sentinel-1d": ("right", _S1),
    "alos": ("right", "https://global.jaxa.jp/press/2014/05/20140526_daichi2.html: '...compared to the PALSAR, which could only "
                      "view from its right side'"),
    "ers-1": ("right", _ERS), "ers-2": ("right", _ERS),
    "envisat": ("right", "https://earth.esa.int/eogateway/instruments/asar/description: ASAR 'was able to image a strip of ground "
                         "to the right side of the flight path'"),
    "radarsat-1": ("right", "https://asf.alaska.edu/wp-content/uploads/2019/03/ramp_description.pdf: 'RADARSAT-1 can be "
                            "maneuvered in orbit to rotate the normally right-looking SAR to a left-looking mode' (left only for "
                            "the 1997 and 2000 Antarctic Mapping Missions)"),
    "seasat": ("right", "https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/seasat-1: 'Look Direction Right'; "
                        "NSSDCA: 'looked to the starboard side of the subsatellite track'"),
    "swot": ("both", "https://podaac.jpl.nasa.gov/dataset/SWOT_L2_LR_SSH_Basic_D: 'the full KaRIn swath width, which spans "
                     "10-60km on each side of the nadir track'"),
    "aeolus": ("right", "https://earth.esa.int/eogateway/instruments/aladin: 'aimed 35° from nadir and 90° to the satellite "
                        "track (on the side away from the Sun)'; with its ascending node at 18:00 (ESA SP-1311) and a "
                        "target-to-satellite azimuth of about 270° on ascending passes (Krisch et al., AMT 15:3465, 2022), the "
                        "night side is to the right of its track"),
    "gpm-core-observatory": ("down", "JAXA GPM Data Utilization Handbook v6.0 (2026): '±17.04 degrees scanning capability (49 "
                                     "beams) for KuPR'; the DPR ATBD: 'the cross-track scan from -18° to +18° with respect to nadir'"),
    "trmm": ("down", "https://www.eorc.jaxa.jp/TRMM/document/pr_manual/pr_manual_v6.pdf: 'PR antenna beam scans in the "
                     "cross-track direction over ±17°'"),
    "fy-3g": ("down", "Yang et al., AMT 18:4249 (2025), with NSMC: PMR has 'a cross-track scanning mechanism ... ground swath width "
                      "of 303 km'; WMO OSCAR: 'Across track scan +/- 20.3 deg'"),
    "cloudsat": ("down", "https://science.nasa.gov/mission/cloudsat/: 'a nadir-pointing 94 GHz (W-band) radar'"),
    "jason-3": ("down", "Jason-3 Products Handbook (2021): Poseidon-3B is 'located on the nadir face of the satellite'; " + _ALT),
    "ostm-jason-2": ("down", "Jason-2 Products Handbook (2017): Poseidon-3 is 'located on the nadir face of the satellite'"),
    "jason-1": ("down", "https://podaac.jpl.nasa.gov/JASON1: 'Poseidon-2, is a nadir-looking dual-frequency radar altimeter'"),
    "topex-poseidon": ("down", "NSSDCA 1992-052A-01: 'The ALT field-of-view at nadir was 3 degrees'; " + _ALT),
    "sentinel-6-michael-freilich": ("down", "https://sentinels.copernicus.eu/missions/sentinel-6/instrument-payload: 'This "
                                            "nadir-pointing dual-frequency SAR altimeter'"),
    "sentinel-6b": ("down", "https://sentinels.copernicus.eu/missions/sentinel-6/instrument-payload: 'This nadir-pointing "
                            "dual-frequency SAR altimeter'"),
    "saral": ("down", "SARAL/AltiKa Products Handbook (CNES, 2021): the altimeter is 'directed toward nadir of the satellite'"),
    "cryosat-2": ("down", "CryoSat Baseline-D Product Handbook (ESA, 2019): 'the real beam direction is along the nadir direction'"),
    "icesat-2": ("down", "https://icesat-2.gsfc.nasa.gov/science/specs: it measures along its reference ground track; 'over land "
                         "the satellite will point slightly off the RGT to measure more of Earth's forests'"),
    "gedi": ("down", "https://gedi.umd.edu/instrument/instrument-overview/: 'GEDI minimizes its off-nadir pointing to be less than "
                     "about 6°'"),
    "calipso": ("down", "NASA ASDC CALIOP Level 1B quality summary: '0.3 degrees off-nadir (along track in the forward direction)', "
                        "3.0 degrees from 28 November 2007"),
    "earthcare": ("down", "https://earth.esa.int/eogateway/instruments/atlid: ATLID points 'close to the nadir (3 degree shift along "
                          "the satellite track)'; Wehr et al., AMT 16:3581 (2023): 'The CPR is nadir pointing'"),
})

# ── Biomass: one sub-swath, not the span of all three ────────────────────────────────────────
FACTS.append(dict(
    id="biomass",
    source="https://earth.esa.int/eogateway/missions/biomass/description ; https://earth.esa.int/eogateway/documents/d/earth-online/biomass-product-definition",
    quote="ESA: 'The satellite will roll in orbit, enabling access to three swaths.' 'Swath 1: From 23° to 27.79° / Swath 2: From "
          "27.06° to 31.18° / Swath 3: From 30.49° to 33.90° ... These ranges result in an overlap of about 10 km.' BIOMASS "
          "Product Performance Description (BIO-BPS-PPD-ARE-010083, 2024): 'Ground Range Coverage [km] 44 km - 67 km (latitude "
          "dependent)'. At 666 km up these incidence angles put swath 2 about 304 to 359 km from the track (about 55 km wide); "
          "all three together span about 254 to 397 km, which the old 255-395 km offset described.",
    set={"offset_km": [304, 359], "swath_km": 55,
         "offset_note": "one sub-swath (swath 2 of 3, incidence 27.06° to 31.18°); the satellite rolls between three swaths that "
                        "together span about 254 to 397 km from the track"}))

# ── the inclusion rule applied to the borderline cases (README.md, "Which satellites are listed") ──
_RULE = "Left out under the inclusion rule of 2026-10-10: "
EXCLUDED_REASON = {
    ("ICEYE constellation", None): _RULE + "the open set is a curated selection of example scenes chosen by ICEYE (registry: "
        "'a curated selection of SAR imagery', 'New data is added frequently'; CC BY 4.0, no account), not an archive of the "
        "satellites' data. Owner's decision whether a growing curated set should count.",
    ("Capella constellation", None): _RULE + "Capella's open data are 'sample datasets' added quarterly (registry: 'New data is "
        "added quarterly'; CC BY 4.0, no account on AWS), not an archive of the satellites' data. Owner's decision whether a "
        "growing curated set should count.",
    ("Umbra constellation", None): _RULE + "the Open Data Program covers sites Umbra chooses (umbra.space: 'Time-series SAR data. "
        "Updated frequently. ... No sign-up required'; CC BY 4.0), a curated set; its additions fell to 0 in August and 3 in "
        "September 2026. Owner's decision whether a growing curated set should count.",
    ("Vantor (formerly Maxar): WorldView and Legion satellites", None): _RULE + "the Open Data Program releases imagery only for "
        "single disaster activations (registry vantor-open-data: 'New data is released in response to activations'; CC BY-NC "
        "4.0, no account). Owner's decision: the programme itself is ongoing.",
    ("Satellogic NewSat constellation", None): _RULE + "EarthView is a one-off set captured between 1 July and 30 December 2022 "
        "and published in February 2025; nothing newer has been added.",
    ("ALOS-4 (DAICHI-4)", None): _RULE + "only single-event disaster releases and samples so far.",
    ("TerraSAR-X", None): _RULE + "the free TanDEM-X 90 m elevation model is a one-off product, for scientific use only.",
    ("TanDEM-X", None): _RULE + "the free TanDEM-X 90 m elevation model is a one-off product, for scientific use only.",
}

# ── access, re-checked against each route's own terms ─────────────────────────────────────────
_AVISO_LIC = ("AVISO License Agreement, Issue 20 (effective 10 August 2026), "
              "https://www.aviso.altimetry.fr/fileadmin/documents/data/License_Aviso.pdf, section 3.2: 'You must not Share the "
              "Licensed Material, in its original, unmodified form, through any operational platform intended for onward mass "
              "distribution — including but not limited to a web portal, public API, or cloud data infrastructure — without prior "
              "written authorization from CNES.'")
FACTS += [
    dict(id="jason-3",
         source="https://www.ncei.noaa.gov/data/oceans/jason3/ ; https://www.ncei.noaa.gov/archive/accession/0122595 ; "
                "https://podaac.jpl.nasa.gov/CitingPODAAC ; https://www-cdn.eumetsat.int/files/2026-01/45173%20-%20Data_Policy.pdf",
         quote="NOAA NCEI's Jason-3 directory answers without an account (a cycle-703 GDR file downloaded anonymously, "
               "2026-10-10); NCEI: 'In most cases, electronic downloads of the data are free.' NASA PO.DAAC: 'Data hosted by the "
               "PO.DAAC is openly shared, without restriction'. EUMETSAT Data Policy (amended 25 November 2025), Art. 18: 'All "
               "Jason-3 data and products are Core Data and Products'; Art. 5.1: 'granted to all users world-wide on a Free and "
               "Unrestricted basis under a CC-BY-4.0 licence'. Only CNES's AVISO+ copy adds a condition: " + _AVISO_LIC,
         set={"access": "open",
              "data.portal": "NOAA NCEI https://www.ncei.noaa.gov/data/oceans/jason3/ (no account); NASA PO.DAAC "
                             "https://podaac.jpl.nasa.gov (near-real-time, Earthdata Login); EUMETSAT (CC BY 4.0); AVISO+ "
                             "https://www.aviso.altimetry.fr (CNES, account and licence)",
              "access_quote": "NCEI: 'In most cases, electronic downloads of the data are free.' (anonymous download confirmed "
                              "2026-10-10)",
              "access_source": "https://www.ncei.noaa.gov/data/oceans/jason3/"},
         lines={"access_line": "NOAA NCEI's archive; also from NASA PO.DAAC with a NASA Earthdata login, and from CNES's AVISO+ "
                               "with an account."}),
    dict(id="saral",
         source="https://www.aviso.altimetry.fr/en/data/data-access/aviso-cnes-data-center.html ; "
                "https://www.earthdata.nasa.gov/data/alerts-outages/data-discontinuation-retirement-altika-saral-l2-ost-xogdr-collection ; "
                "https://www.mosdac.gov.in/data-access-policy",
         quote="AVISO+: 'For registered users, this interface allows ordering… SARAL/AltiKa…' " + _AVISO_LIC + " NASA, 27 July "
               "2026: 'The SARAL Near-Real-Time ... (ALTIKA_SARAL_L2_OST_XOGDR) dataset has been discontinued… Please visit AVISO "
               "to access the official SARAL data products.' ISRO MOSDAC: 'Users are not allowed to resell/redistribute products "
               "downloaded or acquired from MOSDAC.'",
         set={"access": "conditions", "access_quote": "AVISO+ registration, and " + _AVISO_LIC,
              "access_source": "https://www.aviso.altimetry.fr/fileadmin/documents/data/License_Aviso.pdf"},
         lines={"access_line": "With an account at CNES's AVISO+, whose licence bars passing on the original files through web "
                               "portals or other mass-distribution platforms without CNES's permission; ISRO's MOSDAC also has "
                               "it, for registered users who do not pass it on."}),
    dict(id="cfosat",
         source="https://www.aviso.altimetry.fr/en/data/products/wind/wave-products/wave-wind-cfosat-products.html",
         quote="AVISO+: 'Condition of access : The use of CFOSAT wave / wind product is described in the licence agreement'; "
               "'registration: please fill the form… the access will be opened after validation by the Service Desk'; 'All the "
               "publications and communications based on CFOSAT data have to be forwarded to CNSA and CNES'. " + _AVISO_LIC +
               " EUMETSAT's SWIM Level 2 nadir BUFR (wave height and wind only) is 'Free and unrestricted - CC-BY-4.0'.",
         set={"access": "conditions",
              "access_quote": "AVISO+: 'Condition of access : The use of CFOSAT wave / wind product is described in the licence "
                              "agreement'; access 'opened after validation by the Service Desk'; publications 'have to be "
                              "forwarded to CNSA and CNES'."},
         lines={"access_line": "With an account at CNES's AVISO+, opened after its service desk approves you; the licence bars "
                               "passing on the original files through web portals or other mass-distribution platforms, and "
                               "publications must be sent to CNSA and CNES."}),
    dict(id="triton", source="https://tacc.cwa.gov.tw/v2/en/triton_download.html",
         quote="TACC: '1. Users are required to register prior to downloading the Data and Products of TRITON. 2. Users are "
               "prohibited from modifying or redistributing the Data and Products. 3. ... must cite the database source and "
               "acknowledge the Taiwan Space Agency (TASA) TRITON Project. ... 5. TASA reserves the right to approve or reject user "
               "applications at its discretion.' '*Starting from July 1, 2024, one month of data will be added on the 1st of each "
               "month.' Neither TACC's English nor its Chinese pages say the data are free or mention a fee.",
         set={"free_unstated": "TACC's terms neither say the data are free nor mention a fee (checked 2026-10-10)"},
         lines={"status_line": "One month of data is added on the 1st of each month.",
                "access_line": "Register with Taiwan's TACC data centre, which neither says the data are free nor mentions a fee; "
                               "the Taiwan Space Agency can refuse an application, and the data may not be modified or passed on."}),
]
_MUST = ("https://mss.must.edu.mo/data.html: 'In accordance with MSS-1 Data Policy, all MSS-1 Level 2 and Level 3 products are "
         "freely accessible to all users via anonymous access.' In practice downloads need a CAS login with 'Real Name (*)', "
         "'Email (*)' and 'Organization name (*)'. https://mss.must.edu.mo/update.html: 'Without authorization from the Macau "
         "University of Science and Technology, scientific data obtained shall not be provided to any third party'; 'professional "
         "users can get the previous month's data at the end of each month'.")
for _m in ("mss-1a", "mss-1b"):
    FACTS.append(dict(id=_m, source="https://mss.must.edu.mo/data.html ; https://mss.must.edu.mo/update.html", quote=_MUST,
                      lines={"access_line": "MUST's data policy calls its Level 2 and 3 products freely accessible to all, but "
                                            "downloads need a real-name account, the data may not be passed to anyone else "
                                            "without MUST's permission, and each month's data come out at the end of the "
                                            "following month."}))

FACTS += [
    dict(id="cloudsat", source="https://www.cloudsat.cira.colostate.edu/ ; https://cmr.earthdata.nasa.gov/search/collections.json?keyword=CloudSat",
         quote="The CloudSat Data Processing Center at CIRA still serves the data (site and THREDDS answer HTTP 200 on 2026-10-10; "
               "THREDDS banner: 'This site/service is leaving soon'). NASA's catalogue has no CloudSat radar collection yet (no "
               "1B-CPR or 2B-GEOPROF), only matchups made with other sensors.",
         lines={"access_line": "Ordering needs an account at the CloudSat Data Processing Center, whose archive is due to move "
                               "to NASA Earthdata."}),
]
LINES_ONLY = {
    "swot": "With a NASA Earthdata login, or with an account at CNES's AVISO+.",
    "topex-poseidon": "With a NASA Earthdata login, or with an account at CNES's AVISO+, whose licence bars passing on the "
                      "original files through web portals or other mass-distribution platforms without CNES's permission.",
    "jason-1": "With a NASA Earthdata login, or with an account at CNES's AVISO+, whose licence bars passing on the original files "
               "through web portals or other mass-distribution platforms without CNES's permission.",
}
for _id, _line in LINES_ONLY.items():
    FACTS.append(dict(id=_id, source="https://www.aviso.altimetry.fr/fileadmin/documents/data/License_Aviso.pdf ; "
                                     "https://podaac.jpl.nasa.gov/CitingPODAAC",
                      quote="NASA PO.DAAC: 'Data hosted by the PO.DAAC is openly shared, without restriction'. " + _AVISO_LIC,
                      lines={"access_line": _line}))

# ── owners: CEOS's mission agencies, not "European Union" ─────────────────────────────────────
_CEOS = "https://database.eohandbook.com/database/missionsummary.aspx?missionID={}"
def _owner(eid, mid, agencies, line):
    return dict(id=eid, source=_CEOS.format(mid),
                quote=f"CEOS database, Mission Agencies: '{agencies}' (lead agency first; COM is the European Commission, a "
                      "cooperating agency).",
                set={"owner": line + " (CEOS mission agencies: " + agencies + ")"},
                lines={"owner_line": line})
_EC = "ESA and the European Commission (Copernicus programme)"
_EC3 = "ESA, the European Commission and EUMETSAT (Copernicus programme)"
FACTS += [
    _owner("sentinel-1a", 575, "ESA, COM", _EC), _owner("sentinel-1c", 577, "ESA, COM", _EC),
    _owner("sentinel-1d", 814, "ESA, COM", _EC),
    _owner("sentinel-2a", 552, "ESA, COM", _EC), _owner("sentinel-2b", 553, "ESA, COM", _EC),
    _owner("sentinel-2c", 578, "ESA, COM", _EC),
    _owner("sentinel-5p", 581, "ESA, COM, NLSA",
           "ESA and the European Commission (Copernicus programme), with the Netherlands Space Agency"),
    _owner("sentinel-3a", 554, "ESA, COM, EUMETSAT", _EC3), _owner("sentinel-3b", 555, "ESA, COM, EUMETSAT", _EC3),
    _owner("sentinel-3c", 579, "ESA, COM, EUMETSAT", _EC3),
    _owner("copernicus-sentinel-4", 639, "ESA, COM, EUMETSAT", _EC3),
    _owner("sentinel-5a", 641, "ESA, COM, EUMETSAT", _EC3),
    _owner("sentinel-6-michael-freilich", 769, "EUMETSAT, COM, ESA, NASA, NOAA",
           "EUMETSAT, with the European Commission (Copernicus programme), ESA, NASA and NOAA"),
    _owner("sentinel-6b", 770, "EUMETSAT, COM, ESA, NASA, NOAA",
           "EUMETSAT, with the European Commission (Copernicus programme), ESA, NASA and NOAA"),
]
# Sentinel-1B: the same mission as 1A, 1C and 1D, whose CEOS pages all give 'ESA, COM'; its own page was not re-read.
FACTS.append(dict(id="sentinel-1b", source=_CEOS.format(575) + " (Sentinel-1A; the same mission)",
                  quote="CEOS database, Mission Agencies for Sentinel-1A, -1C and -1D: 'ESA, COM' (ESA lead, the European "
                        "Commission cooperating). ESA, 3 August 2022: 'ESA and the European Commission announce that it is the "
                        "end of the mission for Sentinel-1B.'",
                  set={"owner": _EC + " (CEOS mission agencies of the Sentinel-1 mission: ESA, COM)"},
                  lines={"owner_line": _EC}))

LINKS.update({
    "jason-3": ({"url": "https://www.ncei.noaa.gov/data/oceans/jason3/", "label": "NOAA NCEI: Jason-3"},
                "the no-account route that sets its badge (anonymous download confirmed 2026-10-10)"),
    "grace-fo-1": ({"url": "https://isdc.gfz.de/grace-fo-isdc/", "label": "GFZ ISDC: GRACE-FO"},
                   "the no-account route that sets its badge: files at https://isdc-data.gfz.de/grace-fo/ download without a "
                   "login (2026-10-10); the old isdc.gfz-potsdam.de address redirects here"),
    "grace-fo-2": ({"url": "https://isdc.gfz.de/grace-fo-isdc/", "label": "GFZ ISDC: GRACE-FO"},
                   "the no-account route that sets its badge: files at https://isdc-data.gfz.de/grace-fo/ download without a "
                   "login (2026-10-10); the old isdc.gfz-potsdam.de address redirects here"),
    "enmap": ({"url": "https://www.enmap.org/data_access/", "label": "EnMAP data access"},
              "https://planning.enmap.org now redirects to the EnMAP home page (2026-10-10); the data-access page answers HTTP 200"),
    "prisma": ({"url": "https://www.asi.it/en/earth-science/prisma/", "label": "ASI: PRISMA"},
               "https://prisma.asi.it loops between redirects without cookies and ends at a login page (2026-10-10)"),
    "wsf-m1": ({"url": "https://gpm.nasa.gov/data/sources/pps-research", "label": "NASA Precipitation Processing System"},
               "the PPS file server answers HTTP 401 until you register; this page explains registration (HTTP 200, 2026-10-10)"),
    "swot": ({"url": "https://podaac.jpl.nasa.gov/SWOT", "label": "NASA PO.DAAC: SWOT"}, "answers HTTP 200 (2026-10-10)"),
    "cloudsat": ({"url": "https://www.cloudsat.cira.colostate.edu/", "label": "CloudSat Data Processing Center"},
                 "still serving on 2026-10-10; NASA's catalogue has no CloudSat radar collection yet"),
})

# ── satellites added under the inclusion rule: an ongoing operator archive with stated free terms ──
_NOW = "2026-10-10T00:00:00Z"
_A2_SRC = ["https://celestrak.org/satcat/records.php?NAME=ALOS-2&FORMAT=json",
           "https://www.eorc.jaxa.jp/ALOS-2/en/about/overview.htm",
           "https://www.eorc.jaxa.jp/ALOS-2/en/about/palsar2.htm",
           "https://global.jaxa.jp/projects/sat/alos2/index.html",
           "https://www.eorc.jaxa.jp/ALOS/en/alos-2/pdf/ALOS-2_Basic_Observation_Scenario(4th+Edition_verA)_20260319.pdf",
           "https://www.eorc.jaxa.jp/ALOS-2/en/obs/scenario/ALOS-2_Basic_Observation_Scenario(3rd%20Edition_verE)_20200831.pdf",
           "https://www.eorc.jaxa.jp/ALOS/en/dataset/palsar2_l22_e.htm",
           "https://registry.opendata.aws/jaxa-alos-palsar2-scansar/",
           "https://www.eorc.jaxa.jp/ALOS/en/dataset/fnf_e.htm",
           "https://gportal.jaxa.jp/gpr/notice/notice/view/1481",
           "https://www.gportal.jaxa.jp/gpr/index/eula?lang=en",
           "https://www.eorc.jaxa.jp/ALOS/en/inquiry/faq_e.htm",
           CT.format(39766)]
ALOS2 = {
    "id": "alos-2", "name": "ALOS-2", "aka": ["DAICHI-2"], "norad": 39766, "host": None, "list": "operating",
    "family": "radar", "type": "L-band radar imaging satellite (PALSAR-2), able to look right or left",
    "owner": "JAXA (Japan)", "operator": "JAXA", "launched": "2014-05-24", "stopped": None, "stopped_event": None,
    "status": "In operation in its late phase: JAXA's project page gives 'Latter Phase In Operation', and its Basic Observation "
              "Scenario (4th edition, 19 March 2026) says 'The late phase of ALOS-2 operation has entered a new phase, operating "
              "with ALOS-4 in parallel'. Its free ScanSAR Level 2.2 releases resumed after G-Portal maintenance in August 2026 "
              "(notice 1481: new data acquired on or after 1 July 2026 made available after maintenance completed on 17 August).",
    "continuity": [],
    "orbit": {"summary": "sun-synchronous sub-recurrent orbit 628 km above the equator, 97.9 deg, 12:00 +/-15 min at the "
                         "descending node, 14-day revisit (JAXA)",
              "altitude_km": 628, "inclination_deg": 97.9, "period_min": 97.33, "repeat_days": 14,
              "crossing": "12:00 descending (JAXA: '12:00±15min at descending node'); 12:00 on 2026-10-09 from the CelesTrak "
                          "element set (RA_OF_ASC_NODE 17.8317)",
              "lon_deg": None, "note": "period from the CelesTrak element set of 2026-10-09", "regime": "sun-synchronous"},
    "end": {"date": None, "kind": "design life",
            "text": "JAXA: 'Life time | 5years (target: 7years)'; launched 2014-05-24, so past both. No end date announced.",
            "declared": None, "source": "https://www.eorc.jaxa.jp/ALOS-2/en/about/overview.htm"},
    "instrument": "PALSAR-2, an L-band synthetic aperture radar with 'a right-and-left looking function' (JAXA)",
    "sensors": [{"name": "PALSAR-2", "kind": "SAR", "bands_or_frequency": "L band",
                 "resolution_m": "ScanSAR 100 m; free Level 2.2 product 25 m pixels",
                 "swath_km": "ScanSAR Normal 350 (5 scans); ScanSAR Wide 490 (7 scans) (JAXA)"}],
    "swath_km": 350, "offset_km": [204, 554],
    "offset_note": "ScanSAR beam W2, incidence 19.7° to 45.3° (JAXA Basic Observation Scenario, 3rd edition), 350 km wide, at "
                   "628 km; its global ScanSAR observations are coded 'W2(2)R' (right-looking) in the 4th edition",
    "look": "right",
    "look_source": "https://www.eorc.jaxa.jp/ALOS-2/en/about/palsar2.htm: 'giving ALOS-2 a right-and-left looking function'; "
                   "Basic Observation Scenario, 4th edition (2026): global descending ScanSAR rows 'W2(2)R', legend 'Beam "
                   "direction（R：Right、L：Left）'; left-looking over Antarctica and, from April 2026, over Japan",
    "daylight_only": False, "tasked": False, "geostationary": False, "revisit": "14 days (JAXA)",
    "for": "Its L-band radar sees through cloud and into forests, to map disaster damage, tropical forests, farmland and ground "
           "movement.",
    "applications": ["disaster damage mapping", "tropical forests and carbon", "farmland", "ground deformation",
                     "wetlands and deforestation", "polar ice"],
    "data": {"portal": "JAXA EORC, PALSAR-2 ScanSAR Level 2.2 https://www.eorc.jaxa.jp/ALOS/en/dataset/palsar2_l22_e.htm "
                       "(distributed through G-Portal, Google Earth Engine, AWS and ASF); yearly 25 m global mosaics "
                       "https://www.eorc.jaxa.jp/ALOS/en/dataset/fnf_e.htm",
             "terms": "Level 2.2: 'Anyone can use this data free of charge, subject to the terms of use for each platform'. AWS "
                      "registry (JAXA): 'The 25 m PALSAR-2 ScanSAR is normalized backscatter data of PALSAR-2 broad area "
                      "observation mode with observation width of 350 km', updated 'Every month after 42 days observed'. New "
                      "G-Portal terms: free 'for commercial purposes' too, but 'Users are required to notify JAXA in advance' "
                      "and must credit the source. Yearly 25 m global mosaics free under JAXA's Terms of Use of Research Data. "
                      "Finer products are sold: JAXA FAQ, 'contact the following data provider if you wish to have higher "
                      "resolution product. Remote Sensing Technology Center of Japan / PASCO Corporation'.",
             "policy": None, "registration": "G-Portal account (Earth Engine needs a Google account)", "note": None,
             "link": {"url": "https://www.eorc.jaxa.jp/ALOS/en/dataset/palsar2_l22_e.htm",
                      "label": "JAXA EORC: PALSAR-2 ScanSAR"}},
    "data_products": [{"name": "PALSAR-2 ScanSAR Level 2.2 (CEOS-ARD normalised radar backscatter, HH and HV)", "level": "L2",
                       "format": "GeoTIFF", "typical_file_size": None,
                       "where": "G-Portal, Google Earth Engine, AWS, ASF"}],
    "sources": _A2_SRC,
    "confidence": {"level": "high", "note": "added 2026-10-10 from JAXA's own pages and CelesTrak"},
    "domains": ["radar_water"],
    "decisions": ["added 2026-10-10 under the inclusion rule: JAXA keeps an ongoing free archive of its ScanSAR Level 2.2 "
                  "data (new observations added monthly) under stated terms; only part of its data is free, so 'partial'"],
    "access": "partial",
    "access_quote": "'Currently, past data from August 2014 to July 2025 is available, and new observation data will be processed "
                    "in units of 10 days per month and published sequentially.' 'Anyone can use this data free of charge, "
                    "subject to the terms of use for each platform'. The free products are the 25 m ScanSAR Level 2.2 "
                    "backscatter and the yearly 25 m global mosaics; JAXA's finer products are sold through RESTEC and PASCO.",
    "access_source": "https://www.eorc.jaxa.jp/ALOS/en/dataset/palsar2_l22_e.htm",
    "verification": {"slice": None, "checked_utc": _NOW, "verdict": "added",
                     "note": "CelesTrak SATCAT: 'ALOS-2', 2014-029A, NORAD 39766, OPS_STATUS '+', launched 2014-05-24, 97.92 "
                             "deg, 632 x 630 km. JAXA overview: 'Sun-synchronous sub-recurrent orbit', '628km above the "
                             "equator', 'Inclination angle | 97.9°', '12:00±15min at descending node', 'Revisit cycle | 14 "
                             "days', 'Life time | 5years (target: 7years)'. Google Earth Engine (a mirror) holds Level 2.2 data "
                             "to 2026-09-15.",
                     "changes": []},
}
ALOS2_LINES = {
    "type_line": "L-band radar imaging satellite",
    "owner_line": "JAXA (Japan)", "operator_line": "JAXA",
    "for_line": ALOS2["for"], "uses": ALOS2["applications"],
    "status_label": "extended mission",
    "status_line": "In its late phase of operation, working alongside ALOS-4.",
    "end_line": "No end date announced; it was designed for 5 years, with a target of 7.",
    "access_line": "Only its wide-area ScanSAR images, as 25 m analysis-ready radar backscatter, and its yearly 25 m global "
                   "mosaics; JAXA's finer products are sold. The free data need a G-Portal account and may be used for any "
                   "purpose with credit to JAXA, but commercial users must tell JAXA in advance.",
    "orbit_line": "Sun-synchronous, about 628 km up, crossing the equator at 12:00 local time, heading south.",
    "from": {"type_line": ["type"], "owner_line": ["owner"], "operator_line": ["operator"], "for_line": ["for"],
             "uses": ["applications", "for"], "status_label": ["status"], "status_line": ["status"], "end_line": ["end"],
             "access_line": ["access", "access_quote", "data.terms"], "orbit_line": ["orbit.altitude_km", "orbit.crossing"]},
}

_RCM_SRC = ["https://celestrak.org/satcat/records.php?NAME=RCM&FORMAT=json",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/technical-features/radarsat-comparison.asp",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/technical-features/components.asp",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/faq.asp",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/technical-features/characteristics.asp",
            "https://ftp.maps.canada.ca/pub/csa_asc/Space-technology_Technologie-spatiale/radarsat_constellation_mission_plan/RCM-SP-52-9092_Product_Spec_1-15_Public.pdf",
            "https://ftp.maps.canada.ca/pub/csa_asc/Space-technology_Technologie-spatiale/radarsat_constellation_mission_plan/RCM-SP-53-0419_Image_Product_Format_Definition_2-8_Public.pdf",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/what-is-rcm.asp",
            "https://www.canada.ca/en/space-agency/news/2026/06/minister-joly-announces-688m-to-strengthen-canadas-sovereign-satellite-capacity-with-radarsat-constellation-mission-replenishment-satellite.html",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/access-to-data/about.asp",
            "https://www.asc-csa.gc.ca/eng/satellites/radarsat/access-to-data/public-user-license-agreement.asp",
            "https://www.eodms-sgdot.nrcan-rncan.gc.ca/index-en.html"]


def _rcm(eid, name, norad, cospar, epoch, raan):
    ent = {
        "id": eid, "name": name, "aka": ["RADARSAT Constellation Mission"], "norad": norad, "host": None, "list": "operating",
        "family": "radar", "type": "C-band radar imaging satellite, one of the three of the RADARSAT Constellation Mission",
        "owner": "Government of Canada (Canadian Space Agency)", "operator": "Canadian Space Agency",
        "launched": "2019-06-12", "stopped": None, "stopped_event": None,
        "status": "Active (CSA, 'Status: Active'); 'Canada's RCM is actively monitoring the Canadian North' (Government of "
                  "Canada, 30 June 2026). Each satellite was designed for 7 years ('The expected lifespan of the RCM is seven "
                  "years for each satellite'), so it has passed its design life; no formal extension was found. A "
                  "replenishment satellite was contracted in June 2026 and is 'targeted for launch in the early 2030s'.",
        "continuity": [],
        "orbit": {"summary": "sun-synchronous dawn-dusk, 586-615 km ('The RCM orbits Earth at an altitude of 600 km'), 97.74 "
                             "deg; the three satellites equally spaced in one plane; 12-day repeat each, exact revisits every "
                             "4 days for the constellation (CSA)",
                  "altitude_km": 600, "inclination_deg": 97.74, "period_min": 96.4, "repeat_days": 12,
                  "crossing": "18:00 ascending / 06:00 descending (CSA: 'Ascending node | 18 h +/- 15 minutes', 'Descending "
                              f"node | 6 h +/- 15 minutes'); 18:01 ascending on 2026-10-09 from the CelesTrak element set "
                              f"(RA_OF_ASC_NODE {raan})",
                  "lon_deg": None, "note": f"CelesTrak element set epoch {epoch}", "regime": "sun-synchronous"},
        "end": {"date": None, "kind": "design life",
                "text": "CSA: 'The expected lifespan of the RCM is seven years for each satellite' (launched 2019-06-12). No "
                        "end date announced; a replenishment satellite is 'targeted for launch in the early 2030s'.",
                "declared": None, "source": "https://www.asc-csa.gc.ca/eng/satellites/radarsat/faq.asp"},
        "instrument": "C-band synthetic aperture radar, always right-looking",
        "sensors": [{"name": "SAR", "kind": "SAR", "bands_or_frequency": "C band",
                     "resolution_m": "3 to 100 m by mode; the free public products are 16 m or coarser",
                     "swath_km": "Low Resolution 100 m 500; Medium Resolution 50 m 350 (600 accessible); 30 m 125 (350); "
                                 "16 m 30 (350) (CSA)"}],
        "swath_km": 500, "offset_km": [188, 703],
        "offset_note": "Low Resolution 100 m mode: 'ScanSAR, 500km swath defined over a nominal incidence angle range of 19 "
                       "to 54 degrees' (RCM Product Specification), at 600 km",
        "look": "right",
        "look_source": "RCM Image Product Format Definition RCM-SP-53-0419: 'for RCM this is always right-looking'; CSA: 'Look "
                       "direction ... Right-looking'",
        "daylight_only": False, "tasked": False, "geostationary": False,
        "revisit": "12 days each; exact revisits every 4 days with all three (CSA)",
        "for": "Watches Canada's oceans, ice, coasts and land through cloud and darkness, for maritime surveillance, disaster "
               "management and ecosystem monitoring.",
        "applications": ["ships and oil pollution", "sea ice", "disaster management", "agriculture", "wetlands", "forestry",
                         "coastal change"],
        "data": {"portal": "Natural Resources Canada EODMS https://www.eodms-sgdot.nrcan-rncan.gc.ca/index-en.html (public "
                           "users: account required)",
                 "terms": "RCM Public User Licence Agreement: 'a royalty-free, perpetual, non-exclusive license to use the RCM "
                          "imagery ... including for commercial purposes', except that users may not 'Sell the RCM Imagery'; "
                          "credit 'RADARSAT Constellation Mission Imagery © Government of Canada (Year of Acquisition)'.",
                 "policy": None, "registration": "EODMS account", "note": None,
                 "link": {"url": "https://www.eodms-sgdot.nrcan-rncan.gc.ca/index-en.html",
                          "label": "Natural Resources Canada EODMS"}},
        "data_products": [],
        "sources": _RCM_SRC,
        "confidence": {"level": "high", "note": "added 2026-10-10 from CSA's own pages and CelesTrak"},
        "domains": ["radar_water"],
        "decisions": ["added 2026-10-10 under the inclusion rule: the Government of Canada keeps an ongoing free archive of "
                      "RCM products at 16 m or coarser for public users under a stated licence; only part of its data is "
                      "free, so 'partial'"],
        "access": "partial",
        "access_quote": "CSA: 'Public users have currently access to the following products below 50 to 70 degrees of latitude "
                        "(depending on longitude): Products with a resolution of 16 metres or coarser covering Canada's "
                        "landmass and inland waters, northeast of Canada's Exclusive Economic Zone and international land. "
                        "Products with a resolution of 100 metres over world maritime areas'; 'you need to register for an "
                        "Earth Observation Data Management System (EODMS) account'; 'RCM image products are available free of "
                        "charge, to the broadest extent possible'.",
        "access_source": "https://www.asc-csa.gc.ca/eng/satellites/radarsat/access-to-data/about.asp",
        "verification": {"slice": None, "checked_utc": _NOW, "verdict": "added",
                         "note": f"CelesTrak SATCAT: '{name}', {cospar}, NORAD {norad}, OPS_STATUS '+', launched 2019-06-12, "
                                 "97.76 deg. An EODMS catalogue query returned RCM scenes acquired on 2026-10-09; downloading "
                                 "them as a public user was not tried (it needs a login).",
                         "changes": []},
    }
    lines = {
        "type_line": "C-band radar imaging satellite, one of the three of Canada's RADARSAT Constellation Mission",
        "owner_line": "Government of Canada (Canadian Space Agency)", "operator_line": "Canadian Space Agency",
        "for_line": ent["for"], "uses": ent["applications"],
        "status_label": "operating",
        "status_line": "Working past its 7-year design life; a replenishment satellite is due to launch in the early 2030s.",
        "end_line": "No end date announced; each satellite was designed to last seven years.",
        "access_line": "Only products at 16 m resolution or coarser over land and inland waters, and at 100 m over the oceans, "
                       "below 50 to 70° of latitude, with an account at Natural Resources Canada's EODMS; the licence allows "
                       "commercial use but not selling the imagery.",
        "orbit_line": "Sun-synchronous dawn–dusk orbit, about 600 km up, crossing the equator at 18:00 local time heading north "
                      "and 06:00 heading south; the three satellites share the orbit, equally spaced.",
        "from": {"type_line": ["type"], "owner_line": ["owner"], "operator_line": ["operator"], "for_line": ["for"],
                 "uses": ["applications", "for"], "status_label": ["status"], "status_line": ["status", "end"],
                 "end_line": ["end"], "access_line": ["access", "access_quote", "data.terms"],
                 "orbit_line": ["orbit.summary", "orbit.altitude_km", "orbit.crossing"]},
    }
    return ent, lines


NEW_ENTRIES += [(ALOS2, ALOS2_LINES),
                _rcm("rcm-1", "RCM-1", 44322, "2019-033A", "2026-10-09T07:30:36", 288.1431),
                _rcm("rcm-2", "RCM-2", 44324, "2019-033C", "2026-10-09T06:43:14", 288.1547),
                _rcm("rcm-3", "RCM-3", 44323, "2019-033B", "2026-10-09T07:47:48", 288.2488)]

_ADDED = "added to the inventory on 2026-10-10 under the inclusion rule (README.md)"
EXCLUDED += [("ALOS-2 (DAICHI-2)", None, _ADDED),
             ("RCM-1 (RADARSAT Constellation Mission)", None, _ADDED),
             ("RCM-2 (RADARSAT Constellation Mission)", None, _ADDED),
             ("RCM-3 (RADARSAT Constellation Mission)", None, _ADDED)]
