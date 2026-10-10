"""Builds SCR/parts/CLOUDRAD.json (scratch helper for batch CLOUDRAD)."""
import json
import os

OUT = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/parts/CLOUDRAD.json"
READ = "2026-10-10"


def S(url, publisher, kind, quote, via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None, wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


ESA_CPR = "https://earth.esa.int/eogateway/instruments/cpr"
ESA_MSI = "https://earth.esa.int/eogateway/instruments/msi"
ESA_BBR = "https://earth.esa.int/eogateway/instruments/bbr"
ESA_EC = "https://earth.esa.int/eogateway/missions/earthcare/description"
ESA_MSI_ART = "https://www.esa.int/Applications/Observing_the_Earth/FutureEO/EarthCARE/EarthCARE_s_multispectral_imager"
ESA_BBR_ART = "https://www.esa.int/Applications/Observing_the_Earth/FutureEO/EarthCARE/EarthCARE_s_broadband_radiometer"
JAXA_CPR = "https://www.eorc.jaxa.jp/EARTHCARE/about/inst_cpr_e.html"
JAXA_MSI = "https://www.eorc.jaxa.jp/EARTHCARE/about/inst_msi_e.html"
REPEAT_Q = "Repeat Cycle | 25 days/389 orbits"

cpr_ec = {
    "id": "cpr-earthcare", "acronym": "CPR", "name": "Cloud Profiling Radar",
    "satellites": ["earthcare"],
    "type": "cloud radar, W-band, with Doppler",
    "measures": "Radar echoes from cloud droplets, ice and rain straight below the satellite, layer by layer, and how fast those particles move up or down.",
    "spectrum": spec("radar", "94.05 GHz (W-band), with Doppler measurement of particle speed", [0, 1],
                     radar_band="W", cf=94.05, fu="GHz"),
    "ground_detail": {"best": 750, "typical": None, "unit": "m",
                      "text": "footprint about 750 m across, a profile every 500 m along the track; 500 m vertical resolution, sampled every 100 m",
                      "src": [1, 2]},
    "swath": None,
    "revisit": {"text": "records only the line below the satellite; EarthCARE repeats its ground track every 25 days",
                "scope": "not imaging", "src": [4]},
    "per_satellite": [],
    "infer": "How clouds are layered from the ground up, and how much ice and water they hold. Its Doppler measurement shows how fast cloud and rain particles rise or fall, which helps tell drizzle, rain and snow apart. It sees only a thin line under the satellite, not a wide strip.",
    "sources": [
        S(ESA_CPR, "ESA (Earth Online)", "agency",
          "The CPR is a high power 94 GHz radar that measures the vertical profiles of clouds along the sub-satellite track."),
        S(ESA_CPR, "ESA (Earth Online)", "agency",
          "Centre frequency | 94.05 GHz ... Vertical resolution | 500 m (100 m sampling) ... Horizontal resolution | 750 m (Antenna footprint) ... Doppler range | +-10 m/s"),
        S(JAXA_CPR, "JAXA EORC", "agency",
          "Horizontal sampling | 500 m | Vertical resolution | 500 m | Vertical sampling | 100 m"),
        S(JAXA_CPR, "JAXA EORC", "agency",
          "Measuring the vertical Doppler velocity with CPR provides parameters that can be used to estimate the size of cloud and rain particles due to differences in their fall velocity and to discriminate between clouds, rain, snow, and drizzle."),
        S(ESA_EC, "ESA (Earth Online)", "agency", REPEAT_Q),
        S(JAXA_CPR, "JAXA EORC", "agency", "Footprint (IFOV)"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {"swath": "it looks straight down and records a line of profiles, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/cpr_earth_care"],
}
# the JAXA footprint row holds a full-width asterisk; quote the row label and value separately
cpr_ec["sources"][5] = S(JAXA_CPR, "JAXA EORC", "agency", "< 750 m (depending on satellite altitude)")
cpr_ec["ground_detail"]["src"] = [1, 2, 5]

msi_ec = {
    "id": "msi-earthcare", "acronym": "MSI", "name": "Multi-Spectral Imager",
    "satellites": ["earthcare"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by clouds, aerosols and the ground, and heat given off by them, in seven channels, as an image of the strip around the radar and lidar line.",
    "spectrum": spec("optical and infrared",
                     "7 channels from 0.67 µm (red) to 12.0 µm (thermal infrared): visible, near infrared, two shortwave infrared and three thermal infrared",
                     [0, 1, 2], bands=7, rng=[0.67, 12.0], unit="µm"),
    "ground_detail": {"best": 500, "typical": 500, "unit": "m", "text": "500 m in all channels", "src": [0, 2]},
    "swath": {"km": 150,
              "text": "150 km, set off to one side of the track (35 km on one side, 115 km on the other) to avoid sun glint",
              "src": [0, 2]},
    "revisit": {"text": "EarthCARE repeats its ground track every 25 days", "scope": "one satellite", "src": [5]},
    "per_satellite": [],
    "infer": "Cloud type, cloud-top temperature and height, whether cloud tops are ice or water, and how thick clouds are, across a strip around the radar and lidar line. It adds some information on haze, dust and smoke. Its sunlight channels work only by day; at night only the thermal channels record.",
    "sources": [
        S(ESA_MSI, "ESA (Earth Online)", "agency",
          "The Multi Spectral Imager (MSI) onboard EarthCARE is a seven-band, push-broom scanner used to provide images at 500 m ground sampling distance over a 150 km wide swath, which is offset from nadir pointing and distributed -35 to +115 km in order to minimise sun-glint."),
        S(ESA_MSI, "ESA (Earth Online)", "agency",
          "Visible | 0.67 | 0.02 ... SWIR1 | 1.65 | 0.05 ... TIR3 | 12.0 | 0.9"),
        S(ESA_MSI_ART, "ESA", "agency",
          "The multispectral imager collects images over a 150 km swath, with 500 m resolution. It has seven channels: visible, near-infrared, two shortwave infrared and three thermal-infrared."),
        S(JAXA_MSI, "JAXA EORC", "agency",
          "MSI's seven channels consist of four channels (visible, near-infrared, and short-wavelength infrared) that measure the reflection of sunlight by the Earth and three channels (thermal infrared) that measure Earth radiation. Nighttime observation data are obtained from only three thermal infrared bands."),
        S(JAXA_MSI, "JAXA EORC", "agency",
          "Based on these data, level 2 processing is performed to calculate parameters related to the distribution and physical properties of clouds and aerosols, such as the cloud flag, cloud phase, cloud optical thickness, cloud effective particle radius (1.6 μm, 2.2 μm), cloud top temperature and height, and cloud top pressure."),
        S(ESA_EC, "ESA (Earth Online)", "agency", REPEAT_Q),
        S(ESA_MSI_ART, "ESA", "agency",
          "Furthermore, some aerosol information is directly derived from the multispectral imager."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
}

bbr = {
    "id": "bbr", "acronym": "BBR", "name": "Broad-Band Radiometer",
    "satellites": ["earthcare"],
    "type": "broadband radiometer",
    "measures": "Sunlight reflected by Earth and heat given off by it, each summed over a wide range of wavelengths, looking down, forward and backward at the same scene.",
    "spectrum": spec("optical and infrared",
                     "2 broad channels: shortwave from below 0.25 µm to 4.0 µm (reflected sunlight) and total from below 0.25 µm to beyond 50 µm; heat given off by Earth (longwave) is total minus shortwave",
                     [0, 1, 2], bands=2, rng=[0.25, 50], unit="µm"),
    "ground_detail": {"best": 10, "typical": 10, "unit": "km",
                      "text": "scenes 10 x 10 km, one every 1 km along the track", "src": [0, 3]},
    "swath": None,
    "revisit": {"text": "measures scenes along the line below the satellite; EarthCARE repeats its ground track every 25 days",
                "scope": "not imaging", "src": [5]},
    "per_satellite": [],
    "infer": "How much sunlight Earth and its clouds reflect back to space, and how much heat they give off, for scenes about 10 km across. Scientists compare these with the energy expected from the clouds and aerosols measured by the radar, lidar and imager, to test whether those measurements add up.",
    "sources": [
        S(ESA_BBR, "ESA (Earth Online)", "agency",
          "SW channel | < 0.25 to 4.0 μm | TW channel | < 0.25 to > 50 μm ... Spatial resolution | 10 x 10 km | Spatial sampling distance | 1 km"),
        S(ESA_BBR, "ESA (Earth Online)", "agency",
          "BBR will measure the TOA radiance, at the same location, in two wavebands, using three quasi-simultaneous along track views that point nadir, forward and aft of nadir."),
        S(ESA_BBR, "ESA (Earth Online)", "agency",
          "Long Wave (LW) data is estimated by subtraction of SW from TW channel measurements."),
        S(ESA_BBR, "ESA (Earth Online)", "agency",
          "BBR provides an estimate of the outgoing solar reflected and Earth emitted thermal fluxes for a 10 km scene."),
        S(ESA_BBR, "ESA (Earth Online)", "agency",
          "A key activity making use of these radiances and fluxes is the assessment of radiative closure. The radiative transfer calculation is used on the aerosol-cloud-precipitation scenes retrieved from ATLID, CPR and MSI, to calculate heating rates and top of atmosphere (TOA) fluxes and/or radiances, which are then compared to those measured by the BBR."),
        S(ESA_EC, "ESA (Earth Online)", "agency", REPEAT_Q),
        S(ESA_BBR_ART, "ESA", "agency",
          "The shortwave and longwave measurements correspond to the reflected solar radiation and to the thermal radiation emitted by the Earth, respectively."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {"swath": "it measures 10 km scenes along the line below the satellite, not a wide strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/bbr"],
}

ED_CPR = "https://www.earthdata.nasa.gov/data/instruments/cpr"
NASA_CS = "https://www.nasa.gov/missions/cloudsat/nasas-cloudsat-ends-mission-peering-into-the-heart-of-clouds/"
TANELLI = "http://www.atmos.uw.edu/~roj/nobackup/publications/Tanelli_el_al_TGARS_2008.pdf"
TANELLI_PUB = "IEEE Trans. Geosci. Remote Sens. 46(11), Tanelli et al. 2008, doi:10.1109/TGRS.2008.2002030"
DPC = "https://cloudsat.cira.colostate.edu/data-products/1b-cpr"

cpr_cs = {
    "id": "cpr-cloudsat", "acronym": "CPR", "name": "Cloud Profiling Radar",
    "satellites": ["cloudsat"],
    "type": "cloud radar, W-band",
    "measures": "Radar echoes from cloud droplets, ice particles and light rain straight below the satellite, giving a vertical slice through the clouds.",
    "spectrum": spec("radar", "94 GHz (W-band)", [0, 1], radar_band="W", cf=94, fu="GHz"),
    "ground_detail": {"best": 1.4, "typical": None, "unit": "km",
                      "text": "about 1.4 km across the track by 1.7 km along it; 485 m vertical resolution, sampled about every 240 m",
                      "src": [3, 4, 6]},
    "swath": None,
    "revisit": {"text": "records only the line below the satellite; in the A-Train formation it repeated its ground track every 16 days",
                "scope": "not imaging", "src": [5]},
    "per_satellite": [],
    "infer": "The inside of clouds as vertical slices: where cloud layers sit, how much ice and liquid water they hold, and where light rain and snow fall. Its record was used to tally snowfall around the world and how clouds heat and cool the atmosphere. It saw only a line under the satellite, and after a battery fault in 2011 it worked only on the sunlit side of each orbit.",
    "sources": [
        S(ED_CPR, "NASA Earthdata", "agency",
          "Horizontal resolution: ~1.4 km Spectral 94 GHz nadir-looking radar Temporal Twice daily Vertical 500 m"),
        S(NASA_CS, "NASA / JPL", "agency",
          "When launched in 2006, the mission’s Cloud Profiling Radar was the first-ever 94 GHz wavelength (W-band) radar to fly in space."),
        S(NASA_CS, "NASA / JPL", "agency",
          "Launched in 2006, it provided the first global survey of cloud properties before being decommissioned in March 2024 at the end of its lifespan. ... CloudSat, a NASA mission that peered into hurricanes, tallied global snowfall rates, and achieved other weather and climate firsts, has ended its operations."),
        S(TANELLI, TANELLI_PUB, "paper",
          "vertical profiles of cloud liquid water and ice content with a 485-m vertical resolution and a 1.4-km antenna 3-dB footprint"),
        S(TANELLI, TANELLI_PUB, "paper",
          "The resulting horizontal resolution after integration and including latitudinal dependence is between 1.3 and 1.4 km cross track and between 1.7 and 1.8 km along track"),
        S(TANELLI, TANELLI_PUB, "paper", "with a repeat cycle of 16 days (or 233 orbits)"),
        S(DPC, "CloudSat Data Processing Center (CIRA, Colorado State University)", "agency",
          "The backscattered power is sampled every ~240 m; there are 125 range bins, for a total window of 30 km."),
        S(DPC, "CloudSat Data Processing Center (CIRA, Colorado State University)", "agency",
          "A battery anomaly on April 17th, 2011 caused the spacecraft to stop collecting data and lose formation with the A-Train. The radar was turned back on in November 2011 and now collects data only during the sunlit portion of the orbit."),
        S(TANELLI, TANELLI_PUB, "paper", "The CPR required range resolution was 500 m."),
        S(ED_CPR, "NASA Earthdata", "agency",
          "The radar was developed to study clouds in detail to better characterize the role they play in regulating Earth's climate by directly surveying the vertical structure and overlap of cloud systems and their liquid- and ice-water contents."),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "485 m vertical resolution", "src": [3]},
                    {"text": "500 m vertical", "src": [0]}],
         "show": "485 m vertical resolution",
         "why": "500 m was the design requirement (the same paper: 'The CPR required range resolution was 500 m'); 485 m is the achieved value the radar team reports."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it looks straight down and records a line of profiles, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/cpr_cloudsat"],
}

OCI_PG = "https://pace.oceansciences.org/oci.htm"
PACE_M = "https://pace.oceansciences.org/mission.htm"
ED_OCI = "https://www.earthdata.nasa.gov/data/instruments/oci"
NTRS_OCI = "https://ntrs.nasa.gov/citations/20240010981"
PACE_PUB = "NASA PACE mission"

oci = {
    "id": "oci-pace", "acronym": "OCI", "name": "Ocean Color Instrument",
    "satellites": ["pace"],
    "type": "hyperspectral imager",
    "measures": "Sunlight reflected by the ocean, land, clouds and haze, as a continuous spectrum from ultraviolet to near infrared, plus separate shortwave-infrared bands.",
    "spectrum": spec("optical and infrared",
                     "a continuous spectrum from 315 nm (ultraviolet) to 895 nm (near infrared) in 2.5 nm steps, each 5 nm wide, plus 7 shortwave-infrared bands from 940 to 2260 nm; below 340 nm the data are of lower quality",
                     [0, 1, 3], rng=[315, 2260], unit="nm"),
    "ground_detail": {"best": 1050, "typical": None, "unit": "m",
                      "text": "1050 m straight below; pixels grow toward the edges of the scan and with the tilt",
                      "src": [3, 4]},
    "swath": {"km": 2700, "text": "about 2,700 km", "src": [2]},
    "revisit": {"text": "global coverage every 2 days", "scope": "one satellite", "src": [5, 6]},
    "per_satellite": [],
    "infer": "The colour of the ocean in fine detail, which shows how much floating algae (phytoplankton) there is and, for the first time from space, which kinds. Over land it tracks the pigments of plants; in the air, haze, smoke and gases such as nitrogen dioxide. Cloud blocks its view of the surface.",
    "sources": [
        S(OCI_PG, PACE_PUB, "agency",
          "OCI is a hyperspectral imaging radiometer whose continuous coverage extends from 315 nm in the ultraviolet (UV) to 895 nm in the near infrared spectrum at 2.5 nm resolution (with bandwidths of 5 nm)."),
        S(OCI_PG, PACE_PUB, "agency",
          "OCI also includes 7 discrete bands from 940 nm to 2260 nm in the shortwave infrared (SWIR) spectrum."),
        S(OCI_PG, PACE_PUB, "agency",
          "acquiring Earth view data at a 1.2 km × 1.2 km ground sample footprint at the center of the scan (higher at the scan edges) and a ground swath width of ~2700 km."),
        S(ED_OCI, "NASA Earthdata", "agency",
          "Spatial 1050 m Spectral 340 nm - 895 nm UV - near-infrared; 940, 1038, 1250, 1378, 1615, 2130, 2260 nm; shortwave - infrared, (315 nm - 340 nm provided but degraded)"),
        S(NTRS_OCI, "NASA Goddard (NTRS, Knuble, Meister et al.)", "agency",
          "Nominal spatial resolution is similar to the SeaWiFS instrument with 1050 m at nadir. As for SeaWiFS, the pixel size increases due to a ~20 degree tilt and as a function of scan angle."),
        S(PACE_M, PACE_PUB, "agency", "OCI has 2-day global coverage at 60° instrument view angle."),
        S(NTRS_OCI, "NASA Goddard (NTRS, Knuble, Meister et al.)", "agency",
          "Like its predecessors, OCI will provide two day global coverage of TOA radiances."),
        S(OCI_PG, PACE_PUB, "agency",
          "The color of the ocean is determined by the interaction of sunlight with substances or particles present in seawater such as chlorophyll, a green pigment found in most phytoplankton species. ... OCI allows us to identify phytoplankton types from space for the first time."),
        S(OCI_PG, PACE_PUB, "agency",
          "OCI's ground-breaking, high spatial resolution data products reveal more fine details of nitrogen dioxide (NO2) sources such as vehicle emissions and power plants ... OCI's hyperspectral-enabled pigment indices provide new information about vegetation type, health status, productivity and leaf area."),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "1050 m at nadir", "src": [3, 4]},
                    {"text": "1.2 km × 1.2 km at the center of the scan", "src": [2]}],
         "show": "1050 m",
         "why": "Two NASA sources, one of them by the instrument team, give 1050 m at nadir; the mission site's OCI page gives 1.2 km."},
    ],
    "unverified": [{"field": "spectrum.bands",
                    "why": "no source states how many channels the continuous ultraviolet-to-near-infrared part has; only the range and step are given"}],
    "not_applicable": {},
    "pointers": [],
}

HARP_PG = "https://pace.oceansciences.org/harp2.htm"
ED_HARP = "https://www.earthdata.nasa.gov/data/instruments/harp2"
harp2 = {
    "id": "harp2", "acronym": "HARP2", "name": "Hyper-Angular Rainbow Polarimeter #2",
    "satellites": ["pace"],
    "type": "multi-angle polarimeter",
    "measures": "How bright reflected sunlight is and how it is polarised (the direction in which its waves vibrate), seen from up to 60 angles along the track, in four colours.",
    "spectrum": spec("optical", "4 bands centred at 441, 549, 669 and 873 nm (blue, green, red, near infrared), each measured in three polarisation directions",
                     [0, 1], bands=4, rng=[441, 873], unit="nm"),
    "ground_detail": {"best": 2.6, "typical": None, "unit": "km", "text": "about 2.6 km", "src": [3]},
    "swath": {"km": 1556, "text": "1,556 km", "src": [4]},
    "revisit": {"text": "global coverage every 2 days", "scope": "one satellite", "src": [3, 4]},
    "per_satellite": [],
    "infer": "How much haze, dust and smoke is in the air and what its particles are like: their size, shape and how they bend light. It also shows the size of cloud droplets. Together with the other polarimeter it helps correct ocean-colour images for the haze in between.",
    "sources": [
        S(HARP_PG, PACE_PUB, "agency",
          "HARP2 will combine data from multiple along track viewing angles (up to 60), four spectral bands in the visible and near infrared ranges, and three angles of linear polarization to measure the microphysical properties of the atmospheric particles including their size distribution, amount, refractive indices and particle shape."),
        S(HARP_PG, PACE_PUB, "agency",
          "Center wavelengths: 441, 549, 669, 873 nm; Bandwidths: 15, 12, 16 and 43 nm."),
        S(HARP_PG, PACE_PUB, "agency",
          "60 along track viewing angles for the 669 nm band; 10 along track viewing angles for the other 3 bands (441, 549, and 873 nm)"),
        S(HARP_PG, PACE_PUB, "agency", "2 days global coverage at 2.6 km (1.62 miles) resolution."),
        S(PACE_M, PACE_PUB, "agency",
          "Coverage [swath width] | ±4.5° [100 km at nadir] | ±47° [1556 km at nadir] | Global coverage | 30+ days | 2 days | Ground sample distance | 2.5 km | 3 km"),
        S(PACE_M, PACE_PUB, "agency",
          "They provide opportunities for improved OCI atmospheric correction, as well as a comprehensive range of aerosol and cloud science data products beyond what could be accomplished by the OCI alone."),
        S(HARP_PG, PACE_PUB, "agency",
          "HARP2 (Hyper-Angular Rainbow Polarimeter #2) is a wide angle imaging polarimeter designed to measure aerosol particles and clouds, as well as properties of land and water surfaces."),
        S(ED_HARP, "NASA Earthdata", "agency", "Spectral 441, 549, 669, 873 nm Temporal 2 day global"),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "2.6 km", "src": [3]}, {"text": "3 km", "src": [4]}],
         "show": "about 2.6 km",
         "why": "The HARP2 page gives 2.6 km; the mission's summary table gives a rounder 3 km ground sample distance."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
}

SPEX_PG = "https://pace.oceansciences.org/spexone.htm"
ED_SPEX = "https://www.earthdata.nasa.gov/data/instruments/spexone"
spexone = {
    "id": "spexone", "acronym": "SPEXone", "name": "Spectro-Polarimeter for Planetary Exploration (one)",
    "satellites": ["pace"],
    "type": "multi-angle spectropolarimeter",
    "measures": "The full spectrum of reflected sunlight from 385 to 770 nm and how it is polarised (the direction in which its waves vibrate), seen from five angles along the track.",
    "spectrum": spec("optical",
                     "a continuous spectrum from 385 to 770 nm; brightness in 2-5 nm detail, polarisation in 10-40 nm detail",
                     [0, 3], rng=[385, 770], unit="nm"),
    "ground_detail": {"best": 2.7, "typical": None, "unit": "km",
                      "text": "a pixel every 2.7 km; the image detail is close to 5.4 km", "src": [1]},
    "swath": {"km": 100, "text": "100 km", "src": [0, 2, 4]},
    "revisit": {"text": "global coverage in 1 month", "scope": "one satellite", "src": [2]},
    "per_satellite": [],
    "infer": "Detailed properties of aerosols (haze, dust and smoke): how many particles there are, how big they are and how much sunlight they absorb, from very accurate polarisation measurements. Its narrow strip covers the globe only about once a month, so it samples rather than maps.",
    "sources": [
        S(SPEX_PG, PACE_PUB, "agency",
          "SPEXone is a multi-angle spectro-polarimeter that provides continuous wavelengths coverage in the range 385-770 nm. The spectral resolution is 2 nm for radiance and 10-40 nm for DoLP. SPEXone observes each ground pixel in a 100 km swath under 5 viewing angles (0°, ±22° and ±58° on ground), where the ±22° viewports will be used for cross calibration with OCI."),
        S(SPEX_PG, PACE_PUB, "agency",
          "SPEXone has optimized telescopes for each viewing angle, such that for all viewing angles a 100 km swath is imaged onto the detector with a spatial resolution close to 5.4 km (3.4 mi) at a spatial sampling distance of 2.7 km (1.7 mi)."),
        S(SPEX_PG, PACE_PUB, "agency", "100 km (62 mi) swath. Global coverage in 1 month."),
        S(SPEX_PG, PACE_PUB, "agency", "2-5 nm for radiance, 10-40 nm for DoLP."),
        S(PACE_M, PACE_PUB, "agency",
          "385-770 nm in 2-4 nm steps ... 5 [-57°, -20°, 0°, 20°, 57°] ... ±4.5° [100 km at nadir] ... Global coverage | 30+ days ... Ground sample distance | 2.5 km"),
        S(ED_SPEX, "NASA Earthdata", "agency", "Spatial 100 km Spectral 385-770 nm Temporal 2 day global"),
        S(SPEX_PG, PACE_PUB, "agency",
          "It measures the intensity, Degree of Linear Polarization (DoLP) and Angle of Linear Polarization (AoLP) of sunlight reflected back from Earth's atmosphere, land surface, and ocean. The focus of the SPEXone development is to achieve a very high accuracy of DoLP measurements, which facilitates accurate characterization of aerosols in the atmosphere."),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "2.7 km sampling, resolution close to 5.4 km", "src": [1]},
                    {"text": "2.5 km ground sample distance", "src": [4]}],
         "show": "a pixel every 2.7 km; detail close to 5.4 km",
         "why": "The SPEXone page describes the sampling and the resolution separately and in detail; the mission summary table gives a rounder 2.5 km."},
        {"field": "revisit",
         "values": [{"text": "global coverage in 1 month", "src": [2]},
                    {"text": "30+ days", "src": [4]},
                    {"text": "2 day global", "src": [5]}],
         "show": "global coverage in 1 month",
         "why": "Two mission pages agree on about a month; a 100 km strip cannot cover the globe in 2 days, so the Earthdata figure appears to repeat the value for the whole observatory."},
        {"field": "spectrum",
         "values": [{"text": "2 nm for radiance", "src": [0]},
                    {"text": "2-5 nm for radiance", "src": [3]},
                    {"text": "2-4 nm steps", "src": [4]}],
         "show": "2-5 nm",
         "why": "The spectral detail varies across the range; the summary line on the instrument page gives the full span."},
    ],
    "unverified": [{"field": "spectrum.bands",
                    "why": "a continuous spectrum; no source states a channel count"}],
    "not_applicable": {},
    "pointers": [],
}

