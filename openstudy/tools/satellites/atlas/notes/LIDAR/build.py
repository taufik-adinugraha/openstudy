"""Builds SCR/parts/LIDAR.json (scratch helper for the LIDAR batch)."""
import json
import os

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
D = "2026-10-10"


def S(url, publisher, kind, quote, via=None):
    s = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": D}
    if via:
        s["via"] = via
    return s


def spec(kind, wavelength, text, src, bands=None, rng=None, unit=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit,
            "radar_band": None, "centre_frequency": None, "frequency_unit": None,
            "wavelength": wavelength, "wavelength_unit": "nm" if wavelength else None,
            "text": text, "src": src}


# ---------------------------------------------------------------- ATLID
ESA_ATLID = "https://earth.esa.int/eogateway/instruments/atlid"
WEHR = "https://amt.copernicus.org/articles/16/3581/2023/amt-16-3581-2023.pdf"
atlid = {
    "id": "atlid", "acronym": "ATLID", "name": "Atmospheric Lidar",
    "satellites": ["earthcare"],
    "type": "lidar",
    "measures": "Ultraviolet laser light scattered back by aerosols (fine particles such as dust and smoke), thin cloud and air molecules, recorded by height in a thin curtain beneath the satellite.",
    "spectrum": spec("lidar", [354.8],
                     "one ultraviolet laser wavelength, 354.8 nm (about 355 nm), pulsed 51 times a second; the echo is split into three channels: particles seen in two polarisations, and air molecules",
                     [1, 2, 4]),
    "ground_detail": {"best": 30, "typical": 285, "unit": "m",
                      "text": "a laser spot 30 m or less across, sampled every 285 m along the track; height steps of about 103 m up to 20.2 km, and 500 m above that",
                      "src": [0, 1]},
    "swath": None,
    "revisit": {"text": "repeats its ground track every 25 days", "scope": "not imaging", "src": [6]},
    "per_satellite": [],
    "infer": "Where aerosol layers and thin cloud sit in the air, how much light they block and what type of particle they hold. Its profiles are combined with the cloud radar and imager on the same satellite to describe whole cloud scenes and their effect on sunlight and heat. Thick cloud stops the laser, so what lies below it is missed.",
    "sources": [
        S(ESA_ATLID, "ESA (Earth Online)", "agency",
          "ATLID measures atmospheric profiles in a direction close to the nadir (3 degree shift along the satellite track), with a vertical resolution of about 103 m (for ground to 20.2 km altitude) and 500 m (for 20.2-40 km altitude)."),
        S(ESA_ATLID, "ESA (Earth Online)", "agency",
          "Operating Wavelength | 354.8 nm ... Receiver Footprint Diameter | ≤ 30 m ... Along Track Sampling Interval | 285 m (2 shots accumulated onboard)"),
        S(ESA_ATLID, "ESA (Earth Online)", "agency",
          "The instrument transmitter emits short laser pulses at ~355 nm with a repetition rate of 51 Hz"),
        S("https://earth.esa.int/eogateway/missions/earthcare", "ESA (Earth Online)", "agency",
          "The Atmospheric Lidar (ATLID) provides vertical profiles of aerosols and thin clouds. It operates at a wavelength of 355 nm and has a high-spectral resolution receiver and depolarisation channel."),
        S(WEHR, "Wehr et al. 2023, Atmos. Meas. Tech. 16, 3581 (ESA/JAXA mission team), doi:10.5194/amt-16-3581-2023", "paper",
          "the ATLID has three receiver channels, referred to as the cross-polar channel, and the Rayleigh and Mie channels (which are both co-polar)."),
        S(WEHR, "Wehr et al. 2023, Atmos. Meas. Tech. 16, 3581 (ESA/JAXA mission team), doi:10.5194/amt-16-3581-2023", "paper",
          "Its telescope footprint is < 30 m."),
        S("https://earth.esa.int/eogateway/missions/earthcare/description", "ESA (Earth Online)", "agency",
          "Repeat Cycle | 25 days/389 orbits"),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=374", "CEOS EO Handbook", "ceos",
          "300 m horizontal (TBC)"),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "sampled every 285 m along the track", "src": [1]},
                    {"text": "300 m horizontal", "src": [7]}],
         "show": "sampled every 285 m along the track",
         "why": "ESA's own key-parameter table gives 285 m (two shots summed on board); the CEOS 300 m figure is marked 'TBC' (to be confirmed)."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it profiles one line beneath the satellite, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/atlid"],
}

