# Builds SCR/parts/POES.json (scratch helper for batch POES).
import json, sys

OUT = sys.argv[1]
R = "2026-10-10"

KLM3 = "https://www.ncei.noaa.gov/pub/data/cdo/documentation/podguides/N-15%20thru%20N-19/pdf/2.0%20Section%203.0%20Description%20of%20the%20NOAA%20KLM%20Sensor%20Package.pdf"
KLM1 = "https://www.ncei.noaa.gov/pub/data/cdo/documentation/podguides/N-15%20thru%20N-19/pdf/1.8%20Section%201.0%20Introduction%20to%20the%20NOAA%20KLM%20System.pdf"
KLMJ = "https://www.ncei.noaa.gov/pub/data/cdo/documentation/podguides/N-15%20thru%20N-19/pdf/APPENDIX%20J%20Instrument%20Scan%20Properties.pdf"
ATOVS = "https://user.eumetsat.int/s3/eup-strapi-media/pdf_atovsl1b_pg_8bbaa8ba48.pdf"
IASIPG = "https://user.eumetsat.int/s3/eup-strapi-media/pdf_iasi_pg_487c765315.pdf"
PYGAC = "https://user.eumetsat.int/s3/eup-strapi-media/Py_GAC_AVHRR_FDR_Release_1_Product_Users_Guide_89d400fc49.pdf"
G2FACT = "https://service.eumetsat.int/epsreports/history/GOME-2-Factsheet.pdf"
G2PG = "https://www-cdn.eumetsat.int/files/2020-04/pdf_man_050005_gome2-pg.pdf"
OSISAF = "https://scatterometer.knmi.nl:443/publications/pdf/ASCAT_Product_Manual.pdf"
ESA = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/MetOp/"
ESA_IASI_KEY = "https://esa.int/Applications/Observing_the_Earth/Meteorological_missions/MetOp/IASI_MetOp_s_key_instrument"
ESA_AVHRR_HB = "https://earth.esa.int/eogateway/documents/d/earth-online/avhrr-handbook-pdf"
ESA_METOP = "https://earth.esa.int/eogateway/missions/metop"
CNES = "https://cnes.fr/en/projects/iasi"
USGS = "https://www.usgs.gov/centers/eros/science/usgs-eros-archive-advanced-very-high-resolution-radiometer-avhrr-sensor"
CLASS = "https://www.class.noaa.gov/release/data_available/avhrr/index.htm"
OSPO_POES = "https://www.ospo.noaa.gov/operations/poes/status.html"
OSPO_METOP = "https://www.ospo.noaa.gov/operations/metop/status.html"
AIRS = "https://airs.jpl.nasa.gov/"

LEGEND = ("Meaning Operational Operational with Limitation Operational with Degradation Non-Operational "
          "Functional (Off) Status Green Yellow Orange Red Blue")


def S(url, publisher, quote, kind="agency"):
    return {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": R}


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": None, "wavelength_unit": None,
            "text": text, "src": src}


NOAA_KLM = "NOAA NESDIS / NCEI (NOAA KLM User's Guide)"
EUM = "EUMETSAT"
ESA_P = "ESA"

iasi = {
    "id": "iasi", "acronym": "IASI", "name": "Infrared Atmospheric Sounding Interferometer",
    "satellites": ["metop-a", "metop-b", "metop-c"],
    "type": "infrared sounder",
    "measures": "Infrared heat given off by the surface and the air, split into 8,461 narrow channels in which each gas leaves its own fingerprint.",
    "spectrum": spec("infrared", "8,461 channels in three bands, from 645 to 2760 cm-1 in wavenumber, that is 15.5 to 3.63 µm",
                     [0], bands=8461, rng=[3.63, 15.5], unit="µm"),
    "ground_detail": {"best": 12, "typical": None, "unit": "km",
                      "text": "12 km circles at nadir, taken in 2 x 2 groups; at the scan edges they stretch to 39 km across the track and 20 km along it",
                      "src": [1, 2]},
    "swath": {"km": None, "text": "1,100 km either side of the ground track", "src": [2]},
    "revisit": {"text": "global coverage in 12 hours", "scope": "one satellite", "src": [3]},
    "per_satellite": [
        {"satellites": ["metop-a"], "note": "In operational service from July 2007 until Metop-A was deorbited in November 2021.", "src": [4, 5]},
    ],
    "infer": "Temperature and humidity profiles through the lower atmosphere, a main input to weather forecasts. Amounts of ozone, carbon monoxide, methane and other gases, and the temperature of land and sea surfaces. Cloud blocks the view below it, so the best results come from clear scenes.",
    "sources": [
        S(IASIPG, EUM, "IASI has 8461 spectral samples, aligned in three bands between 645.0 cm-1 and 2760 cm-1 (15.5 µm and 3.63 µm), with a spectral resolution of 0.5 cm-1 (Full Width Half Maximum - FWHM) after apodisation (L1c spectra)."),
        S(IASIPG, EUM, "Each EFOV consists of a 2 × 2 matrix of so-called instantaneous fields of view (IFOV). Each IFOV has a diameter of 14.65 mrad, which corresponds to a ground resolution of 12 km at nadir and a satellite altitude of 819 km."),
        S(IASIPG, EUM, "Number of Earth scans / line - EFOV Swath Swath width IFOV - shape at nadir IFOV - size at nadir IFOV - size at edge of scan line across track IFOV - size at edge of scan line along track ... 30 ± 48.333 ± 1100 circular 12 39 20 ... – degrees km – km km km"),
        S(ESA_IASI_KEY, ESA_P, "the IASI instrument observes the Earth up to an angle of 48.5° perpendicular to both sides of the satellite track, which corresponds to a swath width of about 2,000 km on the ground so that global coverage will be achieved in 12 hours."),
        S(CNES, "CNES", "18 July 2007: IASI_FM2 transitions to operational phase (IASI-A)"),
        S(CNES, "CNES", "MetOp-A, carrying IASI-A, was launched in 2006 and was part of the MetOp constellation until it was deorbited in November 2021 after 15 years in operational service."),
        S(CNES, "CNES", "3.7 to 15.5 µm: wavelength range 8,461 light spectrum channels"),
        S(ESA + "About_IASI", ESA_P, "The optical interferometry process offers fine spectral samplings of the atmosphere in the infrared band between wavelengths of 3.4 and 15.5 microns. This enables the instrument to establish temperature and water vapour profiles in the troposphere and the lower stratosphere, as well as measure quantities of ozone, carbon monoxide, methane and other compounds, all of which play major roles in atmospheric processes such as the greenhouse effect."),
        S(ESA + "About_IASI", ESA_P, "In addition, the IASI will deliver data on land-surface emissivity and sea-surface temperature (in cloud free conditions)."),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "15.5 to 3.63 µm", "src": [0]}, {"text": "3.7 to 15.5 µm", "src": [6]},
                                          {"text": "3.4 to 15.5 µm", "src": [7]}],
         "show": "15.5 to 3.63 µm",
         "why": "EUMETSAT's product guide gives the band edges in wavenumber (645.0 to 2760 cm-1) with their exact wavelengths; CNES rounds the short end, and ESA's 3.4 µm does not match 2760 cm-1."},
        {"field": "swath", "values": [{"text": "1,100 km either side of the ground track", "src": [2]},
                                       {"text": "about 2,000 km in total", "src": [3]}],
         "show": "1,100 km either side of the ground track",
         "why": "EUMETSAT, the operator, gives the swath in its scanning table; ESA's page gives a rounded total."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/iasi"],
}

