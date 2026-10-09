"""Plain-language rewrites of reader lines (2026-10-10), used by revise_2026_10_10.py.

Wording only: every fact in these lines is already in the inventory fields the line's `from`
names. The rules they follow are in README.md ("How the reader lines are written"). An empty
string removes a line that only repeated another (the page then shows the structured field,
such as the status label or the date the data stopped).
"""

# ── status lines: the state now, without the label, the end date, the position or how fresh
#    the data are (AS_OF says that once) ─────────────────────────────────────────────────────
STATUS = {
    "tempo": "",
    "ews-g2": "In service since 3 December 2023. Its sounder is degraded and its solar X-ray imager no longer works.",
    "meteosat-10": "Still runs the full-disc service alongside Meteosat-12.",
    "geo-kompsat-2a": "",
    "goci-ii-on-geo-kompsat-2b": "",
    "fy-2g": "In service since 16 April 2018.",
    "fy-2h": "Working, though its imager is degraded.",
    "insat-3dr": "Its images are used in real time together with INSAT-3DS's.",
    "insat-3ds": "",
    "elektro-l-no-2": "Working, though its imager is degraded. Roscosmos may later move Elektro-L No.3 into its slot.",
    "elektro-l-no-4": "Working normally; one of four Elektro-L satellites in service.",
    "arktika-m-no-1": "",
    "arktika-m-no-2": "",
    "goes-17": "Replaced by GOES-18 as GOES-West on 4 January 2023; now a backup in storage, sending no data, with its main imager working only with limitations.",
    "himawari-8": "A standby spare, sending no data. It last stood in for Himawari-9 from 12 October 2025 until Himawari-9 took over again.",
    "meteosat-8": "Retired on 1 July 2022, after Meteosat-9 took over its Indian Ocean service.",
    "meteosat-7": "Retired on 31 March 2017, the last of the first-generation Meteosats.",
    "insat-3d": "Kept as a backup, sending no imager data; its sounder failed in 2020.",
    "coms-1": "Its weather imager stopped on 31 March 2020; its ocean-colour camera worked for one more year.",
    "suomi-npp": "Its infrared sounder stopped on 23 December 2025, and spacecraft faults interrupted data several times in 2026. NOAA points users to NOAA-21 and NOAA-20.",
    "fy-3d": "Its sounders and microwave imager still deliver data, but no imager products have been published since 10 August 2026.",
    "fy-3e": "All its Earth-observing instruments are delivering products.",
    "fy-3f": "Its microwave imager has failed, with no data after 9 August 2024, and the newest data from its downward-looking ozone sensor are from 10 August 2026.",
    "fy-3g": "Its rain radar, imager and radio-occultation receiver deliver products, but its microwave imager has had none since 3 August 2024.",
    "fy-3h": "Basic data from all nine of its instruments are available from 1 June 2026; it is taking over from FY-3D.",
    "dmsp-f16": "A backup, but still sending microwave data. The military's pledge to share these data ran through September 2026; from 1 October 2026 they reach NOAA by a new route.",
    "arctic-weather-satellite": "The prototype for EUMETSAT's planned EPS-Sterna constellation, whose first launches are aimed at 2029; its data can have gaps without notice.",
    "prefire-1": "The newest processed data are from 29 August 2026.",
    "prefire-2": "The newest processed data are from 29 August 2026.",
    "noaa-18": "Decommissioned in an emergency after its last transmitter failed; NOAA had told users on 2 June 2025 to stop using its products. It remains in orbit.",
    "noaa-19": "Decommissioned on 13 August 2025 after a battery cell failed; it remains in orbit.",
    "fy-3a": "China's satellite centre ended its service on 11 February 2018; several instruments had stopped years earlier.",
    "fy-3b": "Its global data service ended in 2020; after that only direct-readout data were available, until 9 December 2021.",
    "fy-3c": "Retired on 28 November 2024. Power limits had switched most instruments off earlier, and from 25 May 2020 its direct broadcasts were not provided outside China.",
    "dmsp-f13": "Its data stopped when its tape recorder failed. It broke up in orbit on 3 February 2015; the main body and 122 of its 241 catalogued fragments are still in orbit.",
    "dmsp-f14": "Its global data stopped when its tape recorder failed; it is still in orbit.",
    "dmsp-f15": "It lost its lock on Earth, and controllers ran its end-of-life procedure that day; it remains in orbit.",
    "iasi-ng": "Not yet public: a first release planned for 24 September 2026 has not appeared. Routine data are planned from the second quarter of 2027.",
    "3mi": "Not yet public: a first release planned for 22 September 2026 has not appeared.",
    "landsat-8": "Built for 5 years, with supplies for 10, it has passed both.",
    "sentinel-2a": "Replaced by Sentinel-2C on 21 January 2025, it now flies an extension campaign, adding extra passes over Europe and cloudy tropical regions.",
    "terra": "MODIS still works, but MOPITT is off, ASTER's thermal channels are off for good and one of its two CERES sensors no longer works.",
    "aqua": "Drifting freely since its last orbit-keeping manoeuvres in December 2021.",
    "cbers-4": "Working far beyond its three-year design life.",
    "amazonia-1": "",
    "resourcesat-2": "Still working 15 years after launch.",
    "resourcesat-2a": "",
    "enmap": "In its operational phase, taking images on request.",
    "gcom-c": "Working past its 5-year design life.",
    "sdgsat-1": "By July 2025 more than 450,000 of its images had gone to scientists in 106 countries.",
    "ecostress": "",
    "emit": "In an extended mission since early 2024.",
    "phisat-2": "Working past its minimum design life of 14 months; its data have been open on CGI's Insula platform since June 2025.",
    "landsat-4": "Its last data downlink failed; it was decommissioned on 15 June 2001 and re-entered the atmosphere on 8 October 2025.",
    "landsat-7": "Science imaging stopped to protect its batteries, and it was decommissioned on 4 June 2025; its scan line corrector had failed in 2003.",
    "eo-1": "Its decommissioning took effect on 22 February 2017, and it was powered off on 30 March 2017; it is still in orbit, and NASA expected it to re-enter in 2056.",
    "envisat": "Contact was suddenly lost, and ESA declared the mission over on 9 May 2012. The 8-tonne satellite, which had served twice its planned life, is uncontrolled and still in orbit.",
    "proba-v": "Its operational phase ended on 30 June 2020; an experimental phase over Europe and Africa followed until its instruments were switched off.",
    "venus": "After imaging ended, it was to be lowered, passivated and left to burn up; it is still in orbit, at 517 by 521 km.",
    "resourcesat-1": "",
    "sentinel-5p": "Working, with only short gaps in 2026. Its methane product uses cloud data from Suomi NPP, which flies 3.5 minutes ahead of it and whose data NOAA ends on 2 November 2026.",
    "aura": "In good health. NASA's 2027 budget request has no line for Aura, which the Planetary Society reads as a proposed end; NASA has not said so. It has made no orbit-keeping burns since early 2023.",
    "oco-2": "A fault left a permanent data gap from 28 July to 13 August 2026; data have been back at normal quality since mid-September.",
    "oco-3": "Back in normal science on the space station since 1 November 2024.",
    "gosat": "Long past its 5-year design life. Its main spectrometer stopped on 18 December 2025 after an unexplained event and resumed on 4 February 2026.",
    "gosat-2": "Its main spectrometer paused twice in 2026 and has been observing again since 27 September 2026.",
    "pace": "All three instruments are working.",
    "sage-iii-iss": "Performing strongly, NASA reported in September 2026.",
    "tsis-1": "Still delivering data. Its successor, TSIS-2, is due to be ready for launch in January 2027.",
    "scisat": "Working far beyond its 2-year design life; its MAESTRO spectrometer is degraded.",
    "dscovr": "Its EPIC camera is working again after an outage from 15 July to 9 October 2025. The newest public data from its NISTAR radiometer are from 2 July 2025, and its calibrated NISTAR data end on 23 April 2025.",
    "tanager-1": "The newest public plume detections are from 2 September 2026; Carbon Mapper publishes them 30 days after detection.",
    "cloudsat": "Its radar was switched off as planned after 17 years and 8 months, against the 22 months planned; the spacecraft was then lowered and passivated in 2024.",
    "methanesat": "Lost: contact failed and the satellite lost power. Its data from May 2024 to mid-June 2025 are a public preview on Google Earth Engine and Google Cloud.",
    "odin": "Ended after 25 years and re-entered the atmosphere on 3 August 2026.",
    "tropics-06": "Its payload failed after about 21 months of data; it re-entered the atmosphere on 25 October 2025.",
    "tropics-07": "A fault stopped its science data about six weeks after they began; it re-entered the atmosphere on 5 September 2025.",
    "tropics-pathfinder": "A fault that NASA's data centre linked to a solar radiation event stopped its data after almost two and a half years; it re-entered the atmosphere on 26 July 2024.",
    "sorce": "Switched off as planned after 17 years; it is still in orbit, and NASA expects it to re-enter in 2032.",
    "lis-on-iss": "Decommissioned; its full record is public.",
    "gpm-core-observatory": "It raised its orbit from 407 to 442 km in November 2023, because high solar activity was shortening its life.",
    "jason-3": "No longer the reference satellite. It went into safe mode on 26 August 2026 and lost about a week of data; its near-real-time products are flowing again.",
    "cryosat-2": "Producing data, including new ice products since 4 August 2026. ESA's last published extension ran to 2025.",
    "saral": "Its altimeter performs normally, though reaction-wheel problems have kept it in a drifting orbit since July 2016.",
    "smos": "Still adding to its long-term record. ESA's last published extension ran to the end of 2025.",
    "smap": "Working on its radiometer alone since its radar failed on 7 July 2015. Its standard products from 14 May to 28 July 2026 had a location error and are being reprocessed.",
    "icesat-2": "Standard products appear about two months after collection; the newest public data are from 20 July 2026.",
    "cygnss-fm01": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm02": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm03": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm04": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm05": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm07": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "cygnss-fm08": "NASA planned to close the mission in its 2026 fiscal year and asked outside partners to take over; no outcome has been announced.",
    "grace-fo-1": "",
    "grace-fo-2": "",
    "swarm-a": "ESA raised Swarm A and C by about 5 km in July 2026 to lower the risk of their falling out of orbit early.",
    "swarm-b": "",
    "swarm-c": "Its absolute scalar magnetometer is inactive. ESA raised Swarm A and C by about 5 km in July 2026 to lower the risk of their falling out of orbit early.",
    "cosmic-2-formosat-7-fm1": "Five of the six satellites deliver data; FM3 has been in safe mode since May 2025.",
    "cosmic-2-formosat-7-fm2": "Five of the six satellites deliver data; FM3 has been in safe mode since May 2025.",
    "cosmic-2-formosat-7-fm4": "Five of the six satellites deliver data; FM3 has been in safe mode since May 2025.",
    "cosmic-2-formosat-7-fm5": "Five of the six satellites deliver data; FM3 has been in safe mode since May 2025.",
    "cosmic-2-formosat-7-fm6": "Five of the six satellites deliver data; FM3 has been in safe mode since May 2025.",
    "mss-1a": "",
    "mss-1b": "",
    "sentinel-1a": "Retired after Sentinel-1C and 1D took over the mission. ESA expected its disposal to begin in summer 2026, but it is still in its working orbit.",
    "sentinel-1b": "Its radar's power supply failed; ESA and the European Commission declared the end of its mission on 3 August 2022. After its orbit was lowered it was passivated on 12 September 2024, and ESA expects it to re-enter in about 24 years.",
    "trmm": "Ended when its fuel ran out: its radar was switched off on 1 April 2015, and it re-entered over the South Indian Ocean in June 2015, after 17 years against a planned 3.",
    "smap-radar": "Its transmitter failed after about three months of science data; SMAP carries on with its radiometer, and the radar's receiver still records in listening-only mode.",
    "ers-1": "Ended by an attitude-control failure, nine years into a three-year design life; it is still in orbit.",
    "radarsat-1": "A technical fault stopped it, and the Canadian Space Agency ended the mission on 9 May 2013, after about 17 years against a 5-year design life. It is still in orbit.",
    "seasat": "A power fault ended it after 106 days. With no on-board recorder, its radar sent about 42 hours of data live to ground stations; a digital archive was made from the tapes in 2013. It is still in orbit.",
    "topex-poseidon": "Science ended when a reaction wheel that kept it pointed stalled; the mission formally ended on 18 January 2006. It is still in orbit.",
    "jason-1": "Contact was lost, and it was passivated and decommissioned on 1 July 2013; it remains in orbit.",
    "ostm-jason-2": "Ageing problems ended its science data; the mission formally ended on 10 October 2019, and it remains in orbit.",
    "goce": "Ran out of fuel, ending the mission, and re-entered the atmosphere on 11 November 2013.",
    "quikscat": "Its antenna stalled, ending routine wind measurements; with the antenna fixed, it kept cross-calibrating other scatterometers until NASA ended the mission on 30 August 2018. It is still in orbit.",
    "aquarius-sac-d": "A hardware failure ended the mission and stopped all data; it is still in orbit.",
    "scatsat-1": "An instrument failure ended all its wind services; it is still in orbit.",
    "champ": "The mission ended after 58,277 orbits, when air drag brought it down into the ocean; its GPS atmosphere profiling had ended in October 2008.",
    "hy-2a": "Its mission ended when its orbit receiver stopped working; all its instruments have been degraded since November 2020.",
    "oceansat-2": "Its scatterometer failed on 20 February 2014; its ocean-colour camera worked on for nine more years.",
    "amsr-e": "Its antenna could no longer spin at normal speed. It ran slowly from 4 December 2012 to 4 December 2015 to cross-calibrate its successor, and NASA powered it off in March 2016; Aqua still flies.",
    "aeolus": "Retired on 30 April 2023 and guided down in the first assisted re-entry of its kind; it re-entered above Antarctica on 28 July 2023.",
}

