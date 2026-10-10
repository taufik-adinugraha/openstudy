"""Build SCR/parts/ALTIMETRY.json from source keys (keeps src indices consistent)."""
import json
import os
import sys

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
READ = "2026-10-10"

AV = "https://www.aviso.altimetry.fr/en/missions/"
U = {
    "cop_s6": "https://sentinels.copernicus.eu/missions/sentinel-6/instrument-payload",
    "esa_s6_how": "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-6/How_it_works",
    "esa_s6b": "https://www.esa.int/ESA_Multimedia/Images/2025/11/Sentinel-6B_launches",
    "av_s6": AV + "current-missions/sentinel-6mf.html",
    "cnes_s6": "https://cnes.fr/en/projects/sentinel-6",
    "av_p3b": AV + "current-missions/jason-3/instruments/poseidon-3b.html",
    "av_j3": AV + "current-missions/jason-3.html",
    "j3_hdbk": "https://www.aviso.altimetry.fr/fileadmin/documents/data/tools/hdbk_j3.pdf",
    "noaa_j3_lro": "https://ospo.noaa.gov/data/messages/2025/06/MSG_20250617_1637.html",
    "nesdis_p3b": "https://www.nesdis.noaa.gov/s3/2021-09/2021-07_Jason-3%2BPoseidon%2B3B%2BAltimeter.pdf",
    "nesdis_j3": "https://www.nesdis.noaa.gov/our-satellites/currently-flying/jason-3/jason-3-spacecraft-instruments",
    "cnes_jason": "https://cnes.fr/en/projects/jason",
    "av_p3": AV + "past-missions/jason-2/instruments/poseidon-3c.html",
    "av_j2_orbit": AV + "past-missions/jason-2/orbit.html",
    "av_amr": AV + "past-missions/jason-2/instruments/amr.html",
    "av_p2": AV + "past-missions/jason-1/instruments-1/poseidon-2.html",
    "av_j1_orbit": AV + "past-missions/jason-1/orbit-1.html",
    "av_nra": AV + "past-missions/topex-poseidon/instruments/nra-topex.html",
    "av_p1": AV + "past-missions/topex-poseidon/instruments/poseidon-1.html",
    "av_tp_orbit": AV + "past-missions/topex-poseidon/orbits.html",
    "av_karin": AV + "current-missions/swot/instruments/karin-wide-swath-altimeter-in-ka-band.html",
    "av_swot": AV + "current-missions/swot.html",
    "jpl_swot": "https://www.jpl.nasa.gov/press-kits/swot/quick-facts/",
    "cnes_swot": "https://cnes.fr/en/projects/swot",
    "av_p3c": AV + "current-missions/swot/instruments/poseidon-3c.html",
    "av_cryosat": AV + "current-missions/cryosat.html",
    "esa_cryosat": "https://earth.esa.int/eogateway/missions/cryosat",
    "esa_siral": "https://earth.esa.int/eogateway/instruments/siral/description",
    "av_altika": AV + "current-missions/saral/instruments-1/altika-a-ka-band-altimeter.html",
    "av_altika_rad": AV + "current-missions/saral/instruments-1/altika-a-dual-frequency-radiometer.html",
    "av_saral_orbit": AV + "current-missions/saral/orbit-1.html",
    "cnes_saral": "https://cnes.fr/en/projects/saral",
    "nsoas_hy2a": "http://www.nsoas.org.cn/eng/item/205.html",
    "nsoas_hy2b": "http://www.nsoas.org.cn/eng/item/206.html",
    "nsoas_hy2c": "http://www.nsoas.org.cn/eng/item/253.html",
    "nsoas_hy2_prod": "http://www.nsoas.org.cn/eng/item/248.html",
    "av_hy2a": AV + "past-missions/hy-2a.html",
    "esa_ra2": "https://earth.esa.int/eogateway/instruments/ra2",
    "esa_ra2_desc": "https://earth.esa.int/eogateway/instruments/ra2/description",
    "esa_ra": "https://earth.esa.int/eogateway/instruments/ra-ers",
    "esa_ra_desc": "https://earth.esa.int/eogateway/instruments/ra-ers/description",
    "av_ers1_orbit": AV + "past-missions/ers-1/orbits.html",
}
PUB = {
    "cop": "ESA / Copernicus (Sentinel Online)", "esa": "ESA", "eog": "ESA Earth Online",
    "av": "CNES / AVISO", "cnes": "CNES", "noaa": "NOAA OSPO", "nesdis": "NOAA NESDIS",
    "jpl": "NASA JPL", "nsoas": "NSOAS (National Satellite Ocean Application Service, China)",
    "avhb": "CNES / EUMETSAT / NASA / NOAA (Jason-3 Products Handbook, AVISO)",
}


def S(key, pub, quote, kind="agency"):
    return {"url": U[key], "publisher": PUB[pub], "kind": kind, "quote": quote, "read": READ}


NADIR = "it looks straight down and measures along a thin line under the satellite, not a strip"


def rec(**kw):
    base = {"per_satellite": [], "disagreements": [], "unverified": [], "not_applicable": {}, "pointers": []}
    base.update(kw)
    order = ["id", "acronym", "name", "satellites", "type", "measures", "spectrum", "ground_detail", "swath",
             "revisit", "per_satellite", "infer", "sources", "disagreements", "unverified", "not_applicable",
             "pointers"]
    return {k: base.get(k) for k in order}


def radar_spec(band, freq, text, src, wavelength=None, wl_unit=None):
    return {"kind": "radar", "bands": None, "range": None, "unit": None, "radar_band": band,
            "centre_frequency": freq, "frequency_unit": "GHz", "wavelength": wavelength,
            "wavelength_unit": wl_unit, "text": text, "src": src}


ALT_MEASURES = ("How long a radar pulse takes to bounce back from the sea, ice or a lake straight below, "
                "which gives the height of the surface; the shape and strength of the echo also give wave "
                "height and wind speed.")

I = []