# ---------------------------------------------------------------- CALIOP
FINAL = "https://assets.science.nasa.gov/content/dam/science/missions/calipso/CALIPSO-Final-Report-NASA_TP%E2%80%932026000771.pdf"
FINAL_PUB = "NASA/CNES CALIPSO Final Report (NASA Technical Publication, 2026)"
SCI = "https://science.nasa.gov/mission/calipso/"
ED_CALIOP = "https://www.earthdata.nasa.gov/data/instruments/caliop"
caliop = {
    "id": "caliop", "acronym": "CALIOP", "name": "Cloud-Aerosol Lidar with Orthogonal Polarization",
    "satellites": ["calipso"],
    "type": "lidar",
    "measures": "Laser light at two wavelengths scattered back by clouds, aerosols (fine particles such as dust and smoke) and the ground, recorded by height, with the green echo split by polarisation (the direction in which the light waves vibrate) to tell round particles from irregular ones.",
    "spectrum": spec("lidar", [532, 1064],
                     "two laser wavelengths, 532 nm (green) and 1064 nm (near infrared); the 532 nm echo is split into two polarisations, giving three channels",
                     [1, 5]),
    "ground_detail": {"best": 70, "typical": 333, "unit": "m",
                      "text": "a laser spot about 70 m across, one every 333 m along the track; height steps of 30 to 60 m",
                      "src": [3, 4]},
    "swath": None,
    "revisit": {"text": "repeated its ground track every 16 days until 2018, when it moved to a lower orbit",
                "scope": "not imaging", "src": [6]},
    "per_satellite": [
        {"satellites": ["calipso"],
         "note": "Its first laser was taken out of service on 16 February 2009; the backup laser took over on 12 March 2009 and ran until it was switched off on 21 June 2023.",
         "src": [7]},
    ],
    "infer": "How high clouds and aerosol layers sit, how thick they are, and whether their particles are round droplets or irregular ice crystals and dust. Its long record shows how dust, smoke and volcanic aerosol spread through the air. It sees only a thin line below the satellite, and thick cloud blocks the laser.",
    "sources": [
        S(SCI, "NASA Science", "agency",
          "Cloud–Aerosol Lidar with Orthogonal Polarization (CALIOP). Two-wavelength, polarization lidar capable of providing aerosol and cloud profiles and properties."),
        S(FINAL, FINAL_PUB, "agency",
          "Cloud-Aerosol Lidar with Orthogonal Polarization (CALIOP) was designed to acquire profile observations over the globe at two wavelengths (532 nm and 1064 nm) to gain insight into the relative size of suspended atmospheric matter"),
        S(FINAL, FINAL_PUB, "agency",
          "Ground spot size Ground spot spacing Vertical resolution ... ~80 m 335 m 30 m/60 m"),
        S(ED_CALIOP, "NASA Earthdata", "agency",
          "Resolution Spatial 333 m Spectral 532 nm, 1064 nm Temporal 16 days Vertical 30-60 m"),
        S("https://ntrs.nasa.gov/api/citations/20070035884/downloads/20070035884.pdf",
          "Winker, Hunt and McGill, Initial Performance Assessment of CALIOP (NASA Technical Reports Server)", "paper",
          "laser beam to produce a beam diameter of 70 meters at the Earth's surface."),
        S("https://ntrs.nasa.gov/api/citations/20080043591/downloads/20080043591.pdf",
          "Winker, Hunt and Weimer, The on-orbit performance of the CALIOP lidar on CALIPSO (NASA Technical Reports Server)", "paper",
          "Backscatter measurements are made for two orthogonal polarizations at 532 nm ... Each of the three beam components goes to its own detector."),
        S(FINAL, FINAL_PUB, "agency",
          "In 2018, CALIPSO and CloudSat descended out of the A-Train ... These parameters yielded an orbit mean altitude of 705 km, and an orbit repeat cycle of 16 days. Following the descent of CALIPSO into the C-Train, the mean orbit altitude decreased to 688 km and the other orbital parameters changed."),
        S(FINAL, FINAL_PUB, "agency",
          "The primary laser was taken out of service on 16 February 2009. The backup laser was activated on 12 March 2009 ... The backup laser continued to produce valuable measurements until the end of the science phase when it was deactivated on 21 June 2023."),
        S("https://ntrs.nasa.gov/api/citations/20060027795/downloads/20060027795.pdf",
          "Winker, Pelon and McCormick, Initial results from CALIPSO (NASA Technical Reports Server)", "paper",
          "channels, passband footprint sampling resolution: ... 1064 nm total, 450 pm 90 m 30-60 m vertical 333 m horizontal"),
        S(FINAL, FINAL_PUB, "agency",
          "active sensors such as CALIPSO and CloudSat have a zero-width swath."),
        S(SCI, "NASA Science", "agency",
          "CALIPSO concluded science operations on August 1, 2023"),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "a spot 70 m across", "src": [4]},
                    {"text": "about 80 m", "src": [2]},
                    {"text": "90 m", "src": [8]}],
         "show": "about 70 m",
         "why": "70 m is the instrument team's figure for the laser beam on the ground; the 90 m in the 2006 table appears to be the receiver's field of view (130 microradians from 705 km, our arithmetic), and the final report rounds to ~80 m."},
        {"field": "ground_detail",
         "values": [{"text": "one spot every 333 m", "src": [3]},
                    {"text": "one spot every 335 m", "src": [2]}],
         "show": "333 m",
         "why": "NASA Earthdata and the data products (named '333m') use 333 m; the final report and a 2008 team paper give 335 m. The difference is within the change in ground speed with altitude."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it profiles one line beneath the satellite, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/caliop"],
}