# ── end lines. A satellite that no longer sends data shows the date its data stopped as a
#    structured field (data_stopped), so its end line is dropped unless it says something else ──
END = {
    "goes-17": "", "himawari-8": "", "meteosat-8": "", "meteosat-7": "", "insat-3d": "", "coms-1": "",
    "noaa-15": "", "noaa-18": "", "noaa-19": "", "metop-a": "", "fy-3a": "", "fy-3b": "", "fy-3c": "",
    "dmsp-f13": "", "dmsp-f14": "", "dmsp-f15": "", "landsat-4": "", "landsat-5": "", "landsat-7": "",
    "eo-1": "", "envisat": "", "proba-v": "", "venus": "", "resourcesat-1": "", "calipso": "",
    "cloudsat": "", "aeolus": "", "methanesat": "", "odin": "", "tropics-03": "", "tropics-05": "",
    "tropics-06": "", "tropics-07": "", "tropics-pathfinder": "", "sorce": "", "lis-on-iss": "",
    "sentinel-1a": "", "sentinel-1b": "", "alos": "", "trmm": "", "smap-radar": "", "icesat": "",
    "ers-1": "", "ers-2": "", "radarsat-1": "", "seasat": "", "topex-poseidon": "", "jason-1": "",
    "ostm-jason-2": "", "grace-1": "", "grace-2": "", "goce": "", "quikscat": "", "aquarius-sac-d": "",
    "scatsat-1": "", "champ": "", "orsted": "", "hy-2a": "", "oceansat-2": "", "amsr-e": "", "cowvr": "", "goes-16": "",
    "suomi-npp": "NOAA ends data delivery at 13:00 UTC on 2 November 2026; no date for switching off the spacecraft has been given.",
}

