"""Build parts/LAND2A.json (scratch helper for batch LAND2A)."""
import json
import os

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
OUT = os.path.join(SCR, "parts", "LAND2A.json")
READ = "2026-10-10"

INPE4 = "https://data.inpe.br/dados/cbers-4/"
INPE4A = "https://data.inpe.br/dados/cbers-4a/"
INPEAMZ = "https://data.inpe.br/dados/amazonia-1/"
CEOS = "https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID="
USGS4A = "https://pubs.usgs.gov/of/2021/1030/j/ofr20211030j.pdf"
USGSAMZ = "https://pubs.usgs.gov/of/2021/1030/n/ofr20211030n.pdf"
USGSCOMP = "https://pubs.usgs.gov/circ/1468/cir1468.pdf"
R2HB = "https://bhoonidhi.nrsc.gov.in/bhoonidhi_resources/help/docs/R2_data_user_handbook.pdf"
R1HB = "https://bhuvan.nrsc.gov.in/bhuvan/PDF/Resourcesat-1_Handbook.pdf"
ISRO2 = "https://www.isro.gov.in/RESOURCESAT_2.html"
ISRO2A = "https://www.isro.gov.in/RESOURCESAT_2A.html"
ISSDC = "https://www.issdc.gov.in/docs/others/ResourceSat.pdf"
USGS = "https://pubs.usgs.gov/publication/ofr20211030{}/full"
CBAS = "https://www.cbas.ac.cn/en/resources/sdgsat/"
CBASPRES = "https://sdgs.un.org/sites/default/files/2025-07/CBAS%20Presentation_Mr.%20Sun%20Zhongchang_CBAS.pdf"
GUO = ("https://sdgs.un.org/sites/default/files/2023-05/A51%20-%20Huadong%20Guo%20-%20Developing%20the%20SDG"
       "%20Satellites%20for%20Measuring%20and%20Evaluating%20Indicators%20of%20SDGs.pdf")
QI = "https://mdpi-res.com/d_attachment/remotesensing/remotesensing-14-06159/article_deploy/remotesensing-14-06159.pdf"
RDA = "https://www.rda.go.kr/board/board.do?mode=view&prgId=day_farmprmninfoEntry&dataNo=100000799088"


def src(url, publisher, kind, quote, via=None):
    s = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        s["via"] = via
    return s


P_INPE = "INPE (Brazil)"
P_CEOS = "CEOS EO Handbook (CEOS MIM database)"
P_USGS = "USGS EROS Cal/Val Center of Excellence"
P_USGSC = "USGS (JACIE Remote Sensing Satellite Compendium, Circular 1468)"
P_NRSC2 = "NRSC/ISRO (Resourcesat-2 Data Users' Handbook)"
P_NRSC1 = "NRSA/ISRO (IRS-P6 Data User's Handbook, on NRSC Bhuvan)"
P_ISRO = "ISRO"
P_CBAS = "CBAS (International Research Center of Big Data for SDGs)"

INPE4_TABLE = ("| | MUX | PAN | IRS | WFI ... | Resolução Espacial | 20 m | 5 m / 10 m | 40 m / 80 m (TIR) | 64 m "
               "| Largura da Faixa Imageada | 120 km | 60 km | 120 km | 866 km | Revisita | 26 dias | 52 dias | 26 dias | 5 dias")
INPE4A_TABLE = ("| | WPM | MUX | WFI ... | Resolução Espacial | 2 m e 8 m | 16 m | 55 m | Largura da Faixa Imageada "
                "| 92 km | 95 km | 684 km | Revisita | 31 dias | 31 dias | 5 dias")

instruments = []

# ---------------------------------------------------------------- CBERS MUX
instruments.append({
    "id": "cbers-mux", "acronym": "MUX", "name": "Multispectral Camera (MUXCam)",
    "satellites": ["cbers-4", "cbers-4a"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, water and cloud, in blue, green, red and near-infrared light.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.45, 0.89], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "four bands (blue, green, red, near-infrared), from 0.45 to 0.89 µm", "src": [2, 3, 6]},
    "ground_detail": {"best": 16, "typical": 20, "unit": "m", "text": "20 m on CBERS-4; 16 m on CBERS-4A",
                      "src": [0, 4]},
    "swath": {"km": 120, "text": "120 km on CBERS-4; 95 km on CBERS-4A", "src": [1, 4]},
    "revisit": {"text": "every 26 days on CBERS-4; every 31 days on CBERS-4A", "scope": "one satellite",
                "src": [1, 4]},
    "per_satellite": [
        {"satellites": ["cbers-4a"], "note": "On CBERS-4A the camera sees 16 m detail over a 95 km strip and "
                                             "returns every 31 days.", "src": [4]}],
    "infer": "Crop fields, forest clearing, rivers, reservoirs and towns across a region, in natural or "
             "false colour. Its detail shows field-sized change but not single buildings. Cloud blocks it.",
    "sources": [
        src(INPE4, P_INPE, "agency",
            "A câmera Multiespectral (Regular Multispectral Camera – MUX) produz imagens com resolução espacial de 20 "
            "metros e uma taxa de revisita de até 26 dias."),
        src(INPE4, P_INPE, "agency", INPE4_TABLE),
        src(CEOS + "818", P_CEOS, "ceos",
            "MUX (CBERS-4) Instrument ... Resolution 20 m [Best Resolution: 20m] Swath 120 km [Max Swath: 120 km] "
            "Accuracy Waveband 0.45 - 0.52 µm, 0.52 - 0.59 µm, 0.63 - 0.69 µm, 0.77 - 0.89 µm"),
        src(USGS4A, P_USGS, "agency",
            "is a medium-resolution land observation instrument consisting of four bands: blue, green, red, and near "
            "infrared (NIR)."),
        src(INPE4A, P_INPE, "agency", INPE4A_TABLE),
        src(INPE4A, P_INPE, "agency",
            "A câmera Multiespectral (Regular Multispectral Camera – MUX) produz imagens com resolução espacial de "
            "16,5 metros. O tempo de revisita das câmeras WPM e MUX é de 31 dias."),
        src(CEOS + "1731", P_CEOS, "ceos",
            "MUX (CBERS-4A) Instrument ... Resolution 16 m [Best Resolution: 16m] Swath 90 km [Max Swath: 90 km] "
            "Accuracy Waveband 0.45 - 0.52 µm, 0.52 - 0.59 µm, 0.63 - 0.69 µm, 0.77 - 0.89 µm"),
        src(USGS4A, P_USGS, "agency", "Sensor name is CBERS–4A multispectral camera; swath width is 90 kilometers"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "95 km on CBERS-4A", "src": [4]},
                                      {"text": "90 km on CBERS-4A", "src": [6, 7]}],
         "show": "95 km on CBERS-4A",
         "why": "INPE, which runs the camera and distributes its data, gives 95 km on its current data page; CEOS "
                "and the 2021 USGS characterisation report give 90 km."},
        {"field": "ground_detail", "values": [{"text": "16 m on CBERS-4A", "src": [4, 6]},
                                              {"text": "16,5 metres on CBERS-4A", "src": [5]}],
         "show": "16 m on CBERS-4A",
         "why": "INPE's own table, CEOS and USGS give 16 m; the 16,5 m appears only in the introductory paragraph of "
                "the same INPE page, and the distributed products are 16 m."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/mux"],
})