# ---------------------------------------------------------------- IIR
iir = {
    "id": "iir", "acronym": "IIR", "name": "Imaging Infrared Radiometer",
    "satellites": ["calipso"],
    "type": "thermal infrared imager",
    "measures": "Heat given off by cloud, mainly thin ice cloud, and by the surface below it, in three thermal infrared channels, in a narrow strip centred on the lidar track.",
    "spectrum": {"kind": "infrared", "bands": 3, "range": [8.65, 12.05], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "3 channels, at 8.65, 10.6 and 12.05 µm (thermal infrared)", "src": [0, 1]},
    "ground_detail": {"best": 1, "typical": 1, "unit": "km", "text": "1 km pixels", "src": [0, 3]},
    "swath": {"km": 64, "text": "64 km, centred on the lidar track", "src": [0]},
    "revisit": {"text": "passed over the same strip every 16 days until 2018, when the satellite moved to a lower orbit",
                "scope": "one satellite", "src": [5]},
    "per_satellite": [],
    "infer": "The size of ice crystals in thin cirrus cloud and how much heat such cloud absorbs and gives off, worked out together with the lidar profile through the same cloud. Its strip is narrow, so it describes the scene around the lidar track rather than whole regions.",
    "sources": [
        S(FINAL, FINAL_PUB, "agency",
          "Wavelengths 8.65, 10.6, and 12.05 μm Spectral resolution 0.98, 0.6 and 1.0 μm NETD, 250 K scene 0.09, 0.14, and 0.11K Calibration < 1K IFOV 1 km Swath 64 km centered on lidar track"),
        S(FINAL, FINAL_PUB, "agency",
          "The three IIR channels at 8.65, 10.6 and 12.05 μm were chosen specifically for retrieving cirrus microphysical properties."),
        S(SCI, "NASA Science", "agency",
          "Imaging Infrared Radiometer (IIR). Three-channel infrared imager that complements CALIOP and provides additional cloud properties."),
        S("https://www.earthdata.nasa.gov/data/instruments/iir", "NASA Earthdata", "agency",
          "IIR providing data about layer-average cloud properties and CALIOP sampling the same 1 km IIR pixel to acquire vertical profiles of the cloud layers"),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=696", "CEOS EO Handbook", "ceos",
          "TIR: 8.7 µm, 10.5 µm, and 12.0 µm (0.8 µm resolution)"),
        S(FINAL, FINAL_PUB, "agency",
          "In 2018, CALIPSO and CloudSat descended out of the A-Train ... These parameters yielded an orbit mean altitude of 705 km, and an orbit repeat cycle of 16 days. Following the descent of CALIPSO into the C-Train, the mean orbit altitude decreased to 688 km and the other orbital parameters changed."),
        S("https://ntrs.nasa.gov/api/citations/20060027795/downloads/20060027795.pdf",
          "Winker, Pelon and McCormick, Initial results from CALIPSO (NASA Technical Reports Server)", "paper",
          "The IIR provides calibrated radiances at 8.65 μm, 10.6 μm, and 12.05 μm over a 64 km swath. These wavelengths were chosen to optimize joint lidar/IIR retrievals of cirrus emissivity and particle size."),
    ],
    "disagreements": [
        {"field": "spectrum",
         "values": [{"text": "8.65, 10.6 and 12.05 µm", "src": [0]},
                    {"text": "8.7, 10.5 and 12.0 µm", "src": [4]}],
         "show": "8.65, 10.6 and 12.05 µm",
         "why": "The mission's final report and team papers give 8.65, 10.6 and 12.05 µm; the CEOS entry rounds them."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
}

# ---------------------------------------------------------------- ALADIN
ESA_AL = "https://earth.esa.int/eogateway/instruments/aladin"
ESA_ALD = "https://earth.esa.int/eogateway/instruments/aladin/description"
aladin = {
    "id": "aladin", "acronym": "ALADIN", "name": "Atmospheric Laser Doppler Instrument",
    "satellites": ["aeolus"],
    "type": "Doppler wind lidar",
    "measures": "The tiny change in colour (Doppler shift) of ultraviolet laser light scattered back by air molecules, particles and cloud droplets, which gives the speed of the wind along its line of sight at different heights.",
    "spectrum": spec("lidar", [355],
                     "one ultraviolet laser wavelength, 355 nm; two receivers, one for echoes from air molecules (Rayleigh) and one for echoes from particles, ice crystals and droplets (Mie)",
                     [0, 2]),
    "ground_detail": {"best": 10, "typical": 87, "unit": "km",
                      "text": "a wind profile every 10 km (winds from cloud and particle echoes) to 87 km (winds from clear air) along the track, in 24 layers 250 m to 2 km thick, up to about 30 km; the laser spot on the ground is around 8 m across",
                      "src": [3, 4, 8]},
    "swath": None,
    "revisit": {"text": "repeated its ground track every 7 days", "scope": "not imaging", "src": [5]},
    "per_satellite": [
        {"satellites": ["aeolus"],
         "note": "Retired on 30 April 2023; the satellite re-entered the atmosphere on 28 July 2023.",
         "src": [6]},
    ],
    "infer": "Wind speed along its line of sight, mostly the east-west wind, at many heights over the whole globe. Weather centres fed its winds into their forecasts. Thick cloud stops the laser, so winds below it are missed.",
    "sources": [
        S(ESA_AL, "ESA (Earth Online)", "agency",
          "The Atmospheric Laser Doppler Instrument (ALADIN), onboard the Aeolus mission, is a Direct Detection Doppler Wind Lidar operated in the ultra-violet spectral region (355 nm)."),
        S(ESA_AL, "ESA (Earth Online)", "agency",
          "The lidar is aimed 35° from nadir and 90° to the satellite track (on the side away from the Sun), in order to transmit and receive light perpendicular to the speed of the satellite. This allows ALADIN to determine the east-west horizontal component of the wind along most of its orbit around the Earth."),
        S(ESA_AL, "ESA (Earth Online)", "agency",
          "Two optical receivers measure the frequency of the light backscattered along the instrument line of sight by molecules ('Rayleigh signal'), and particles, ice crystals and water droplets ('Mie signal')."),
        S(ESA_ALD, "ESA (Earth Online)", "agency",
          "The processing of the backscatter signals produced line-of-sight wind-component profiles above thick clouds or down to the surface in clear air along the satellite track, every 10 (particle and cloud backscatter winds) to 87 (clear air backscatter winds) kilometres."),
        S(ESA_ALD, "ESA (Earth Online)", "agency",
          "Aeolus measured the average (mostly east-west) wind component in 24 vertical layers for each channel, resulting in wind profiles every 250 m to 2 km from the surface up to about 30 km (lower stratosphere)."),
        S("https://earth.esa.int/eogateway/missions/aeolus/description", "ESA (Earth Online)", "agency",
          "Aeolus flew in a Sun-synchronous orbit at a mean altitude of 320 km. Approximately 16 orbits were achieved per day and the satellite had a seven day repeat cycle with an orbital period of 90 minutes."),
        S("https://earth.esa.int/eogateway/missions/aeolus", "ESA (Earth Online)", "agency",
          "Aeolus, was launched into space on 22 August 2018 and was retired on 30 April 2023. ... It re-entered Earth’s atmosphere successfully on 28 July at around 19:00 UTC above Antarctica. ... data acquired during the End of Life phase before Aeolus' re-entry in July 2023."),
        S(ESA_ALD, "ESA (Earth Online)", "agency",
          "The data were provided to users in near-real-time (within three hours of sensing), and the wind product was used in operational weather forecasts by centres across the world."),
        S("https://arxiv.org/pdf/2310.08616",
          "Pierre Auger Collaboration with Lux, Krisch, Reitebuch (DLR), Huber, Wernham, Parrinello (ESA): Optica 11, 263 (2024)", "paper",
          "Thus, the footprint of the laser beam is around 8 m on the Earth’s surface from a satellite altitude of 320 km and an off-nadir angle of 37.7°, resulting in a range of 414 km."),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=375", "CEOS EO Handbook", "ceos",
          "One wind profile every 200 km along track, averaged over 50 km"),
        S("https://earth.esa.int/eogateway/missions/aeolus/objectives", "ESA (Earth Online)", "agency",
          "Profile separation | >200 km ... Horizontal integration | 50 km"),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "a wind profile every 10 to 87 km along the track", "src": [3]},
                    {"text": "one wind profile every 200 km, averaged over 50 km", "src": [9]}],
         "show": "a wind profile every 10 to 87 km along the track",
         "why": "ESA's instrument page describes the winds actually produced in orbit; the CEOS figures repeat the pre-launch observation requirements (ESA objectives page: profile separation >200 km, horizontal integration 50 km)."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it looks along one slanted line to the side of the track and records a single curtain of wind profiles, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/aladin"],
}