TSIS_I = "https://lasp.colorado.edu/tsis/instruments/"
TSIS_M = "https://lasp.colorado.edu/missions/tsis-1/"
TSIS_TIM = "https://lasp.colorado.edu/tsis/instruments/tim-total-irradiance-monitor/"
TSIS_TIM_C = "https://lasp.colorado.edu/tsis/instruments/tim-total-irradiance-monitor/tim-concept-operation/"
TSIS_SIM_C = "https://lasp.colorado.edu/tsis/instruments/sim-spectral-irradiance-monitor/sim-concept-operation/"
SORCE_M = "https://lasp.colorado.edu/missions/sorce/"
SORCE_I = "https://lasp.colorado.edu/sorce/instruments/"
SORCE_TIM = "https://lasp.colorado.edu/sorce/instruments/tim/"
SORCE_TIM_C = "https://lasp.colorado.edu/sorce/instruments/tim/concept-operation/"
SORCE_SIM = "https://lasp.colorado.edu/sorce/instruments/sim/"
SORCE_SIM_C = "https://lasp.colorado.edu/sorce/instruments/sim/concept-operation/"
SORCE_SOL = "https://lasp.colorado.edu/sorce/instruments/solstice/"
SORCE_SOL_C = "https://lasp.colorado.edu/sorce/instruments/solstice/concept-operation/"
LASP = "LASP, University of Colorado Boulder"
SORCE_END = "The SORCE mission ended on February 25, 2020 after completing more than 17 years of excellent observations."

