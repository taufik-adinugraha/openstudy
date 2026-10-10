"""Build SCR/parts/FY3.json (scratch builder for batch FY3)."""
import json
import os
import sys

OUT = sys.argv[1]
READ = "2026-10-10"

NSMC_I = "http://www.nsmc.org.cn/nsmc/en/instrument/"
NSMC_S = "https://www.nsmc.org.cn/nsmc/en/satellite/"
CEOS = "https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID="
HU2019 = "https://img.nsmc.org.cn/PORTAL/NSMC/DOC/CONFERENCE/FYSUF/2019/08_FY-Polar-data-and-products_XiuqingHU.pdf"
PENG2022 = "https://itwg.ssec.wisc.edu/wordpress/wp-content/uploads/2023/05/iifs_iterim2022_fy3e_fy4b_commissioning_Peng.pdf"
AAS2022 = "https://www.iapjournals.ac.cn/aas/en/article/pdf/preview/10.1007/s00376-021-1304-7.pdf"
HAN2019 = "https://html.rhhz.net/qxxb_en/html/20190510.htm"
WGCV = "https://ceos.org/document_management/Working_Groups/WGCV/Meetings/WGCV-44/2018-08-30/2018.08.30_14.00_WGCV44_FY-3D%20MERSI-II%20commission%20test.pdf"


def S(url, publisher, kind, quote):
    return {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}


NSMC = "CMA National Satellite Meteorological Center (NSMC)"
P_CEOS = "CEOS EO Handbook (MIM database)"
P_HU = "NSMC/CMA (X. Hu, FengYun Satellite User Conference 2019)"
P_PENG = "NSMC/CMA (P. Zhang, FY-3E commissioning status, ITWG meeting 2022)"
P_AAS = "Zhang et al. 2022, Adv. Atmos. Sci. 39(1), doi:10.1007/s00376-021-1304-7 (NSMC team)"
P_HAN = "Han et al. 2019, J. Meteor. Res. 33(5), doi:10.1007/s13351-019-9028-7 (NSMC team)"
P_WGCV = "NSMC/CMA (FY-3D MERSI-II commissioning test, CEOS WGCV-44, 2018)"


def rec(**k):
    base = {"per_satellite": [], "disagreements": [], "unverified": [], "not_applicable": {}, "pointers": []}
    base.update(k)
    order = ["id", "acronym", "name", "satellites", "type", "measures", "spectrum", "ground_detail", "swath",
             "revisit", "per_satellite", "infer", "sources", "disagreements", "unverified", "not_applicable",
             "pointers"]
    return {key: base[key] for key in order}


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None, wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


R = []