# ---------------------------------------------------------------- Poseidon-4
I.append(rec(
    id="poseidon-4", acronym="Poseidon-4", name="Poseidon-4 radar altimeter",
    satellites=["sentinel-6-michael-freilich", "sentinel-6b"],
    type="radar altimeter, Ku-band and C-band, with a synthetic-aperture mode",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.41 GHz to correct for the "
                        "ionosphere and to spot rain", [0]),
    ground_detail={"best": 300, "typical": None, "unit": "m",
                   "text": "about 300 m along the track in its synthetic-aperture mode, against several "
                           "kilometres for a conventional altimeter", "src": [1]},
    swath=None,
    revisit={"text": "repeats its ground track every 10 days", "scope": "not imaging", "src": [2, 3]},
    per_satellite=[{"satellites": ["sentinel-6b"],
                    "note": "The second copy, on Sentinel-6B, was launched on 17 November 2025.", "src": [4]}],
    infer=("Global and regional sea level and how fast it is rising, continuing the record of the "
           "TOPEX/Poseidon and Jason satellites. Ocean currents, eddies, wave height and wind speed along "
           "its track, and with the sharper mode, water levels of rivers and lakes. It sees only a line under "
           "the satellite, so maps of the whole ocean combine many days or several satellites."),
    sources=[
        S("cop_s6", "cop", "The altimeter's main frequency for surface height measurements is the Ku-band "
          "(central frequency: 13.575 GHz, total bandwidth: 320 MHz). The secondary C-band frequency (central "
          "frequency: 5.41 GHz, total bandwidth: 320 MHz) is used for ionosphere corrections, rain cell "
          "measurements and surface roughness estimates."),
        S("esa_s6_how", "esa", "improves the along track resolution from several kilometres to about 300 "
          "meters."),
        S("av_s6", "av", "Altitude | 1336 km | Inclination | 66° | Repetitivity | 10 days"),
        S("cnes_s6", "cnes", "2 Sentinel-6 satellites 10-day revisit interval to same point"),
        S("esa_s6b", "esa", "Copernicus Sentinel-6B was launched on 17 November 2025 ... The mission’s main "
          "instrument is the Poseidon-4 dual-frequency (C-band and Ku-band) radar altimeter."),
        S("cop_s6", "cop", "The Copernicus Sentinel-6 satellites carry three scientific measuring instruments: "
          "A Ku/C-band nadir-pointing Synthetic Aperture Radar (SAR, in Ku-band only) altimeter, Poseidon-4"),
        S("esa_s6_how", "esa", "The unique capability of the Copernicus Sentinel-6 Poseidon-4 altimeter is "
          "designed to ensure enhanced continuity with the long time series of measurements from the Topex "
          "Poseidon and Jason series of satellite altimeters."),
    ],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- AMR-C
I.append(rec(
    id="amr-c", acronym="AMR-C", name="Advanced Microwave Radiometer for Climate",
    satellites=["sentinel-6-michael-freilich", "sentinel-6b"],
    type="microwave radiometer",
    measures=("Natural microwave radiation from the sea and the air above it, which shows how much water "
              "vapour and cloud water the altimeter's radar pulses pass through, so the height can be "
              "corrected for the delay."),
    spectrum={"kind": "microwave", "bands": None, "range": [18.7, 168], "unit": "GHz",
              "radar_band": None, "centre_frequency": None, "frequency_unit": None,
              "wavelength": None, "wavelength_unit": None,
              "text": "three main channels at 18.7, 23.8 and 34 GHz, plus experimental channels at 90, 130 "
                      "and 168 GHz for use near coasts", "src": [0, 1]},
    ground_detail={"best": None, "typical": 35, "unit": "km",
                   "text": "less than 35 km in all main channels", "src": [0]},
    swath=None,
    revisit={"text": "rides with the altimeter, which repeats its ground track every 10 days",
             "scope": "not imaging", "src": [3]},
    infer=("The water-vapour correction for the altimeter's sea-level measurements, without which heights "
           "would be off by centimetres. Total water vapour and cloud water along the track over the ocean. "
           "Land in the view spoils the main channels near coasts, which is what the experimental "
           "channels are for."),
    sources=[
        S("cop_s6", "cop", "The AMR-C measures linear polarised brightness temperature (TB) at 18.7, 23.8 and "
          "34 GHz. The three-frequencies are used to separate the three dominant components of the TB signal "
          "to estimate wet path delay: total atmospheric water vapour, total integrated cloud liquid water and "
          "wind induced ocean surface roughness. The spatial resolution of the measurements in all channels is "
          "less than 35 km"),
        S("cop_s6", "cop", "The instrument includes millimetre-wave channels at 90, 130 and 168 GHz. These "
          "channels will extend the microwave retrievals closer to the coast under cloud-free conditions on an "
          "experimental basis."),
        S("cop_s6", "cop", "primarily provides data necessary to generate a correction for the delay (slowing) "
          "of the Poseidon-4 pulses due to atmospheric water loads."),
        S("av_s6", "av", "Altitude | 1336 km | Inclination | 66° | Repetitivity | 10 days"),
    ],
    unverified=[{"field": "spectrum.bands", "why": "no source gives the total channel count; the range and "
                 "channel frequencies are given instead"}],
    not_applicable={"swath": "it looks straight down beside the altimeter and records a line, not a strip"},
))

# ---------------------------------------------------------------- Poseidon-3B
I.append(rec(
    id="poseidon-3b", acronym="Poseidon-3B", name="Poseidon-3B radar altimeter",
    satellites=["jason-3"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.3 GHz to correct for the "
                        "ionosphere and to flag rain", [0, 1, 2]),
    ground_detail=None, swath=None,
    revisit={"text": "repeated its ground track about every 9.9 days; moved to an interleaved track in April "
                     "2022 and to a long-repeat orbit in June 2025",
             "scope": "not imaging", "src": [3, 4, 5]},
    infer=("Sea level rise, ocean currents and eddies, and the heat stored in the upper ocean that feeds "
           "tropical storms. Wave height and wind speed along the track. It measures only a line under the "
           "satellite, so ocean maps blend many passes and several satellites."),
    sources=[
        S("av_p3b", "av", "Poseidon-3B operates at two frequencies (13.6 GHz in the Ku-band, 5.3 GHz in the "
          "C-band) to determine atmospheric electron content, which affects the radar signal path delay. These "
          "two frequencies also serve to define if there is rain or not."),
        S("j3_hdbk", "avhb", "It operates at 13.575 GHz (Ku-band) and 5.3 GHz (C-band)."),
        S("nesdis_p3b", "nesdis", "Transmission frequencies: 5.3 GHz (Cband), 13.575 GHz (Ku-band)"),
        S("j3_hdbk", "avhb", "After one repeat cycle of 254 passes, Jason-3 revisits the same ground-track "
          "within a margin of ±1 km. That means that every location along the Jason-3 ground-track is measured "
          "every approximately 9.9 days."),
        S("av_j3", "av", "From April 25th, 2022 (cycle 300), Jason-3 is on the repeat interleaved orbit"),
        S("noaa_j3_lro", "noaa", "Jason-3 has changed its orbit to a Long Repeat Orbit (LRO). ... the Jason-3 "
          "mission will resume between 1316 and 1338 Z tomorrow June 18, 2025."),
        S("nesdis_p3b", "nesdis", "NOAA will use the altimeter measurements to monitor ocean conditions that "
          "trigger changes in the strength of tropical cyclones as they move over the ocean towards the land."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- Poseidon-3
I.append(rec(
    id="poseidon-3", acronym="Poseidon-3", name="Poseidon-3 radar altimeter",
    satellites=["ostm-jason-2"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.3 GHz to correct for the "
                        "ionosphere and to measure rain", [0, 1]),
    ground_detail=None, swath=None,
    revisit={"text": "repeated its ground track every 9.9156 days for 8 years; then flew an interleaved track, "
                     "and from July 2017 a long-repeat orbit",
             "scope": "not imaging", "src": [2, 3]},
    infer=("Sea level rise and the ocean's currents and eddies over its years in orbit. Wave height and wind "
           "speed along the track, and the heights of lakes and rivers it crosses. It measures only a line "
           "under the satellite, so ocean maps blend many passes and several satellites."),
    sources=[
        S("av_p3", "av", "Poseidon-3 operates at two frequencies (13.6 GHz in the Ku-band, 5.3 GHz in the "
          "C-band) to determine atmospheric electron content, which affects the radar signal path delay. These "
          "two frequencies also serve to measure the amount of rain in the atmosphere."),
        S("av_p3", "av", "Emitted Frequency (GHz) | Dual-frequency (Ku, C) - 13.575 and 5.3"),
        S("av_j2_orbit", "av", "The orbit's repeat cycle is just under 10 days (9.9156 days to be precise, "
          "i.e., 10 days minus two hours)"),
        S("av_j2_orbit", "av", "From 2008 to Oct.2016, Jason-2 is located on its nominal orbit. From Oct.2016 "
          "(at the end of cycle 303), after more than 8 years of service on this nominal ground track, Jason-2 "
          "swifted to the interleaved orbit that was used by Topex from 2002-2005 and Jason-1 from 2009-2012. "
          "From July 2017, Jason-2 operates on a new long-repeat orbit (LRO) at roughly 1309.5 km altitude."),
        S("av_p3", "av", "Poseidon-3 is equipped with an open-loop tracking technique for which a Digital "
          "Elevation Model (DEM) has been developed."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- AMR (Jason-2, Jason-3)
I.append(rec(
    id="amr", acronym="AMR", name="Advanced Microwave Radiometer",
    satellites=["jason-3", "ostm-jason-2"],
    type="microwave radiometer",
    measures=("Natural microwave radiation from the sea and the air above it, which shows how much water "
              "vapour and cloud water the altimeter's radar pulses pass through, so the height can be "
              "corrected for the delay."),
    spectrum={"kind": "microwave", "bands": 3, "range": [18.7, 34], "unit": "GHz",
              "radar_band": None, "centre_frequency": None, "frequency_unit": None,
              "wavelength": None, "wavelength_unit": None,
              "text": "three channels at 18.7, 23.8 and 34 GHz; the 23.8 GHz channel senses water vapour",
              "src": [0, 1]},
    ground_detail=None, swath=None,
    revisit={"text": "rides with the altimeter, which repeated its ground track about every 9.9 days",
             "scope": "not imaging", "src": [2]},
    per_satellite=[{"satellites": ["jason-3"], "note": "NOAA calls the Jason-3 copy AMR-2.", "src": [3]}],
    infer=("The water-vapour correction for the altimeter's sea-level measurements, without which heights "
           "would be off by centimetres. Total water vapour and cloud water along the track over the ocean, "
           "and signs of rain. Readings near coasts are spoiled by land in the view."),
    sources=[
        S("j3_hdbk", "avhb", "The three frequency microwave radiometer, named the Advanced Microwave "
          "Radiometer, consists of three separate channels at 18.7, 23.8 and 34 GHz."),
        S("av_amr", "av", "The AMR is a passive receiver that collects radiation reflected by the oceans at "
          "frequencies of 18.7, 23.8 and 34.0GHz. ... The main 23.8-GHz frequency is used to measure water "
          "vapor; the 34-GHz channel provides the correction for non-rainbearing clouds; and the 18.7-GHz "
          "channel is highly sensitive to wind-driven variations in the sea surface."),
        S("j3_hdbk", "avhb", "That means that every location along the Jason-3 ground-track is measured every "
          "approximately 9.9 days."),
        S("nesdis_j3", "nesdis", "Advanced Microwave Radiometer-2 (AMR-2) The AMR-2 measures radar travel time "
          "delay caused by water vapor content in the atmosphere."),
        S("av_amr", "av", "Its measurements also can be used directly for studying other atmospheric "
          "phenomena, particularly rain."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "radiometer"}],
    not_applicable={"swath": "it looks straight down beside the altimeter and records a line, not a strip"},
))

# ---------------------------------------------------------------- Poseidon-2
I.append(rec(
    id="poseidon-2", acronym="Poseidon-2", name="Poseidon-2 radar altimeter",
    satellites=["jason-1"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.3 GHz to correct for the "
                        "ionosphere and to measure rain", [0, 1]),
    ground_detail=None, swath=None,
    revisit={"text": "repeated its ground track every 9.9156 days; moved to an interleaved track in February "
                     "2009, and after an anomaly in 2012 to a drifting geodetic orbit",
             "scope": "not imaging", "src": [2, 3]},
    infer=("Sea level rise and the ocean's currents and eddies, continuing the TOPEX/Poseidon record on the "
           "same track. Wave height and wind speed along the track. Its last, drifting geodetic orbit gave dense "
           "tracks for mapping the shape of the sea surface and the gravity field beneath it."),
    sources=[
        S("av_p2", "av", "Poseidon-2 operates at two frequencies (13.6 GHz in the Ku band and 5.3 GHz in the C "
          "band) to determine atmospheric electron content, which affects the radar signal path delay. These "
          "two frequencies also serve to measure the amount of rain in the atmosphere."),
        S("av_p2", "av", "Emitted Frequency (GHz) | Dual-frequency (Ku, C) - 13.575 and 5.3"),
        S("av_j1_orbit", "av", "The orbit's repeat cycle is just under 10 days (9.9156 days to be precise, "
          "i.e. 10 days minus two hours) - in other words, the satellite passes over the same point on the "
          "Earth's surface (to within one kilometre) every ten days."),
        S("av_j1_orbit", "av", "Jason-1 has undergone an orbit change at the end of OSTM/Jason-2's calibration "
          "phase in February 2009. ... After having encountered an anomaly at the end of February 2012 and "
          "early in March 2012, Jason-1 was in Safe Hold Mode ... begin a series of maneuvers to reduce the "
          "orbit on a drifting geodetic orbit at 1324.0 km."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- TOPEX altimeter (NRA)
I.append(rec(
    id="topex-altimeter", acronym="NRA", name="TOPEX altimeter (NASA Radar Altimeter)",
    satellites=["topex-poseidon"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.3 GHz to correct for the "
                        "ionosphere and to measure rain", [0, 1]),
    ground_detail=None, swath=None,
    revisit={"text": "repeated its ground track every 9.916 days; in September 2002 it moved to a new track "
                     "midway between the old ones",
             "scope": "not imaging", "src": [2, 3]},
    infer=("The start of the precise satellite record of global sea level rise. Ocean currents, eddies and "
           "tides, and the El Niño changes in the Pacific, along with wave height and wind speed. It measured "
           "only a line under the satellite, repeated along the same tracks."),
    sources=[
        S("av_nra", "av", "The Topex altimeter, or NRA (206 kg including redundancy, 237 W), operating "
          "simultaneously at 13.6 GHz (Ku-band) and 5.3 GHz (C-band) was provided by Nasa."),
        S("av_nra", "av", "Emitted Frequency (GHz) | Dual-frequency (Ku, C) - 13.575 and 5.3"),
        S("av_tp_orbit", "av", "A repeat period of 9.916 days was chosen (ie; the satellite passed vertically "
          "over the same location, to within 1 km, every ten days)"),
        S("av_tp_orbit", "av", "On 15 September 2002 Topex/Poseidon assumed a new orbit midway between its "
          "original ground tracks."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- Poseidon-1 (SSALT)
I.append(rec(
    id="poseidon-1", acronym="Poseidon-1", name="Poseidon-1 solid-state altimeter (SSALT)",
    satellites=["topex-poseidon"],
    type="radar altimeter, Ku-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku", 13.65,
                        "Ku-band only, at 13.65 GHz; with one frequency it needed an outside correction for "
                        "the ionosphere", [0]),
    ground_detail=None, swath=None,
    revisit={"text": "flew the TOPEX/Poseidon track, repeated every 9.916 days, but shared the antenna with "
                     "the TOPEX altimeter and ran only about one cycle in ten",
             "scope": "not imaging", "src": [1, 2]},
    infer=("It proved that a small, low-power altimeter could measure sea level as well as a large one, "
           "which led to the Poseidon altimeters on the Jason satellites. Its data add sea height, wave "
           "height and wind speed to the TOPEX/Poseidon record. It ran only part of the time."),
    sources=[
        S("av_p1", "av", "SSALT operates at a single frequency of 13.65 GHz (Ku-band). Its measurements give "
          "the same geophysical information as NRA's. However since this sensor uses a single frequency, an "
          "external correction for the ionosphere must be supplied (see the Doris instrument)."),
        S("av_p1", "av", "It shares the same antenna as the NRA; thus only one altimeter operates at any given "
          "time (on Topex/Poseidon it operated about 10% of the time, or one cycle in ten"),
        S("av_tp_orbit", "av", "A repeat period of 9.916 days was chosen (ie; the satellite passed vertically "
          "over the same location, to within 1 km, every ten days)"),
        S("av_p1", "av", "SSALT (Single frequency Solid State radar ALTimeter ), also called Poseidon-1, has "
          "validated the technology of a low-power (49 W), lightweight (23 kg without redundancy) altimeter for "
          "future Earth observing missions."),
        S("av_p2", "av", "The Poseidon-2 altimeter is the main instrument on the Jason-1 mission. Derived from "
          "the Poseidon-1 altimeter on Topex/Poseidon"),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- KaRIn
I.append(rec(
    id="karin", acronym="KaRIn", name="Ka-band Radar Interferometer",
    satellites=["swot"],
    type="radar interferometer (wide-swath altimeter), Ka-band",
    measures=("The height of water across a wide strip on both sides of the track: two radar antennas at the "
              "ends of a 10 m boom receive the same echo, and the tiny difference between them gives the "
              "height of each spot."),
    spectrum=radar_spec("Ka", 35.75, "Ka-band at 35.75 GHz, a wavelength of 8.4 mm", [0, 1],
                        wavelength=8.4, wl_unit="mm"),
    ground_detail={"best": "5 x 10-70", "typical": None, "unit": "m",
                   "text": "about 5 m along the track by 10 to 70 m across it before averaging; rivers 100 m "
                           "wide and lakes of 250 x 250 m can be mapped; ocean heights are given on a 1 km x 1 "
                           "km grid", "src": [2, 3]},
    swath={"km": 120, "text": "about 120 km: two strips, from 10 to 70 km out on each side of the track",
           "src": [0]},
    revisit={"text": "covers all of Earth between 78 degrees south and 78 degrees north at least once every 21 "
                     "days (its orbit repeats every 21 days)",
             "scope": "one satellite", "src": [4, 5]},
    infer=("Maps of the height of rivers, lakes and reservoirs worldwide, and from repeated passes, how much "
           "water they gain or lose. Ocean eddies and currents far smaller than a nadir altimeter can resolve. "
           "Heavy rain spoils the signal, and the strip under the satellite is left to the nadir altimeter."),
    sources=[
        S("av_karin", "av", "The look angles at the altitude of the satellite entail swath coverage of about "
          "120 km (from 10 to 70 km in cross-track distance on both sides of the nadir track). It is making "
          "measurements at Ka-band (35.75 GHz) with two Ka-band synthetic aperture radar (SAR) antennae at "
          "opposite ends of a 10-m boom."),
        S("av_karin", "av", "Center frequency | 35.75 GHz | 8.4 mm wavelength"),
        S("av_karin", "av", "Interferometry SAR processing of the returned pulses yields a 5 m azimuth and 10 m "
          "to 70 m range resolution, with instantaneous elevation precision of 50 cm."),
        S("av_swot", "av", "Over the deep oceans, provide SSH within each swath with a posting every 1 km x 1 "
          "km Over land, produce a water mask able to resolve 100 meter wide rivers and lakes of 250x250 m in "
          "size, wetlands, or reservoirs."),
        S("jpl_swot", "jpl", "SWOT will cover the entire surface of Earth between 78 degrees south and 78 "
          "degrees north latitude at least once every 21 days."),
        S("av_swot", "av", "Repetitivity | 21 days (1 day repeat cycle during CalVal phase)"),
        S("av_swot", "av", "The technology for Swot is a Ka-band Radar Interferometer (KaRIn, 0.86 cm "
          "wavelength)."),
    ],
    disagreements=[{"field": "spectrum.wavelength",
                    "values": [{"text": "8.4 mm", "src": [1]}, {"text": "0.86 cm", "src": [6]}],
                    "show": "8.4 mm",
                    "why": "8.4 mm is the wavelength of the 35.75 GHz centre frequency both AVISO pages give; "
                           "0.86 cm on the SWOT overview page does not match that frequency"}],
))

# ---------------------------------------------------------------- Poseidon-3C (SWOT nadir altimeter)
I.append(rec(
    id="poseidon-3c", acronym="Poseidon-3C", name="Poseidon-3C nadir altimeter",
    satellites=["swot"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.575,
                        "Ku-band at 13.575 GHz for the height; C-band at 5.3 GHz to correct for the "
                        "ionosphere and to flag rain", [0, 1]),
    ground_detail=None, swath=None,
    revisit={"text": "repeats its ground track every 21 days", "scope": "not imaging", "src": [2]},
    infer=("Sea height, wave height and wind speed in the gap straight under SWOT that the wide-swath radar "
           "does not cover. Its measurements, in line with the Jason altimeters, help calibrate the wide-swath "
           "heights. It measures only a line under the satellite."),
    sources=[
        S("av_p3c", "av", "Poseidon-3C operates at two frequencies (13.6 GHz in the Ku-band, 5.3 GHz in the "
          "C-band) to determine atmospheric electron content, which affects the radar signal path delay. These "
          "two frequencies also serve to define if there is rain or not."),
        S("av_p3c", "av", "Emitted Frequency (GHz) | Dual-frequency (Ku, C) - 13.575 and 5.3"),
        S("av_swot", "av", "Repetitivity | 21 days (1 day repeat cycle during CalVal phase)"),
        S("av_p3c", "av", "It provides with a classical nadir altimeter measurements to calibrate and "
          "complement KarIn, in continuity with previous satellites."),
    ],
    unverified=[{"field": "ground_detail", "why": "no agency page found giving the footprint size of this "
                 "altimeter"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- SIRAL
I.append(rec(
    id="siral", acronym="SIRAL", name="SAR Interferometric Radar Altimeter",
    satellites=["cryosat-2"],
    type="radar altimeter, Ku-band, with synthetic-aperture and interferometric modes",
    measures=("How long a radar pulse takes to bounce back from ice, sea or land below, which gives the height "
              "of the surface; over sloping ice a second antenna tells which spot the echo came from."),
    spectrum=radar_spec("Ku", 13.575, "Ku-band only, at 13.575 GHz", [0]),
    ground_detail={"best": 250, "typical": None, "unit": "m",
                   "text": "about 250 m along the track in its synthetic-aperture mode, used over sea ice",
                   "src": [0]},
    swath=None,
    revisit={"text": "repeats its ground track every 369 days, with a 30-day sub-cycle; its orbit reaches "
                     "almost all of the polar regions",
             "scope": "not imaging", "src": [1, 2]},
    infer=("How thick Arctic and Antarctic sea ice is, worked out from how high the floes stand above the "
           "water. Where and how fast ice sheets and glaciers are thinning, including steep ice-sheet edges. "
           "It measures only a line under the satellite, so maps build up over weeks."),
    sources=[
        S("av_cryosat", "av", "Siral is a Ku-band instrument (13.575 GHz) operating in three modes : ... SAR "
          "mode improves along-trackresolution (~250 m) over sea ice by significantly increased pulse repetition "
          "frequency and complex ground processing,"),
        S("esa_cryosat", "eog", "Repeat Cycles | 369 days with 30 day sub-cycle"),
        S("av_cryosat", "av", "Its orbit -at an inclination of about 92 degrees and an altitude of 717 "
          "kilometers- covers almost all polar regions."),
        S("esa_siral", "eog", "SIRAL is a single frequency Ku-band radar altimeter capable of operating in "
          "three modes: Low Resolution Mode (LRM), Synthetic Aperture Radar (SAR) and SAR Interferometric "
          "(SARIn or SIN) mode."),
        S("esa_siral", "eog", "This mode is used to obtain high-resolution measurements of floating sea ice, "
          "enabling the indirect measurement of sea ice thickness."),
        S("esa_siral", "eog", "SIRAL's most advanced mode, SARIn, is used over ice sheet margins, small ice "
          "caps and mountain glaciers."),
    ],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- AltiKa
I.append(rec(
    id="altika", acronym="AltiKa", name="AltiKa Ka-band radar altimeter",
    satellites=["saral"],
    type="radar altimeter, Ka-band, with a built-in microwave radiometer",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ka", 35.75,
                        "Ka-band only, at 35.75 GHz (a wavelength of about eight millimetres); its built-in "
                        "radiometer uses 23.8 and 37 GHz to correct for water vapour", [0, 1, 2],
                        wavelength=8, wl_unit="mm"),
    ground_detail={"best": 2, "typical": None, "unit": "km", "text": "2 km", "src": [3]},
    swath=None,
    revisit={"text": "repeated its ground track every 35 days from 2013 to July 2016; since then the orbit "
                     "drifts and tracks no longer repeat",
             "scope": "not imaging", "src": [4, 5]},
    infer=("Sea level, currents and eddies, with finer detail along the track than Ku-band altimeters, which "
           "helps near coasts and over rivers and lakes. Ice-sheet height from a thin surface layer, because "
           "the signal barely enters snow. Rain blocks it: heavy rain makes the echoes unusable."),
    sources=[
        S("av_altika", "av", "The altimeter named AltiKa onboard Saral uses a single frequency in Ka-band "
          "(35.75 GHz)."),
        S("av_altika", "av", "The eight-millimetre wavelength is better suited to describing the slopes of "
          "small facets on the sea surface"),
        S("av_altika_rad", "av", "It operates in dual-frequency (23.8 and 37 GHz) to correct altimetry "
          "measurements from wet troposphere crossing effects."),
        S("cnes_saral", "cnes", "2 km: spatial resolution of AltiKa instrument"),
        S("av_saral_orbit", "av", "From its launch on February 2013 to July 2016, Saral/AltiKa has a "
          "repetitive orbit, on the same ground-track as Envisat (during its repetitive orbit, before 2010/10) "
          "with a 501-pass, 35-day exact repeat cycle on a sun-synchronous orbit"),
        S("av_saral_orbit", "av", "From July 2016, and during this drifting phase, the repetitive ground track "
          "are no more maintained and with the natural decay of the orbit, the ground track will drift."),
        S("av_altika", "av", "Lower radar penetration of snow and ice (penetration of snowpack is less than "
          "one centimetre at Ka-band, compared with five metres at Ku-band)"),
        S("av_altika", "av", "Typically, if the rain rate is higher than 1.5 mm/h, radar echoes will be "
          "unusable (in Ku band, echoes are hardly affected at rain rates less than 3 mm/h)."),
        S("cnes_saral", "cnes", "Developed for CNES by Thales Alenia Space, the AltiKa altimeter provides "
          "improved ground resolution, giving a clearer picture of coastlines, rivers"),
    ],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- HY-2 altimeter
I.append(rec(
    id="hy-2-altimeter", acronym="ALT", name="HY-2 radar altimeter",
    satellites=["hy-2a", "hy-2b", "hy-2c"],
    type="radar altimeter, Ku-band and C-band",
    measures=ALT_MEASURES,
    spectrum=radar_spec("Ku and C", 13.58,
                        "Ku-band at 13.58 GHz and C-band at 5.25 GHz", [1, 2]),
    ground_detail={"best": 2, "typical": 7, "unit": "km",
                   "text": "a pulse-limited footprint of 2 km; height products are given every 7 km along "
                           "the track", "src": [1, 2, 3]},
    swath=None,
    revisit={"text": "repeats its ground track every 14 days (HY-2A, HY-2B) or 10 days (HY-2C) in the "
                     "ocean-watching orbit; in the later geodetic orbits only every 168 days (HY-2A, HY-2B) or "
                     "400 days (HY-2C)",
             "scope": "not imaging", "src": [0, 1, 2]},
    per_satellite=[{"satellites": ["hy-2a"], "note": "HY-2A's mission ended on 14 September 2020.",
                    "src": [4]}],
    infer=("Sea surface height, wave height and wind speed for China's ocean forecasts and storm warnings. "
           "Its long geodetic orbits map the shape of the sea surface, which reflects the gravity field. It "
           "measures only a line under the satellite."),
    sources=[
        S("nsoas_hy2a", "nsoas", "Repeat period | 14 days (for three years) & 168 days ... Frequency | "
          "13.58GHz,5.52GHz | Footprint in limited pulse way | ≤2km"),
        S("nsoas_hy2b", "nsoas", "Repeat period: 14 days & 168 days ... Frequency: 13.58GHz, 5.25GHz Footprint "
          "in limited pulse way: 2km"),
        S("nsoas_hy2c", "nsoas", "Repeat period:10 days ... Repeat period:400 days ... Frequency: 13.58GHz, "
          "5.25GHz Footprint in limited pulse way: 2km"),
        S("nsoas_hy2_prod", "nsoas", "7km along the track"),
        S("av_hy2a", "av", "Launch on | 15/08/2011 | End Date | 14/09/2020"),
        S("nsoas_hy2b", "nsoas", "Major application: Sea surface wind, sea state forecast, storm warning, local "
          "sea surface/botton topography, local ocean gravity field, local geoid, ocean circulation"),
    ],
    disagreements=[{"field": "spectrum",
                    "values": [{"text": "C-band at 5.25 GHz", "src": [1, 2]},
                               {"text": "C-band at 5.52 GHz", "src": [0]}],
                    "show": "C-band at 5.25 GHz",
                    "why": "the HY-2B and HY-2C pages of the same agency give 5.25 GHz for the same "
                           "altimeter design; 5.52 GHz on the HY-2A page looks like transposed digits"}],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- RA-2 (Envisat)
I.append(rec(
    id="ra-2", acronym="RA-2", name="Radar Altimeter 2",
    satellites=["envisat"],
    type="radar altimeter, Ku-band and S-band",
    measures=ALT_MEASURES.replace("the sea, ice or a lake", "the sea, ice or land"),
    spectrum=radar_spec("Ku and S", 13.575,
                        "Ku-band at 13.575 GHz for the height; S-band at 3.2 GHz to correct for the "
                        "ionosphere, until the S-band part was lost on 18 January 2008", [0, 2]),
    ground_detail={"best": None, "typical": 20, "unit": "km",
                   "text": "a 20 km field of view on the ground", "src": [1]},
    swath=None,
    revisit={"text": "repeated its ground track every 35 days until October 2010, then every 30 days after "
                     "Envisat was moved to a lower orbit",
             "scope": "not imaging", "src": [2]},
    infer=("Sea level, currents and wave height from 2002, continuing the ERS record on the same "
           "track. Height changes of the Greenland and Antarctic ice sheets, sea-ice thickness, and the levels "
           "of large rivers and lakes. It measured only a line under the satellite."),
    sources=[
        S("esa_ra2", "eog", "The RA-2 instrument was a dual-frequency, nadir-pointing, pulse-limited radar "
          "operating at 13.575 GHz (Ku-band) and 3.2 GHz (S-Band) using a single antenna dish and was based on "
          "the heritage of the ERS-1 RA."),
        S("esa_ra2_desc", "eog", "Spatial Resolution: 20 km IFOV"),
        S("esa_ra2_desc", "eog", "From April 2002 to October 2010, Envisat's orbital period was 35 days, the "
          "same as ERS-2 and some of the ERS-1 phases. The RA-2 S-band module was definitively lost on 18 "
          "January 2008. To ensure an additional three year lifespan, the Envisat satellite moved to a new "
          "lower orbit on 22 October 2010. From 2 November 2010, for the Envisat extension orbit, the ground "
          "track changed and consequently the repeat cycle changed: 30 days with 431 orbits per cycle instead "
          "of 35 days with 501 orbits per cycle."),
        S("esa_ra2_desc", "eog", "RA-2 was also be able to map and monitor sea ice and polar ice sheets"),
    ],
    not_applicable={"swath": NADIR},
))

# ---------------------------------------------------------------- RA (ERS-1, ERS-2)
I.append(rec(
    id="ra-ers", acronym="RA", name="ERS Radar Altimeter",
    satellites=["ers-1", "ers-2"],
    type="radar altimeter, Ku-band",
    measures=("How long a radar pulse takes to bounce back from the sea or ice straight below, which gives "
              "the height of the surface; the shape and strength of the echo also give wave height and wind "
              "speed."),
    spectrum=radar_spec("Ku", 13.8, "Ku-band only, at 13.8 GHz", [0]),
    ground_detail={"best": 16, "typical": 20, "unit": "km",
                   "text": "a footprint 16 to 20 km across, depending on the sea state", "src": [1]},
    swath=None,
    revisit={"text": "repeated its ground track every 35 days for most of the time, with 3-day and 168-day "
                     "phases on ERS-1; it reached latitude 82 degrees north and south",
             "scope": "not imaging", "src": [2, 3, 4]},
    per_satellite=[{"satellites": ["ers-1"], "note": "ERS-1's mission ended on 10 March 2000.", "src": [5]},
                   {"satellites": ["ers-2"], "note": "ERS-2 was retired on 5 September 2011.", "src": [5]}],
    infer=("Sea level, currents and wave height from 1991, including the stormy Southern Ocean. The first "
           "long record of height change over the Greenland and Antarctic ice sheets, and of Arctic sea-ice "
           "thickness. It measured only a line under the satellite."),
    sources=[
        S("esa_ra", "eog", "The Radar Altimeter (RA) onboard the ERS-1 and ERS-2 missions was a Ku-band (13.8 "
          "GHz) nadir-pointing active microwave sensor designed to measure the time return echoes from ocean "
          "and ice surfaces."),
        S("esa_ra_desc", "eog", "Spatial Resolution: Footprint is 16 km - 20 km, depending on sea state"),
        S("av_ers1_orbit", "av", "Repeat cycle | 35 days"),
        S("av_ers1_orbit", "av", "For the other repeat periods: | | 3-day | 35-day | 168-day"),
        S("esa_ra_desc", "eog", "The Radar Altimeter provided measurements to latitude 82°, north and south, "
          "extending to regions which previously had no regular observations - this included the major "
          "wave-generation regions in the Southern oceans."),
        S("esa_ra", "eog", "The ERS-1 mission launched on 17 July 1991 and ended on 10 March 2000. ERS-2 was "
          "launched on 21 April 1995 and retired on 5 September 2011."),
        S("esa_ra2_desc", "eog", "Techniques developed using the ERS Radar Altimeters allowed the monitoring of "
          "ice sheet mass balance and the derivation of sea ice thickness through the measurement of freeboard."),
    ],
    not_applicable={"swath": NADIR},
))

OWNED = ["sentinel-6-michael-freilich", "sentinel-6b", "jason-3", "ostm-jason-2", "jason-1",
         "topex-poseidon", "swot", "cryosat-2", "saral"]

BY_SAT = {
    "sentinel-6-michael-freilich": ["poseidon-4", "amr-c"],
    "sentinel-6b": ["poseidon-4", "amr-c"],
    "jason-3": ["poseidon-3b", "amr"],
    "ostm-jason-2": ["poseidon-3", "amr"],
    "jason-1": ["poseidon-2"],
    "topex-poseidon": ["topex-altimeter", "poseidon-1"],
    "swot": ["karin", "poseidon-3c"],
    "cryosat-2": ["siral"],
    "saral": ["altika"],
}

ALSO = {
    "sentinel-6-michael-freilich": ["GNSS radio-occultation receiver (GNSS-RO), for temperature and humidity "
                                    "profiles", "GNSS precise orbit determination receivers", "DORIS orbit "
                                    "tracking", "laser retroreflector array", "radiation environment monitor"],
    "sentinel-6b": ["GNSS radio-occultation receiver (GNSS-RO), for temperature and humidity profiles",
                    "GNSS precise orbit determination receivers", "DORIS orbit tracking",
                    "laser retroreflector array", "radiation environment monitor"],
    "jason-3": ["DORIS orbit tracking", "GPSP GPS receiver", "laser retroreflector array",
                "CARMEN-3 and LPT radiation detectors (Joint Radiation Experiment)"],
    "ostm-jason-2": ["DORIS orbit tracking", "GPSP GPS receiver", "laser retroreflector array",
                     "T2L2 laser time-transfer experiment", "LPT and CARMEN-2 radiation detectors"],
    "jason-1": ["JMR (Jason Microwave Radiometer), for the water-vapour correction", "DORIS orbit tracking",
                "TRSR GPS receiver", "laser retroreflector array"],
    "topex-poseidon": ["TMR (TOPEX Microwave Radiometer), for the water-vapour correction",
                       "DORIS orbit tracking", "laser retroreflector array", "GPSDR GPS demonstration receiver"],
    "swot": ["three-frequency microwave radiometer (AMR type), for the water-vapour correction",
             "DORIS orbit tracking", "GPSP GPS receiver", "laser retroreflector array"],
    "cryosat-2": ["DORIS orbit tracking", "laser retroreflector", "three star trackers"],
    "saral": ["Argos-3 data-collection and relay system", "DORIS orbit tracking", "laser retroreflector array"],
}

CONTRA = [
    {"satellite": "saral", "field": "sensors (AltiKa radiometer frequencies)",
     "inventory_says": "radiometer 23.8 and 36.5 GHz (OSCAR)",
     "source_says": "the built-in radiometer works at 23.8 and 37 GHz",
     "url": U["av_altika_rad"],
     "quote": "Radiometer band | 23.8 GHz +/- 200 MHz - 37 GHz +/- 500 MHz"},
    {"satellite": "saral", "field": "sensors (AltiKa resolution)",
     "inventory_says": "10 km footprint (OSCAR)",
     "source_says": "CNES gives 2 km as the spatial resolution of AltiKa (a different measure from the beam "
                    "footprint, but the figure the page should show)",
     "url": U["cnes_saral"],
     "quote": "2 km: spatial resolution of AltiKa instrument"},
    {"satellite": "hy-2a", "field": "sensors (altimeter resolution)",
     "inventory_says": "16 km IFOV (OSCAR)",
     "source_says": "NSOAS gives a pulse-limited footprint of 2 km or less",
     "url": U["nsoas_hy2a"],
     "quote": "Footprint in limited pulse way | ≤2km"},
    {"satellite": "ostm-jason-2", "field": "stopped",
     "inventory_says": "2019-10-01",
     "source_says": "CNES dates the end of the Jason-2 mission 10 October 2019 (possibly the decommissioning, "
                    "after science ended earlier in the month)",
     "url": U["cnes_jason"],
     "quote": "10 October 2019: End of Jason-2 mission"},
    {"satellite": "jason-1", "field": "stopped",
     "inventory_says": "2013-06-21",
     "source_says": "CNES dates the end of the Jason-1 mission 1 July 2013 (possibly the decommissioning, "
                    "after contact was lost in June)",
     "url": U["cnes_jason"],
     "quote": "1 July 2013: End of Jason-1 mission"},
    {"satellite": "ers-2", "field": "stopped",
     "inventory_says": "2011-07-04",
     "source_says": "ESA says ERS-2 was retired on 5 September 2011 (the end of de-orbiting, after operations "
                    "ended in July)",
     "url": U["esa_ra"],
     "quote": "ERS-2 was launched on 21 April 1995 and retired on 5 September 2011."},
]

NOTES = (
    "WebSearch budget ran out part-way (shared limit); later pages were found by following links on agency "
    "sites (AVISO, ESA Earth Online, NSOAS, CNES). "
    "Dual-frequency altimeters: centre_frequency holds the main (height) frequency; the second frequency is "
    "in spectrum.text. "
    "AVISO pages give both 13.6 GHz (rounded, in prose) and 13.575 GHz (in the technical table) for the "
    "Poseidon and TOPEX altimeters; these are the same frequency, not a disagreement. "
    "No agency footprint figure was found for the Jason-class Poseidon altimeters, the TOPEX altimeter, "
    "Poseidon-1, Poseidon-3C or AMR, so ground_detail is null there (OSCAR's 25-30 km IFOV figures were not "
    "used). "
    "The ESA ERS RA description page states the footprint twice: '16 km - 20 km' in the parameter list and "
    "'16 - 20 m' in a later paragraph; the m is a slip, km is used. "
    "Sentinel-6 Michael Freilich and Sentinel-6B carry the same payload (ESA/Copernicus page says 'The "
    "Copernicus Sentinel-6 satellites carry ...'). "
    "Not this batch's satellites, for the owner of HY-2C: AVISO's HY-2C page says it carries 'a microwave "
    "imager', but NSOAS's product page says only HY-2B has the scanning microwave radiometer; NSOAS's HY-2C "
    "payload list has no imager, matching the inventory. NSOAS gives HY-2C a 10-day repeat early on and a "
    "400-day geodetic orbit at end of life. "
    "SWOT's radiometer is an AMR-type instrument (AVISO); it is in also_carries, not in the amr record, "
    "because the assignment lists amr for Jason-2 and Jason-3 only. "
    "Inventory contradictions on 'stopped' dates (Jason-1, Jason-2, ERS-2) may be different events (end of "
    "science vs decommissioning); listed so the owner can decide."
)

part = {"batch": "ALTIMETRY", "satellites_owned": OWNED, "instruments": I, "by_satellite": BY_SAT,
        "also_carries": ALSO, "inventory_contradictions": CONTRA, "notes": NOTES}

out = os.path.join(SCR, "parts", "ALTIMETRY.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(part, f, ensure_ascii=False, indent=1)
print("wrote", out, len(I), "instruments")