tim = {
    "id": "tim", "acronym": "TIM", "name": "Total Irradiance Monitor",
    "satellites": ["tsis-1", "sorce"],
    "type": "solar radiometer (total sunlight)",
    "measures": "The total power of sunlight arriving at the top of Earth's atmosphere, all wavelengths together.",
    "spectrum": spec("other", "all wavelengths of sunlight together, not split into colours", [0]),
    "ground_detail": None,
    "swath": None,
    "revisit": {"text": "looks at the Sun, not the ground; it reports total sunlight 4 times a day",
                "scope": "not imaging", "src": [1, 7]},
    "per_satellite": [
        {"satellites": ["tsis-1"],
         "note": "On the International Space Station since December 2017, measuring from March 2018; built for an absolute accuracy of 100 parts per million (0.01%).",
         "src": [2, 3]},
        {"satellites": ["sorce"],
         "note": "Launched in 2003 and measured until the mission ended on 25 February 2020; estimated absolute accuracy 350 parts per million (0.035%).",
         "src": [4, 5, 6]},
    ],
    "infer": "How much energy the Sun delivers to Earth, and how that changes over days and over the Sun's activity cycle. It is a basic input for climate models and for judging how changes in the Sun affect Earth's climate.",
    "sources": [
        S(TSIS_I, LASP, "agency",
          "The Total Irradiance Monitor (TIM) instrument: measures total solar irradiance (TSI) that is incident at the outer boundaries of the atmosphere."),
        S(TSIS_TIM_C, LASP, "agency",
          "The TIM reports 4 TSI values per day, each an average of the 50-second cadence measurements the instrument acquires when the Sun is observed."),
        S(TSIS_TIM, LASP, "agency",
          "the TSIS/TIM is expected to measure TSI to an estimated absolute accuracy of 100 ppm (0.01%)."),
        S(TSIS_M, LASP, "agency",
          "Launch Date: Delivery to ISS on December 15, 2017; Instruments powered on in March 2018"),
        S(SORCE_TIM, LASP, "agency", "the TIM measures TSI to an estimated absolute accuracy of 350 ppm (0.035%)."),
        S(SORCE_M, LASP, "agency", SORCE_END),
        S(TSIS_I, LASP, "agency",
          "The TIM and SIM instruments are designed similarly to those currently flying on the Solar Radiation and Climate Experiment (SORCE) satellite, which launched in 2003"),
        S(SORCE_TIM_C, LASP, "agency", "The TIM reports 4 TSI values per day"),
        S(SORCE_I, LASP, "agency",
          "the TIM measures TSI to an absolute accuracy of 100 parts per million (ppm), where 1 ppm = 0.0001%, with a precision and long-term relative accuracy of 10 ppm per year."),
        S(TSIS_M, LASP, "agency",
          "The overall goal of TSIS is the accurate measurement of total and spectral solar irradiance for better understanding of solar forcing variations and their impacts on the Earth climate system."),
    ],
    "disagreements": [
        {"field": "per_satellite",
         "values": [{"text": "SORCE TIM: estimated absolute accuracy of 350 ppm", "src": [4]},
                    {"text": "SORCE TIM: absolute accuracy of 100 ppm", "src": [8]}],
         "show": "350 ppm (0.035%)",
         "why": "The SORCE TIM instrument page gives 350 ppm as the estimated accuracy; the SORCE overview page gives 100 ppm, the figure LASP gives for the newer TSIS-1 TIM."},
    ],
    "unverified": [],
    "not_applicable": {"ground_detail": "it points at the Sun and measures it as a whole; it makes no picture of the ground",
                       "swath": "it points at the Sun, not at the ground"},
    "pointers": [],
}