# ---------------------------------------------------------------- CBERS PAN
instruments.append({
    "id": "cbers-pan", "acronym": "PAN", "name": "Panchromatic and Multispectral Camera (PANMUX)",
    "satellites": ["cbers-4"],
    "type": "panchromatic and multispectral imager",
    "measures": "Sunlight reflected by land and water, as a sharp black-and-white image and in green, red and "
                "near-infrared light.",
    "spectrum": {"kind": "optical", "bands": None, "range": [0.51, 0.89], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "a panchromatic band (0.51 to 0.85 µm) and three colour bands: green, red and near-infrared, "
                         "from 0.52 to 0.89 µm", "src": [2, 3]},
    "ground_detail": {"best": 5, "typical": 10, "unit": "m", "text": "5 m panchromatic; 10 m in colour",
                      "src": [0, 2]},
    "swath": {"km": 60, "text": "60 km", "src": [1, 2]},
    "revisit": {"text": "every 52 days; it can also be pointed to the side", "scope": "one satellite",
                "src": [1, 2]},
    "per_satellite": [],
    "infer": "Detailed maps of towns, roads, field boundaries and land clearing, by merging the 5 m black-and-white "
             "image with the 10 m colour bands. Its narrow strip and long wait between views suit mapping more than "
             "tracking fast change. Cloud blocks it.",
    "sources": [
        src(INPE4, P_INPE, "agency",
            "A câmera Multiespectral e Pancromática de Ampla Varredura (Panchromatic and Multispectral Camera – PAN) "
            "produz imagens pancromáticas com 5 metros de resolução espacial e multiespectrais de 10 metros."),
        src(INPE4, P_INPE, "agency", INPE4_TABLE),
        src(CEOS + "867", P_CEOS, "ceos",
            "PAN (CBERS-4) Instrument ... Steerable viewing ... Resolution 5 m panchromatic and 10 m multispectral "
            "[Best Resolution: 5m] Swath 60 km [Max Swath: 60 km] Accuracy Waveband 0.52 - 0.59 µm, 0.63 - 0.69 µm, "
            "0.77 - 0.89 µm, 0.51 - 0.85 µm"),
        src(USGSCOMP, P_USGSC, "agency",
            "The PANMUX is a three-band visible and near-infrared and panchromatic camera designed by INPE."),
        src(USGSCOMP, P_USGSC, "agency", "Pan 0.510 0.620 0.730 5"),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "panchromatic band 0.51 to 0.85 µm", "src": [2]},
                                         {"text": "panchromatic band 0.510 to 0.730 µm", "src": [4]}],
         "show": "panchromatic band 0.51 to 0.85 µm",
         "why": "INPE's own camera table (0,51-0,85 µm, decimal commas) and CEOS agree on 0.51-0.85 µm; only the "
                "USGS compendium lists 0.73 µm as the upper edge."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- CBERS IRS
instruments.append({
    "id": "cbers-irs", "acronym": "IRS", "name": "Infrared Multispectral Scanner (IRMSS)",
    "satellites": ["cbers-4"],
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected in visible, near-infrared and shortwave-infrared light, and heat given off by "
                "the ground in the thermal infrared.",
    "spectrum": {"kind": "optical and infrared", "bands": None, "range": [0.5, 12.5], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "bands at 0.5 to 0.9 µm (visible and near-infrared), 1.55 to 1.75 and 2.08 to 2.35 µm "
                         "(shortwave infrared) and 10.4 to 12.5 µm (thermal infrared)", "src": [1]},
    "ground_detail": {"best": 40, "typical": 40, "unit": "m", "text": "40 m; 80 m in the thermal band",
                      "src": [0, 1, 2]},
    "swath": {"km": 120, "text": "120 km", "src": [0, 1]},
    "revisit": {"text": "every 26 days", "scope": "one satellite", "src": [0]},
    "per_satellite": [],
    "infer": "Patterns of land and water surface temperature from its thermal band, at coarser detail than its other "
             "bands. Its shortwave-infrared bands help tell bare soil, burnt ground and vegetation apart. Cloud "
             "blocks it.",
    "sources": [
        src(INPE4, P_INPE, "agency", INPE4_TABLE),
        src(CEOS + "866", P_CEOS, "ceos",
            "IRS Instrument ... Full Name Thermal and Multispectral Scanner ... Resolution PAN, SWIR: 40 m, TIR: 80 m "
            "[Best Resolution: 40m] Swath 120 km [Max Swath: 120 km] Accuracy Waveband 0.5 - 0.9 µm; 1.55 - 1.75 µm, "
            "2.08 - 2.35 µm; 10.4 - 12.5 µm"),
        src(USGSCOMP, P_USGSC, "agency",
            "This sensor on CBERS-4 offers an improvement in the spatial resolution with a ground sample distance of "
            "40 meters (m) in shortwave infrared and 80 m in thermal infrared."),
        src(USGSCOMP, P_USGSC, "agency", "NIR 0.770 0.830 0.890 40 SWIR 1 1.550 1.650 1.750 40"),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "first band 0.5 to 0.9 µm (panchromatic)", "src": [1]},
                                         {"text": "first band 0.770 to 0.890 µm (near-infrared)", "src": [3]}],
         "show": "first band 0.5 to 0.9 µm (panchromatic)",
         "why": "INPE's camera table (0,50-0,90 µm, Pan) and CEOS agree; the USGS compendium lists a near-infrared "
                "first band instead."},
    ],
    "unverified": [{"field": "spectrum.bands",
                    "why": "no source states the band count in words or digits; the bands are listed one by one"}],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- CBERS WFI