avhrr = {
    "id": "avhrr-3", "acronym": "AVHRR/3", "name": "Advanced Very High Resolution Radiometer/3",
    "satellites": ["metop-a", "metop-b", "metop-c", "noaa-15", "noaa-18", "noaa-19"],
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by land, sea, cloud, snow and ice, and the heat they give off, in six channels from visible light to thermal infrared; five are sent to the ground at any one time.",
    "spectrum": spec("optical and infrared",
                     "6 channels from 0.58 to 12.5 µm: visible, near-infrared, 1.6 µm (channel 3A), 3.7 µm (channel 3B) and two thermal infrared; 3A and 3B take turns",
                     [0, 1], bands=6, rng=[0.58, 12.5], unit="µm"),
    "ground_detail": {"best": 1.1, "typical": None, "unit": "km",
                      "text": "1.1 km at nadir, growing to about 4 km x 6 km at the edges of the scan; the reduced global (GAC) data are 1.1 km by 4 km",
                      "src": [2, 6, 7]},
    "swath": {"km": 2893, "text": "2,893 km", "src": [2]},
    "revisit": {"text": "the whole globe twice a day per satellite, normally a daytime and a night-time view", "scope": "one satellite", "src": [3, 4]},
    "per_satellite": [
        {"satellites": ["noaa-18"], "note": "Channel 3A was switched off from 5 August 2005.", "src": [9]},
        {"satellites": ["noaa-19"], "note": "Channel 3A was switched off from 14 May 2009.", "src": [9]},
    ],
    "infer": "Sea surface temperature, cloud cover, snow and ice, and how green the vegetation is, across the whole planet every day. Copies on many satellites over decades make it a source for long climate records. Pixels of about 1 km show regions rather than single fields, and cloud hides the surface.",
    "sources": [
        S(KLM3, NOAA_KLM, "The AVHRR/3 is a six channel scanning radiometer providing three solar channels in the visiblenear infrared region and three thermal infrared channels. The AVHRR/3 has two onemicrometer wide channels between 10.3 and 12.5 micrometers. ... Although AVHRR/3 is a six channel radiometer, only five channels are transmitted to the ground at any given time. Channels 3A and 3B cannot operate simultaneously. ... Spectral Range (micrometers) 0.58-0.68 .725-1.0 1.58-1.64 3.55-3.93 10.3-11.3 11.5-12.5"),
        S(ESA + "About_AVHRR_3", ESA_P, "The AVHRR/3 scans the Earth surface in six spectral bands in the range of 0.58 - 12.5 microns. It provides day and night imaging of land, water and clouds, measures sea surface temperature, ice, snow and vegetation cover. ... Channel 3A, at 1.6 microns, provides snow, ice, and cloud discrimination. Channel 3A will be time-shared with the 3.7-micron channel, designated 3B, to provide five channels of continuous data."),
        S(PYGAC, EUM, "The AVHRR instrument takes 2048 Earth views per scan and per channel, having a swath width of 2893 km and a pixel resolution of about 1.1 km at nadir."),
        S(PYGAC, EUM, "14 Orbits per day, twice daily coverage"),
        S(CLASS, "NOAA NESDIS (CLASS)", "The orbits are timed to allow complete global coverage twice per day, per satellite (normally a daytime and a nighttime view of the earth) in swaths of about 2,600 km in width."),
        S(USGS, "USGS EROS", "Each pass of the satellite provides a 2399 km (1491 mi) wide swath."),
        S(ESA_AVHRR_HB, "ESA (AVHRR Master Data Set Handbook)", "The spatial resolution of 1.09 km is degraded when scanning the areas from nadir to the edges of the swath. The wide scanning angle of 110° results in a pixel size at the edges of approximately 4 km x 6 km, thereby blurring the image."),
        S(USGS, "USGS EROS", "The GAC data are derived from an on board sample averaging of the full resolution AVHRR data yielding 1.1-km by 4-km resolution at nadir."),
        S(ESA_AVHRR_HB, "ESA (AVHRR Master Data Set Handbook)", "A rotating mirror scans the Earth’s surface, covering a swath 2700 km wide. ... Each minor frame corresponds to one AVHRR scan line covering a ground swath of approximately 3000 km."),
        S(ESA_AVHRR_HB, "ESA (AVHRR Master Data Set Handbook)", "NOAA-18 AVHRR/3 PM 2005-05-20 2005-08-30 ongoing 3A deactivated since 2005-08-05 NOAA-19 AVHRR/3 PM 2009-02-06 2009-06-02 ongoing 3A deactivated since 2009-05-14"),
        S(KLMJ, NOAA_KLM, "Nadir to far edge of outer FOV (km) 1463.3"),
        S(ESA_METOP, ESA_P, "For these reasons the AVHRR is one of the few instruments with such a long history that can be used to ensure sound statistical analysis for climatological studies from more than three decades."),
    ],
    "disagreements": [
        {"field": "swath", "values": [
            {"text": "2,893 km", "src": [2]},
            {"text": "about 2,600 km", "src": [4]},
            {"text": "2399 km", "src": [5]},
            {"text": "2700 km, and elsewhere approximately 3000 km", "src": [8]},
            {"text": "1463.3 km from the track to the far edge of the scan, on each side", "src": [10]}],
         "show": "2,893 km",
         "why": "EUMETSAT's 2023 guide states it for full-resolution data, and it fits NOAA's own scan table (1463.3 km from the track to each far edge); the NOAA archive and USGS pages give older, smaller round figures, and the ESA handbook gives two different round figures."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/avhrr_3"],
}

amsua = {
    "id": "amsu-a", "acronym": "AMSU-A", "name": "Advanced Microwave Sounding Unit-A",
    "satellites": ["metop-a", "metop-b", "metop-c", "noaa-15", "noaa-18", "noaa-19", "aqua"],
    "type": "microwave sounder",
    "measures": "Microwaves given off by oxygen and water in the air, in 15 channels, from which the temperature of each layer of the atmosphere is worked out from the surface up to about 45 km.",
    "spectrum": spec("microwave", "15 channels from 23.8 to 89 GHz", [0, 1], bands=15, rng=[23.8, 89], unit="GHz"),
    "ground_detail": {"best": 47.63, "typical": None, "unit": "km",
                      "text": "about 48 km across at nadir, growing to about 147 km by about 79 km at the scan edges",
                      "src": [2]},
    "swath": {"km": 2053, "text": "2,053 km", "src": [2]},
    "revisit": None,
    "per_satellite": [
        {"satellites": ["aqua"], "note": "On Aqua it works as the microwave partner of the AIRS infrared sounder.", "src": [4]},
    ],
    "infer": "Temperature profiles of the air from the surface to the upper stratosphere, used in weather forecasting. Its channels also give estimates of rain, snow cover, sea ice and soil moisture. Footprints of about 48 km show large weather systems, not local detail.",
    "sources": [
        S(KLM3, NOAA_KLM, "AMSU-A is a cross-track, line-scanned instrument designed to measure scene radiances in 15 discrete frequency channels which permit the calculation of the vertical temperature profile from about 3 millibars (45 km) pressure height to the Earth's surface. ... These scan patterns and geometric resolution translate to a 50 km diameter cell at nadir and a 2,343 km swath width from the 833 km nominal orbital altitude."),
        S(KLM1, NOAA_KLM, "Vertical profiles are obtained through the measurements of scene radiance in fifteen channels, ranging from 23.8 to 89 GHz."),
        S(ATOVS, EUM, "The instantaneous field of view (IFOV) of each channel is approximately 57.6 milliradians (3.3°) leading to a circular instantaneous field of view size close to 47.63 km at nadir and a swath width of ±1026.31 km (sampling time of 200.0 ms) for a nominal altitude of 833 km. ... IFOV size (nadir) 47.63 km IFOV size (edge) - across track 146.89 km IFOV size (edge) - along track 78.79 km ... AMSU-A Level 1b Geolocated from Metop radiances Accuracy Resolution /grid spacing (nadir) Swath width Coverage Generated <1K 47.3 km/ 30 pixels per scan, 52.69 km scan separation along track 2053 km"),
        S(ESA + "About_AMSU-A1", ESA_P, "The data from this instrument is used in conjunction with the High-resolution Infrared Sounder (HIRS) instrument to calculate the global atmospheric temperature and humidity profiles from the Earth's surface to the upper stratosphere, at approximately 2-millibar pressure altitude (48 km). The data is used to provide precipitation and surface measurements including snow cover, sea-ice concentration and soil moisture. ... The footprint (resolution at nadir) is 50 km. The swath width is approximately 2000 km."),
        S(AIRS, "NASA JPL (AIRS project)", "AIRS along with its partner microwave instrument the Advanced Microwave Sounding Unit (AMSU-A), represents the most advanced atmospheric sounding system ever deployed in space."),
        S(ESA + "Instrument_overview", ESA_P, "Several of the instruments measure similar aspects of the atmosphere, namely temperature and humidity, but use a variety of measuring techniques to acquire their data. This approach is crucial for numerical weather prediction"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "2,053 km", "src": [2]}, {"text": "2,343 km", "src": [0]},
                                       {"text": "approximately 2000 km", "src": [3]}],
         "show": "2,053 km",
         "why": "EUMETSAT gives the width between the outermost footprint centres for the 833 km orbit; NOAA's 2,343 km counts the scan out to 50 degrees, and ESA's figure is rounded."},
        {"field": "ground_detail", "values": [{"text": "47.63 km at nadir", "src": [2]}, {"text": "50 km at nadir", "src": [0, 3]}],
         "show": "about 48 km at nadir",
         "why": "EUMETSAT gives the footprint size for the 833 km orbit; NOAA and ESA quote the nominal 50 km cell."},
    ],
    "unverified": [{"field": "revisit", "why": "no agency source read here states how often this instrument covers a given place; the NOAA archive's twice-daily global coverage refers to the wider AVHRR swath"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/amsu_a"],
}

mhs = {
    "id": "mhs", "acronym": "MHS", "name": "Microwave Humidity Sounder",
    "satellites": ["metop-a", "metop-b", "metop-c", "noaa-18", "noaa-19"],
    "type": "microwave sounder",
    "measures": "Microwaves around the 183 GHz water-vapour line and at 89 and 157 GHz, in five channels, from which the humidity at different heights is worked out.",
    "spectrum": spec("microwave", "5 channels from 89 to 190 GHz: 89, 157, 183.311 ± 1, 183.311 ± 3 and 190.311 GHz", [0, 1],
                     bands=5, rng=[89, 190], unit="GHz"),
    "ground_detail": {"best": 15.88, "typical": 17, "unit": "km",
                      "text": "about 16 km at nadir from Metop's 833 km orbit (17 km from NOAA's 870 km orbit), growing to about 53 km by about 27 km at the scan edges",
                      "src": [2, 3]},
    "swath": {"km": 2155, "text": "2,155 km", "src": [3]},
    "revisit": None,
    "per_satellite": [
        {"satellites": ["noaa-18"], "note": "Marked non-operational (red) on NOAA's final status board for NOAA-18, which was decommissioned on 6 June 2025.", "src": [5]},
    ],
    "infer": "Humidity at different heights in the air, used in weather prediction models. Its sensitivity to large drops in rain clouds gives a rough estimate of how hard it is raining. Footprints of about 16 km show broad patterns rather than local detail.",
    "sources": [
        S(KLM3, NOAA_KLM, "The Microwave Humidity Sounder (MHS) is a self-calibrating microwave radiometer, observing the Earth with a field of view of ±50° across nadir, in five frequency channels of the millimeterwave band (89-190 GHz). ... Channels at 157 GHz and around the 183 GHz water vapor absorption line provide a humidity profile sounding capability, while the 89 GHz channel provides information on surface temperature and emissivity"),
        S(ATOVS, EUM, "(H1) channel 16: 89 GHz ... (H2) channel 17: 157 GHz ... (H3 and H4) channels 18 & 19: 183.311 +/- 1 and +/- 3 GHz ... (H5) channel 20: 190.311 GHz ... Additionally, the instrument’s sensitivity to large water droplets in precipitating clouds can provide a qualitative estimate of precipitation rates."),
        S(KLM3, NOAA_KLM, "These scan patterns and geometric resolution translate to a 17-km diameter cell at nadir from the 870 km nominal orbital altitude."),
        S(ATOVS, EUM, "The IFOV of each channel is approximately 19.2 milliradians (1.1°) leading to a circular instantaneous field of view size close to 15.88 km at nadir for a nominal altitude of 833 km. ... IFOV size (nadir) 15.88 km IFOV size (edge) - across track 52.83 km IFOV size (edge) - along track 27.10 km ... MHS Level 1b from NOAA <1K 2155 km"),
        S(ESA + "About_MHS", ESA_P, "Since humidity in the atmosphere (ice, cloud cover, rain and snow) attenuate microwave radiation emitted from the surface of the Earth, it is possible, from the observations made by MHS, to derive a detailed picture of atmospheric humidity with the different channels relating to different altitudes. ... In conjunction with these American instruments, the MHS instrument will provide improved data for weather prediction models with a resulting improvement in weather forecasting."),
        S(OSPO_POES, "NOAA OSPO", LEGEND + " ... On June 6, 2025 at 17:40 UTC, NOAA-18 was Decommissioned. ... | HIRS | High Resolution Infrared Radiation Sounder | RED | MHS | Microwave Humidity Sounder | RED"),
    ],
    "disagreements": [],
    "unverified": [{"field": "revisit", "why": "no agency source read here states how often this instrument covers a given place"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/mhs"],
}

ascat = {
    "id": "ascat", "acronym": "ASCAT", "name": "Advanced Scatterometer",
    "satellites": ["metop-a", "metop-b", "metop-c"],
    "type": "radar scatterometer, C-band",
    "measures": "Radar echoes from the sea surface, which small wind-driven ripples make stronger or weaker, and from land and ice.",
    "spectrum": spec("radar", "C-band radar at 5.255 GHz, vertically polarised", [0, 1], radar_band="C-band", cf=5.255, fu="GHz"),
    "ground_detail": {"best": 12.5, "typical": 25, "unit": "km",
                      "text": "measurements gridded at 25 km, or 12.5 km in the finer products", "src": [1]},
    "swath": {"km": None, "text": "two strips about 550 km wide, either side of a gap of about 700 km beneath the satellite", "src": [0, 1]},
    "revisit": None,
    "per_satellite": [],
    "infer": "Wind speed and direction over the oceans, by day and night and through cloud. It also tracks soil moisture, snow cover and sea ice. Its C-band signal is little affected by rain, but each measurement averages over a cell 12.5 to 25 km across.",
    "sources": [
        S(ESA + "About_ASCAT", ESA_P, "The two sets of three antennae allow simultaneous observations to be made from three directions in each of its two 550 km-wide swaths. ... Like its predecessors on ERS-1 and ERS-2, ASCAT operates at a frequency in C-band (5.255 GHz) and will provide day- and night-time measurement capability, which is unaffected by cloud cover."),
        S(OSISAF, "EUMETSAT OSI SAF (KNMI)", "ASCAT is a real aperture radar using vertically polarised antennas. ... These beams illuminate approximately 550 km-wide swaths (separated by about 700 km) as the satellite moves along its orbit, and each provide measurements of radar backscatter from the sea surface on a 25 km or 12.5 km grid ... The instrument operates at a frequency of 5.255 GHz (C-band), which makes it rather insensitive to rain."),
        S(ESA + "About_ASCAT", ESA_P, "Data from ASCAT will also find applications in a number of other areas such as the monitoring of land- and sea-ice, snow cover and soil moisture. ASCAT uses radar to measure the electromagnetic backscatter from the wind-roughened ocean surface, from which data on wind speed and direction can be derived."),
    ],
    "disagreements": [],
    "unverified": [{"field": "revisit", "why": "ESA's ASCAT page says near-global coverage takes five days, which looks too slow for two 550 km strips on a 14-orbit-a-day orbit; no second agency figure could be read (EUMETSAT's website refuses automated reading), so none is shown"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/ascat"],
}

gome2 = {
    "id": "gome-2", "acronym": "GOME-2", "name": "Global Ozone Monitoring Experiment-2",
    "satellites": ["metop-a", "metop-b", "metop-c"],
    "type": "ultraviolet-visible spectrometer",
    "measures": "Sunlight scattered back by the air and the ground, spread into a fine spectrum from ultraviolet to red light, in which gases such as ozone and nitrogen dioxide leave their marks.",
    "spectrum": spec("optical", "4096 spectral points in four channels, from 240 to 790 nm (ultraviolet and visible), at 0.26 to 0.51 nm resolution",
                     [0], bands=4, rng=[240, 790], unit="nm"),
    "ground_detail": {"best": "40 x 40", "typical": "80 x 40", "unit": "km",
                      "text": "80 km x 40 km on the standard swath; 40 km x 40 km on the narrow swath Metop-A used from July 2013",
                      "src": [1]},
    "swath": {"km": 1920, "text": "1,920 km (960 km on Metop-A from 15 July 2013)", "src": [2]},
    "revisit": {"text": "global coverage within 1.5 days on the 1,920 km swath", "scope": "one satellite", "src": [3]},
    "per_satellite": [
        {"satellites": ["metop-a"], "note": "From 15 July 2013 it scanned a narrow 960 km swath with 40 km x 40 km pixels, while Metop-B covered the wide swath.", "src": [1, 2]},
    ],
    "infer": "Maps of the ozone layer and of nitrogen dioxide, sulphur dioxide and other trace gases, used in air-quality forecasting. It measures reflected sunlight, so it works only on the sunlit side of the Earth. Its pixels, tens of kilometres across, show regional pollution rather than single sources.",
    "sources": [
        S(G2FACT, EUM, "GOME-2 senses the Earth’s backscattered radiance and extraterrestrial solar irradiance in the ultraviolet and visible part of the spectrum (240 nm – 790 nm) at a high spectral resolution between 0.26 nm and 0.51 nm. There are 4096 spectral points from four detector channels transferred for each individual GOME-2 measurement."),
        S(G2FACT, EUM, "The footprint size is 80 ˟ 40 km (Metop-B) and 40 ˟ 40 km (Metop-A) for main channel data. ... Since July 2013, the two instruments on Metop-A and Metop-B operated in tandem with a wide swath of 1920 km at 40 ˟ 80 km ground pixel resolution for Metop-B and a narrow swath of 960 km at 40 ˟ 40 km resolution for Metop-A."),
        S(G2FACT, EUM, "Swath width Metop-A (km) before 15 July 2013 1920 Swath width Metop-A (km) after 15 July 2013 960 Swath width Metop-B (km) 1920 Swath width Metop-C (km) 1920"),
        S(G2PG, EUM, "The default swath width of the scan is 1920km which enables global coverage of the Earth's surface within 1.5 days (note that other swath widths are also commandable)."),
        S(ESA + "About_GOME-2", ESA_P, "Each scan back and forth across the satellite track takes just six seconds and with a scan-width of 1920 km, global coverage can be achieved within one day."),
        S(ESA + "About_GOME-2", ESA_P, "GOME-2 will map concentrations of atmospheric ozone as well as nitrogen dioxide, sulphur dioxide, other trace gases and ultraviolet radiation. ... The more advanced GOME-2 is set to make a significant contribution towards climate and atmospheric research, whilst providing near real-time data for use in air quality forecasting."),
        S(G2FACT, EUM, "Earth observation–also called earthshine –modes are those modes where the earth is in the field of view of GOME-2. They are usually employed on the dayside of the earth (the sun lighted part of the orbit)."),
    ],
    "disagreements": [
        {"field": "revisit", "values": [{"text": "within 1.5 days", "src": [3]}, {"text": "within one day", "src": [4]}],
         "show": "within 1.5 days",
         "why": "EUMETSAT's products guide (the operator) gives 1.5 days for the 1,920 km swath; ESA's general page gives a rounder figure."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/gome_2"],
}

gras = {
    "id": "gras", "acronym": "GRAS", "name": "Global Navigation Satellite System Receiver for Atmospheric Sounding",
    "satellites": ["metop-a", "metop-b", "metop-c"],
    "type": "GNSS radio occultation receiver",
    "measures": "GPS radio signals that pass edge-on through the atmosphere as a GPS satellite rises or sets behind the Earth; how much the signal bends reveals temperature and humidity layer by layer.",
    "spectrum": spec("radio", "GPS navigation signals", [0]),
    "ground_detail": {"best": None, "typical": None, "unit": "km",
                      "text": "vertical resolution from a few hundred metres to 1.5 km; each profile is spread over a few hundred kilometres horizontally",
                      "src": [1]},
    "swath": None,
    "revisit": {"text": "about 500 profiles a day per satellite, wherever GPS satellites rise or set behind the Earth", "scope": "not imaging", "src": [1, 3]},
    "per_satellite": [],
    "infer": "Accurate temperature profiles in the stratosphere and upper troposphere, and combined temperature and humidity lower down, used in weather forecasts. Its stable measurements help monitor climate change. Each profile averages over a few hundred kilometres, so it shows layers, not local detail.",
    "sources": [
        S(ESA + "GRAS2", ESA_P, "GRAS uses radio occultation to measure vertical profiles of atmospheric temperature and humidity by tracking signals received from a constellation of GPS navigation satellites while they are setting or rising behind the Earth's atmosphere."),
        S(ESA + "GRAS2", ESA_P, "As the measurements are made tangentially to the atmosphere, the profiles will be provided with a resolution within a few hundred metres to 1.5 kilometres, while horizontal coverage of each profile is in the order of a few hundred kilometres. The GRAS instrument will provide 500 very precise atmospheric profiles per day, which will be fed into Numerical Weather Prediction (NWP) models to improve the accuracy of weather forecasts. At the same time, due to the very good stability of the instrument, GRAS measurements will contribute to monitoring climate change."),
        S(ESA + "GRAS2", ESA_P, "In the stratosphere and upper troposphere, where water vapour density is low, refraction is dominated by the vertical temperature gradients, and an accurate temperature profile can be retrieved. In the lower troposphere, the water vapour effects are dominant and the combined temperature/water vapour profile can be retrieved."),
        S(ESA + "Instrument_overview", ESA_P, "GRAS is a Global Positioning Satellite (GPS) receiver that operates as an atmospheric-sounding instrument, providing a minimum of 500 atmospheric profiles per day through a process of GPS radio occultation."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {"swath": "it records profiles where GPS signals graze the atmosphere far from the satellite, not a strip beneath it"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/gras"],
}

hirs = {
    "id": "hirs", "acronym": "HIRS", "name": "High-resolution Infrared Radiation Sounder (HIRS/3 and HIRS/4)",
    "satellites": ["noaa-15", "noaa-18", "noaa-19", "metop-a", "metop-b"],
    "type": "infrared sounder",
    "measures": "Infrared heat from the air, the surface and clouds in nineteen infrared channels plus one visible channel, from which temperature and humidity at different heights are worked out.",
    "spectrum": spec("optical and infrared",
                     "20 channels: one visible (0.69 µm), seven shortwave infrared (3.7 to 4.6 µm) and twelve longwave infrared (6.5 to 15 µm)",
                     [0], bands=20, rng=[0.69, 15], unit="µm"),
    "ground_detail": {"best": 10, "typical": 20, "unit": "km",
                      "text": "10 km at nadir for HIRS/4; about 20 km for the older HIRS/3", "src": [1, 2]},
    "swath": {"km": 2161, "text": "2,161 km", "src": [2]},
    "revisit": None,
    "per_satellite": [
        {"satellites": ["noaa-15"], "note": "Carries the older HIRS/3, with footprints about 20 km across.", "src": [1, 2, 5]},
        {"satellites": ["noaa-18", "noaa-19", "metop-a", "metop-b"], "note": "Carry HIRS/4, with 10 km footprints.", "src": [1, 4, 5]},
        {"satellites": ["noaa-18"], "note": "Marked non-operational (red) on NOAA's final status board for NOAA-18, which was decommissioned on 6 June 2025.", "src": [6]},
        {"satellites": ["metop-b"], "note": "Marked non-operational (red) on NOAA's Metop status board.", "src": [7]},
    ],
    "infer": "Temperature and humidity profiles from the surface to about 40 km, worked out together with the microwave sounders. Also total ozone, cloud height and cover, and ocean surface temperature. The instrument family has flown since 1975, giving one of the longest records of its kind.",
    "sources": [
        S(KLM3, NOAA_KLM, "The High Resolution Infrared Radiation Sounder (HIRS/3) is a discrete stepping, line-scan instrument designed to measure scene radiance in 20 spectral bands to permit the calculation of the vertical temperature profile from Earth's surface to about 40 km. Multispectral data from one visible channel (0.69 micrometers), seven shortwave channels (3.7 to 4.6 micrometers) and twelve longwave channels (6.5 to 15 micrometers) are obtained from a single telescope and a rotating filter wheel containing twenty individual filters."),
        S(KLM3, NOAA_KLM, "The first High Resolution Infrared Radiation Sounder (HIRS) instrument was developed and flown in 1975 on the Nimbus 6 satellite. ... Three HIRS/3 instruments were built for use on the NOAA KLM spacecraft. The HIRS/4 design is a modification of the HIRS/3 design, built to fly on the NOAA-N, -N’ spacecraft. The design changes for the HIRS/4 consist of: 1) radiant cooler operation at 95 K; 2) IFOV size reduced to 10 km; ... which, from an altitude of 833 kilometers, encompasses an area of 20.3 kilometers and 18.9 kilometers in diameter, respectively, at nadir on the Earth."),
        S(ATOVS, EUM, "The instantaneous field of view (IFOV) of each channel is approximately 0.69°, leading to a circular IFOV size close to 10.0 km at nadir for a nominal altitude of 833 ± 19 km. The major difference between HIRS/3 and HIRS/4 is that HIRS/3 has an IFOV size close to 20 km. ... 10.0 km/ channels 56 pixels per scan, 42.15 km scan separation along track 2161 km"),
        S(KLM1, NOAA_KLM, "The HIRS/3 has twenty spectral bands, nineteen in the IR band and one in the visible band. ... The instrument scans ±49.5 degrees, having a ground resolution (nadir) of 17.4 km, 56 instantaneous fields of view (IFOV) for each 2250-km scan line at 6.4 seconds per scan line and 42 km between IFOV's along-track (nadir)."),
        S(ESA + "About_HIRS_4", ESA_P, "Data from HIRS/4 is used in conjunction with data from the Advanced Microwave Sounding Unit (AMSU) instruments to calculate the atmosphere's vertical temperature profile and pressure from the Earth's surface to an altitude of about 40 km. HIRS/4 data is also to be used to determine: ocean surface temperatures total atmospheric ozone levels precipitable water cloud height and coverage surface radiance (albedo) ... Each Earth scan takes 6.4 seconds and covers ± 49.5° from nadir; this represents a swath of approximately 1084 km. ... HIRS/4 is part of the payload on MetOp-A and B, and NOAA-N, -N' but not on MetOp-C."),
        S(OSPO_POES, "NOAA OSPO", "NOAA-19 Spacecraft Status Summary Spacecraft Letter: N-PRIME ... NOAA-15 Spacecraft Status Summary Spacecraft Letter: K ... NOAA-18 Spacecraft Status Summary Spacecraft Letter: N"),
        S(OSPO_POES, "NOAA OSPO", LEGEND + " ... On June 6, 2025 at 17:40 UTC, NOAA-18 was Decommissioned. ... | HIRS | High Resolution Infrared Radiation Sounder | RED | MHS | Microwave Humidity Sounder | RED"),
        S(OSPO_METOP, "NOAA OSPO", LEGEND + " ... MetOp-B Spacecraft Status Summary ... | HIRS | High Resolution Infrared Radiation Sounder | RED"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "2,161 km", "src": [2]}, {"text": "2250 km", "src": [3]},
                                       {"text": "approximately 1084 km", "src": [4]}],
         "show": "2,161 km",
         "why": "EUMETSAT gives the HIRS/4 swath for the 833 km orbit; NOAA's 2250 km scan line is from the HIRS/3 overview, and ESA's 1084 km matches the width on one side of the track only."},
        {"field": "ground_detail", "values": [{"text": "about 20 km for HIRS/3", "src": [2]}, {"text": "20.3 km and 18.9 km for HIRS/3", "src": [1]},
                                               {"text": "17.4 km", "src": [3]}],
         "show": "about 20 km for HIRS/3",
         "why": "The HIRS/3 instrument section gives 20.3 km (visible and shortwave) and 18.9 km (longwave); the 17.4 km figure in NOAA's overview chapter does not match it."},
    ],
    "unverified": [{"field": "revisit", "why": "no agency source read here states how often this instrument covers a given place"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/hirs_4", "https://space.oscar.wmo.int/instruments/view/hirs_3"],
}

amsub = {
    "id": "amsu-b", "acronym": "AMSU-B", "name": "Advanced Microwave Sounding Unit-B",
    "satellites": ["noaa-15"],
    "type": "microwave sounder",
    "measures": "Microwaves at 89 and 150 GHz and around the 183 GHz water-vapour line, in five channels, from which the humidity at different heights is worked out.",
    "spectrum": spec("microwave", "5 channels from 89 to 183 GHz", [0, 2], bands=5, rng=[89, 183], unit="GHz"),
    "ground_detail": {"best": 16.3, "typical": None, "unit": "km", "text": "16.3 km at nadir", "src": [1]},
    "swath": None,
    "revisit": None,
    "per_satellite": [
        {"satellites": ["noaa-15"], "note": "Marked non-operational (red) on NOAA's final status board for NOAA-15, which was decommissioned on 19 August 2025.", "src": [3]},
    ],
    "infer": "Humidity profiles from the surface to about 12 km, used together with AMSU-A. Its 89 and 150 GHz channels see down to the surface. Later satellites carry the Microwave Humidity Sounder in its place.",
    "sources": [
        S(KLM3, NOAA_KLM, "The Advanced Microwave Sounding Unit-B (AMSU-B) is a 5 channel microwave radiometer. ... The highest channels: 18, 19 and 20, span the strongly opaque water vapor absorption line at 183 GHz and provide data on the atmosphere's humidity level. ... Channels 16 and 17, at 89 GHz and 150 GHz, respectively, enable deeper penetration through the atmosphere to the Earth's surface."),
        S(KLM3, NOAA_KLM, "These scan patterns and geometric resolution translate to a 16.3 km diameter cell at nadir at a nominal altitude of 850 km."),
        S(KLM1, NOAA_KLM, "The AMSU-B is a line scan instrument designed to allow the calculation of the vertical water vapor profiles from the Earth's surface to about a 20-millibar pressure 12 km (7.5 mi). Vertical profiles are obtained through the measurements of scene radiance in five channels, ranging from 89 to 183 GHz. ... Spatial resolution at nadir is nominally 16.7 km (10.4 mi)."),
        S(OSPO_POES, "NOAA OSPO", LEGEND + " ... Note: NOAA-15 was decommissioned as planned on Aug 19, 2025 at 20:37 UTC. ... | AMSU-B | Advanced Microwave Sounding Unit -B | RED"),
        S(KLM3, NOAA_KLM, "The MHS instrument represents an improvement to the AMSU-B radiometer on board previous NOAA satellites, while providing continuity to its data."),
    ],
    "disagreements": [
        {"field": "ground_detail", "values": [{"text": "16.3 km at nadir", "src": [1]}, {"text": "16.7 km at nadir", "src": [2]}],
         "show": "16.3 km at nadir",
         "why": "The instrument section of NOAA's guide gives 16.3 km at its stated 850 km altitude; the overview chapter gives a nominal 16.7 km."},
    ],
    "unverified": [{"field": "swath", "why": "no agency source read here states the swath width in km"},
                   {"field": "revisit", "why": "no agency source read here states how often this instrument covers a given place"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/amsu_b"],
}

sbuv = {
    "id": "sbuv-2", "acronym": "SBUV/2", "name": "Solar Backscatter Ultraviolet Radiometer/2",
    "satellites": ["noaa-18", "noaa-19"],
    "type": "ultraviolet spectrometer",
    "measures": "Ultraviolet sunlight scattered back by the atmosphere, and sunlight itself, at 12 wavelengths, from which the total ozone and how ozone changes with height are worked out.",
    "spectrum": spec("ultraviolet", "12 bands from 252.00 to 339.89 nm; a sweep mode covers 160 to 406 nm", [0, 1],
                     bands=12, rng=[252.0, 339.89], unit="nm"),
    "ground_detail": {"best": 172, "typical": None, "unit": "km",
                      "text": "a footprint about 172 km across (an 11.33° field of view) straight below the satellite", "src": [0]},
    "swath": None,
    "revisit": {"text": "it measures along the track below the satellite, on each of about 14 orbits a day", "scope": "not imaging", "src": [3]},
    "per_satellite": [
        {"satellites": ["noaa-18"], "note": "Marked non-operational (red) on NOAA's final status board for NOAA-18, which was decommissioned on 6 June 2025.", "src": [4]},
    ],
    "infer": "Total ozone and how ozone is spread with height in the stratosphere, and changes in the Sun's ultraviolet output. It gives usable data only from afternoon orbits, because of the angle of the sunlight. It records a single footprint below the satellite, so its coverage is a line along each orbit.",
    "sources": [
        S(KLM1, NOAA_KLM, "The SBUV/2 is a non-spatially scanning, spectrally scanning sounding radiometer. It is designed to measure scene radiance and solar spectral irradiance in the spectral range from 160 to 406 nanometers (nm). In the discrete mode, measurements are made in 12 spectral bands from which the total ozone and vertical distribution of the ozone are deduced. The sweep mode provides a continuous spectral scan from 406 to 160 nm that is used primarily for solar spectral irradiance measurements. The half power FOV is 11.33 degrees or 172 km (106.9 mi)."),
        S(KLM1, NOAA_KLM, "Central Wavelength (nm) Bandwidth (nm) 1 252.00 ±0.05 ... 12 339.89 ±0.05"),
        S(KLM3, NOAA_KLM, "The global and vertical distribution of stratospheric ozone ... Long-term solar activity in the Ultraviolet spectrum. Usable data can only be collected by the SBUV when it is integrated onto an afternoon spacecraft due to solar angle requirements. ... The SBUV/2 is a nadir pointing no spatial scanning instrument sensitive to radiation in the 160 nm to 400 nm ultraviolet spectrum."),
        S(CLASS, "NOAA NESDIS (CLASS)", "The POES and Metop satellites operate in relatively low orbits, ranging from 830 to 870 km above the earth. They circle the earth approximately 14 times per day (with orbital periods of about 102 minutes)."),
        S(OSPO_POES, "NOAA OSPO", LEGEND + " ... On June 6, 2025 at 17:40 UTC, NOAA-18 was Decommissioned. ... | SBUV | Solar Backscatter Ultraviolet Radiometer | RED"),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "sweep from 160 to 406 nm", "src": [0]}, {"text": "160 nm to 400 nm", "src": [2]}],
         "show": "160 to 406 nm",
         "why": "NOAA's overview chapter gives 406 nm both for the range and for the sweep; the 400 nm in the instrument section reads as a rounded value."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it looks straight down without scanning and records a line of measurements along the track"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/sbuv_2"],
}

part = {
    "batch": "POES",
    "satellites_owned": ["metop-a", "metop-b", "metop-c", "noaa-15", "noaa-18", "noaa-19"],
    "instruments": [iasi, avhrr, amsua, mhs, ascat, gome2, gras, hirs, amsub, sbuv],
    "by_satellite": {
        "metop-a": ["iasi", "avhrr-3", "gome-2", "ascat", "amsu-a", "mhs", "hirs", "gras"],
        "metop-b": ["iasi", "avhrr-3", "amsu-a", "mhs", "ascat", "gome-2", "gras", "hirs"],
        "metop-c": ["iasi", "avhrr-3", "amsu-a", "mhs", "ascat", "gome-2", "gras"],
        "noaa-15": ["avhrr-3", "amsu-a", "hirs", "amsu-b"],
        "noaa-18": ["avhrr-3", "amsu-a", "mhs", "hirs", "sbuv-2"],
        "noaa-19": ["avhrr-3", "amsu-a", "mhs", "hirs", "sbuv-2"],
    },
    "also_carries": {
        "metop-a": ["A-DCS Argos data collection system", "SEM-2 space environment monitor", "SARP-3 and SARR search-and-rescue payloads"],
        "metop-b": ["A-DCS Argos data collection system", "SEM space environment monitor", "SARP and SARR search-and-rescue payloads"],
        "metop-c": ["A-DCS Argos data collection system", "SEM space environment monitor"],
        "noaa-15": ["DCS Argos data collection system", "SEM space environment monitor", "SARP and SARR search-and-rescue payloads"],
        "noaa-18": ["DCS Argos data collection system", "SEM space environment monitor", "SARP and SARR search-and-rescue payloads"],
        "noaa-19": ["A-DCS Argos data collection system", "SEM space environment monitor", "SARP and SARR search-and-rescue payloads"],
    },
    "inventory_contradictions": [
        {"satellite": "metop-b", "field": "sensors IASI swath_km (same value on metop-a and metop-c)", "inventory_says": "2130",
         "source_says": "1100 km either side of the ground track", "url": IASIPG,
         "quote": "Number of Earth scans / line - EFOV Swath Swath width IFOV - shape at nadir IFOV - size at nadir IFOV - size at edge of scan line across track IFOV - size at edge of scan line along track ... 30 ± 48.333 ± 1100 circular 12 39 20 ... – degrees km – km km km"},
        {"satellite": "metop-b", "field": "sensors AMSU-A swath_km (same value on metop-a, metop-c, noaa-15, noaa-18, noaa-19)", "inventory_says": "2250",
         "source_says": "2053 km", "url": ATOVS,
         "quote": "AMSU-A Level 1b Geolocated from Metop radiances Accuracy Resolution /grid spacing (nadir) Swath width Coverage Generated <1K 47.3 km/ 30 pixels per scan, 52.69 km scan separation along track 2053 km"},
        {"satellite": "metop-b", "field": "sensors MHS swath_km (same value on metop-a, metop-c, noaa-18, noaa-19)", "inventory_says": "2180",
         "source_says": "2155 km", "url": ATOVS, "quote": "MHS Level 1b from NOAA <1K 2155 km"},
        {"satellite": "noaa-18", "field": "sensors HIRS/4 swath_km (same value on noaa-19 and metop-a)", "inventory_says": "2200",
         "source_says": "2161 km", "url": ATOVS, "quote": "10.0 km/ channels 56 pixels per scan, 42.15 km scan separation along track 2161 km"},
        {"satellite": "noaa-15", "field": "sensors HIRS/3 swath_km", "inventory_says": "2200",
         "source_says": "2250 km scan line", "url": KLM1,
         "quote": "56 instantaneous fields of view (IFOV) for each 2250-km scan line at 6.4 seconds per scan line"},
        {"satellite": "noaa-18", "field": "sensors SBUV/2 bands_or_frequency (same value on noaa-19)", "inventory_says": "12 channels 252-340 nm, or sweep 160-340 nm",
         "source_says": "sweep from 406 to 160 nm", "url": KLM1,
         "quote": "The sweep mode provides a continuous spectral scan from 406 to 160 nm that is used primarily for solar spectral irradiance measurements."},
    ],
    "notes": ("1) www.eumetsat.int refuses curl and WebFetch (HTTP 403) and user.eumetsat.int pages need JavaScript, so EUMETSAT facts come from its PDFs "
              "(user.eumetsat.int/s3, www-cdn.eumetsat.int, service.eumetsat.int): IASI L1 and ATOVS L1b product guides, PyGAC AVHRR FDR guide, GOME-2 factsheet and products guide; "
              "ASCAT from the EUMETSAT OSI SAF wind manual (KNMI). 2) HIRS: metop-b added to the record's satellites (ESA: HIRS/4 flies on MetOp-A and B; NOAA OSPO's Metop board marks "
              "Metop-B HIRS red, non-operational) with a per-satellite note; drop it if the page should list only working instruments. Metop-C carries no HIRS (ESA). "
              "3) Sounder swaths (AMSU-A 2053, MHS 2155, HIRS/4 2161 km) are EUMETSAT's Table 4-7 values for the 833 km orbit; NOAA's KLM guide gives wider figures (AMSU-A 2,343 km). "
              "The amsu-a record lists aqua, but its numbers are for the NOAA/Metop copies at 833 km; Aqua flies lower, so its AMSU-A swath and footprint are smaller - not researched here. "
              "4) IASI and ASCAT swath.km left null on purpose: EUMETSAT gives IASI only as +/-1100 km, and ASCAT records two 550 km strips. "
              "5) ASCAT revisit left unverified: ESA's About ASCAT page says 'near global coverage in a period of just five days', which looks wrong for this geometry; not shown. "
              "6) Revisit unverified for AMSU-A, MHS, HIRS, AMSU-B: no agency statement found for these instruments. "
              "7) The shared WebSearch budget ran out mid-batch; later facts come from documents already found. "
              "8) NOAA OSPO's Metop status page is updated monthly, so the Metop-B HIRS quote may drift; the POES page is a frozen archive (19 August 2025)."),
}

json.dump(part, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT)