# ---------------------------------------------------------------- GLAS
GSFC_GLAS = "https://icesat.gsfc.nasa.gov/icesat/glas.php"
NSIDC_UG = "https://nsidc.org/sites/default/files/multi-glah01-v033-v034-userguide_0.pdf"
NSIDC_IS = "https://nsidc.org/data/icesat"
glas = {
    "id": "glas", "acronym": "GLAS", "name": "Geoscience Laser Altimeter System",
    "satellites": ["icesat"],
    "type": "laser altimeter and atmospheric lidar",
    "measures": "The time laser pulses take to bounce back from ice, land, water and cloud, which gives their height, plus green laser light scattered back by cloud and aerosol layers.",
    "spectrum": spec("lidar", [1064, 532],
                     "two laser wavelengths: 1064 nm (near infrared) for surface height and thick cloud tops, and 532 nm (green) for cloud and aerosol layers; 40 pulses a second",
                     [0, 1, 2]),
    "ground_detail": {"best": 70, "typical": 170, "unit": "m",
                      "text": "spots 70 m across, one every 170 m along the track", "src": [1]},
    "swath": None,
    "revisit": {"text": "repeated its ground track every 91 days (every 8 days in one orbit phase)",
                "scope": "not imaging", "src": [3]},
    "per_satellite": [
        {"satellites": ["icesat"], "note": "Its data run from 20 February 2003 to 11 October 2009.", "src": [7]},
    ],
    "infer": "How fast ice sheets were thinning between 2003 and 2009, and how thick sea ice was. Its spots also gave land heights and tree heights, and its green channel the heights of cloud and aerosol layers. Cloud blocks the laser.",
    "sources": [
        S(GSFC_GLAS, "NASA Goddard Space Flight Center (ICESat)", "agency",
          "The laser will transmit short pulses (4 nano seconds) of infrared light (1064 nanometers wavelength) and visible green light (532 nanometers)."),
        S(GSFC_GLAS, "NASA Goddard Space Flight Center (ICESat)", "agency",
          "Laser pulses at 40 times per second will illuminate spots (footprints) 70 meters in diameter, spaced at 170-meter intervals along Earth's surface."),
        S(NSIDC_UG, "NSIDC DAAC (NASA), GLAS/ICESat L1 and L2 Global Altimetry Data user guide", "agency",
          "GLAS has a 1064 nm laser channel for surface altimetry and dense cloud heights, and a 532 nm LIDAR channel for the vertical distribution of clouds and aerosols."),
        S(NSIDC_UG, "NSIDC DAAC (NASA), GLAS/ICESat L1 and L2 Global Altimetry Data user guide", "agency",
          "Repeat ground-track phase (1 = 8-day, 2 = 91-day, 3 = transfer orbit)"),
        S(NSIDC_IS, "NSIDC DAAC (NASA)", "agency",
          "GLAS collected observations along specific observational ground tracks, repeating observations every 180 days."),
        S("https://database.eohandbook.com/database/missionsummary.aspx?missionID=212", "CEOS EO Handbook", "ceos",
          "Repeat Cycle 183 days"),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=421", "CEOS EO Handbook", "ceos",
          "66 m spots separated by 170 m"),
        S("https://nsidc.org/data/glah06/versions/34", "NSIDC DAAC (NASA)", "agency",
          "Temporal Coverage: 20 February 2003 to 11 October 2009 ... Spatial Resolution: 60 m to 70 m"),
        S(NSIDC_UG, "NSIDC DAAC (NASA), GLAS/ICESat L1 and L2 Global Altimetry Data user guide", "agency",
          "Secondary objectives of GLAS are to measure sea ice roughness and thickness, cloud and atmospheric properties, land topography, vegetation canopy heights, ocean surface topography, and surface reflectivity."),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "70 m spots", "src": [1]},
                    {"text": "66 m spots", "src": [6]},
                    {"text": "60 m to 70 m", "src": [7]}],
         "show": "70 m",
         "why": "NASA Goddard's instrument page gives 70 m; the spot size changed between lasers and campaigns, which is why NSIDC gives a 60 to 70 m range and CEOS 66 m."},
        {"field": "revisit",
         "values": [{"text": "every 91 days (8 days in one phase)", "src": [3]},
                    {"text": "every 180 days", "src": [4]},
                    {"text": "183 days", "src": [5]}],
         "show": "every 91 days (8 days in one phase)",
         "why": "The data products themselves label their repeat ground-track phases as 8-day and 91-day; the 180- and 183-day figures are not tied to any orbit phase in the products."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it records a line of spots beneath the satellite, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/glas"],
}