instruments.append({
    "id": "cbers-wfi", "acronym": "WFI", "name": "Wide Field Imager",
    "satellites": ["cbers-4", "cbers-4a"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, water and cloud across a very wide strip, in blue, green, red and "
                "near-infrared light.",
    "spectrum": {"kind": "optical", "bands": None, "range": [0.45, 0.89], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "blue, green, red and near-infrared bands, from 0.45 to 0.89 µm", "src": [2, 6]},
    "ground_detail": {"best": 55, "typical": 64, "unit": "m", "text": "64 m on CBERS-4; 55 m on CBERS-4A",
                      "src": [0, 3]},
    "swath": {"km": 866, "text": "866 km on CBERS-4; 684 km on CBERS-4A", "src": [1, 4]},
    "revisit": {"text": "within 5 days, for each satellite", "scope": "one satellite", "src": [0, 3]},
    "per_satellite": [
        {"satellites": ["cbers-4a"], "note": "On CBERS-4A the camera sees 55 m detail over a 684 km strip.",
         "src": [3, 4]}],
    "infer": "Large-area views of forest clearing, burn scars, crops and floods, often enough to catch change "
             "between cloudy spells. Its pixels show patterns across a region, not single fields. Cloud blocks it.",
    "sources": [
        src(INPE4, P_INPE, "agency",
            "A terceira câmera, Imageadora de Campo Largo (Wide Field Imaging Camera – WFI), produz imagens com "
            "resolução espacial de 64 metros com rápida revisita (até 5 dias)."),
        src(INPE4, P_INPE, "agency", INPE4_TABLE),
        src(CEOS + "817", P_CEOS, "ceos",
            "WFI (CBERS-4) Instrument ... Resolution 64 m Nadir [Best Resolution: 64m] Swath 866 km [Max Swath: "
            "866 km] Accuracy Waveband 0.45 - 0.52 µm, 0.52 - 0.59 µm, 0.63 - 0.69 µm; 0.77 - 0.89 µm"),
        src(INPE4A, P_INPE, "agency",
            "A terceira câmera, Imageadora de Campo Largo (Wide Field Imaging Camera – WFI), produz imagens com "
            "resolução espacial de 55 metros com rápida revisita (até 5 dias)."),
        src(INPE4A, P_INPE, "agency", INPE4A_TABLE),
        src(CEOS + "1732", P_CEOS, "ceos",
            "WFI (CBERS-4A) Instrument ... Resolution 55 m [Best Resolution: 55m] Swath 690 km [Max Swath: 690 km]"),
        src(CEOS + "1732", P_CEOS, "ceos",
            "Waveband 0.45 - 0.52 µm, 0.52 - 0.59 µm, 0.63 - 0.69 µm, 0.77 - 0.89 µm"),
        src(USGSCOMP, P_USGSC, "agency",
            "The WFI is a proven design by INPE flown on previous CBERS satellites. The sensor adds blue and green "
            "bands and an improved resolution of 64 m. The swath width is reduced to 690 kilometers, and the "
            "operational capability remains the same."),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "866 km on CBERS-4", "src": [1, 2]},
                                      {"text": "690 km on CBERS-4", "src": [7]}],
         "show": "866 km on CBERS-4",
         "why": "INPE's camera table and CEOS both give 866 km; the 690 km figure is in the USGS compendium only."},
        {"field": "swath", "values": [{"text": "684 km on CBERS-4A", "src": [4]},
                                      {"text": "690 km on CBERS-4A", "src": [5]}],
         "show": "684 km on CBERS-4A",
         "why": "INPE, which runs the camera, gives 684 km on its current data page; CEOS rounds to 690 km."},
    ],
    "unverified": [{"field": "spectrum.bands",
                    "why": "the four bands are listed one by one, but no source on the CBERS copies states the count"}],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- CBERS-4A WPM