# ── for lines: no dates the end line already gives ─────────────────────────────────────────
FOR = {
    "suomi-npp": "Its imager maps fires, clouds, snow and sea temperature by day and night, and its microwave sounder feeds weather forecasts.",
    "sentinel-2a": "Adds extra pictures in 13 colours, at up to 10 m detail, alongside Sentinel-2B and 2C, so Europe and cloudy parts of tropical Africa and South America are seen more often.",
    "tropics-06": "One of four small satellites that together measured the temperature, moisture and rain inside tropical storms about once an hour.",
    "tropics-pathfinder": "A test satellite that tried out the whole TROPICS system in orbit before the constellation launched, then kept measuring storm temperature and moisture.",
}

# ── orbit lines: the orbit only (no re-entry or "still in orbit", which the status says) ────
ORBIT = {
    "noaa-15": "Flew a sun-synchronous orbit about 813 km up, crossing the equator at about 07:29 local time, heading south.",
    "noaa-19": "Flew a sun-synchronous orbit about 870 km up, crossing the equator at about 08:22 local time, heading south.",
    "noaa-18": "Flew a sun-synchronous orbit about 854 km up; its equator crossing drifted from about 13:30 heading north at launch to about 10:47 heading south by January 2024.",
    "landsat-4": "Flew a sun-synchronous orbit about 705 km up, crossing the equator at about 09:45 local time, heading south.",
    "envisat": "Flew a sun-synchronous orbit about 800 km up, crossing the equator at 10:00 local time, heading south.",
    "aeolus": "Flew a sun-synchronous dawn–dusk orbit about 320 km up, crossing the equator at 06:00 local time heading south.",
    "odin": "Flew a sun-synchronous orbit that started about 610 km up and had sunk to about 450 km by 2025, crossing the equator at 18:00 local time heading north.",
    "tropics-03": "Flew about 550 km up, in an orbit tilted about 33° to the equator.",
    "tropics-05": "Flew about 550 km up, in an orbit tilted about 33° to the equator.",
    "tropics-06": "Flew about 550 km up, in an orbit tilted about 33° to the equator.",
    "tropics-07": "Flew about 550 km up, in an orbit tilted about 33° to the equator.",
    "tropics-pathfinder": "Flew a sun-synchronous orbit about 535 km up, crossing the equator at 02:00 local time heading north.",
    "sorce": "Flew about 640 km up, in an orbit tilted 40° to the equator; it is now about 543-565 km up and slowly sinking.",
    "sentinel-1a": "Sun-synchronous, about 693 km up, crossing the equator at 18:00 local time heading north and 06:00 heading south.",
    "ers-1": "Flew a sun-synchronous orbit about 785 km up, crossing the equator at 10:30 local time, heading south.",
    "ers-2": "Flew a sun-synchronous orbit about 785 km up, crossing the equator at 10:30 local time, heading south.",
    "radarsat-1": "Flew a sun-synchronous dawn–dusk orbit about 798 km up, crossing the equator at 06:00 local time heading south.",
    "seasat": "Flew about 800 km up, in an orbit tilted 108° to the equator that was not sun-synchronous.",
    "goce": "Flew a sun-synchronous dawn–dusk orbit about 263 km up, crossing the equator at 18:00 local time heading north.",
    "quikscat": "Flew a sun-synchronous orbit about 803 km up, crossing the equator at 06:00 local time heading north.",
    "scatsat-1": "Flew a sun-synchronous orbit about 720 km up, tilted 98.1° to the equator; it is now lower.",
    "champ": "Flew a near-polar orbit tilted 87° to the equator, starting near 470 km and sinking with air drag.",
    "meteosat-8": "Was fixed over the equator at 41.5° E; moved later in 2022 to a graveyard orbit above geostationary height.",
    "saral": "Sun-synchronous, about 800 km up in the former Envisat orbit, crossing the equator at about 05:56 local time, heading north.",
    "amazonia-1": "Sun-synchronous, about 752 km up, crossing the equator at about 10:22 local time, heading south.",
    "sdgsat-1": "About 505 km up, in an orbit tilted 97.5° to the equator, crossing the equator at about 08:28 local time, heading south.",
    "swarm-a": "About 414 km up, in a near-polar orbit tilted about 87.3° to the equator, flying side by side with Swarm C.",
    "swarm-c": "About 414 km up, in a near-polar orbit tilted about 87.3° to the equator, flying side by side with Swarm A.",
    "swarm-b": "About 478 km up, in a near-polar orbit tilted about 87.7° to the equator; its orbit slowly turns relative to Swarm A and C.",
    "sentinel-3a": "Sun-synchronous, about 815 km up, crossing the equator at 10:00 local time, heading south.",
    "sentinel-3b": "Sun-synchronous, about 815 km up, crossing the equator at 10:00 local time, heading south.",
    "pace": "Sun-synchronous, about 677 km up, crossing the equator at 13:00 local time, heading north.",
    "dmsp-f18": "Sun-synchronous, about 850 km up, and drifting: it now crosses the equator at about 04:20 local time, heading south.",
}