sim = {
    "id": "sim", "acronym": "SIM", "name": "Spectral Irradiance Monitor",
    "satellites": ["tsis-1", "sorce"],
    "type": "solar spectral radiometer",
    "measures": "The power of sunlight arriving at the top of Earth's atmosphere, colour by colour, from ultraviolet to shortwave infrared.",
    "spectrum": spec("optical and infrared",
                     "a continuous spectrum from 200 nm (ultraviolet) to 2400 nm (shortwave infrared), with detail varying from about 2 to 45 nm; together about 96% of the Sun's total energy",
                     [0, 2], rng=[200, 2400], unit="nm"),
    "ground_detail": None,
    "swath": None,
    "revisit": {"text": "looks at the Sun, not the ground; a full spectrum twice a day", "scope": "not imaging",
                "src": [0, 3]},
    "per_satellite": [
        {"satellites": ["tsis-1"],
         "note": "On TSIS-1 three independent spectrometers take turns so that their ageing can be tracked.",
         "src": [1]},
        {"satellites": ["sorce"],
         "note": "On SORCE its main channel covered 300 to 2400 nm and an extra channel 200 to 300 nm; it measured until the mission ended on 25 February 2020.",
         "src": [2, 4]},
    ],
    "infer": "Which colours of sunlight change most as the Sun's activity rises and falls. Changes in ultraviolet light matter for the ozone layer and the upper atmosphere; changes in visible and infrared light matter for heating near the surface.",
    "sources": [
        S(TSIS_SIM_C, LASP, "agency",
          "The TSIS-1 SIM measures SSI (units of W m-2 nm-1) incident on a plane surface at the top of the atmosphere that is normal to the Sun two times per day from 200 to 2400 nm at variable (~2-45 nm) spectral resolution. The integrated irradiance contribution measured by SIM is approximately 96% of the total solar irradiance measured by the TIM instrument."),
        S(TSIS_SIM_C, LASP, "agency",
          "Long-term relative accuracy is maintained by duty cycling three independent spectrometers and directly measuring the prism transmission for each."),
        S(SORCE_SIM, LASP, "agency",
          "The wavelength coverage is primarily from 300 to 2400 nm, with an additional channel to cover the 200-300 nm ultraviolet spectral region to overlap with the SOLSTICE, another instrument on-board the SORCE satellite."),
        S(SORCE_SIM_C, LASP, "agency", "SIM measures the absolute solar spectral irradiance twice per day throughout the mission."),
        S(SORCE_M, LASP, "agency", SORCE_END),
        S(TSIS_I, LASP, "agency",
          "The Spectral Irradiance Monitor (SIM) instrument: measures solar spectral irradiance (SSI) from 200 nm to 2,400 nm (96 percent of the TSI)."),
        S(SORCE_M, LASP, "agency",
          "The measurements provided by SORCE specifically address long-term climate change, natural variability and enhanced climate prediction, and atmospheric ozone and UV-B radiation."),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.bands", "why": "a continuous spectrum; no source states a channel count"}],
    "not_applicable": {"ground_detail": "it points at the Sun and measures it as a whole; it makes no picture of the ground",
                       "swath": "it points at the Sun, not at the ground"},
    "pointers": [],
}

solstice = {
    "id": "solstice", "acronym": "SOLSTICE", "name": "Solar Stellar Irradiance Comparison Experiment",
    "satellites": ["sorce"],
    "type": "ultraviolet solar spectrometer",
    "measures": "The power of the Sun's ultraviolet light, colour by colour, checked against steady bright stars.",
    "spectrum": spec("ultraviolet",
                     "115 to 320 nm in two overlapping ranges (115-180 nm and 170-320 nm), in 0.1 nm detail",
                     [0, 1, 2], rng=[115, 320], unit="nm"),
    "ground_detail": None,
    "swath": None,
    "revisit": {"text": "looks at the Sun, not the ground; a solar spectrum at least every 6 hours, and stars on the night side of each orbit",
                "scope": "not imaging", "src": [3]},
    "per_satellite": [],
    "infer": "How the Sun's ultraviolet light changes from day to day and over the Sun's activity cycle. This light makes and destroys ozone and heats the upper atmosphere, so the record helps explain changes there.",
    "sources": [
        S(SORCE_SOL, LASP, "agency",
          "The new SOLSTICE makes daily solar ultraviolet (115-320 nm) irradiance measurements and compares them to the irradiance from an ensemble of 18 stable early-type stars."),
        S(SORCE_SOL_C, LASP, "agency",
          "It measures spectral irradiance from 115 nm to 320 nm with a 0.1 nm resolution for the Sun and between 1.1 and 2.2 nm for the stars."),
        S(SORCE_SOL_C, LASP, "agency",
          "These instruments utilize traditional techniques of scanning spectrometers to make ultraviolet spectral measurements in two intervals: 115-180 nm and 170-320 nm."),
        S(SORCE_SOL_C, LASP, "agency",
          "During any given orbit, the SOLSTICE instruments make solar spectral measurements during the daytime and stellar observations during the night. This provides solar spectra at least every 6 hours and multiple stellar observations each calendar day."),
        S(SORCE_M, LASP, "agency", SORCE_END),
        S(SORCE_M, LASP, "agency",
          "The measurements provided by SORCE specifically address long-term climate change, natural variability and enhanced climate prediction, and atmospheric ozone and UV-B radiation."),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.bands", "why": "a scanning spectrometer; no source states a channel count"}],
    "not_applicable": {"ground_detail": "it points at the Sun (and at stars) and measures them as a whole; it makes no picture of the ground",
                       "swath": "it points at the Sun, not at the ground"},
    "pointers": [],
}

ED_LIS = "https://www.earthdata.nasa.gov/data/instruments/lis"
NTRS_LIS = "https://ntrs.nasa.gov/api/citations/20150001411/downloads/20150001411.pdf"
GPM_LIS = "https://gpm.nasa.gov/TRMM/LIS"
LIS_FS = "https://www.earthdata.nasa.gov/sites/default/files/2022-01/2014_OnePagers_LIS_FactSheet.pdf"
CAT_TRMM = "https://www.earthdata.nasa.gov/data/catalog/ghrc-daac-lislip-4"
CAT_ISS = "https://www.earthdata.nasa.gov/data/catalog/ghrc-daac-isslis-v2-fin-2"
lis = {
    "id": "lis", "acronym": "LIS", "name": "Lightning Imaging Sensor",
    "satellites": ["lis-on-iss", "trmm"],
    "type": "lightning imager",
    "measures": "Brief flashes of light from lightning, by day and by night, in one narrow near-infrared band that picks the flashes out from bright sunlit cloud tops.",
    "spectrum": spec("optical", "a single narrow band centred at 777 nm (near infrared)", [0, 1],
                     wl=[777], wlu="nm"),
    "ground_detail": {"best": 4, "typical": None, "unit": "km",
                      "text": "4 to 8 km pixels, finest straight below, from a 128 x 128 pixel camera", "src": [1, 4]},
    "swath": {"km": 600, "text": "a square view about 600 km on a side (TRMM)", "src": [5]},
    "revisit": {"text": "each pass watches a storm for about 80 seconds; TRMM's drifting orbit sampled every hour of the day over 49 days",
                "scope": "one satellite", "src": [5, 6]},
    "per_satellite": [
        {"satellites": ["trmm"],
         "note": "On TRMM it recorded from 1998 to 2015, seeing lightning up to about 38 degrees north and south.",
         "src": [5, 8]},
        {"satellites": ["lis-on-iss"],
         "note": "On the International Space Station it recorded from March 2017 to November 2023; the station's orbit, inclined 51.6 degrees, took it to higher latitudes than TRMM.",
         "src": [3, 9]},
    ],
    "infer": "Where and how often lightning strikes, day and night, including flashes inside and between clouds. Flash rates show whether a storm is growing or decaying, and the long records give lightning maps of the tropics and subtropics. Each pass watches a storm for only about 80 seconds.",
    "sources": [
        S(ED_LIS, "NASA Earthdata", "agency",
          "LIS is a calibrated lightning sensor which uses a wide field-of-view expanded optics lens with a narrow-band filter (at 777nm) in conjunction with a high speed charge-coupled device (CCD) detection array."),
        S(ED_LIS, "NASA Earthdata", "agency",
          "Resolution Spatial 4-8 km Spectral Narrow-band filter centered at 777 nm"),
        S(ED_LIS, "NASA Earthdata", "agency",
          "An LIS was aboard NASA's Tropical Rainfall Measuring Missing (TRMM) spacecraft (operational 1997 to 2015) and an LIS was installed on the International Space Station in February 2017."),
        S(ED_LIS, "NASA Earthdata", "agency",
          "ISS (International Space Station) Launch Date November 2, 2000 Altitude 415 km Inclination 51.6"),
        S(NTRS_LIS, "NASA Marshall Space Flight Center (NTRS, Blakeslee et al.)", "agency", "128x128 CCD Focal Plane"),
        S(NTRS_LIS, "NASA Marshall Space Flight Center (NTRS, Blakeslee et al.)", "agency",
          "Orbit: 35º inclin., 350 km (boosted to 400 km in 2001) (detects to ~38º) Field of view: 600 x 600 km Diurnal cycle: sampled in 49 days"),
        S(GPM_LIS, "NASA GPM", "agency",
          "The imager's field of view allows the sensor to observe a point on the Earth or a cloud for 80 seconds, a sufficient time to estimate the flashing rate, which tells researchers whether a storm is growing or decaying."),
        S(LIS_FS, "NASA Earthdata (fact sheet)", "agency",
          "The LIS sensor contains a staring imager which is optimized to locate and detect lightning with storm-scale spatial resolution of 3-6 km (3 at nadir, 6 at limb) over a large region (500-550 km) of Earth’s surface."),
        S(CAT_TRMM, "NASA Earthdata (GHRC DAAC)", "agency", "Temporal Extent 1998-01-01 to 2015-04-08"),
        S(CAT_ISS, "NASA Earthdata (GHRC DAAC)", "agency", "Temporal Extent 2017-03-01 to 2023-11-16"),
        S(GPM_LIS, "NASA GPM", "agency",
          "The sensor studies both day and night cloud-to-ground, cloud-to-cloud and intra-cloud lightning and its distribution around the globe."),
        S(CAT_ISS, "NASA Earthdata (GHRC DAAC)", "agency",
          "are used to detect the distribution and variability of total lightning occurring in the Earth’s tropical and subtropical regions"),
    ],
    "disagreements": [
        {"field": "ground_detail",
         "values": [{"text": "4-8 km", "src": [1]}, {"text": "3-6 km (3 at nadir, 6 at limb)", "src": [7]}],
         "show": "4 to 8 km",
         "why": "The current NASA instrument page gives 4-8 km for both platforms; the older fact sheet's 3-6 km fits TRMM's original 350 km orbit, before it was raised to about 400 km in 2001 (the ISS flies at a similar height)."},
        {"field": "swath",
         "values": [{"text": "600 x 600 km", "src": [5]}, {"text": "500-550 km", "src": [7]}],
         "show": "about 600 km",
         "why": "The instrument team's mission summary gives a 600 x 600 km field of view for TRMM; the fact sheet's 500-550 km region is less specific."},
    ],
    "unverified": [{"field": "revisit (ISS)",
                    "why": "the viewing time per pass (80 seconds) and the 49-day cycle are given for TRMM; no source read gives the same figures for the ISS"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/lis_iss", "https://space.oscar.wmo.int/instruments/view/lis"],
}

# ---------------- inventory contradictions ----------------
contra = [
    {"satellite": "earthcare", "field": "sensors[CPR].resolution_m", "inventory_says": "800",
     "source_says": "horizontal resolution 750 m (antenna footprint); JAXA gives under 750 m",
     "url": ESA_CPR, "quote": "Horizontal resolution | 750 m (Antenna footprint)"},
    {"satellite": "earthcare", "field": "sensors[MSI].bands_or_frequency", "inventory_says": "1.67 um",
     "source_says": "the first shortwave-infrared channel is at 1.65 µm",
     "url": ESA_MSI, "quote": "SWIR1 | 1.65 | 0.05"},
    {"satellite": "earthcare", "field": "sensors[BBR].bands_or_frequency", "inventory_says": "shortwave 0.2-4 um; total 0.2-50 um",
     "source_says": "shortwave below 0.25 to 4.0 µm; total below 0.25 to beyond 50 µm",
     "url": ESA_BBR, "quote": "SW channel | < 0.25 to 4.0 μm | TW channel | < 0.25 to > 50 μm"},
    {"satellite": "cloudsat", "field": "swath_km", "inventory_says": "1.4",
     "source_says": "1.4 km is the radar's footprint; it records a single line of profiles below the satellite, not a swath",
     "url": TANELLI, "quote": "with a 485-m vertical resolution and a 1.4-km antenna 3-dB footprint"},
    {"satellite": "cloudsat", "field": "sensors[CPR].resolution_m", "inventory_says": "1500",
     "source_says": "1.3 to 1.4 km across the track and 1.7 to 1.8 km along it",
     "url": TANELLI, "quote": "The resulting horizontal resolution after integration and including latitudinal dependence is between 1.3 and 1.4 km cross track and between 1.7 and 1.8 km along track"},
    {"satellite": "pace", "field": "sensors[OCI].bands_or_frequency",
     "inventory_says": "342.5-887.5 nm in 5 nm steps, plus SWIR bands at 940, 1240, 1378, 1615, 2130, 2260 nm",
     "source_says": "340 nm to 895 nm (315 to 340 nm provided but degraded), plus shortwave-infrared bands at 940, 1038, 1250, 1378, 1615, 2130 and 2260 nm",
     "url": ED_OCI,
     "quote": "Spatial 1050 m Spectral 340 nm - 895 nm UV - near-infrared; 940, 1038, 1250, 1378, 1615, 2130, 2260 nm; shortwave - infrared, (315 nm - 340 nm provided but degraded)"},
    {"satellite": "pace", "field": "sensors[OCI].resolution_m", "inventory_says": "1000",
     "source_says": "1050 m at nadir",
     "url": NTRS_OCI, "quote": "Nominal spatial resolution is similar to the SeaWiFS instrument with 1050 m at nadir."},
    {"satellite": "pace", "field": "sensors[SPEXone].swath_km", "inventory_says": "106",
     "source_says": "100 km",
     "url": SPEX_PG, "quote": "100 km (62 mi) swath. Global coverage in 1 month."},
    {"satellite": "pace", "field": "sensors[SPEXone].resolution_m", "inventory_says": "2500",
     "source_says": "sampling every 2.7 km, resolution close to 5.4 km",
     "url": SPEX_PG,
     "quote": "a 100 km swath is imaged onto the detector with a spatial resolution close to 5.4 km (3.4 mi) at a spatial sampling distance of 2.7 km (1.7 mi)."},
    {"satellite": "tsis-1", "field": "sensors[SIM].bands_or_frequency", "inventory_says": "0.2-2 um (CEOS)",
     "source_says": "200 to 2400 nm",
     "url": TSIS_SIM_C,
     "quote": "two times per day from 200 to 2400 nm at variable (~2-45 nm) spectral resolution"},
    {"satellite": "sorce", "field": "sensors[SIM].bands_or_frequency", "inventory_says": "200-2490 nm",
     "source_says": "300 to 2400 nm, with an extra channel for 200 to 300 nm",
     "url": SORCE_SIM,
     "quote": "The wavelength coverage is primarily from 300 to 2400 nm, with an additional channel to cover the 200-300 nm ultraviolet spectral region"},
    {"satellite": "sorce", "field": "sensors[SOLSTICE].bands_or_frequency", "inventory_says": "115-310 nm",
     "source_says": "115 to 320 nm",
     "url": SORCE_SOL_C, "quote": "It measures spectral irradiance from 115 nm to 320 nm with a 0.1 nm resolution for the Sun"},
]

part = {
    "batch": "CLOUDRAD",
    "satellites_owned": ["earthcare", "cloudsat", "pace", "tsis-1", "sorce", "lis-on-iss"],
    "instruments": [cpr_ec, msi_ec, bbr, cpr_cs, oci, harp2, spexone, tim, sim, solstice, lis],
    "by_satellite": {
        "earthcare": ["atlid", "cpr-earthcare", "msi-earthcare", "bbr"],
        "cloudsat": ["cpr-cloudsat"],
        "pace": ["oci-pace", "harp2", "spexone"],
        "tsis-1": ["tim", "sim"],
        "sorce": ["tim", "sim", "solstice"],
        "lis-on-iss": ["lis"],
    },
    "also_carries": {
        "sorce": ["XPS (XUV Photometer System), measuring the Sun's extreme-ultraviolet and soft X-ray light"],
    },
    "inventory_contradictions": contra,
    "notes": "All 11 records done (10 R + optional SOLSTICE). LIS: the shared web-search budget ran out mid-batch; ISS-specific viewing time per pass and field-of-view size were not found, so the 80 s, 49-day and 600 km figures are TRMM's (stated as such); ghrc.nsstc.nasa.gov is unreachable by curl (http 0), so GHRC facts come from Earthdata catalog pages instead. SPEXone view angles differ between pages (0, +-22, +-58 deg on ground on the SPEXone page; -57, -20, 0, 20, 57 deg in the mission table); not shown on the page. OCI swath: source says ~2700 km; the inventory's 2663 km is consistent with that but was not found in any source read. CloudSat: radar data end 19 September 2023 (DPC epoch 10); NASA says decommissioned March 2024; the 16-day repeat applies to its A-Train years (it left the A-Train in 2018). Tanelli et al. 2008 (IEEE TGRS, JPL radar team) is cited from a University of Washington copy because IEEE pages block curl; DOI in the publisher field. JAXA's BBR page table is garbled (150 km listed under 'Channel'); not used. TSIS-1: LASP says 'currently operating on the International Space Station' (read 2026-10-10). SORCE XPS has no record (also_carries); the inventory's 1-35 nm for it was not checked.",
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(part, f, ensure_ascii=False, indent=1)
print("wrote", OUT)