instruments.append({
    "id": "cbers-wpm", "acronym": "WPM", "name": "Wide Swath Panchromatic and Multispectral Camera",
    "satellites": ["cbers-4a"],
    "type": "panchromatic and multispectral imager",
    "measures": "Sunlight reflected by land and water, as a sharp black-and-white image and in blue, green, red and "
                "near-infrared light.",
    "spectrum": {"kind": "optical", "bands": None, "range": [0.45, 0.9], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "four colour bands (blue, green, red, near-infrared, 0.45 to 0.89 µm) and a panchromatic band "
                         "(0.45 to 0.90 µm)", "src": [2, 3]},
    "ground_detail": {"best": 2, "typical": 8, "unit": "m", "text": "2 m panchromatic; 8 m in colour",
                      "src": [0, 2]},
    "swath": {"km": 92, "text": "92 km", "src": [1]},
    "revisit": {"text": "every 31 days", "scope": "one satellite", "src": [0, 1]},
    "per_satellite": [],
    "infer": "Detailed images of towns, roads, farms and land clearing, with 2 m detail when the black-and-white and "
             "colour images are merged. Its narrow strip and long wait between views suit mapping more than tracking "
             "fast change. Cloud blocks it.",
    "sources": [
        src(INPE4A, P_INPE, "agency",
            "A câmera Multiespectral e Pancromática de Ampla Varredura (Wide Swath Panchromatic and Multispectral – "
            "WPM) produz imagens pancromáticas com 2 metros de resolução espacial e multiespectrais de 8 metros. ... "
            "O tempo de revisita das câmeras WPM e MUX é de 31 dias."),
        src(INPE4A, P_INPE, "agency", INPE4A_TABLE),
        src(CEOS + "1733", P_CEOS, "ceos",
            "WPM Instrument ... Resolution 8 m multispectral, 2 m panchromatic [Best Resolution: 2m] Swath 90 km "
            "[Max Swath: 90 km] Accuracy Waveband 0.45 - 0.52 µm, 0.52 - 0.59 µm, 0.63 - 0.69 µm, 0.77 - 0.89 µm, "
            "0.45 - 0.90 µm"),
        src(USGSCOMP, P_USGSC, "agency",
            "The WPM is a four-band visible and near-infrared and panchromatic camera designed by INPE."),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "92 km", "src": [1]}, {"text": "90 km", "src": [2]}],
         "show": "92 km",
         "why": "INPE, which runs the camera, gives 92 km on its current data page; CEOS gives 90 km."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- Amazonia-1 WFI
instruments.append({
    "id": "amazonia-wfi", "acronym": "WFI", "name": "Wide Field Imager (Amazonia-1)",
    "satellites": ["amazonia-1"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, water and cloud across a very wide strip, in blue, green, red and "
                "near-infrared light.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.45, 0.89], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "four bands (blue, green, red, near-infrared), from 0.45 to 0.89 µm", "src": [2, 3]},
    "ground_detail": {"best": 64, "typical": 64, "unit": "m", "text": "64 m", "src": [0, 1, 2]},
    "swath": {"km": 850, "text": "850 km", "src": [1, 2]},
    "revisit": {"text": "within 5 days", "scope": "one satellite", "src": [0, 1]},
    "per_satellite": [],
    "infer": "Deforestation, burn scars and farm change across the Amazon and other large regions. Frequent views "
             "raise the chance of a cloud-free look, though cloud still blocks it. Its pixels show regional "
             "patterns, not single fields.",
    "sources": [
        src(INPEAMZ, P_INPE, "agency",
            "O Amazonia-1 é equipado com uma câmera, Imageadora de Campo Largo (Wide Field Imaging Camera – WFI), "
            "produz imagens com resolução espacial de 64 metros com rápida revisita (até 5 dias)."),
        src(INPEAMZ, P_INPE, "agency",
            "| Resolução Espacial | 64 m | Largura da Faixa Imageada | 850 km | Revisita | 5 dias | Quantização | "
            "10 bits"),
        src(USGSAMZ, P_USGS, "agency",
            "Amazônia-1 is a four-band imager with a 64-meter (m) pixel ground sample distance. Amazônia-1 was "
            "launched in February 2021 into a Sun-synchronous orbit of 752 kilometers with an inclination of 98.4 "
            "degrees and a swath width of 850 kilometers."),
        src(USGSAMZ, P_USGS, "agency",
            "Band 1—blue 0.45 0.52 10 64 Band 2—green 0.52 0.59 10 64 Band 3—red 0.63 0.69 10 64 Band 4—NIR 0.77 "
            "0.89 10 64"),
        src(CEOS + "1698", P_CEOS, "ceos",
            "WFI (Amazonia-1) Instrument ... Resolution VIS - NIR: 60 m [Best Resolution: 60m] Swath 740 km "
            "[Max Swath: 740 km] Accuracy Waveband VIS: 0.45 - 0.50 µm, 0.52 - 0.57 µm, 0.63 - 0.69 µm, NIR: 0.76 - "
            "0.90 µm"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "850 km", "src": [1, 2]}, {"text": "740 km", "src": [4]}],
         "show": "850 km",
         "why": "INPE, which built and runs the satellite, and the USGS characterisation of its images give 850 km; "
                "CEOS still lists 740 km."},
        {"field": "ground_detail", "values": [{"text": "64 m", "src": [1, 2]}, {"text": "60 m", "src": [4]}],
         "show": "64 m",
         "why": "INPE and USGS give 64 m; CEOS lists 60 m."},
        {"field": "spectrum", "values": [{"text": "0.45 to 0.89 µm", "src": [3]},
                                         {"text": "0.45 to 0.90 µm", "src": [4]}],
         "show": "0.45 to 0.89 µm",
         "why": "INPE's table (0,45-0,52 to 0,77-0,89 µm) and USGS agree; CEOS lists slightly different band edges "
                "(0.45-0.50, 0.52-0.57, 0.63-0.69, 0.76-0.90 µm)."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- LISS-4
instruments.append({
    "id": "liss-4", "acronym": "LISS-4", "name": "Linear Imaging Self Scanner IV",
    "satellites": ["resourcesat-1", "resourcesat-2", "resourcesat-2a"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land and water in green, red and near-infrared light, in fine detail.",
    "spectrum": {"kind": "optical", "bands": 3, "range": [0.52, 0.86], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "three bands: green (0.52 to 0.59 µm), red (0.62 to 0.68 µm) and near-infrared (0.77 to "
                         "0.86 µm)", "src": [0, 1]},
    "ground_detail": {"best": 5.8, "typical": 5.8, "unit": "m", "text": "5.8 m", "src": [0]},
    "swath": {"km": 70, "text": "70 km; a 23.5 km strip when all three bands were recorded on Resourcesat-1",
              "src": [0, 3]},
    "revisit": {"text": "it can be pointed up to 26° to either side to see a place every 5 days; its track "
                        "repeats every 24 days",
                "scope": "on request", "src": [2]},
    "per_satellite": [
        {"satellites": ["resourcesat-1"],
         "note": "On Resourcesat-1 the three-band image covered a 23.5 km strip; the full 70 km strip was one band "
                 "only.", "src": [3]},
        {"satellites": ["resourcesat-1"],
         "note": "Resourcesat-1 sent 7 of its 10 bits; Resourcesat-2 and 2A send full 10-bit data.", "src": [4, 5]},
    ],
    "infer": "Field-by-field maps of crops, orchards, roads and village boundaries. Because it can be pointed "
             "sideways, it can return to a flood or other disaster within days. Cloud blocks it.",
    "sources": [
        src(R2HB, P_NRSC2, "agency",
            "LISS-IV is a high resolution multi-spectral camera operating in three spectral bands (B2, B3, B4). "
            "LISS-IV provides a ground resolution of 5.8 m (at Nadir) and can be operated in either of the two "
            "modes. In the multi-spectral mode (Mx), a swath of 23.5 Km (selectable out of 70 Km total swath) is "
            "covered in three bands, or in 70 km swath with two of the bands into SSR and one in Real Time "
            "transmission."),
        src(R2HB, P_NRSC2, "agency",
            "5.8 at nadir B2 0.52 - 0.59 B3 0.62 - 0.68 B4 0.77 - 0.86 23.9 (MX mode) 70 (Mx mode using onboard "
            "memory) 70 (Mono mode)"),
        src(R2HB, P_NRSC2, "agency",
            "Repetevity Revisit 341 orbits / cycle (24 days) 5 days (LISS-IV Mono & AWiFS) ... The LISS-IV camera "
            "can be tilted up to ± 26° in the across track direction thereby providing a revisit period of 5 days."),
        src(R1HB, P_NRSC1, "agency",
            "In the multispectral mode, the LISS-IV sensor provides data corresponding to pre-selected 4096 "
            "contiguous pixels, corresponding to 23.5 Km swath. ... In Mono mode, the data of full 12K pixels of any "
            "one selected band, corresponding to a swath of 70 Km, can be transmitted."),
        src(R1HB, P_NRSC1, "agency",
            "10 bits selected 7 bits will be transmitted by the data handling system"),
        src(R2HB, P_NRSC2, "agency",
            "The new feature in Resourcesat-2 is that for LISS-III and LISS-4 data which is acquired with 10 bit "
            "resolution."),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "23.5 km for the three-band strip", "src": [0, 3]},
                                      {"text": "23.9 km for the three-band strip", "src": [1]}],
         "show": "23.5 km for the three-band strip",
         "why": "Both NRSC handbooks state 23.5 km in their text, and the Resourcesat-1 handbook's own specification "
                "table gives 23.5 km; 23.9 km appears only in the Resourcesat-2 handbook's table."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- LISS-3
instruments.append({
    "id": "liss-3", "acronym": "LISS-3", "name": "Linear Imaging Self Scanner III",
    "satellites": ["resourcesat-1", "resourcesat-2", "resourcesat-2a"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land and water in green, red, near-infrared and shortwave-infrared light.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.52, 1.7], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "four bands: green, red, near-infrared and shortwave infrared, from 0.52 to 1.70 µm",
                 "src": [0, 1]},
    "ground_detail": {"best": 23.5, "typical": 23.5, "unit": "m", "text": "23.5 m", "src": [0, 1, 3]},
    "swath": {"km": 141, "text": "141 km", "src": [1, 2]},
    "revisit": {"text": "every 24 days for one satellite; every 12 to 13 days with Resourcesat-2 and 2A together",
                "scope": "constellation", "src": [4, 6]},
    "per_satellite": [
        {"satellites": ["resourcesat-1"],
         "note": "Resourcesat-1 sent 7-bit data, its shortwave band cut down from 10 bits; the later satellites send "
                 "10-bit data.", "src": [5, 9]},
    ],
    "infer": "Crop types and crop area across districts and states, forest cover and the spread of water. Its "
             "shortwave-infrared band helps separate moist from dry soil and plants. Cloud blocks it.",
    "sources": [
        src(R2HB, P_NRSC2, "agency",
            "LISS-IV provides 5.8m resolution in three bands with 70Km swath, LISS-III provides 23.5m resolution in "
            "four bands with 140 Km swath"),
        src(R2HB, P_NRSC2, "agency",
            "23.5 B2 0.52 - 0.59 B3 0.62 - 0.68 B4 0.77 - 0.86 B5 1.55 - 1.70 141"),
        src(R2HB, P_NRSC2, "agency",
            "The swath of LISS-III is 141 Km in all the four bands."),
        src(R1HB, P_NRSC1, "agency",
            "The new feature in IRS-P6 LISS-III camera is the SWIR band (1.55 to 1.7 microns), which provides data "
            "with a spatial resolution of 23.5 m unlike in IRS-1C/1D (where the spatial resolution is 70.5 m)."),
        src(USGS.format("T"), P_USGS, "agency",
            "The camera has a swath width of 141 kilometers, which enables LISS–3 to provide a 24-day repeat "
            "capability."),
        src(R2HB, P_NRSC2, "agency",
            "The new feature in Resourcesat-2 is that for LISS-III and LISS-4 data which is acquired with 10 bit "
            "resolution."),
        src(ISSDC, "ISRO ISSDC (ResourceSat-2 and -2A mission summary)", "agency",
            "With Resourcesat-2 and Resourcesat-2A together in orbit, the revisit capability has improved to 2-3 "
            "days for AWiFS, 12-13 days for LISS-3 and 25-26 days for LISS-4."),
        src(CEOS + "934", P_CEOS, "ceos",
            "Resolution 23.5 m [Best Resolution: 23.5m] Swath 141 km [Max Swath: 141 km] ... Waveband VIS: Band 2: "
            "0.52 - 0.59 µm, Band 3: 0.62 - 0.68 µm, NIR: Band 4: 0.77 - 0.86 µm, SWIR: Band 5: 1.55 - 1.75 µm"),
        src(USGS.format("H"), P_USGS, "agency",
            "The Resourcesat-2 Linear Imaging Self Scanning-3 (LISS–3) sensor has a swath width of 140 kilometers"),
        src(R1HB, P_NRSC1, "agency",
            "7 bits SWIR band has 10 bit quantisation, selected 7 bits out of 10 bits will be transmitted by the "
            "data handling system"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "141 km", "src": [1, 2, 4, 7]}, {"text": "140 km", "src": [0, 8]}],
         "show": "141 km",
         "why": "NRSC's specification table and its coverage section give 141 km, as do CEOS and USGS's Resourcesat-2A "
                "text; 140 km appears in the handbook's summary paragraph and a USGS table note."},
        {"field": "spectrum", "values": [{"text": "shortwave band 1.55 to 1.70 µm", "src": [1]},
                                         {"text": "shortwave band 1.55 to 1.75 µm", "src": [7]}],
         "show": "shortwave band 1.55 to 1.70 µm",
         "why": "The NRSC handbook, which describes the camera's design, gives 1.55-1.70 µm; CEOS lists 1.75 µm."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- AWiFS
instruments.append({
    "id": "awifs", "acronym": "AWiFS", "name": "Advanced Wide Field Sensor",
    "satellites": ["resourcesat-1", "resourcesat-2", "resourcesat-2a"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land and water across a very wide strip, in green, red, near-infrared and "
                "shortwave-infrared light.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.52, 1.7], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "four bands: green, red, near-infrared and shortwave infrared, from 0.52 to 1.70 µm",
                 "src": [0, 1]},
    "ground_detail": {"best": 56, "typical": 56, "unit": "m",
                      "text": "56 m looking straight down; 70 m at the edges of the strip", "src": [1]},
    "swath": {"km": 740, "text": "740 km", "src": [1, 4]},
    "revisit": {"text": "every 5 days for one satellite; every 2 to 3 days with Resourcesat-2 and 2A together",
                "scope": "constellation", "src": [2, 3]},
    "per_satellite": [
        {"satellites": ["resourcesat-1"],
         "note": "Resourcesat-1 recorded 10-bit data; the later satellites record 12-bit data.", "src": [6, 8]},
    ],
    "infer": "Crop condition and crop area over whole states and countries, every few days through a growing "
             "season. Its pixels show regional patterns rather than single fields. Cloud blocks it, but frequent "
             "passes give more chances of a clear view.",
    "sources": [
        src(R2HB, P_NRSC2, "agency",
            "AWiFS operates in four spectral bands identical to LISSIII, providing a spatial resolution of 56 m and "
            "covering a swath of 737 Km."),
        src(R2HB, P_NRSC2, "agency",
            "56 at nadir , 70 m (at field edge) B2 0.52 - 0.59 B3 0.62 - 0.68 B4 0.77 - 0.86 B5 1.55 - 1.70 740"),
        src(R2HB, P_NRSC2, "agency",
            "Thus global coverage by AWiFS is still achieved in 5 days even with a reduced swath of 737 Km."),
        src(USGS.format("V"), P_USGS, "agency",
            "Resourcesat-2A was launched in 2016 on the Polar Satellite Launch Vehicle-C36; it is identical to "
            "Resourcesat-2, and together, they decrease imaging revisit time from 5 days to 2–3 days"),
        src(USGS.format("G"), P_USGS, "agency",
            "The Resourcesat-2 Advanced Wide Field Sensor (AWiFS) is a wide-angle medium-resolution camera "
            "consisting of four bands: green, red, near infrared, and shortwave infrared. The camera has a swath "
            "width of 740 kilometers, which enables AWiFS to provide a 5-day repeat capability."),
        src(CEOS + "460", P_CEOS, "ceos",
            "AWiFS Instrument ... Resolution 55 m [Best Resolution: 55m] Swath 740 km [Max Swath: 740 km]"),
        src(R2HB, P_NRSC2, "agency",
            "The AWiFS camera provides 12 bit radiometry through Multi Linear Gain (MLG) technique."),
        src(R1HB, P_NRSC1, "agency", "737 Km (combined) 370 Km each head"),
        src(R1HB, P_NRSC1, "agency",
            "The AWiFS camera provides enhanced capabilities compared to the WiFS camera on-board IRS-1C/1D, in "
            "terms of spatial resolution (56m Vs 188m), radiometric resolution (10 bits Vs 7 bits) and Spectral "
            "bands (4 Vs 2)"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "740 km", "src": [1, 4, 5]}, {"text": "737 km", "src": [0, 2, 7]}],
         "show": "740 km",
         "why": "NRSC's Resourcesat-2 specification table, USGS and CEOS give 740 km; NRSC's text and the "
                "Resourcesat-1 handbook give 737 km. The difference is under half a percent."},
        {"field": "ground_detail", "values": [{"text": "56 m", "src": [1]}, {"text": "55 m", "src": [5]}],
         "show": "56 m",
         "why": "Both NRSC handbooks give 56 m at nadir, as does ISRO's Resourcesat-2A page; CEOS lists 55 m."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- SDGSAT-1 TIS
CBAS_TABLE_TIS = ("Thermal Infrared Spectrometer | Swath Width | 300 km | Bands | 8~10.5 μm 10.3~11.3 μm 11.5~12.5 μm "
                  "| Spatial Resolution | 30 m")
CBAS_GLOBE = ("SDGSAT-1 flies in a sun-synchronous orbit at an altitude of 505 km and inclination angle of 97.5°, "
              "resulting in a spatial resolution of 30 m for the Thermal Infrared Spectrometer and 10 m for the "
              "Glimmer and Multispectral Imagers, which allows SDGSAT-1 to cover the globe in eleven days.")
instruments.append({
    "id": "sdgsat-tis", "acronym": "TIS", "name": "Thermal Infrared Spectrometer",
    "satellites": ["sdgsat-1"],
    "type": "thermal infrared imager",
    "measures": "Heat given off by land, water and towns, in three thermal-infrared bands, by day and by night.",
    "spectrum": {"kind": "infrared", "bands": 3, "range": [8, 12.5], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "three bands: 8 to 10.5, 10.3 to 11.3 and 11.5 to 12.5 µm", "src": [0, 2]},
    "ground_detail": {"best": 30, "typical": 30, "unit": "m", "text": "30 m", "src": [0, 1]},
    "swath": {"km": 300, "text": "300 km", "src": [0]},
    "revisit": {"text": "covers the whole globe in 11 days", "scope": "one satellite", "src": [1]},
    "per_satellite": [],
    "infer": "Surface temperature of cities, rivers, coasts and industrial sites, fine enough to pick out "
             "neighbourhoods and large factories. Warm water from power stations and urban heat islands show "
             "clearly. Cloud blocks it.",
    "sources": [
        src(CBAS, P_CBAS, "agency", CBAS_TABLE_TIS),
        src(CBAS, P_CBAS, "agency", CBAS_GLOBE),
        src(CBASPRES, "CBAS (presentation to UN DESA, July 2025)", "agency",
            "Thermal Infrared Spectrometer: 30m resolution with 3 bands"),
        src(GUO, "CBAS (Huadong Guo, director; UN SDG brief)", "agency",
            "The multi-mode capacity of SDGSAT-1 allows synergetic operation of its three sensors around the clock. "
            "This mode allows the thermal infrared spectrometer to work simultaneously with the multispectral imager "
            "during daylight monitoring, the glimmer imager during night-time monitoring, and the thermal infrared "
            "spectrometer operating day and night"),
        src(QI, "Qi et al. 2022, Remote Sensing 14, 6159 (doi:10.3390/rs14236159)", "paper",
            "The thermal infrared spectrometer (TIS) mainly collects three thermal infrared bands with a spatial "
            "resolution of 30 m"),
        src(QI, "Qi et al. 2022, Remote Sensing 14, 6159 (doi:10.3390/rs14236159)", "paper",
            "fine portrayal of human traces, offshore ecology, urban heat island effect, and polar environment"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- SDGSAT-1 glimmer imager
CBAS_TABLE_GIU = ("Glimmer/Multispectral Imager | Swath Width | 300 km | Bands ofGlimmer Imager | P: 444～910 nm "
                  "B: 424～526nm G: 506～612 nm R: 600～894 nm | Spatial Resolution ofGlimmer Imager | P:10 m, RGB: "
                  "40 m")
instruments.append({
    "id": "sdgsat-giu", "acronym": "GIU", "name": "Glimmer Imager (night-light imager)",
    "satellites": ["sdgsat-1"],
    "type": "night-light imager",
    "measures": "Faint light at night from towns, roads and other lit places, in a black-and-white band and in "
                "red, green and blue.",
    "spectrum": {"kind": "optical", "bands": None, "range": [424, 910], "unit": "nm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "a panchromatic band (444 to 910 nm) and blue (424 to 526 nm), green (506 to 612 nm) and "
                         "red (600 to 894 nm) bands", "src": [0]},
    "ground_detail": {"best": 10, "typical": 40, "unit": "m", "text": "10 m panchromatic; 40 m in colour",
                      "src": [0, 1]},
    "swath": {"km": 300, "text": "300 km", "src": [0]},
    "revisit": {"text": "covers the whole globe in 11 days", "scope": "one satellite", "src": [2]},
    "per_satellite": [],
    "infer": "Where places are lit at night and how brightly, down to streets and single large sites, and the "
             "colour of that light. People use it to map settlements and to estimate population and economic "
             "activity. Cloud blocks it.",
    "sources": [
        src(CBAS, P_CBAS, "agency", CBAS_TABLE_GIU),
        src(GUO, "CBAS (Huadong Guo, director; UN SDG brief)", "agency",
            "The glimmer imager in SDGSAT-1 is innovative in its design by adding color bands in addition to a "
            "panchromatic band, a feature not available in other spaceborne night-time light sensors. The spatial "
            "resolution of the color bands is 40 m, and that of the panchromatic band is 10 m. The glimmer imager "
            "will be useful for picking up low-light data for monitoring urban populations and human activity "
            "during nighttime"),
        src(CBAS, P_CBAS, "agency", CBAS_GLOBE),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.bands",
                    "why": "sources list a panchromatic band and red, green and blue bands but none states the total"}],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- SDGSAT-1 multispectral imager
instruments.append({
    "id": "sdgsat-mii", "acronym": "MII", "name": "Multispectral Imager",
    "satellites": ["sdgsat-1"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, coastal water and lakes, in seven colours from deep blue to "
                "near-infrared.",
    "spectrum": {"kind": "optical", "bands": 7, "range": [374, 911], "unit": "nm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "seven bands from 374 to 911 nm, including two deep-blue bands and a red-edge band",
                 "src": [0, 1, 2]},
    "ground_detail": {"best": 10, "typical": 10, "unit": "m", "text": "10 m", "src": [0, 1]},
    "swath": {"km": 300, "text": "300 km", "src": [3]},
    "revisit": {"text": "covers the whole globe in 11 days", "scope": "one satellite", "src": [4]},
    "per_satellite": [],
    "infer": "Water colour along coasts and in lakes, which shows sediment and algae, and plant growth on land "
             "through its red-edge band. Its detail resolves fields, ponds and city blocks. Cloud blocks it.",
    "sources": [
        src(CBAS, P_CBAS, "agency",
            "Bands ofMultispectral Imager | B1: 374 nm～427 nm B2: 410 nm～467 nm B3: 457 nm～529 nm B4: 510 nm～597 "
            "nm B5: 618 nm～696 nm B6: 744 nm～813 nm B7: 798 nm～911 nm | Spatial Resolution ofMultispectral Imager "
            "| 10 m"),
        src(QI, "Qi et al. 2022, Remote Sensing 14, 6159 (doi:10.3390/rs14236159)", "paper",
            "The multispectral imager (MSI) is one of its main optical payloads, containing a total of seven bands, "
            "mainly in 380~900 nm, with a spatial resolution of 10 m."),
        src(GUO, "CBAS (Huadong Guo, director; UN SDG brief)", "agency",
            "It is also equipped with two deep blue bands to detect water composition in a variety of water bodies, "
            "as well as a red edge band to monitor vegetation growth on land."),
        src(CBAS, P_CBAS, "agency", "Glimmer/Multispectral Imager | Swath Width | 300 km"),
        src(CBAS, P_CBAS, "agency", CBAS_GLOBE),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ---------------------------------------------------------------- CAS500-4 camera
instruments.append({
    "id": "cas500-4-camera", "acronym": "CAS500-4 camera", "name": "Compact Advanced Payload Wide Swath",
    "satellites": ["cas500-4"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by crops, forests and other land, in several visible and near-infrared colours.",
    "spectrum": {"kind": "optical", "bands": None, "range": [0.4, 0.88], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "visible to near-infrared light, 0.40 to 0.88 µm, in more than 5 bands", "src": [0]},
    "ground_detail": {"best": 5, "typical": 5, "unit": "m", "text": "5 m", "src": [0, 1]},
    "swath": {"km": 120, "text": "120 km", "src": [0, 1]},
    "revisit": {"text": "all of South Korea within 3 days", "scope": "one satellite", "src": [1]},
    "per_satellite": [],
    "infer": "Crop growth, crop area and forest condition across South Korea, refreshed every few days. Its detail "
             "resolves single fields. Cloud blocks it.",
    "sources": [
        src(CEOS + "1991", P_CEOS, "ceos",
            "Compact Advanced Payload Wide Swath (CAS500-4) Instrument ... Resolution 5m Swath 120km Accuracy Waveband "
            "VIS - NIR: 0.40 - 0.88 µm (more than 5 channels)"),
        src(RDA, "Rural Development Administration (RDA), Korea", "agency",
            "농림위성은 120km 관측 폭, 5m 해상도로 지구 표면을 관측해 전국을 3일이면 촬영할 수 있다."),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.bands",
                    "why": "CEOS gives 'more than 5 channels'; no KARI or RDA source read gives the exact count or "
                           "the band edges"}],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/satellites/view/cas_500_4"],
})

NOTES = (
    "1) WebSearch budget for the session ran out mid-batch; the rest was done by fetching known agency URLs. "
    "Band counts left unverified (cbers-irs, cbers-wfi, sdgsat-giu, cas500-4-camera) might be closed by a further "
    "search (KARI/RDA/NIFoS pages for CAS500-4; a CIOMP glimmer-imager paper for SDGSAT-1). "
    "2) www.cbers.inpe.br fails certificate checks, so all INPE quotes come from data.inpe.br (Portuguese). Its "
    "decimal commas (0,45) cannot be matched as numbers, so band edges are cited from CEOS/USGS, which agree with "
    "INPE's table except where a disagreement is recorded. "
    "3) ISRO's RESOURCESAT_2 and RESOURCESAT_2A pages put all text inside an unclosed <head>, so page_text.py "
    "reads nothing. Read through WebFetch, they agree with the NRSC handbooks (2A: LISS-4 5.8 m, steerable +/-26 "
    "deg, five-day revisit; LISS-3 23.5 m; AWiFS 56 m; RS-2: 7 to 10 bits for LISS-3/4, 10 to 12 bits for AWiFS, "
    "LISS-4 multispectral swath 23 to 70 km, AIS payload), so the records cite the handbooks instead. "
    "4) The ISSDC PDF (issdc.gov.in/docs/others/ResourceSat.pdf) is hosted by ISRO but its text reads like an "
    "eoPortal article; it is cited as 'agency' only for the LISS-3 12-13 day two-satellite revisit. Treat it as a "
    "pointer if that is too generous; LISS-3 revisit would then fall back to 24 days (USGS). The same passage says "
    "25-26 days for LISS-4, which looks wrong (a single satellite repeats in 24 days), so it is not used. "
    "5) CBERS-4 IRS: INPE's page table still lists IRS, but its text says the satellite 'é equipado com três "
    "câmeras imageadoras' (PAN, MUX, WFI) and INPE's STAC has no IRS collection; whether IRS still delivers data is "
    "unknown. "
    "6) Resourcesat-2 AWiFS: Bhoonidhi lists no 56 m data for Resourcesat-2 (inventory status note); no source "
    "read says whether its AWiFS still works. "
    "7) USGS's Resourcesat-2A LISS-4 report says 'a swath width of 74 kilometers in panchromatic' in its text but "
    "70 km in its own table; not used. "
    "8) CBERS-4A MUX: INPE's text says 16,5 m, its table and products 16 m (recorded as a disagreement)."
)

part = {
    "batch": "LAND2A",
    "satellites_owned": ["cbers-4", "cbers-4a", "amazonia-1", "resourcesat-1", "resourcesat-2", "resourcesat-2a",
                         "sdgsat-1", "cas500-4"],
    "instruments": instruments,
    "by_satellite": {
        "cbers-4": ["cbers-wfi", "cbers-mux", "cbers-pan", "cbers-irs"],
        "cbers-4a": ["cbers-wpm", "cbers-wfi", "cbers-mux"],
        "amazonia-1": ["amazonia-wfi"],
        "resourcesat-1": ["liss-4", "liss-3", "awifs"],
        "resourcesat-2": ["liss-4", "liss-3", "awifs"],
        "resourcesat-2a": ["liss-4", "liss-3", "awifs"],
        "sdgsat-1": ["sdgsat-tis", "sdgsat-giu", "sdgsat-mii"],
        "cas500-4": ["cas500-4-camera"],
    },
    "also_carries": {
        "cbers-4": ["DCS data-collection transponder (relays readings from ground data platforms)"],
        "resourcesat-2": ["AIS ship-tracking receiver (experimental, from COMDEV, Canada)"],
    },
    "inventory_contradictions": [
        {"satellite": "resourcesat-1", "field": "sensors (LISS-4 swath_km)", "inventory_says": "23.9",
         "source_says": "23.5 km in three-band (multispectral) mode; 70 km in one-band (mono) mode",
         "url": R1HB, "quote": "23.5 Km (multispectral mode) 70 Km (Mono mode)"},
        {"satellite": "cas500-4", "field": "instrument / sensors (band count)",
         "inventory_says": "optical camera with 5 spectral bands including red edge",
         "source_says": "more than 5 channels between 0.40 and 0.88 µm (exact count and red-edge band not given)",
         "url": CEOS + "1991",
         "quote": "Waveband VIS - NIR: 0.40 - 0.88 µm (more than 5 channels)"},
    ],
    "notes": NOTES,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(part, f, ensure_ascii=False, indent=1)
print("wrote", OUT)