# ---------------------------------------------------------------- ATLAS
I2_SPECS = "https://icesat-2.gsfc.nasa.gov/science/specs"
ATBD03 = "https://nsidc.org/sites/default/files/documents/technical-reference/icesat2_atl03_atbd_v007.pdf"
UG03 = "https://nsidc.org/sites/default/files/documents/user-guide/atl03-v007-userguide.pdf"
atlas = {
    "id": "atlas", "acronym": "ATLAS", "name": "Advanced Topographic Laser Altimeter System",
    "satellites": ["icesat-2"],
    "type": "laser altimeter (photon-counting lidar)",
    "measures": "The travel time of single particles of green laser light (photons) bounced back from ice, water, land, trees and cloud, which gives their height along six tracks.",
    "spectrum": spec("lidar", [532],
                     "one green laser wavelength, 532 nm, pulsed 10,000 times a second and split into six beams",
                     [0, 2]),
    "ground_detail": {"best": 11, "typical": None, "unit": "m",
                      "text": "spots about 11 m across, one every 0.7 m along each of the six tracks",
                      "src": [0, 8]},
    "swath": None,
    "revisit": {"text": "repeats its ground tracks every 91 days over the poles and oceans, with a monthly sub-cycle; over land it points off its track to build a denser grid. It reaches 88 degrees north and south.",
                "scope": "not imaging", "src": [1]},
    "per_satellite": [],
    "infer": "How fast ice sheets and glaciers are gaining or losing height, and how thick sea ice is. Over land it gives the height of the ground and of the trees on it. Cloud blocks the laser.",
    "sources": [
        S(I2_SPECS, "NASA Goddard Space Flight Center (ICESat-2)", "agency",
          "Number of beams | 6 organized in 3 pairs | Beam pattern | | Footprint size | 11 m | Field of view | 45 m | Pulse repetition frequency | 10kHz (~0.7m on the ground) | Laser wavelength | 532 nm"),
        S(I2_SPECS, "NASA Goddard Space Flight Center (ICESat-2)", "agency",
          "Inclination | 92 degrees (coverage up to 88 degrees north and south) ... Coverage | 91-day exact repeat orbit with monthly sub-cycle for the polar regions and oceans. Operational off-nadir pointing over land areas to generate a dense grid of data over 2 years"),
        S("https://icesat-2.gsfc.nasa.gov/mission", "NASA Goddard Space Flight Center (ICESat-2)", "agency",
          "measures the height of a changing Earth, one laser pulse at a time, 10,000 laser pulses a second."),
        S(ATBD03, "NASA ICESat-2 project, ATL03 Algorithm Theoretical Basis Document, Release 007 (via NSIDC)", "agency",
          "The beams within each pair have different transmit energies (‘weak’ and ‘strong,’ with an energy ratio between them of approximately 1:4) and are separated by 90 meters in the across-track direction. The beam pairs are separated by ~3.3 kilometers in the across-track direction"),
        S(ATBD03, "NASA ICESat-2 project, ATL03 Algorithm Theoretical Basis Document, Release 007 (via NSIDC)", "agency",
          "The track width for each ground track is approximately 14 meters, equal to the ATLAS footprint diameter."),
        S(ATBD03, "NASA ICESat-2 project, ATL03 Algorithm Theoretical Basis Document, Release 007 (via NSIDC)", "agency",
          "The track width is approximately the diameter of the spot on the surface which is approximately 17 meters** wide."),
        S(UG03, "NSIDC DAAC (NASA), ATL03 user guide, Version 7", "agency",
          "The ATLAS instrument uses a single laser and a beam splitter to illuminate six different “spots” that each trace out a ~11 m wide track (Magruder et al., 2020)"),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=998", "CEOS EO Handbook", "ceos",
          "6 spots 15 m in diameter separated by 1.5 cm along track"),
        S(UG03, "NSIDC DAAC (NASA), ATL03 user guide, Version 7", "agency",
          "The ATLAS instrument transmits laser pulses at 10 kHz. At the nominal ICESat-2 orbit altitude of 500 km, this yields approximately one transmitted laser pulse every 0.7 meters along ground tracks."),
        S("https://nsidc.org/data/icesat-2", "NSIDC DAAC (NASA)", "agency",
          "ATLAS has a single laser split into six beams and arranged in three pairs to better gauge the slope of Earth's surface."),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "11 m", "src": [0, 6]},
                    {"text": "about 14 m", "src": [4]},
                    {"text": "about 17 m", "src": [5]},
                    {"text": "15 m, spaced 1.5 cm along track", "src": [7]}],
         "show": "about 11 m",
         "why": "The mission's specification page and the current user guide give 11 m, a size measured in orbit (Magruder et al. 2020); 14 m and 17 m (the latter starred as a pre-launch value) remain in the algorithm document; the CEOS entry's 15 m and 1.5 cm spacing do not match the 0.7 m spacing NASA gives."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it records six narrow lines in three pairs, not a continuous strip; the pairs are about 3.3 km apart"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/atlas"],
}

