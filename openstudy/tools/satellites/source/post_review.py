"""Corrections from the post-publication reviews (2026-10-02), applied to inventory.json and reader.json.

Each correction names its source and quotes it; the quote is stored on the entry
(verification.post_review), so check_reader.py can trace every date and number in the new lines to
it. Re-runnable: it sets values, it does not append twice. Run from this folder, then rebuild:

    python3 post_review.py && python3 check_reader.py
    python3 ../build.py --inventory inventory.json      (from openstudy/tools/satellites/)
"""
import json

INV, RD = "inventory.json", "reader.json"
inv = json.load(open(INV)); rd = json.load(open(RD))
by_id = {e["id"]: e for e in inv["satellites"]}
R = rd["entries"]

FIX = [
 dict(id="aura", source="https://www.planetary.org/articles/analyzing-the-fy-2027-nasa-budget-request ; "
      "https://www.nasa.gov/wp-content/uploads/2026/04/fiscal-year-2027-full-budget-request.pdf",
      quote="The FY2027 request has no line naming Aura; the Planetary Society lists 'likely terminated science "
            "missions ... identifiable only by their absence ... NASA has not provided a response'. Aura data to "
            "1 October 2026; no orbit-keeping burns since early 2023 (final DMUs January 2023). TLE of 1 October "
            "2026: period 98.53 min, inclination 98.35 deg.",
      set={"orbit.period_min": 98.53, "orbit.inclination_deg": 98.35},
      lines={"status_line": "In good health in an extended mission, with data up to 1 October 2026. NASA's 2027 "
             "budget request has no line for Aura, which the Planetary Society reads as a proposed end; NASA has "
             "not said so. With no orbit-keeping burns since early 2023, its equator crossing is drifting later."}),
 dict(id="dscovr", source="https://cmr.earthdata.nasa.gov/search/granules.json?short_name=DSCOVR_NISTAR_L1A&sort_key=-end_date ; "
      "https://www.earthdata.nasa.gov/data/catalog/larc-cloud-dscovr-epic-l1b-4",
      quote="DSCOVR_NISTAR_L1A v3 newest granules nist_1a_20250701 and nist_1a_20250702 (to 2 July 2025); the newest "
            "calibrated L1B granule nist_1b_20250423 runs to 23 April 2025. EPIC images to 28 September 2026, after "
            "an outage from 15 July to 9 October 2025. The old DOI link redirects to a 404.",
      set={"data.portal": "NASA Earthdata https://www.earthdata.nasa.gov/data/catalog/larc-cloud-dscovr-epic-l1b-4 "
                          "(EPIC Level 1B v4); EPIC images also at https://epic.gsfc.nasa.gov/"},
      lines={"status_line": "Its EPIC camera is working, with images up to 28 September 2026, after an outage from "
             "15 July to 9 October 2025. The newest public data from its NISTAR radiometer are from 2 July 2025, and "
             "its calibrated NISTAR data end on 23 April 2025."}),
 dict(id="himawari-9", source="https://www.jma.go.jp/jma/jma-eng/satellite/index.html",
      quote="JMA: Himawari-9 'Observation period (JFY) ... From 2022 to 2030 (scheduled)'. Japan's fiscal year 2030 "
            "runs from April 2030 to March 2031. Himawari-10 launch 2030 at the earliest.",
      set={"end": {"date": "2031-03", "kind": "scheduled end of observations",
                   "text": "JMA schedules Himawari-9's observations for Japan's fiscal years 2022 to 2030; fiscal year "
                           "2030 runs from April 2030 to March 2031.",
                   "source": "https://www.jma.go.jp/jma/jma-eng/satellite/index.html"}},
      lines={"end_line": "JMA schedules its observations to end in Japan's 2030 fiscal year, which runs from April "
             "2030 to March 2031. Its successor, Himawari-10, is due in 2030 at the earliest."}),
 dict(id="elektro-l-no-4", source="https://electro.ntsomz.ru/electro/electrol4/ (and its image archive)",
      quote="The download button offers 1080 px images; the page also links an image archive (shared login printed "
            "on the page) holding full-resolution originals, e.g. 261002_0000_original_RGB.jpg, 11136 x 11136 px. "
            "Each time slot holds only JPEGs; no calibrated data.",
      lines={"status_line": "Working normally at 165.8° E, one of four Elektro-L satellites in service.",
             "access_line": "Only colour JPEG images are free from the Roscosmos Elektro-L website: 1080-pixel "
             "images from its download button, and full-resolution originals, 11136 pixels across, from its image "
             "archive, whose shared login is printed on the page; the calibrated measurements are not posted."}),
 dict(id="landsat-9", source="https://www.usgs.gov/landsat-missions/news/landsat-9-returns-normal-operations-following-brief-safehold",
      quote="'It began on Friday, October 17, 2025 ... preliminary imaging resumed ... on October 22, 2025'; 'Nominal "
            "science mission operations and data collection resumed on Friday October 24, 2025'. A safehold from "
            "17 October 2025; imaging back on 22 October 2025; normal on 24 October 2025.",
      lines={"status_line": "Working normally since 24 October 2025, after a safehold stopped imaging from 17 to "
             "22 October 2025."}),
 dict(id="suomi-npp", source="https://service.eumetsat.int/tle/javascript/data_content_npp.js ; "
      "https://www.ospo.noaa.gov/operations/jpss/status.html",
      quote="EUMETSAT element set of 2 October 2026: inclination 98.8036 deg (OSPO 98.79 deg); the northbound "
            "equator crossing computed from it is about 13:38 local time, against the nominal 13:25 (the same "
            "method gives NOAA-21 13:25). Altitude 824 km.",
      set={"orbit.inclination_deg": 98.8},
      lines={"orbit_line": "Sun-synchronous, about 824 km up; built to cross the equator at 13:25 local time heading "
             "north, it now crosses at about 13:38."}),
 dict(id="sentinel-5p", source="Copernicus Data Space Ecosystem product footprints, orbits 46470 and 46477",
      quote="Equator crossings of orbits 46470 (1 October 2026) and 46477 (2 October 2026) both at 13:42.6 local "
            "time, so about 13:43; SentiWiki's 13:30 is the design value. Altitude 824 km.",
      lines={"orbit_line": "Sun-synchronous, about 824 km up; built to cross the equator at 13:30 local time heading "
             "north, it now crosses at about 13:43."}),
 dict(id="enmap", source="https://geoservice.dlr.de/eoc/ogc/stac/v1/ (ENMAP_HSI_L2A) ; "
      "https://www.enmap.org/data/resources/EnMAP_Data_License.pdf",
      quote="Newest L2A item ENMAP01-____L2A-DT0000218643_20261001T134823Z (1 October 2026). Licence: use 'for "
            "commercial and non-commercial use', the right 'to share the data with any affiliated user', and the "
            "licensee may not 'sell, lease, rent or sub-license', 'distribute ... through a public network ... in a "
            "format that allows manipulation', or 'transfer ... to any third party except to an Affiliated user'.",
      lines={"status_line": "In its operational phase and still imaging, with images as recent as 1 October 2026.",
             "access_line": "Free, for commercial and non-commercial use, with an account at the EnMAP Instrument "
             "Planning Portal, but the data may not be sold, passed to anyone outside your own affiliated users, or "
             "posted online in a form others can work with."}),
 dict(id="emit", source="NASA CMR, granule EMIT_L2A_RFL_002_20260930T034035",
      quote="Newest EMIT L2A granule 20260930T034035, i.e. 30 September 2026. Extended mission since early 2024.",
      lines={"status_line": "In an extended mission since early 2024; the newest data are from 30 September 2026."}),
 dict(id="tanager-1", source="https://carbonmapper.org/terms ; https://api.carbonmapper.org/api/v1/catalog/plumes/annotated",
      quote="Terms: 'Non-Commercial basis only, and (b) in furtherance of the Purpose'; 'Purpose means the use of the "
            "Data Product(s) to drive greenhouse gas emission reductions'; a 'revocable license'. Newest plume "
            "scenes dated 2 September 2026 (published 30 days after detection). Near-nadir scenes put the "
            "equator crossing at 11:47 to 11:50, about 11:50. Altitude about 435 km.",
      lines={"status_line": "Working; Carbon Mapper's public catalogue has plume detections from it dated "
             "2 September 2026.",
             "access_line": "Free, but only for non-commercial work that helps cut greenhouse-gas emissions, with "
             "credit, under a revocable licence from Carbon Mapper; its other data are sold by Planet.",
             "orbit_line": "Sun-synchronous, about 435 km up, crossing the equator at about 11:50 local time, "
             "heading south."}),
 dict(id="gcom-w", source="https://gportal.jaxa.jp/gpr/notice/notice/view/1497?lang=en ; "
      "https://www.ospo.noaa.gov/data/messages/2026/09/MSG_20260917_1655.html",
      quote="JAXA notice 1497: from 2 September 2026 the AMSR2 Standard Level 1 products and the Level 2 snow-depth "
            "and soil-moisture products are provided 4 times a day instead of 14 to 15; the other Level 2 and all "
            "Level 3 products are unchanged. NOAA moved to AMSR3 products on 2 September 2026. Design life 5 years.",
      lines={"status_line": "Working well past its 5-year design life. Since 2 September 2026 JAXA delivers its "
             "Level 1 products, and its snow-depth and soil-moisture products, 4 times a day instead of 14 to 15; "
             "its other products are unchanged. NOAA switched to the newer AMSR3 that day."}),
 dict(id="smap", source="https://nsidc.org/data/user-resources/data-announcements",
      quote="NSIDC, 11 August 2026: 'All Standard products for that time period are currently being reprocessed "
            "... Near Real-Time products will not be replaced' (14 May to 28 July 2026). Radar failed 7 July 2015; "
            "data run to 1 October 2026.",
      lines={"status_line": "In an extended mission, working on its radiometer alone since its radar failed on "
             "7 July 2015; data run to 1 October 2026. Its standard products from 14 May to 28 July 2026 had a "
             "location error and are being reprocessed."}),
 dict(id="hy-2b", source="https://stac.marine.copernicus.eu/metadata/SEALEVEL_GLO_PHY_L3_NRT_008_044/product.stac.json ; "
      "https://marine.copernicus.eu/user-corner/service-commitments-and-licence",
      quote="Copernicus Marine distributes HY-2B along-track sea-surface heights "
            "(cmems_obs-sl_glo_phy-ssh_nrt_h2b-l3-duacs); 'This Licence is granted free of charge'; a free account "
            "is needed. OSI SAF winds are free with EUMETSAT's credit; NSOAS serves only PRC citizens.",
      lines={"access_line": "Only products made from it by others are free: its winds from EUMETSAT's OSI SAF, with "
             "credit, and its sea-surface heights from Copernicus Marine, with an account; China's own archive "
             "serves only Chinese citizens."}),
 dict(id="mss-1a", source="https://mss.must.edu.mo/introduction.html",
      quote="MUST: 'the life time is designed longer than 5 years'. CEOS's May 2035 end rests on a wrong launch "
            "year (2025; the satellites are 2023-069A/B).",
      lines={"end_line": "No end date announced; designed to last more than five years."}),
 dict(id="mss-1b", source="https://mss.must.edu.mo/introduction.html",
      quote="MUST: 'the life time is designed longer than 5 years'. CEOS's May 2035 end rests on a wrong launch "
            "year (2025; the satellites are 2023-069A/B).",
      lines={"end_line": "No end date announced; designed to last more than five years."}),
 dict(id="earthcare", source="https://earth.esa.int/eogateway/news/earthcare-lifetime-update-mission-targets-2034-and-beyond",
      quote="ESA, 28 July 2025: 'could remain operational for at least 10 years ... This would extend the mission "
            "lifetime to 2034 and possibly beyond'; 'fuel is not the only factor ... CPR is expected to last until "
            "at least 2030'.",
      lines={"end_line": "No end date announced; ESA says its fuel could last to 2034 or beyond, though its "
             "instruments may not: the radar is expected to last until at least 2030."}),
 dict(id="icesat-2", source="https://www.nasa.gov/wp-content/uploads/2026/04/fiscal-year-2027-full-budget-request.pdf",
      quote="FY2027 request: 'The 2023 Senior Review approved extended mission operations for ICESat-2 through "
            "FY 2026. NASA will allocate ICESat-2 funding beyond FY 2026 based on the 2026 Senior Review'; it "
            "supports 'continued operations of high-impact missions such as ... ICESat-2'. FY 2026 ends in "
            "September 2026; the request is for 2027.",
      lines={"end_line": "No end date announced. NASA's approval ran through September 2026; its 2027 budget "
             "request supports continuing the mission, with funding set by NASA's 2026 review of extended "
             "missions."}),
 dict(id="meteosat-10", source="https://user.eumetsat.int/strapi/api/service-statuses?filters[slug]=meteosat-orbital-parameters&populate=*",
      quote="EUMETSAT orbital parameters, epoch 28 September 2026: Meteosat-10 inclination I = 4.8903373 deg, mean "
            "longitude 0.08 deg; about 35,800 km up.",
      lines={"orbit_line": "Over the equator at 0° longitude, about 35,800 km up; its orbit is now tilted about "
             "4.9°, so each day it swings that far north and south of the equator."}),
 dict(id="meteosat-11", source="Element set in openstudy/src/data/orbits.json (2 October 2026)",
      quote="Meteosat-11 inclination about 3.46 deg at 9.5 deg E; about 35,800 km up.",
      lines={"orbit_line": "Over the equator at 9.5° E, about 35,800 km up; its orbit is now tilted about 3.5°, "
             "so each day it swings that far north and south of the equator."}),
 dict(id="nisar", source="NASA NISAR Science Users' Handbook, 2nd ed. (Oct 2025), Table 4-4 ; https://nisar-docs.asf.alaska.edu/nisar-intro/",
      quote="'Incidence Angle Range 34-47 deg', 'Swath Width >240 km'; at 747 km the strip runs about 440 to 680 km "
            "from the track. 'NISAR is a left-looking mission'.",
      set={"offset_km": [440, 680], "look": "left"}),
 dict(id="biomass", source="https://earth.esa.int/eogateway/missions/biomass/description",
      quote="ESA: 'The SAR will operate in a standard stripmap left-looking imaging geometry. The satellite will "
            "roll in orbit, enabling access to three swaths.'",
      set={"look": "left"}),
 dict(id="sentinel-1c", source="https://sentiwiki.copernicus.eu/web/s1-products",
      quote="'The Sentinel-1 C-band radar antenna beam illuminates the ground to the right side of the satellite'.",
      set={"look": "right"}),
 dict(id="sentinel-1d", source="https://sentiwiki.copernicus.eu/web/s1-products",
      quote="'The Sentinel-1 C-band radar antenna beam illuminates the ground to the right side of the satellite'.",
      set={"look": "right"}),
 dict(id="sentinel-1b", source="https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Mission_ends_for_Copernicus_Sentinel-1B_satellite",
      quote="ESA, 3 August 2022: 'ESA and the European Commission announce that it is the end of the mission for "
            "Sentinel-1B.' It failed on 23 December 2021; passivated 12 September 2024; re-entry expected in about "
            "24 years.",
      lines={"status_line": "Failed on 23 December 2021; ESA and the European Commission declared the end of its "
             "mission on 3 August 2022. After its orbit was lowered it was passivated on 12 September 2024, and ESA "
             "expects it to re-enter in about 24 years."}),
 dict(id="cloudsat", source="https://www.eoportal.org/satellite-missions/cloudsat ; https://science.nasa.gov/mission/cloudsat/",
      quote="'CloudSat is being monitoring and controlled from a USAF facility using the Air Force Satellite Control "
            "Network (AFSCN)'; 'The CloudSat Project is managed for NASA by JPL'.",
      lines={"operator_line": "Flown for NASA from a U.S. Air Force (later Space Force) facility; NASA's Jet "
             "Propulsion Laboratory managed the mission, and Colorado State University processes the data"}),
 dict(id="radarsat-1", source="s3://radarsat-r1-l1-cog (listed without an account, 2 October 2026) ; "
      "https://www.asc-csa.gc.ca/eng/satellites/radarsat1/data-access.asp",
      quote="The AWS bucket holds 571,262 processed GeoTIFFs from 1996 to 2013 (about 55 TB); the CSA says "
            "RADARSAT-1 'captured approximately 1.8 million images'. Open Government Licence - Canada; no AWS "
            "account required.",
      lines={"access_line": "Free, no account: about 570,000 processed images from 1996 to 2013 on Amazon Web "
             "Services, under the Open Government Licence – Canada; the full archive, raw data included, is at "
             "Natural Resources Canada's EODMS."}),
 dict(id="methanesat", source="https://developers.google.com/earth-engine/datasets/catalog/projects_edf-methanesat-ee_assets_public-preview_L3concentration ; "
      "https://www.methanesat.org/frequently-asked-questions",
      quote="Public-preview L3 data cover 2024-05-22 to 2025-06-14. 'MethaneSAT may (in its sole discretion) grant you "
            "access to the Data'; 'You may not distribute ... L3 Data or L4 Data in its raw form'; 'Commercial "
            "entities need a paid subscription to use GEE'; Google Cloud 'egress fees apply'. Contact lost 20 June "
            "2025. Orbit about 590 km; OSCAR's 13:00 crossing disagrees with launch geometry (about 13:41).",
      lines={"status_line": "Lost: contact failed on 20 June 2025 and the satellite lost power. Its data from "
             "May 2024 to mid-June 2025 are available as a public preview on Google Earth Engine and Google Cloud.",
             "access_line": "Free on request for research and non-commercial users, but MethaneSAT decides who gets "
             "access and the raw maps may not be passed on; commercial users pay for Earth Engine, and Google Cloud "
             "downloads carry egress fees. Its web viewer is open to all.",
             "orbit_line": "Flew a sun-synchronous orbit about 590 km up, crossing the equator in the early "
             "afternoon, heading south."}),
 dict(id="noaa-18", source="https://www.ospo.noaa.gov/operations/poes/status.html ; https://space.oscar.wmo.int/satellites/view/noaa_18",
      quote="OSPO: 'LTAN: 22:47', 'All LTAN values are valid as of January 04, 2024', i.e. 4 January 2024 (so 10:47 heading south); "
            "OSCAR: 'The ECT, initially 13:30 asc, is drifting'. Altitude 854 km.",
      lines={"orbit_line": "Flew a sun-synchronous orbit about 854 km up; its equator crossing drifted from about "
             "13:30 heading north at launch to about 10:47 heading south by January 2024. It remains in orbit."}),
 dict(id="odin", source="https://sscspace.com/news/odin-in-final-year-as-operational-satellite/",
      quote="SSC, 6 May 2025: 'Orbit altitude (start) 610 km ... Orbit altitude (today) 450 km'. Re-entered 3 August "
            "2026; crossing 18:00 heading north.",
      lines={"orbit_line": "Flew a sun-synchronous orbit that started about 610 km up and had sunk to about 450 km "
             "by 2025, crossing the equator at 18:00 local time heading north; it re-entered in 2026."}),
 dict(id="aeolus", source="https://www.esa.int/Applications/Observing_the_Earth/FutureEO/Aeolus/Aeolus_a_historic_end_to_a_trailblazing_mission",
      quote="Retired 30 April 2023; 'the first assisted reentry of its kind'; 're-entered Earth's atmosphere "
            "successfully on 28 July at around 19:00 UTC above Antarctica' (2023).",
      lines={"status_line": "Retired on 30 April 2023 and guided down in the first assisted re-entry of its kind; "
             "it re-entered above Antarctica on 28 July 2023."}),
]

def set_path(e, path, value):
    parts = path.split("."); cur = e
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            cur[p] = {}
        cur = cur[p]
    cur[parts[-1]] = value

missing = []
for f in FIX:
    e = by_id.get(f["id"]); r = R.get(f["id"])
    if e is None or r is None:
        missing.append(f["id"]); continue
    for path, value in (f.get("set") or {}).items():
        set_path(e, path, value)
    pr = e.setdefault("verification", {}).setdefault("post_review", [])
    note = {"date": "2026-10-02", "source": f["source"], "quote": f["quote"],
            "set": f.get("set") or {}, "lines": sorted((f.get("lines") or {}).keys())}
    pr[:] = [x for x in pr if x.get("source") != f["source"]] + [note]
    frm = r.setdefault("from", {})
    for k, text in (f.get("lines") or {}).items():
        r[k] = text
        frm[k] = sorted(set((frm.get(k) or []) + ["verification.post_review"]))
json.dump(inv, open(INV, "w"), indent=1, ensure_ascii=False)
json.dump(rd, open(RD, "w"), indent=1, ensure_ascii=False)
print(f"applied {len(FIX) - len(missing)} corrections; missing ids: {missing}")