# ---------------------------------------------------------------- MERSI-I
R.append(rec(
    id="mersi-1", acronym="MERSI", name="Medium Resolution Spectral Imager (first generation, MERSI-I)",
    satellites=["fy-3a", "fy-3b", "fy-3c"],
    type="multispectral imager",
    measures="Sunlight reflected by land, ocean and cloud in 19 narrow channels from blue light to shortwave infrared, and heat given off by them in one broad thermal-infrared channel.",
    spectrum=spec("optical and infrared",
                  "20 channels: 19 narrow visible, near-infrared and shortwave-infrared channels centred from 0.412 µm, and 1 broad thermal-infrared channel centred at 11.25 µm",
                  [0, 1], bands=20, rng=[0.412, 11.25], unit="µm"),
    ground_detail={"best": 250, "typical": 1000, "unit": "m",
                   "text": "250 m in five channels (four visible, one thermal infrared); 1000 m in the rest",
                   "src": [0, 2]},
    swath={"km": 2900, "text": "2900 km", "src": [3, 4]},
    revisit={"text": "global coverage in 1 day", "scope": "one satellite", "src": [3]},
    per_satellite=[
        {"satellites": ["fy-3a"], "note": "Morning orbit, crossing the equator at 09:05 local time heading south; service ended 2018-02-11.", "src": [6]},
        {"satellites": ["fy-3b"], "note": "Afternoon orbit, crossing the equator at 13:40 local time heading north; service ended 2020-06-01.", "src": [7]},
        {"satellites": ["fy-3c"], "note": "Morning orbit, crossing the equator at 10:15 local time heading south; service ended 2024-11-28.", "src": [8]},
    ],
    infer="Ocean colour: chlorophyll and suspended mud in the water. Land cover, plant growth, snow cover and natural-colour pictures for watching storms and disasters. Most channels need daylight, and cloud blocks the view.",
    sources=[
        S(NSMC_I + "MERSI-1.html", NSMC, "agency",
          "No. Channels | 20 (19 narrow-band VIS/NIR/SWIR, 1 broadband IR) | Spatial Resolution | 250m (8192 probes) / 1000m (2048 probes)"),
        S(NSMC_I + "MERSI-1.html", NSMC, "agency",
          "| 5 | 11.25 | 2.5 | 250 | ... | 8 | 0.412 | 0.02 | 1000 |"),
        S(NSMC_I + "MERSI-1.html", NSMC, "agency",
          "MERSI-I has five channels (four VIS and one thermal IR) with a spatial resolution of 250 m, which enable imaging of the Earth with high resolution in natural color during the day and high-resolution thermal IR imaging during the night."),
        S(HU2019, P_HU, "agency",
          "A swath of 10 km (along-track) by 2900 km (nadir alongscan) Global coverage in 1 day"),
        S(CEOS + "893", P_CEOS, "ceos",
          "Swath Cross-track: 2048 samples for channels at 1000 m resolution at nadir, or 8192 samples for channels at 250 m resolution, swath 2900 km"),
        S(CEOS + "893", P_CEOS, "ceos", "25 channels from 0.47 - 12.0 µm"),
        S(NSMC_S + "FY3A.html", NSMC, "agency", "ECT | 09:05 desc ... End of service | 2018-02-11"),
        S(NSMC_S + "FY3B.html", NSMC, "agency", "ECT | 13:40 asc ... End of service | 2020-06-01"),
        S(NSMC_S + "FY3C.html", NSMC, "agency", "ECT | 10:15 desc ... End of service | 2024-11-28"),
        S(NSMC_I + "MERSI-1.html", NSMC, "agency",
          "8-16 wave channel is high SNR narrow-band channel, can be realized by chlorophyll, suspended sediment and the concentration of soluble yellow substance inversion."),
        S(WGCV, P_WGCV, "agency",
          "A swath of 10 km (along-track) by 2900 km (nadir along-scan) Global coverage in 1 day"),
    ],
    disagreements=[
        {"field": "spectrum",
         "values": [{"text": "20 channels, 0.412 to 11.25 µm (channel centres)", "src": [0, 1]},
                    {"text": "25 channels from 0.47 to 12.0 µm", "src": [5]}],
         "show": "20 channels, 0.412 to 11.25 µm",
         "why": "The operator's instrument page lists 20 channels for MERSI-I on FY-3A, FY-3B and FY-3C; the 25-channel figure matches the later MERSI-II."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/mersi_1"],
))

# ---------------------------------------------------------------- VIRR
R.append(rec(
    id="virr", acronym="VIRR", name="Visible and Infra-Red Radiometer",
    satellites=["fy-3a", "fy-3b", "fy-3c"],
    type="visible and infrared imager",
    measures="Sunlight reflected by cloud, land and sea, and heat given off by them, in 10 visible, near-infrared, shortwave-infrared and thermal-infrared channels.",
    spectrum=spec("optical and infrared",
                  "10 channels from 0.43 to 12.5 µm, including three thermal-infrared window channels",
                  [0, 1], bands=10, rng=[0.43, 12.5], unit="µm"),
    ground_detail={"best": 1.1, "typical": 1.1, "unit": "km",
                   "text": "1.1 km at the point straight below the satellite", "src": [1, 4]},
    swath={"km": 2800, "text": "2800 km", "src": [4]},
    revisit={"text": "the whole globe twice a day, once by day and once by night", "scope": "one satellite", "src": [7]},
    per_satellite=[
        {"satellites": ["fy-3a"], "note": "On FY-3A the 3.74 µm channel was noisier: 0.4 K against 0.3 K on the later copies.", "src": [2]},
    ],
    infer="Cloud cover, cloud height, type and phase, sea-surface temperature, vegetation and snow. It kept the channel set of the older FY-1C and FY-1D imager, so the record runs on from 1999. Cloud hides the surface, but the thermal channels work by night.",
    sources=[
        S(NSMC_I + "VIRR.html", NSMC, "agency",
          "Visible-infrared light Scanning Radiometer has ten 1km-resolution spectral channels, including the high sensitivity visible channel. And there are three infrared atmospheric window channels."),
        S(NSMC_I + "VIRR.html", NSMC, "agency",
          "No. Channels | 10 | Spatial Resolution | 1.1km ... | 0.455 | 0.43~0.48 | ... | 12.00 | 11.5~12.5 |"),
        S(NSMC_I + "VIRR.html", NSMC, "agency", "| 3.740 | 3.55~3.93 | 0.3K (FY-3A 0.4K) |"),
        S(NSMC_I + "VIRR.html", NSMC, "agency",
          "This instrument is a copy of the Multi-channel Visible and Infrared Scanning Radiometer (MVISR, 10 channels) that used to fly on FY-1C/D satellites (1999-2011)."),
        S(CEOS + "684", P_CEOS, "ceos",
          "Resolution 1.1 km at nadir [Best Resolution: 1100m] Swath Cross-track: 2048 pixel of 800 m s.s.p., swath 2800 km"),
        S(CEOS + "684", P_CEOS, "ceos", "10 channels over 0.43 - 10.5 µm"),
        S(NSMC_I + "VIRR.html", NSMC, "agency",
          "The primary purpose of Visible-infrared light Scanning Radiometer is to monitor global cloud cover, identification of cloud height, type and phase, aimed at detecting sea surface temperature, monitoring of vegetation growth conditions"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3A.html", NSMC + " (Chinese page)", "agency",
          "FY-3A卫星星上存储回放的数据分为两类，一类为全球覆盖，每天有白天和夜晚两个时次，此类资料有除中分辨率成像光谱仪外所有探测器原分辨率的资料，包含扫描辐射计10通道1.1公里分辨率原始数据。"),
    ],
    disagreements=[
        {"field": "spectrum",
         "values": [{"text": "10 channels, 0.43 to 12.5 µm", "src": [1]},
                    {"text": "10 channels over 0.43 to 10.5 µm", "src": [5]}],
         "show": "10 channels, 0.43 to 12.5 µm",
         "why": "The operator's channel table includes a split-window channel at 11.5 to 12.5 µm; the shorter upper limit leaves it out."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/virr_fy_3"],
))

# ---------------------------------------------------------------- MERSI-II
R.append(rec(
    id="mersi-ii", acronym="MERSI-II", name="Medium Resolution Spectral Imager-II",
    satellites=["fy-3d"],
    type="visible and infrared imager",
    measures="Sunlight reflected by land, water and cloud, and heat given off by them, in 25 channels from blue light to thermal infrared.",
    spectrum=spec("optical and infrared",
                  "25 channels, centred from 0.412 µm (blue) to 12.0 µm (thermal infrared)",
                  [0, 1], bands=25, rng=[0.412, 12.0], unit="µm"),
    ground_detail={"best": 250, "typical": 1000, "unit": "m",
                   "text": "250 m in some visible, near-infrared and thermal channels; 1000 m in the rest",
                   "src": [0]},
    swath={"km": 2900, "text": "2900 km", "src": [4]},
    revisit={"text": "the whole globe twice a day", "scope": "one satellite", "src": [3]},
    infer="Natural-colour pictures of dust and sand storms, snow, algal blooms, fires and typhoons. Cloud, aerosol, vegetation, snow and sea-surface temperature maps for weather, climate and disaster work. Cloud hides the surface.",
    sources=[
        S(NSMC_I + "MERSI-2.html", NSMC, "agency",
          "MERSI-2 combines the function of MERSI-I and VIRR. Characteristics | Satellite | FY-3D | Number of Channels | 25 | Spatial Resolution | 250m (8192 detectors) / 1000m (2048 detectors)"),
        S(HU2019, P_HU, "agency",
          "FY-3D MERSI-II 0.470 0.550 0.650 0.865 1.03 1.64 2.13 0.412 0.443 0.490 0.555 0.670 0.709 0.746 0.865 0.905 0.936 0.940 1.38 3.8 4.05 7.2 8.550 10.8 12.0"),
        S(HAN2019, P_HAN, "paper",
          "MERSI-II has 6 visible channels, 10 visible/near-IR channels, 3 shortwave IR channels, and 6 medium- and long-wave channels (Table 1)."),
        S(HAN2019, P_HAN, "paper",
          "Its wide swaths can complete the global coverage twice a day, and its spectral bands meet the true color imaging requirements."),
        S(CEOS + "1620", P_CEOS, "ceos",
          "Swath Cross-track: 2048 samples for channels at 1000 m resolution at nadir, or 8192 samples for channels at 250 m resolution, swath 2900 km"),
        S(HAN2019, P_HAN, "paper",
          "Various natural events are displayed with true-color images, including the sand dust, snow, sand storm, algal bloom, fire, and typhoon."),
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/mersi_2"],
))

# ---------------------------------------------------------------- HIRAS (I)
R.append(rec(
    id="hiras", acronym="HIRAS", name="Hyperspectral Infrared Atmospheric Sounder (HIRAS-I)",
    satellites=["fy-3d"],
    type="infrared sounder",
    measures="Infrared heat given off by the air and the surface below, split into thousands of very narrow channels, from which temperature and humidity at different heights are worked out.",
    spectrum=spec("infrared",
                  "2287 channels in three bands between 3.92 and 15.39 µm (650 to 2550 cm-1), with gaps between the bands",
                  [0, 1], bands=2287, rng=[3.92, 15.39], unit="µm"),
    ground_detail={"best": 16, "typical": 16, "unit": "km",
                   "text": "16 km footprint at the point straight below the satellite", "src": [0, 2]},
    swath={"km": 2400, "text": "2400 km", "src": [2]},
    revisit=None,
    infer="Temperature and humidity at many heights, used to start weather-forecast models. It replaced the older filter sounder IRAS flown on FY-3A, FY-3B and FY-3C. Cloud hides the air below it, so clear patches give the best profiles.",
    sources=[
        S(NSMC_I + "HIRAS-1.html", NSMC, "agency",
          "| Satellite | FY-3D | Number of Channels | 2287 | Spatial Resolution | 1.1° (16km)"),
        S(NSMC_I + "HIRAS-1.html", NSMC, "agency",
          "8.80~15.39 µm | 650~1136 cm-1 | 0.625 cm-1 | 0.15~0.4K | 5.71~8.26 µm | 1210~1750 cm-1 | 0.625 cm-1 | 0.07~0.49K | 3.92~4.64 µm | 2155~2550 cm-1"),
        S(CEOS + "670", P_CEOS, "ceos",
          "Resolution 1.1 degree (16 km at nadir) IFOV [Best Resolution: 16000m] Swath 2400km"),
        S(HU2019, P_HU, "agency",
          "HIRAS: Upgraded from filter-type sounder IRAS FY-3A/B/C"),
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often HIRAS covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/hiras"],
))

# ---------------------------------------------------------------- HIRAS-II
R.append(rec(
    id="hiras-ii", acronym="HIRAS-II", name="Hyperspectral Infrared Atmospheric Sounder-II",
    satellites=["fy-3e", "fy-3f", "fy-3h"],
    type="infrared sounder",
    measures="Infrared heat given off by the air and the surface below, split into more than 3,000 very narrow channels, from which temperature, humidity and some gases at different heights are worked out.",
    spectrum=spec("infrared",
                  "3053 channels from 3.92 to 15.41 µm (648.75 to 2551.25 cm-1) on FY-3E, in three bands that join without gaps",
                  [0, 1], bands=3053, rng=[3.92, 15.41], unit="µm"),
    ground_detail={"best": 14, "typical": 14, "unit": "km",
                   "text": "14 km footprint at the point straight below the satellite", "src": [0, 3]},
    swath={"km": 2300, "text": "2300 km", "src": [0, 8]},
    revisit={"text": "on FY-3E, global temperature and humidity soundings twice a day, at dawn and dusk", "scope": "one satellite", "src": [9]},
    per_satellite=[
        {"satellites": ["fy-3h"], "note": "On FY-3H the bands are split differently and span 650 to 2550 cm-1 (15.38 to 3.92 µm).", "src": [2]},
        {"satellites": ["fy-3f"], "note": "On FY-3F: 3041 channels in one continuous range, 650 to 2550 cm-1.", "src": [10]},
    ],
    infer="Temperature and humidity at many heights for weather-forecast models, plus surface temperature, dust, cloud cover and some trace gases. Cloud hides the air below it, so clear patches give the best profiles.",
    sources=[
        S(NSMC_I + "HIRAS-2.html", NSMC, "agency",
          "Compared to HIRAS-I, HIRAS-II has firstly expanded to thermal infrared bands with more than 3,000 channels, has a finer spatial resolution from 16km to 14km, more than two times better sensitivity and significantly improved calibration accuracy. | Satellite | FY-3E, FY-3F, FY-3H | Number of Channels | 3053 | Spatial Resolution | 14km | Swath Width | 2300km"),
        S(NSMC_I + "HIRAS-2.html", NSMC, "agency",
          "HIRAS-II onboard FY-3E and FY-3F as below. | Band | Wavelength | Spectral range | Spectral resolution | LW IR | 15.41~8.55 µm | 648.75~1169.375 cm-1 | 0.625 cm-1 | MW IR | 8.56~5.20 µm | 1167.5~1921.25 cm-1 | 0.625 cm-1 | SW IR | 5.21~3.92 µm | 1919.375~2551.25 cm-1"),
        S(NSMC_I + "HIRAS-2.html", NSMC, "agency",
          "HIRAS-II onboard FY-3H as below. | Band | Wavelength | Spectral range | Spectral resolution | LW | 15.38~8.6 µm | 650~1160 cm-1 | 0.625 cm-1 | MW 1 | 8.61~5.08 µm | 1160.625~1965 cm-1 | 0.625 cm-1 | MW 2 | 5.08~3.92 µm | 1965.625~2550 cm-1"),
        S(CEOS + "2216", P_CEOS, "ceos",
          "Resolution 1 degree (14 km at s.s.p.) IFOV [Best Resolution: 14000m] Swath 2000km"),
        S(PENG2022, P_PENG, "agency",
          "Scanning 84 pixels / scan line, arranged in Technique 3 x 3 arrays; swath 2700 km Resolution 1 degree (14 km at s.s.p.) IFOV"),
        S(PENG2022, P_PENG, "agency",
          "HIRAS-II Benefits： numerical weather forecast Potential Products: atmospheric temperature and humidity profiles, sea and land surface temperature, atmospheric composition, dust, cloud cover, etc."),
        S(NSMC_S + "FY3E.html", NSMC, "agency",
          "| HIRAS-II | Hyperspectral Infrared Atmospheric Sounder-II | 3053"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html", NSMC + " (Chinese page)", "agency",
          "| HIRAS-II | 红外高光谱大气垂直探测仪-II型 | Hyperspectral Infrared Atmospheric Sounder-II | 3041 | 650~2550cm-1 | 2000 | 14km |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", NSMC + " (Chinese page)", "agency",
          "| HIRAS-II | 红外高光谱大气垂直探测仪-II型 | 3053 | 14km | 2300 |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3E.html", NSMC + " (Chinese page)", "agency",
          "FY-3E卫星拥有晨昏轨道上微波温度、微波湿度、高光谱红外、无线电掩星全球大气温度湿度垂直分布探测能力，能够每天为主要的数值天气预报机构提供清晨和黄昏两次宝贵的全球跨谱段大气温度湿度垂直分布观测数据"),
        S("https://data.nsmc.org.cn/FY3F/html/index.html", NSMC + " (FY-3F mission site, Chinese)", "agency",
          "光谱覆盖650~2550cm-1连续谱段，共3041个通道"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "2300 km", "src": [0, 8]}, {"text": "2000 km", "src": [3, 7]}, {"text": "2700 km", "src": [4]}],
         "show": "2300 km",
         "why": "2300 km is on the operator's current English instrument page and its FY-3H page; 2000 km is in the database and on the operator's Chinese FY-3F page; 2700 km comes from a 2022 commissioning slide."},
        {"field": "spectrum",
         "values": [{"text": "3053 channels", "src": [0, 6, 8]}, {"text": "3041 channels, 650 to 2550 cm-1 (FY-3F)", "src": [7, 10]}],
         "show": "3053 channels",
         "why": "3053 is on the operator's instrument page and its FY-3E and FY-3H pages; both FY-3F pages give 3041. The operator's pages do not agree on which copy has which band layout."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/hiras_2"],
))

# ---------------------------------------------------------------- MERSI-LL
R.append(rec(
    id="mersi-ll", acronym="MERSI-LL", name="Medium Resolution Spectral Imager-LL (low light)",
    satellites=["fy-3e"],
    type="low-light and infrared imager",
    measures="Faint visible light at night and near dawn in one wide low-light channel, and heat given off by cloud, land and sea in six infrared channels.",
    spectrum=spec("optical and infrared",
                  "7 channels: 1 low-light channel centred at 0.7 µm and 400 nm wide, and 6 infrared channels from 3.8 to 12.0 µm; 0.5 to 12.5 µm overall",
                  [1, 2, 3], bands=7, rng=[0.5, 12.5], unit="µm"),
    ground_detail={"best": 250, "typical": 1000, "unit": "m",
                   "text": "250 m in the two split-window thermal channels (10.8 and 12.0 µm); 1000 m in the others, including the low-light channel",
                   "src": [2]},
    swath={"km": 2900, "text": "2900 km", "src": [4]},
    revisit=None,
    infer="Night and twilight pictures of low cloud and fog, smoke, snow and ice, fires and city lights, from an early-morning orbit where the Sun is low or below the horizon. Sea-surface temperature and the heat leaving the Earth, from its thermal channels. Thick cloud hides the surface.",
    sources=[
        S(NSMC_I + "MERSI-LL.html", NSMC, "agency",
          "Succeeding the IR channel settings of MERSI-II, MERSI-LL has an additional low-light level channel with wide spectral range, which gives FengYun satellite the ability of visible band observation at night-time for the first time."),
        S(NSMC_I + "MERSI-LL.html", NSMC, "agency",
          "| Satellite | FY-3E | Number of Channels | 7 | Spatial Resolution | 250m / 1000m ... | 1 | 0.7 | 400 | 1000 | ... | 2 | 3.8 | 180 | 1000 | ... | 7 | 12.0 | 1000 | 250 |"),
        S(PENG2022, P_PENG, "agency",
          "MERSI-LL has a total of 7 channels, including 1 low-light channel and 6 thermal infrared channels, of which two infrared split window channels (10.8 and 12.0 microns) have a spatial resolution of 250m, and the remaining channels have a spatial resolution of 1000m."),
        S(AAS2022, P_AAS, "paper", "MERSI-LL 0.5–12.5 μm 0.25–1 km"),
        S(CEOS + "1947", P_CEOS, "ceos",
          "Swath Cross-track: 2048 samples for channels at 1000 m resolution at nadir, or 8192 samples for channels at 250 m resolution, swath 2900 km"),
        S(PENG2022, P_PENG, "agency",
          "MERSI-LL 400nm bandwidth low-light channel, through 3-level gain settings, can realize the observation of visible light reflected radiation with a large dynamic span near the twilight line."),
        S("https://satellite.nsmc.org.cn/FY3E/html/data-en.html", NSMC, "agency",
          "FY-3E MERSI 5-min granule outgoing long-wave radiation ... FY-3E MERSI 1KM granule Sea Surface Temperature (Night)"),
        S("https://data.nsmc.org.cn/FY3E/html/index.html", NSMC + " (FY-3E mission site, Chinese)", "agency",
          "继承MERSI-II型全部红外通道设置，增加可见光微光宽谱段通道，首次实现风云卫星可见光波段的夜间观测功能，除了微光信息可用于低云和大雾监测、烟雾、冰雪、火情和灯光监测外，更可持续实现云和地表气候变量长期观测。"),
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often MERSI-LL covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/mersi_ll"],
))

# ---------------------------------------------------------------- WindRAD
R.append(rec(
    id="windrad", acronym="WindRAD", name="Wind Radar",
    satellites=["fy-3e"],
    type="radar scatterometer, C-band and Ku-band",
    measures="Radar echoes from the sea surface, whose strength depends on the small waves raised by the wind; wind speed and direction are worked out from them.",
    spectrum=spec("radar",
                  "two radar frequencies, each in two polarisations (4 channels): C band at 5.4 GHz and Ku band at 13.256 GHz",
                  [0], bands=4, radar_band="C and Ku", cf=[5.4, 13.256], fu="GHz"),
    ground_detail={"best": "10 x 0.5", "typical": "25 x 0.5", "unit": "km",
                   "text": "10 x 0.5 km cells in the Ku band, 25 x 0.5 km in the C band", "src": [0]},
    swath={"km": 1200, "text": "more than 1200 km; 1272 to 1337 km measured in orbit, depending on band and polarisation",
           "src": [1, 2]},
    revisit=None,
    infer="Wind speed and direction over the open sea, through cloud in nearly all weather, for weather forecasts. Sea-ice cover around the North and South poles. It cannot measure wind over land.",
    sources=[
        S(NSMC_I + "WindRAD.html", NSMC, "agency",
          "| Satellite | FY-3E | No. Channels | 4 | Center frequency | 5.4±0.010 GHz (C band)，13.256±0.006 GHz (Ku band) | Polarization mode | VV, HH | Spatial Resolution | 25 × 0.5km (C band), 10 × 0.5km (Ku band)"),
        S(PENG2022, P_PENG, "agency",
          "It adopts a fan-beam conical scanning system with an observation width of over 1200km and a minimum detectable wind speed of 3m/s."),
        S(PENG2022, P_PENG, "agency",
          "Swath ＞1200km Sensitivity of wind speed C-band：3 m/s(-26.2dB) Ku-band：3 m/s(-30.8dB) VV、HH C-HH：22.92km × 0.22km; C-VV：23.17km × 0.22km; Ku-HH：10.24km × 0.25km; Ku-VV：10.62km × 0.25km C-HH：1337km; C-VV：1327km; Ku-HH：1273km; Ku-VV：1272km"),
        S(CEOS + "1625", P_CEOS, "ceos",
          "Conical scanning with incidence angles 36-45° (C-band) and 37-43° (Ku-band). Swath > 1200 km."),
        S(NSMC_I + "WindRAD.html", NSMC, "agency",
          "WindRAD is the first active remote sensor on FengYun satellite series. It's the first all over the world to use dual-band observations that measure the global sea surface wind field vectors in all weather, at any time, with high accuracy and high resolution."),
        S("https://satellite.nsmc.org.cn/FY3E/html/data-en.html", NSMC, "agency",
          "FY-3E WindRAD Sea Ice Parameters at North Pole FY-3E WindRAD Sea Ice Parameters at South Pole"),
        S(HU2019, P_HU, "agency", "•Nearly all-weather capability"),
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often WindRAD covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/windrad"],
))

# ---------------------------------------------------------------- MERSI-III
R.append(rec(
    id="mersi-iii", acronym="MERSI-III", name="Medium Resolution Spectral Imager-III",
    satellites=["fy-3f", "fy-3h"],
    type="visible and infrared imager",
    measures="Sunlight reflected by land, water and cloud, and heat given off by them, in 25 channels from blue light to thermal infrared.",
    spectrum=spec("optical and infrared",
                  "25 channels, centred from 0.412 µm (blue) to 12.0 µm (thermal infrared)",
                  [0, 1], bands=25, rng=[0.412, 12.0], unit="µm"),
    ground_detail={"best": 250, "typical": 1000, "unit": "m",
                   "text": "250 m in six channels (0.47, 0.55, 0.65 and 0.865 µm, and the thermal channels near 11 and 12 µm); 1 km in the rest",
                   "src": [0, 5]},
    swath={"km": 2800, "text": "2800 km", "src": [0, 5, 6]},
    revisit={"text": "the whole globe every day, in natural colour at 250 m", "scope": "one satellite", "src": [7]},
    per_satellite=[
        {"satellites": ["fy-3f"], "note": "Morning orbit: crosses the equator between 10:00 and 10:20 local time heading south.", "src": [3]},
        {"satellites": ["fy-3h"], "note": "Afternoon orbit: crosses the equator at 14:00 local time heading north.", "src": [4]},
    ],
    infer="Natural-colour pictures, cloud, aerosol, fire, snow, vegetation and sea-surface temperature, carrying on the MERSI-II record from a morning and an afternoon orbit. Cloud hides the surface.",
    sources=[
        S(NSMC_I + "MERSI-3.html", NSMC, "agency",
          "Succeeding the channel settings of MERSI-I and MERSI-II, it has enhancements in calibration accuracy, observation sensitivity and operational lifetime. Characteristics | Satellite | FY-3F , FY-3H | Number of Channels | 25 | Spatial Resolution | 250m / 1000m | Swath Width | 2800km"),
        S(NSMC_I + "MERSI-3.html", NSMC, "agency",
          "| 1 | 0.470 | 50 | 250 | ... | 4 | 0.865 | 50 | 250 | ... | 8 | 0.412 | 20 | 1000 | ... | 24 | 10.8 | 1000 | 250 | ... | 25 | 12.0 | 1000 | 250 |"),
        S(CEOS + "1946", P_CEOS, "ceos",
          "Swath Cross-track: 2048 samples for channels at 1000 m resolution at nadir, or 8192 samples for channels at 250 m resolution, swath 2900 km"),
        S(NSMC_S + "FY3F.html", NSMC, "agency", "| ECT | 10:00~10:20 desc | Launch | 2023-08-03"),
        S(NSMC_S + "FY3H.html", NSMC, "agency", "| ECT | 14:00 asc | Launch | 2025-09-27"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html", NSMC + " (Chinese page)", "agency",
          "| MERSI-III | 中分辨率光谱成像仪-III型 | Medium Resolution Spectral Imager-III | 25 | 0.412~12μm | 2800 | 0.47,0.55,0.65,0.865,11和12μm：250m 其它：1km |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", NSMC + " (Chinese page)", "agency",
          "| MERSI-III | 中分辨率光谱成像仪-III型 | 25 | 0.25/1km | 2800 |"),
        S("https://data.nsmc.org.cn/FY3F/html/index.html", NSMC + " (FY-3F mission site, Chinese)", "agency",
          "可获取每日覆盖全球百米级（250 m）空间分辨率真彩色合成图像产品"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "2800 km", "src": [0, 5, 6]}, {"text": "2900 km", "src": [2]}],
         "show": "2800 km",
         "why": "2800 km is the operator's figure on its instrument page and on both its FY-3F and FY-3H pages; the database entry repeats the MERSI-II wording word for word."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/mersi_3"],
))

# ---------------------------------------------------------------- PMR
R.append(rec(
    id="pmr", acronym="PMR", name="Precipitation Measurement Radar",
    satellites=["fy-3g"],
    type="rain radar, Ku-band and Ka-band",
    measures="Radar echoes from raindrops and snowflakes at two frequencies, layer by layer from the top of a storm down to the ground.",
    spectrum=spec("radar", "2 radar frequencies: 13.35 GHz (Ku band) and 35.55 GHz (Ka band)",
                  [0], bands=2, radar_band="Ku and Ka", cf=[13.35, 35.55], fu="GHz"),
    ground_detail={"best": 5, "typical": 5, "unit": "km",
                   "text": "5 km across at the point straight below; 250 m steps in height", "src": [0, 2]},
    swath={"km": 300, "text": "300 km", "src": [2, 5]},
    revisit=None,
    infer="The three-dimensional structure of rain and snow inside storms such as typhoons, with rain rate and type. The Ka band picks up light rain from 0.2 mm/h, the Ku band from 0.5 mm/h. Its orbit, tilted at 50 degrees, covers rain and snow between 50 degrees north and south, not the polar regions.",
    sources=[
        S(NSMC_I + "PMR.html", NSMC, "agency",
          "PMR is the key sensor on the rainfall satellite, which can provide three-dimensional structure of rainfall system such as typhoon, heavy rain and snow storm, with accurate information of precipitation strength and type by retrieving. | Satellite | FY-3G | No. Channels | 2 | Center frequency | 13.35±0.01 GHz(Ku band), 35.55±0.01 GHz (Ka band) | Polarization mode | HH | Spatial Resolution | 5km @SSP"),
        S(NSMC_I + "PMR.html", NSMC, "agency",
          "Minimum detectable precipitation | 0.5 mm/h (18dBZ) | 0.2 mm/h (12dBZ)"),
        S(CEOS + "1761", P_CEOS, "ceos",
          "Resolution Horizontal 5 km, Vertical 250 m [Best Resolution: 5000m] Swath Across track scan +/- 20.3 deg 300 km [Max Swath: 300 km]"),
        S(NSMC_S + "FY3G.html", NSMC, "agency",
          "| Orbit | Sun-asynchronous tilted orbit | Altitude | 407±5km | Orbit angle | 50°±1°"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3G.html", NSMC + " (Chinese page)", "agency",
          "风云三号G星（FY-3G卫星）是中国首颗低倾角轨道降水测量卫星，主要用于灾害性天气系统降水监测，提供全球中低纬度地区降水三维结构信息。"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3G.html", NSMC + " (Chinese page)", "agency",
          "| PMR | 降水测量雷达 | Precipitation Measurement Radar | 2 | 300 |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3G.html", NSMC + " (Chinese page)", "agency",
          "覆盖南北纬50度范围内的降水/降雪"),
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often PMR passes over a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/pmr_fy_3"],
))

# ---------------------------------------------------------------- MERSI-RM
R.append(rec(
    id="mersi-rm", acronym="MERSI-RM", name="Medium Resolution Spectral Imager-Rainfall Mission",
    satellites=["fy-3g"],
    type="visible and infrared imager",
    measures="Sunlight reflected by cloud and land, and heat given off by them, in 8 channels kept from MERSI-II for watching cloud and rain.",
    spectrum=spec("optical and infrared", "8 channels, centred from 0.650 µm (red) to 12.0 µm (thermal infrared)",
                  [0, 1], bands=8, rng=[0.650, 12.0], unit="µm"),
    ground_detail={"best": 500, "typical": 500, "unit": "m", "text": "500 m in every channel", "src": [0, 2]},
    swath={"km": 1000, "text": "about 1000 km", "src": [2, 5]},
    revisit=None,
    infer="Cloud pictures, cloud-top temperature and height, and cloud-particle size, which help show which clouds are raining. Land and sea-surface temperature from its thermal channels. Cloud hides the surface.",
    sources=[
        S(NSMC_I + "MERSI-RM.html", NSMC, "agency",
          "Medium Resolution Spectral Imager-Rainfall Mission (MERSI-RM) has simplified channels from MERSI-II, which performs accurate cloud and precipitation observations in cooperation with the active radar and other microwave instruments. | Satellite | FY-3G | Number of Channels | 8 | Spatial Resolution | 500m"),
        S(NSMC_I + "MERSI-RM.html", NSMC, "agency",
          "| 1 | 0.650 | 50 | 500 | 150 | 5% / 3% | Vegetation, True color (red) | ... | 8 | 12.0 | 1000 | 500 | 0.10K | 0.4K / 0.2K | LST, SST, Cloud properties"),
        S("http://www.nsmc.org.cn/nsmc/cn/instrument/MERSI-RM.html", NSMC + " (Chinese page)", "agency",
          "中分辨率光谱成像仪-降水型（MERSI-RM）是风云三号降水星配置的光学成像仪器，所有通道的星下点空间分辨率均达到500m，幅宽约1000km。"),
        S(CEOS + "1759", P_CEOS, "ceos",
          "Resolution 500m [Best Resolution: 500m] Swath Cross-track: 4096 samples, swath 2900 km [Max Swath: 1000 km]"),
        S("https://data.nsmc.org.cn/FY3G/html/index.html", NSMC + " (FY-3G mission site, Chinese)", "agency",
          "仪器保留了MERSI-II型主要用于探测云和降水的通道，获取可见光/红外云图、云顶温度、云顶高度、有效粒子半径等宏微观参数，进而辅助判断降水云的存在。"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3G.html", NSMC + " (Chinese page)", "agency",
          "| MERSI-RM | 中分辨率光谱成像仪-降水型 | Medium Resolution Spectral Imager -Rainfall Mission | 8 | 1000 |"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "about 1000 km", "src": [2, 5]}, {"text": "2900 km (with a maximum of 1000 km in the same entry)", "src": [3]}],
         "show": "about 1000 km",
         "why": "The operator gives about 1000 km; the database entry contradicts itself, and FY-3G flies at about 407 km, far lower than the other FY-3 imagers."},
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often MERSI-RM covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/mersi_rm"],
))

# ---------------------------------------------------------------- MWRI (FY-3 first generation)
R.append(rec(
    id="mwri-fy3", acronym="MWRI", name="Micro-Wave Radiation Imager (MWRI-I)",
    satellites=["fy-3a", "fy-3b", "fy-3c", "fy-3d"],
    type="microwave imager",
    measures="Natural microwave radiation from the land and sea surface, water vapour, cloud water and rain, at five frequencies in two polarisations each.",
    spectrum=spec("microwave",
                  "10 channels: 5 frequencies from 10.65 to 89 GHz, each in vertical and horizontal polarisation",
                  [0, 1], bands=10, rng=[10.65, 89], unit="GHz"),
    ground_detail={"best": "9 x 15", "typical": "51 x 85", "unit": "km",
                   "text": "from 9 x 15 km at 89 GHz to 51 x 85 km at 10.65 GHz", "src": [1]},
    swath={"km": 1400, "text": "1400 km", "src": [1, 3]},
    revisit=None,
    per_satellite=[
        {"satellites": ["fy-3a"], "note": "240 samples per scan line.", "src": [1]},
        {"satellites": ["fy-3b", "fy-3c"], "note": "253 samples per scan line.", "src": [1]},
        {"satellites": ["fy-3d"], "note": "266 samples per scan line.", "src": [1]},
    ],
    infer="Rain rate, cloud water, sea-surface temperature, ocean wind speed, soil moisture, snow depth and sea-ice cover, through cloud, by day and night. Its footprints are tens of kilometres wide, so it shows regional patterns rather than local detail.",
    sources=[
        S(NSMC_I + "MWRI-1.html", NSMC, "agency",
          "MWRI-I is a conical scanning microwave imager at five frequencies with dual polarizations (10 channels)."),
        S(NSMC_I + "MWRI-1.html", NSMC, "agency",
          "No. sampling points | 240 (FY-3A) / 253 (FY-3B, FY-3C) / 266 (FY-3D) | ... | Width | 1400km | ... | 10.65 | V.H | 180 | 0.5 | 2.0 | ≤51×85 | ... | 89 | V.H | 2×2300 | 0.8 | 2.0 | ≤9×15"),
        S(NSMC_I + "MWRI-1.html", NSMC, "agency",
          "MWRI-I provide us information of land surface temperature, soil moisture, snow depth, sea ice concentration, sea surface temperature, precipitation rate, cloud water, and ocean surface wind speed."),
        S(CEOS + "672", P_CEOS, "ceos",
          "Resolution 7.5 x 12 km at 150 GHz to 51 x 85 km at 10.65 GHz [Best Resolution: 7500m] Swath 1400 km [Max Swath: 1400 km] Accuracy Waveband 12 channels, 6 frequencies: 10.65 GHz, 18.7 GHz, 23.8 GHz, 36.5 GHz, 89 GHz, 150 GHz"),
    ],
    disagreements=[
        {"field": "spectrum",
         "values": [{"text": "10 channels on 5 frequencies, 10.65 to 89 GHz", "src": [0, 1]},
                    {"text": "12 channels on 6 frequencies, 10.65 to 150 GHz", "src": [3]}],
         "show": "10 channels on 5 frequencies, 10.65 to 89 GHz",
         "why": "The operator's page and channel table list five frequencies up to 89 GHz; no 150 GHz channel appears in it."},
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often MWRI covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/mwri_1"],
))

# ---------------------------------------------------------------- MWRI-II
R.append(rec(
    id="mwri-ii", acronym="MWRI-II", name="Micro-Wave Radiation Imager-II",
    satellites=["fy-3f", "fy-3h"],
    type="microwave imager",
    measures="Natural microwave radiation from the surface, water vapour, cloud and rain, plus channels near the oxygen lines around 53 GHz and at 118 GHz that sense air temperature.",
    spectrum=spec("microwave",
                  "22 channels on 13 frequencies, from 10.65 GHz to the 118.7503 GHz oxygen line",
                  [0, 1, 3], bands=22, rng=[10.65, 118.7503], unit="GHz"),
    ground_detail={"best": 7, "typical": 30, "unit": "km", "text": "7 to 30 km on FY-3H, depending on frequency",
                   "src": [0]},
    swath={"km": 1400, "text": "at least 1400 km", "src": [0, 3]},
    revisit=None,
    per_satellite=[
        {"satellites": ["fy-3f"], "note": "Footprints 5 to 50 km, depending on frequency.", "src": [4]},
        {"satellites": ["fy-3h"], "note": "Footprints 7 to 30 km, depending on frequency.", "src": [0]},
    ],
    infer="Rain, cloud water, water vapour, sea-surface temperature, ocean wind speed, soil moisture, snow and sea ice, through cloud by day and night. Its added oxygen-line channels also sense air temperature.",
    sources=[
        S(NSMC_I + "MWRI-2.html", NSMC, "agency",
          "Succeeding the channel settings of MWRI-I, MWRI-II has enhanced observation abilities with additional channels and improvements in calibration accuracy, observation sensitivity, positioning accuracy and operational lifetime. | Satellite | FY-3F , FY-3H | No. Channels | 22 | Dynamic range | 3～340K | Main-beam efficiency | ≥95% | Channel registration | ≤2km (0.5km expected) | Spatial Resolution | 7~30km (FY-3H) | Swath width | ≥1400km"),
        S(NSMC_I + "MWRI-2.html", NSMC, "agency",
          "| 10.65 | V，H | 180 | 10 | 0.5 | 0.8 / 0.8 | ... | 118.7503±3.2 | V | 2×500 | 25 | 0.8 | 1.2 / 0.8 |"),
        S(NSMC_I + "MWRI-2.html", NSMC, "agency",
          "| 50.30 | V，H | 400 | 25 | 0.5 | 0.8 / 0.8 | 52.61 | V，H | 400 | 25 | 0.5 | 0.8 / 0.8 | 53.24 | V，H | 400 | 25 | 0.5 | 0.8 / 0.8 | 53.75 |"),
        S(CEOS + "2218", P_CEOS, "ceos",
          "Resolution 6 x 10 km at 118 GHz to 27 x 45 km at 10.65 GHz [Best Resolution: 6000m] Swath 1400 km [Max Swath: 1400 km] Accuracy Waveband 13 frequencies, 22 channels"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html", NSMC + " (Chinese page)", "agency",
          "| MWRI-II | 微波成像仪-II型 | Micro-Wave Radiation Imager-II | 22 | 10~118GHz | 1400 | 5~50km |"),
    ],
    disagreements=[
        {"field": "ground_detail",
         "values": [{"text": "7 to 30 km (FY-3H)", "src": [0]},
                    {"text": "6 x 10 km at 118 GHz to 27 x 45 km at 10.65 GHz", "src": [3]}],
         "show": "7 to 30 km",
         "why": "The operator's figure is for the FY-3H copy in orbit; the database gives design footprints."},
    ],
    unverified=[{"field": "revisit", "why": "no agency, database or team paper read gives how often MWRI-II covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/mwri_2"],
))

# ---------------------------------------------------------------- MWHS-II
R.append(rec(
    id="mwhs-ii", acronym="MWHS-II", name="Micro-Wave Humidity Sounder-II",
    satellites=["fy-3c", "fy-3d", "fy-3e", "fy-3f", "fy-3h"],
    type="microwave sounder",
    measures="Natural microwave radiation near the 183.31 GHz water-vapour line and the 118.75 GHz oxygen line, which shows humidity and temperature at different heights, even through most cloud.",
    spectrum=spec("microwave", "15 channels from 89 to 191 GHz", [0], bands=15, rng=[89, 191], unit="GHz"),
    ground_detail={"best": 16, "typical": 32, "unit": "km",
                   "text": "16 km at 183 GHz, 32 km in the other channels", "src": [1]},
    swath={"km": 2700, "text": "2600 to 2700 km", "src": [0, 1, 2]},
    revisit={"text": "FY-3E, FY-3C and FY-3D together give global data for weather models every 6 hours (three satellites in early-morning, morning and afternoon orbits)",
             "scope": "constellation", "src": [3]},
    per_satellite=[
        {"satellites": ["fy-3c", "fy-3d"], "note": "Second window channel at 150 GHz.", "src": [0]},
        {"satellites": ["fy-3e", "fy-3f", "fy-3h"], "note": "Second window channel moved to 166 GHz.", "src": [0, 7, 8]},
        {"satellites": ["fy-3f", "fy-3h"], "note": "Footprint 15 km; swath 2600 km.", "src": [5, 6]},
    ],
    infer="Humidity at several heights and temperature from its 118.75 GHz channels, fed into weather-forecast models. It also tracks heavy rain and the inside of typhoons, in nearly all weather.",
    sources=[
        S(NSMC_I + "MWHS-2.html", NSMC, "agency",
          "MWHS-II is a total power microwave radiometer, which has fifteen channels in the range 89-191GHz. Five sounding channels have center frequency at 183.31GHz water vapor absorption line, each having two pass-bands. Eight sounding channels have center frequency at 118.75GHz oxygen absorption line. One of the two window channels is at 89GHz, and the other one is at 150GHz on FY-3C/D or 166GHz on FY-3E. In the normal working mode for MWHS-II on orbit, two offset-fed parabolic antennas are perpendicular to flight track. MWHS-II performs cross-track scanning with a swath of 2700 km."),
        S(NSMC_I + "MWHS-2.html", NSMC, "agency",
          "| No. Channels | 15 | Spatial Resolution | 16km (183GHz) / 32km (other) FY-3H: 15km | Swath Width | 2600km"),
        S(CEOS + "1621", P_CEOS, "ceos",
          "Resolution 16km (183GHz) / 32km (other) [Best Resolution: 16000m] Swath Cross-track: 98 steps of 16 km s.s.p., swath 2700 km"),
        S(AAS2022, P_AAS, "paper",
          "The FY-3E satellite will fill the vacancy of the global early-morning-orbit satellite observation, working together with the FY-3C and FY-3D satellites to achieve the data coverage of early morning, morning, and afternoon orbits. The combination of these three satellites will provide global data coverage for numerical weather prediction (NWP) at 6-hour intervals"),
        S(NSMC_I + "MWHS-2.html", NSMC, "agency",
          "MWHS-II was designed for observing the distribution of global atmospheric thermodynamics information, and monitoring the severe convective systems such as typhoon and rainstorm in all-weather conditions."),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html", NSMC + " (Chinese page)", "agency",
          "| MWHS-II | 微波湿度计-II型 | Micro-Wave Humidity Sounder-II | 15 | 89~190GHz | 2600 | 15km |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", NSMC + " (Chinese page)", "agency",
          "| MWHS-II | 微波湿度计-II型 | 15 | 15km | 2600 |"),
        S("https://data.nsmc.org.cn/FY3F/html/index.html", NSMC + " (FY-3F mission site, Chinese)", "agency",
          "结合89GHz和166GHz两个窗区通道的探测"),
        S("https://data.nsmc.org.cn/FY3H/html/index.html", NSMC + " (FY-3H mission site, Chinese)", "agency",
          "结合89GHz和166GHz两个窗区通道，获取全球大气湿度和温度垂直分布廓线"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "2700 km", "src": [0, 2]}, {"text": "2600 km", "src": [1, 5, 6]}],
         "show": "2600 to 2700 km",
         "why": "The operator's description of the instrument and the database give 2700 km; the operator's summary table and its FY-3F and FY-3H pages give 2600 km. Showing the range avoids picking one."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/mwhs_2"],
))

# ---------------------------------------------------------------- MWTS-III
R.append(rec(
    id="mwts-iii", acronym="MWTS-III", name="Micro-Wave Temperature Sounder-III",
    satellites=["fy-3e", "fy-3f", "fy-3h"],
    type="microwave sounder",
    measures="Natural microwave radiation from oxygen in the 50 to 60 GHz band, which shows air temperature at different heights, plus 23.8 and 31.4 GHz channels for water vapour, cloud and rain.",
    spectrum=spec("microwave", "17 channels from 23.8 to 57.29 GHz", [0, 2], bands=17, rng=[23.8, 57.29], unit="GHz"),
    ground_detail={"best": 33, "typical": 33, "unit": "km",
                   "text": "33 km in the 50.3 to 57 GHz temperature channels, 75 km at 23.8 GHz",
                   "src": [2, 3]},
    swath={"km": 2800, "text": "about 2800 km", "src": [3, 4]},
    revisit={"text": "on FY-3E, global temperature and humidity soundings twice a day, at dawn and dusk", "scope": "one satellite", "src": [5]},
    infer="Air temperature at many heights, through most cloud, for weather-forecast models; on FY-3E it fills the dawn gap left by morning and afternoon sounders. Its 23.8 and 31.4 GHz channels flag cloud and rain that would spoil the temperature readings.",
    sources=[
        S(NSMC_I + "MWTS-3.html", NSMC, "agency",
          "To fill the gap of temperature sounding in the dawn and dusk time, it has added 23.8 GHz and 31.4 GHz channels for cloud and precipitation detection, and 4 km and 6 km temperature channels for more troposphere information. | Satellite | FY-3E , FY-3F , FY-3H | No. Channels | 17"),
        S(PENG2022, P_PENG, "agency",
          "The 13 channels in the original 50~60GHz frequency band have been increased to 17 channels, including: • Added 23.8GHz water vapor column total measurement channel. • Add 31.4GHz window channel."),
        S(CEOS + "2217", P_CEOS, "ceos",
          "Resolution 33 km at s.s.p. [Best Resolution: 33000m] Swath Cross-track: 98 steps of 33 km s.s.p., swath 2700 km [Max Swath: 2700 km] Accuracy Waveband Microwave: 23.8 - 57.29 GHz (17 channels)"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html", NSMC + " (Chinese page)", "agency",
          "| MWTS-III | 微波温度计-III型 | Micro-Wave Temperature Sounder-III | 17 | 23.8~57GHz | 2813 | 23.8GHz：75km 31.8GHz：65km 50.3~57GHz：33km |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", NSMC + " (Chinese page)", "agency",
          "| MWTS-III | 微波温度计-III型 | 17 | 33km | 2800 |"),
        S("https://www.nsmc.org.cn/nsmc/cn/satellite/FY3E.html", NSMC + " (Chinese page)", "agency",
          "FY-3E卫星拥有晨昏轨道上微波温度、微波湿度、高光谱红外、无线电掩星全球大气温度湿度垂直分布探测能力，能够每天为主要的数值天气预报机构提供清晨和黄昏两次宝贵的全球跨谱段大气温度湿度垂直分布观测数据"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "2813 km (FY-3F)", "src": [3]}, {"text": "2800 km (FY-3H)", "src": [4]}, {"text": "2700 km", "src": [2]}],
         "show": "about 2800 km",
         "why": "The operator's FY-3F and FY-3H pages give 2813 km and 2800 km; only the database gives 2700 km."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/mwts_3"],
))

by_sat = {
    "fy-3a": ["mersi-1", "virr", "mwri-fy3"],
    "fy-3b": ["mersi-1", "virr", "mwri-fy3"],
    "fy-3c": ["mersi-1", "virr", "mwhs-ii", "mwri-fy3"],
    "fy-3d": ["mersi-ii", "hiras", "mwhs-ii", "mwri-fy3"],
    "fy-3e": ["hiras-ii", "mersi-ll", "windrad", "mwts-iii", "mwhs-ii"],
    "fy-3f": ["mersi-iii", "hiras-ii", "mwts-iii", "mwhs-ii", "mwri-ii"],
    "fy-3g": ["pmr", "mersi-rm"],
    "fy-3h": ["mersi-iii", "hiras-ii", "mwts-iii", "mwhs-ii", "mwri-ii"],
}

also = {
    "fy-3a": ["IRAS infrared sounder", "MWTS-I microwave temperature sounder", "MWHS-I microwave humidity sounder",
              "TOU total ozone unit", "SBUS solar backscatter ultraviolet sounder", "ERM-I Earth radiation measurement",
              "SIM-I solar irradiance monitor", "SEM space environment monitor"],
    "fy-3b": ["IRAS infrared sounder", "MWTS-I microwave temperature sounder", "MWHS-I microwave humidity sounder",
              "TOU total ozone unit", "SBUS solar backscatter ultraviolet sounder", "ERM-I Earth radiation measurement",
              "SIM-I solar irradiance monitor", "SEM space environment monitor"],
    "fy-3c": ["IRAS infrared sounder", "MWTS-II microwave temperature sounder", "GNOS-I GNSS radio occultation sounder",
              "TOU total ozone unit", "SBUS solar backscatter ultraviolet sounder", "ERM-I Earth radiation measurement",
              "SIM-II solar irradiance monitor", "SEM space environment monitor"],
    "fy-3d": ["MWTS-II microwave temperature sounder", "GNOS-I GNSS radio occultation sounder",
              "GAS-I greenhouse-gas absorption spectrometer", "WAI-I wide-field auroral imager",
              "IPM-I ionospheric photometer", "SEM space environment monitor"],
    "fy-3e": ["GNOS-II GNSS radio occultation sounder", "SSIM solar spectral irradiance monitor",
              "SIM-II solar irradiance monitor", "X-EUVI solar X-ray and extreme-ultraviolet imager",
              "Tri-IPM triple-angle ionospheric photometer", "SEM space environment monitor"],
    "fy-3f": ["GNOS-II GNSS radio occultation sounder", "OMS-L ozone monitoring suite (limb)",
              "OMS-N ozone monitoring suite (nadir)", "ERM-II Earth radiation measurement",
              "SIM-II solar irradiance monitor"],
    "fy-3g": ["MWRI-RM microwave imager (rainfall mission)", "GNOS-II GNSS radio occultation sounder",
              "PMAI shortwave-infrared polarized multi-angle imager", "HAOC high-accuracy on-board calibrator"],
    "fy-3h": ["GNOS-II GNSS radio occultation sounder", "GAS-II greenhouse-gas absorption spectrometer",
              "IPM-II ionospheric photometer", "WAI-II wide-field auroral imager"],
}

C = []


def contra(sat, field, inv, says, url, quote):
    C.append({"satellite": sat, "field": field, "inventory_says": inv, "source_says": says, "url": url, "quote": quote})


q_h1 = "| Satellite | FY-3D | Number of Channels | 2287 | Spatial Resolution | 1.1° (16km)"
contra("fy-3d", "sensors[HIRAS].bands_or_frequency", "3 bands, 1370 channels", "2287 channels", NSMC_I + "HIRAS-1.html", q_h1)
q_h2 = "| Satellite | FY-3E, FY-3F, FY-3H | Number of Channels | 3053 | Spatial Resolution | 14km | Swath Width | 2300km"
for s in ("fy-3e", "fy-3f", "fy-3h"):
    if s == "fy-3f":
        contra(s, "sensors[HIRAS-II].bands_or_frequency", "3056 channels, 648.75-2551.25 cm-1",
               "3041 channels, 650 to 2550 cm-1 (FY-3F mission site)",
               "https://data.nsmc.org.cn/FY3F/html/index.html", "光谱覆盖650~2550cm-1连续谱段，共3041个通道")
    else:
        contra(s, "sensors[HIRAS-II].bands_or_frequency", "3056 channels, 648.75-2551.25 cm-1",
               "3053 channels", NSMC_I + "HIRAS-2.html", q_h2)
    contra(s, "sensors[HIRAS-II].swath_km", "2000", "2300 km", NSMC_I + "HIRAS-2.html", q_h2)
contra("fy-3h", "sensors[HIRAS-II].bands_or_frequency", "648.75-2551.25 cm-1",
       "FY-3H: 650 to 2550 cm-1", NSMC_I + "HIRAS-2.html",
       "HIRAS-II onboard FY-3H as below. | Band | Wavelength | Spectral range | Spectral resolution | LW | 15.38~8.6 µm | 650~1160 cm-1 | 0.625 cm-1 | MW 1 | 8.61~5.08 µm | 1160.625~1965 cm-1 | 0.625 cm-1 | MW 2 | 5.08~3.92 µm | 1965.625~2550 cm-1")
q_w = "| Satellite | FY-3E | No. Channels | 4 | Center frequency | 5.4±0.010 GHz (C band)，13.256±0.006 GHz (Ku band)"
contra("fy-3e", "sensors[WindRAD].bands_or_frequency", "C-band 5.3 GHz and Ku-band 13.265 GHz",
       "C band 5.4 GHz, Ku band 13.256 GHz", NSMC_I + "WindRAD.html", q_w)
q_m3 = "| Satellite | FY-3F , FY-3H | Number of Channels | 25 | Spatial Resolution | 250m / 1000m | Swath Width | 2800km"
for s in ("fy-3f", "fy-3h"):
    contra(s, "sensors[MERSI-III].swath_km (and swath_km)", "2900", "2800 km", NSMC_I + "MERSI-3.html", q_m3)
contra("fy-3g", "sensors[MERSI-RM].swath_km", "2900", "about 1000 km",
       "http://www.nsmc.org.cn/nsmc/cn/instrument/MERSI-RM.html",
       "中分辨率光谱成像仪-降水型（MERSI-RM）是风云三号降水星配置的光学成像仪器，所有通道的星下点空间分辨率均达到500m，幅宽约1000km。")
q_mw = "MWRI-I is a conical scanning microwave imager at five frequencies with dual polarizations (10 channels)."
for s in ("fy-3a", "fy-3b", "fy-3c", "fy-3d"):
    contra(s, "sensors[MWRI].bands_or_frequency", "6 frequencies, 12 channels", "5 frequencies, 10 channels",
           NSMC_I + "MWRI-1.html", q_mw)
q_vr = "No. Channels | 10 | Spatial Resolution | 1.1km"
contra("fy-3a", "stopped", "2018-03-06", "end of service 2018-02-11", NSMC_S + "FY3A.html",
       "ECT | 09:05 desc ... End of service | 2018-02-11")
for s in ("fy-3e", "fy-3f", "fy-3h"):
    contra(s, "sensors[MWTS-III].swath_km", "2700", "2813 km on the FY-3F page",
           "https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html",
           "| MWTS-III | 微波温度计-III型 | Micro-Wave Temperature Sounder-III | 17 | 23.8~57GHz | 2813 | 23.8GHz：75km 31.8GHz：65km 50.3~57GHz：33km |")
    contra(s, "sensors[MWTS-III].swath_km", "2700", "2800 km on the FY-3H page",
           "https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", "| MWTS-III | 微波温度计-III型 | 17 | 33km | 2800 |")
for s, u, q in (("fy-3f", "https://www.nsmc.org.cn/nsmc/cn/satellite/FY3F.html",
                 "| MWHS-II | 微波湿度计-II型 | Micro-Wave Humidity Sounder-II | 15 | 89~190GHz | 2600 | 15km |"),
                ("fy-3h", "https://www.nsmc.org.cn/nsmc/cn/satellite/FY3H.html", "| MWHS-II | 微波湿度计-II型 | 15 | 15km | 2600 |")):
    contra(s, "sensors[MWHS-II].swath_km and resolution_m", "2700 km; 16,000 (183 GHz) / 32,000 (others)",
           "2600 km swath, 15 km footprint", u, q)
q_hs = "| No. Channels | 15 | Spatial Resolution | 16km (183GHz) / 32km (other) FY-3H: 15km | Swath Width | 2600km"
contra("fy-3d", "instrument and sensors (missing payloads)", "no WAI or IPM listed",
       "FY-3D also carries WAI-I and IPM-I", NSMC_S + "FY3D.html",
       "| WAI-I | Wide-field Auroral Imager-I | | IPM-I | Ionospheric PhotoMeter-I | | SEM | Space Environment Monitor")
contra("fy-3g", "instrument and sensors (missing payloads)", "PMR, MERSI-RM, MWRI-RM, GNOS-II only",
       "FY-3G also carries PMAI and HAOC", NSMC_S + "FY3G.html",
       "| PMAI | short-wave infrared Polarized Multi-Angle Imager | | HAOC | High Accuracy On-board Calibrator")

notes = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "part_notes.txt")).read().strip()

part = {
    "batch": "FY3",
    "satellites_owned": ["fy-3a", "fy-3b", "fy-3c", "fy-3d", "fy-3e", "fy-3f", "fy-3g", "fy-3h"],
    "instruments": R,
    "by_satellite": by_sat,
    "also_carries": also,
    "inventory_contradictions": C,
    "notes": notes,
}
with open(OUT, "w") as f:
    json.dump(part, f, ensure_ascii=False, indent=1)
print("wrote", OUT, len(R), "instruments", len(C), "contradictions")