# ── access lines: the details only. The badge says the level (ACCESS in build.py) and the data
#    link names the portal, so a line never repeats either; it is dropped when they say it all.
NASA_LOGIN = "Sign in with a NASA Earthdata login."
ESA_TERMS = "With an ESA account, for your own research and applications only; anyone you pass the data to must accept ESA's terms."
FENGYUN = "The account needs real-name checks, which usually take up to 7 working days, and downloads are capped at 30 GB a day."
EUM_MTG = ("With an account. Hourly images and derived products are open to all, but the full-rate original data may not be "
           "passed on, and data under an hour old are free only for personal, educational and research use.")
ACCESS_BY_TEXT = {
    "Free with an account at NASA Earthdata.": NASA_LOGIN,
    "Free, but the account at China's FENGYUN Satellite Data Service needs real-name checks, which usually take up to 7 working days, and downloads are capped at 30 GB a day.": FENGYUN,
    "Free with an ESA account, but only for your own research and applications; anyone you pass the data to must accept ESA's terms.": ESA_TERMS,
    "Free with an account at the Copernicus Data Space Ecosystem.": "",
    "Free, no account: NOAA's open data on Amazon Web Services.": "",
    "Free with an account at the EUMETSAT Data Store.": "",
    "Free, no account: UCAR's COSMIC data archive, updated daily.": "",
    "Free from the EUMETSAT Data Store with an account. Hourly images and derived products are open to all, but the full-rate original data may not be passed on, and data under an hour old are free only for personal, educational and research use.": EUM_MTG,
    "Free from the EUMETSAT Data Store with an account. Hourly data and derived products are open to all, but the full-rate original data may not be passed on, and data under an hour old are free only for personal, educational and research use.":
        "With an account. Hourly data and derived products are open to all, but the full-rate original data may not be passed on, and data under an hour old are free only for personal, educational and research use.",
    "Free, no account: GFZ's ISDC archive; also from NASA with a free Earthdata account.": "Also from NASA PO.DAAC, with a NASA Earthdata login.",
    "Free, no account: NOAA's open data on Amazon Web Services, Google Cloud and Azure. Some products are kept there only 90 days; NOAA CLASS keeps the full archive.":
        "Also on Google Cloud and Azure. Some products are kept there only 90 days; NOAA CLASS keeps the full archive.",
    "Free with an account at NASA Earthdata, as the processed microwave files of NASA's GPM mission.": "As the processed microwave files of NASA's GPM mission. " + NASA_LOGIN,
    "Free with an account at USGS EarthExplorer, with no limits on use or sharing.": "No limits on use or sharing.",
    "Free, no account: INPE's Brazil Data Cube catalogue, under a CC BY 4.0 licence.": "Under a CC BY 4.0 licence.",
    "Free with an account at ISRO's Bhoonidhi portal, but the licence covers a single user, the data may not be hosted online, and downloads are capped at 100 products a day.":
        "The licence covers a single user, the data may not be hosted online, and downloads are capped at 100 products a day.",
    "Free with an account at NOAA CLASS for imager data; NCEI's microwave records need no account.": "Imager data need a NOAA CLASS account; NCEI's microwave records need none.",
    "Free, no account: NOAA's microwave records on Amazon Web Services and NCEI's archive.": "Also in NCEI's archive.",
    "Free, no account: NOAA's Himawari archive on Amazon Web Services.": "",
    "Free, but you need an account at ISRO's MOSDAC portal, approved by email; products may not be resold or passed on, and general users get a limited set of data with a 3-day delay.":
        "The account must be approved by email; products may not be resold or passed on, and general users get a limited set of data with a 3-day delay.",
    "Only full-disc colour pictures are free, as JPEG files from the Roscosmos Arktika-M website; the calibrated measurements are not posted.":
        "Only full-disc colour pictures, as JPEG files; the calibrated measurements are not posted.",
    "Free with an account at JAXA's G-Portal, for any use including commercial, with credit to JAXA.": "For any use, including commercial, with credit to JAXA.",
    "Free with an account at NASA Earthdata, from NASA's Atmospheric Science Data Center.": NASA_LOGIN,
    "Free with an account at the EUMETSAT Data Store, or with a NASA Earthdata account.": "Also from NASA PO.DAAC, with a NASA Earthdata login.",
    "Free with an account at USGS EarthExplorer, with no limits on use or sharing; the copy on Amazon Web Services is not free to download.":
        "No limits on use or sharing; the copy on Amazon Web Services is not free to download.",
    "Only a sea-surface temperature product made from its images is free, with an account at NASA Earthdata.":
        "Only a sea-surface temperature product made from its images. " + NASA_LOGIN,
    "Free, no account: the Environmental Satellite Center of Korea's National Institute of Environmental Research. Web downloads are limited to 20 GB and 40 files at a time.":
        "Web downloads are limited to 20 GB and 40 files at a time.",
    "Free, no account: Korea's National Ocean Satellite Center, after a short one-time form.": "After a short one-time form.",
    "Only full-disc colour pictures are free, as JPEG files from the Roscosmos Elektro-L website; the calibrated measurements are not posted.":
        "Only full-disc colour pictures, as JPEG files; the calibrated measurements are not posted.",
    "Only colour JPEG images are free from the Roscosmos Elektro-L website: 1080-pixel images from its download button, and full-resolution originals, 11136 pixels across, from its image archive, whose shared login is printed on the page; the calibrated measurements are not posted.":
        "Only colour JPEG images: 1080-pixel images from the download button, and full-resolution originals, 11136 pixels across, from the image archive, whose shared login is printed on the page; the calibrated measurements are not posted.",
    "Only a reduced near-real-time version made for rain estimates is free, after e-mail registration with NASA's Precipitation Processing System.":
        "Only a reduced near-real-time version made for rain estimates, after e-mail registration with NASA's Precipitation Processing System.",
    "Free with an account at JAXA's G-Portal; the greenhouse-gas data are free from the NIES TANSO-3 archive. Near-real-time microwave data need JAXA's approval.":
        "The greenhouse-gas data come from the NIES TANSO-3 archive. Near-real-time microwave data need JAXA's approval.",
    "Free, for commercial and non-commercial use, with an account at the EnMAP Instrument Planning Portal, but the data may not be sold, passed to anyone outside your own affiliated users, or posted online in a form others can work with.":
        "For commercial and non-commercial use, but the data may not be sold, passed to anyone outside your own affiliated users, or posted online in a form others can work with.",
    "Free, but only for the purposes you declare when registering at ASI's PRISMA portal; the original data may not be passed on or used commercially.":
        "Only for the purposes you declare when registering; the original data may not be passed on or used commercially.",
    "Free, but only for scientific research: the data may not be passed on without permission, and new accounts at the SDGSAT-1 Open Science Program start with a quota of 20 images.":
        "Only for scientific research: the data may not be passed on without permission, and new accounts start with a quota of 20 images.",
    "Free with an account on CGI's Insula platform, but for your own research and applications, and anyone you pass the data to must accept ESA's terms.":
        "With an account, for your own research and applications only; anyone you pass the data to must accept ESA's terms.",
    "Free with an account at the GOSAT Data Archive Service of NIES; standard products may be passed on.": "Standard products may be passed on.",
    "Free with an account at the GOSAT-2 Product Archive of NIES.": "",
    "Free with an account at DatabACE, the ACE science team's archive, after a short sign-up form describing your project.":
        "After a short sign-up form describing your project.",
    "Free with an account at NASA Earthdata; EPIC's colour images are also open without an account on NASA's EPIC website.":
        NASA_LOGIN + " EPIC's colour images are also open without an account on NASA's EPIC website.",
    "Free, but only for non-commercial work that helps cut greenhouse-gas emissions, with credit, under a revocable licence from Carbon Mapper; its other data are sold by Planet.":
        "Only for non-commercial work that helps cut greenhouse-gas emissions, with credit, under a revocable licence from Carbon Mapper; its other data are sold by Planet.",
    "Free with a NASA Earthdata account from the Alaska Satellite Facility for L-band data; S-band data are free with an account at ISRO's Bhoonidhi portal.":
        "L-band data from the Alaska Satellite Facility, with a NASA Earthdata login; S-band data from ISRO's Bhoonidhi portal, with an account there.",
    "Free with an account at NASA Earthdata or by e-mail registration with NASA's Precipitation Processing System; also at JAXA's G-Portal.":
        "With a NASA Earthdata login, or by e-mail registration with NASA's Precipitation Processing System; also at JAXA's G-Portal.",
    "Free, but ISRO's MOSDAC portal needs an account, and its products may not be resold or passed on; wind products made from it are also free from EUMETSAT's OSI SAF.":
        "ISRO's MOSDAC products may not be resold or passed on; wind products made from it are also free from EUMETSAT's OSI SAF.",
    "Only products made from it by others are free: its winds from EUMETSAT's OSI SAF, with credit, and its sea-surface heights from Copernicus Marine, with an account; China's own archive serves only Chinese citizens.":
        "Only products made from it by others: its winds from EUMETSAT's OSI SAF, with credit, and its sea-surface heights from Copernicus Marine, with an account; China's own archive serves only Chinese citizens.",
    "Only the wind products made from it by EUMETSAT's OSI SAF are free, with credit; China's own archive serves only Chinese citizens.":
        "Only the wind products made from it by EUMETSAT's OSI SAF, with credit; China's own archive serves only Chinese citizens.",
    "Free from the EUMETSAT Data Store with an account, but the original image data may not be passed on; derived products are open to all.":
        "With an account; the original image data may not be passed on, and derived products are open to all.",
    "Free from the EUMETSAT Data Store with an account, but the original image data may not be passed on; the derived climate records are open to all.":
        "With an account; the original image data may not be passed on, and the derived climate records are open to all.",
    "Free, but you need an account at ISRO's MOSDAC portal, approved by email, and downloaded products may not be resold or passed on.":
        "The account must be approved by email, and downloaded products may not be resold or passed on.",
    "Free with an account: weather images at the KMA Open MET Data Portal, ocean-colour images at NASA's Ocean Biology archive with an Earthdata login.":
        "Weather images at the KMA Open MET Data Portal; ocean-colour images at NASA's Ocean Biology archive, with a NASA Earthdata login.",
    "Free with an account at USGS EarthExplorer; its data are in the public domain.": "Its data are in the public domain.",
    "Free with an account at VITO's Terrascope.": "",
    "Free with an account at CNES's GEODES portal.": "",
    "Free with an account at NASA Earthdata; a copy is also kept by France's AERIS/ICARE data centre.": NASA_LOGIN + " A copy is also kept by France's AERIS/ICARE data centre.",
    "Free with an ESA account, but only for your own research and applications; anyone you pass the data to must accept ESA's terms. Registration needs an institutional e-mail address.":
        ESA_TERMS + " Registration needs an institutional e-mail address.",
    "Free on request for research and non-commercial users, but MethaneSAT decides who gets access and the raw maps may not be passed on; commercial users pay for Earth Engine, and Google Cloud downloads carry egress fees. Its web viewer is open to all.":
        "On request, for research and non-commercial users; MethaneSAT decides who gets access and the raw maps may not be passed on. Commercial users pay for Earth Engine, and Google Cloud downloads carry egress fees. Its web viewer is open to all.",
    "Free, no account: its OSIRIS data from the University of Saskatchewan, with a shared login printed on the data page.": "Its OSIRIS data, with a shared login printed on the data page.",
    "Only some products are fully open: the Alaska Satellite Facility's terrain-corrected radar images, with a free Earthdata account, and JAXA's 25 m forest mosaics. JAXA keeps the rights to its other products.":
        "Only some products are fully open: the Alaska Satellite Facility's terrain-corrected radar images, with a NASA Earthdata login, and JAXA's 25 m forest mosaics. JAXA keeps the rights to its other products.",
    "Free with an account at NASA Earthdata, from NSIDC and the Alaska Satellite Facility.": "From NSIDC and the Alaska Satellite Facility. " + NASA_LOGIN,
    "Free, no account: about 570,000 processed images from 1996 to 2013 on Amazon Web Services, under the Open Government Licence – Canada; the full archive, raw data included, is at Natural Resources Canada's EODMS.":
        "About 570,000 processed images from 1996 to 2013, under the Open Government Licence – Canada; the full archive, raw data included, is at Natural Resources Canada's EODMS.",
    "Free with an account at NASA Earthdata, from the Alaska Satellite Facility.": "From the Alaska Satellite Facility. " + NASA_LOGIN,
    "Free, no account: NOAA NCEI's Jason-2 archive; also at CNES's AVISO+ with an account.": "Also at CNES's AVISO+, with an account.",
    "Free, but ISRO's full archive at MOSDAC needs an approved account and may not be passed on; NASA's and EUMETSAT's processed wind records need only a free account.":
        "ISRO's full archive at MOSDAC needs an approved account and may not be passed on; NASA's and EUMETSAT's processed wind records need only an account.",
    "Free, no account: GFZ's ISDC archive.": "",
    "Free, no account: DTU Space's anonymous FTP archive.": "",
    "Free with an account at CNES's AVISO+ data center, but the original files may not be re-shared in bulk without CNES's permission; China's own archive serves only Chinese citizens.":
        "The original files may not be re-shared in bulk without CNES's permission; China's own archive serves only Chinese citizens.",
    "Free with an account: wind data from NASA Earthdata or the EUMETSAT Data Centre, and other data at ISRO's MOSDAC.":
        "Wind data from NASA Earthdata or the EUMETSAT Data Centre; other data at ISRO's MOSDAC.",
    # upcoming: what the terms will be, without a badge
    "Not released yet. It will be free from the EUMETSAT Data Store with an account; hourly images and derived products will be open to all, but the full-rate original data may not be passed on, and data under an hour old will be free only for personal, educational and research use.":
        "Not released yet. It will need a EUMETSAT Data Store account; hourly images and derived products will be open to all, but the full-rate original data may not be passed on, and data under an hour old will be free only for personal, educational and research use.",
    "Not released yet; it will be free with an account at EUMETSAT, under the Copernicus data policy.":
        "Not released yet; it will need a EUMETSAT account, under the Copernicus data policy.",
    "Free, but so far only sample datasets, sent after an emailed application is approved by China's National Satellite Meteorological Center.":
        "So far only sample datasets, sent after an emailed application is approved by China's National Satellite Meteorological Center.",
    "Not released yet; it will be free with an account at the EUMETSAT Data Store, under the Copernicus data policy.":
        "Not released yet; it will need a EUMETSAT Data Store account, under the Copernicus data policy.",
    "Not released yet; it will be free with an account at the EUMETSAT Data Store, for any use with credit.":
        "Not released yet; it will need a EUMETSAT Data Store account, for any use with credit.",
    "Not released yet; it will be free from the EUMETSAT Data Store with an account, but the original data may not be passed on.":
        "Not released yet; it will need a EUMETSAT Data Store account, and the original data may not be passed on.",
    "Not released yet; it will be free with an account at the Copernicus Data Space Ecosystem or EUMETSAT.":
        "Not released yet; it will need an account at the Copernicus Data Space Ecosystem or EUMETSAT.",
    "Not released yet; NASA will release the data after checkout, free with an account at NASA Earthdata.":
        "Not released yet; NASA will release the data after checkout, with a NASA Earthdata login.",
    "Not released yet. Free with an ESA account, but only for your own research and applications; anyone you pass the data to must accept ESA's terms.":
        "Not released yet. It will need an ESA account, for your own research and applications only; anyone you pass the data to must accept ESA's terms.",
}

# ── extra source fields a rewritten line now draws on (all already on the entry) ───────────────
FROM = {
    "noaa-18": {"status_line": ["status", "verification.note"]},
    "noaa-15": {"access_line": ["access", "access_quote", "data.portal"]},
}
