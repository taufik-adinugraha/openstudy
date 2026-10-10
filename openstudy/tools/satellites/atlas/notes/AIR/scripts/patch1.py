import json, os
SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
p = os.path.join(SCR, "parts", "AIR.json")
d = json.load(open(p))
R = {r["id"]: r for r in d["instruments"]}
t = R["tropomi"]
t["measures"] = "Sunlight scattered back by the air, clouds and ground, split into many narrow wavelengths from ultraviolet to shortwave infrared, so that each gas can be told apart by the light it absorbs."
t["infer"] = ("Daily maps of nitrogen dioxide, sulphur dioxide, carbon monoxide, formaldehyde, ozone and aerosol (smoke and dust), "
              "showing pollution from traffic and industry, fires and volcanic eruptions. Global methane maps show where this strong greenhouse gas builds up. "
              "Cloud hides the air beneath it, and pixels several kilometres wide show regions and large sources rather than single chimneys.")
t["sources"].append({"url": "https://sentiwiki.copernicus.eu/web/s5p-applications", "publisher": "ESA / Copernicus (SentiWiki)", "kind": "agency",
    "quote": "natural causes such as vegetation, fires, volcanic eruptions, alongside human activities like traffic and industrial productions can have a significant impact to the molecules and chemical reactions in the atmosphere. ... TROPOMI multispectral imaging spectrometer does measure other greenhouse gases such as methane (CH4) a potent greenhouse gas, trapping about 30 times more heat per mass unit than carbon dioxide.",
    "read": "2026-10-10"})
m = R["mls"]
m["infer"] = ("How the ozone layer and the chlorine and bromine gases that destroy it change, including the large ozone losses over the Antarctic and Arctic. "
              "Water vapour and cloud ice high in the atmosphere, carbon monoxide carried long distances by polluted air, and sulphur dioxide from volcanoes. "
              "It works through ice cloud and haze, but its profiles are hundreds of kilometres long and do not map the ground.")
m["sources"].append({"url": "https://mls.jpl.nasa.gov/eos-aura-mls/", "publisher": "NASA JPL (Aura MLS team)", "kind": "agency",
    "quote": "provide key information on polar processes that can lead to large ozone losses in the Antarctic and Arctic. ... The volcanic SO2 measurements help diagnose the effects of volcanoes on the ozone layer ... CO is an excellent tracer of pollution transport.",
    "read": "2026-10-10"})
d["also_carries"] = {
    "aura": ["HIRDLS high-resolution dynamics limb sounder (no longer working)", "TES tropospheric emission spectrometer (no longer working)"],
    "scisat": ["two small imagers inside ACE-FTS (0.525 and 1.02 µm) that watch the Sun's disk for cloud and aerosol"],
    "microcarb": ["a cloud imager that picks out cloud-free scenes for the spectrometer"]
}
tmp = p + ".tmp"
json.dump(d, open(tmp, "w"), indent=2, ensure_ascii=False)
os.replace(tmp, p)
print("ok")