# ---------------------------------------------------------------- GEDI
GEDI_SPEC = "https://gedi.umd.edu/instrument/specifications/"
gedi = {
    "id": "gedi-lidar", "acronym": "GEDI", "name": "Global Ecosystem Dynamics Investigation lidar",
    "satellites": ["gedi"],
    "type": "lidar (full-waveform laser altimeter)",
    "measures": "Near-infrared laser light reflected by leaves, branches and the ground beneath them, recorded as a waveform that shows how plant material is spread with height.",
    "spectrum": spec("lidar", [1064],
                     "one near-infrared laser wavelength, 1064 nm, from three lasers, each pulsing 242 times a second",
                     [0]),
    "ground_detail": {"best": 25, "typical": 25, "unit": "m",
                      "text": "spots averaging 25 m across, 60 m apart along each track; the 8 tracks are 600 m apart",
                      "src": [1, 2]},
    "swath": {"km": 4.2, "text": "4.2 km across, sampled by 8 lines of spots rather than imaged as a full strip", "src": [4]},
    "revisit": {"text": "samples land between 51.6° N and 51.6° S from the space station; it can be turned up to 6° to aim up to 40 km either side of the track, to fill gaps left by cloud",
                "scope": "not imaging", "src": [3]},
    "per_satellite": [
        {"satellites": ["gedi"],
         "note": "Placed in storage on the space station on 17 March 2023 and collected no data until it was reinstalled; it resumed work on 26 April 2024.",
         "src": [5]},
    ],
    "infer": "How tall forests are, how much of the ground their canopy covers and how leaves and branches are layered, and from these how much carbon forests store. It also gives the height of the ground under the trees. It only covers the band between 51.6° N and 51.6° S, and cloud blocks the laser.",
    "sources": [
        S(GEDI_SPEC, "University of Maryland GEDI mission team", "agency",
          "GEDI contains three Nd:YAG lasers, emitting 1064 nm light. These pulse 242 times per second with a power of 10 mJ, firing short pulses of light (14 ns long) down towards the Earth’s surface"),
        S(GEDI_SPEC, "University of Maryland GEDI mission team", "agency",
          "resulting in footprints averaging 25 m in diameter. Two of the lasers are full power, and one is split into two beams, producing a total of four beams."),
        S(GEDI_SPEC, "University of Maryland GEDI mission team", "agency",
          "This produces eight ground tracks; four power and four cover tracks. Footprints are separated by 60 m along-track and 600 m across track."),
        S(GEDI_SPEC, "University of Maryland GEDI mission team", "agency",
          "GEDI measurements are made over the Earth’s surface between 51.6° N and 51.6° S. GEDI can be rotated on the JEM by up to 6°, allowing the lasers to be pointed up to 40 km on either side of the ISS ground track. This capability is used to sample the Earth’s land surface as completely as possible, filling in gaps due to clouds."),
        S("https://lpdaac.usgs.gov/documents/997/GEDI01B_User_Guide_V21.pdf", "NASA LP DAAC, GEDI L1B user guide", "agency",
          "The GEDI instrument consists of three lasers that are split and beam dithered resulting in a total of eight beam ground transects that are spaced 600 meters (m) apart on the Earth’s surface in the cross-track direction. ... 4.2 km cross-track by one fourth of an ISS orbit alongtrack"),
        S("https://lpdaac.usgs.gov/products/gedi01_bv002/", "NASA LP DAAC", "agency",
          "The GEDI instrument was removed from the ISS and placed into storage on March 17, 2023. No data were acquired during the hibernation period from March 17, 2023, to April 24, 2024. GEDI has since been reinstalled on the ISS and resumed operations as of April 26, 2024."),
        S("https://gedi.umd.edu/mission/mission-overview/", "University of Maryland GEDI mission team", "agency",
          "The GEDI instrument is a geodetic-class, light detection and ranging (lidar) laser system comprised of 3 lasers that produce 8 parallel tracks of observations."),
        S("https://gedi.umd.edu/instrument/instrument-overview/", "University of Maryland GEDI mission team", "agency",
          "From GEDI waveforms, four types of structure information can be extracted: surface topography, canopy height metrics, canopy cover metrics, and vertical structure metrics."),
        S("https://www.earthdata.nasa.gov/data/instruments/gedi", "NASA Earthdata", "agency",
          "By accurately measuring forests in 3D, GEDI data play an important role in understanding the amounts of biomass and carbon forests store and how much they lose when disturbed."),
        S("https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID=1717", "CEOS EO Handbook", "ceos",
          "Global Ecosystem Dynamics Investigation Lidar ... No longer operational"),
        S("https://gedi.umd.edu/mission/timeline/", "University of Maryland GEDI mission team", "agency",
          "After a period of hibernation on the ISS from March 2023 through April 2024, GEDI has returned to its original spot on the ISS to collect data for years to come."),
    ],
    "disagreements": [
        {"field": "per_satellite",
         "values": [{"text": "resumed work on 26 April 2024", "src": [5]},
                    {"text": "no longer operational", "src": [9]}],
         "show": "resumed work on 26 April 2024",
         "why": "NASA's data centre and the mission team report the return to work after storage; the CEOS instrument status looks unchanged since the March 2023 storage (its own mission entry still lists GEDI as operational, extended)."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/gedi"],
}

part = {
    "batch": "LIDAR",
    "satellites_owned": ["calipso", "aeolus", "icesat", "icesat-2", "gedi"],
    "instruments": [atlid, caliop, iir, aladin, glas, atlas, gedi],
    "by_satellite": {
        "calipso": ["caliop", "iir"],
        "aeolus": ["aladin"],
        "icesat": ["glas"],
        "icesat-2": ["atlas"],
        "gedi": ["gedi-lidar"],
    },
    "also_carries": {
        "calipso": ["WFC wide-field camera (a single visible channel, giving context around the lidar track)"],
    },
    "inventory_contradictions": [],
    "notes": "",
}

if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from contra import CONTRA, NOTES
    part["inventory_contradictions"] = CONTRA
    part["notes"] = NOTES
    out = os.path.join(SCR, "parts", "LIDAR.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(part, f, ensure_ascii=False, indent=1)
    print("wrote", out)
