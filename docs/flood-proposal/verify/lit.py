"""Check each paper: the DOI's Crossref record must match the title words and year, and each quoted fragment
must appear in the abstract (Crossref, else OpenAlex). Usage: python3 lit.py"""
import html, json, re, subprocess, unicodedata, urllib.parse

def get(url):
    r = subprocess.run(["curl", "-s", "--max-time", "40", url], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}

def norm(s):
    s = unicodedata.normalize("NFKC", html.unescape(s or ""))
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-").replace("−", "-")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip().lower()

P = [
 ("NEARING24", "10.1038/s41586-024-07145-1", "global prediction of extreme floods", 2024, ["achieves reliability in predicting extreme riverine events in ungauged watersheds at up to a five-day lead time"]),
 ("KRATZERT19", "10.1029/2019WR026065", "toward improved predictions in ungauged basins", 2019, ["higher median nash-sutcliffe efficiencies across the 531 basins (0.69)"]),
 ("FRAME22", "10.5194/hess-26-3377-2022", "deep learning rainfall", 2022, ["remained relatively accurate in predicting extreme (high-return-period) events"]),
 ("MACLEOD21", "10.1016/j.wace.2021.100325", "verification of forecasts for extreme rainfall", 2021, ["significantly overconfident probabilities over myanmar"]),
 ("HARRIGAN20", "10.5194/essd-12-2043-2020", "glofas-era5 operational global river discharge reanalysis", 2020, []),
 ("BHANDARI23", "10.3390/w15030604", "data-driven rating curve", 2023, ["the rating curve has not been updated"]),
 ("BONAFILIA20", "10.1109/CVPRW50498.2020.00113", "sen1floods11", 2020, []),
 ("WAGNER26", "10.1016/j.rse.2025.115108", "global flood monitoring", 2026, ["typically delivers flood maps within five hours of image acquisition", "a significant percentage of floods may go undetected due to coverage gaps"]),
 ("SHEN19", "10.3390/rs11070879", "inundation extent mapping by synthetic aperture radar", 2019, ["not yet satisfactory, however, for the detection of beneath-vegetation flood mapping"]),
 ("RAMADHAN22", "10.3390/rs14051172", "evaluation of gpm imerg performance", 2022, ["the cc value was in the range of 0.39 to 0.44", "imerg generally overestimated rainfall"]),
 ("DASILVA21", "10.1029/2021EA001738", "validation of gpm imerg extreme precipitation", 2021, ["tends to overestimate above the 95th"]),
 ("ARYASTANA22", "10.1029/2022EA002382", "assessment of satellite precipitation data sets", 2022, ["the gsmap data set overestimated the gauge observations during peak rainfall"]),
 ("BRADSHAW07", "10.1111/j.1365-2486.2007.01446.x", "global evidence that deforestation amplifies flood risk", 2007, ["flood frequency is negatively correlated with the amount of remaining natural forest"]),
 ("VANDIJK09", "10.1111/j.1365-2486.2008.01708.x", "forest", 2009, ["population density alone already explains up to 83%"]),
 ("BATHURST20", "10.1002/hyp.13802", "forests and floods", 2020, ["forests do not mitigate large floods, whereas flood frequency comparisons have shown that forests mitigate frequencies over all magnitudes"]),
 ("TANSOO16", "10.1007/s10640-014-9834-4", "econometric evidence on forest ecosystem services", 2016, []),
 ("TARIGAN18", "10.5194/hess-22-581-2018", "minimum forest cover required", 2018, []),
 ("BLUM20", "10.1029/2019GL086480", "causal effect of impervious cover", 2020, ["a one percentage point increase in impervious basin cover causes a 3.3% increase in annual flood magnitude"]),
 ("HACKNEY20", "10.1038/s41893-019-0455-3", "river bank instability from unsustainable sand mining", 2020, []),
 ("HACKNEY21", "10.5194/esurf-9-1323-2021", "sand mining far outpaces natural supply", 2021, []),
 ("ALLEN18", "10.1126/science.aat0636", "global extent of rivers and streams", 2018, []),
 ("BOOTHROYD21", "10.1002/wat2.1496", "google earth engine in fluvial geomorphology", 2021, []),
 ("JANSSENS22", "10.1088/1748-9326/ac52ca", "rivers running green", 2022, ["mapped in sentinel-2 imagery with an accuracy of 91%"]),
 ("FU24", "10.1029/2023GL107652", "surface water and ocean topography mission", 2024, ["rivers wider than 100 m"]),
 ("ANDREADIS25", "10.1029/2024GL114185", "a first look at river discharge estimation from swot", 2025, ["median correlation is 0.73", "median bias is 50%"]),
 ("PAPPENBERGER15", "10.1016/j.envsci.2015.04.016", "monetary benefit of early flood warnings in europe", 2015, ["400 euro for every 1 euro invested"]),
 ("MERZ20", "10.1029/2020RG000704", "impact forecasting to support emergency management", 2020, ["these systems rarely provide impact estimates"]),
 ("HAPUARACHCHI11", "10.1002/hyp.8040", "a review of advances in flash flood forecasting", 2011, ["the largest source of uncertainty of flash flood forecasts remains unknown future precipitation"]),
 ("GEORGAKAKOS22", "10.1175/BAMS-D-20-0241.1", "flash flood guidance system implementation worldwide", 2022, ["more than 60 countries, serving nearly 3 billion people"]),
 ("MAQTAN22", "10.1007/s11069-022-05486-6", "scoping review of flash floods in malaysia", 2022, []),
 ("CHITWATKULSIRI23", "10.3390/w15010178", "real-time urban flood forecasting systems for southeast asia", 2023, []),
 ("HALLEGATTE12", "10.1596/1813-9450-6058", "cost effective solution to reduce disaster losses", 2012, []),
]
out = {}
for key, doi, words, year, frags in P:
    m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi)).get("message", {})
    title = norm(" ".join(m.get("title") or [""]))
    yr = None
    for f in ("published-print", "issued", "published-online"):
        if m.get(f, {}).get("date-parts"):
            yr = m[f]["date-parts"][0][0]; break
    ab = norm(m.get("abstract", ""))
    src = "crossref" if ab else ""
    missing = [fr for fr in frags if norm(fr) not in ab]
    if missing:
        oa = get("https://api.openalex.org/works/doi:" + doi)
        inv = oa.get("abstract_inverted_index") or {}
        if inv:
            pos = sorted((p, w) for w, ps in inv.items() for p in ps)
            ab2 = norm(" ".join(w for _, w in pos))
            missing = [fr for fr in missing if norm(fr) not in ab2]
            src = (src + "+openalex") if src else "openalex"
    ok_title = words in title
    first = (m.get("author") or [{}])[0].get("family", "?")
    print(f"{key:16s} title:{'ok' if ok_title else 'MISMATCH'} year:{yr}{'' if yr == year else ' (expected ' + str(year) + ')'} first:{first} abstract:{src or 'none'} quotes:{len(frags) - len(missing)}/{len(frags)}")
    for fr in missing:
        print("      NOT FOUND:", fr[:100])
    out[key] = {"doi": doi, "crossref": m}
json.dump({k: v["crossref"] for k, v in out.items()}, open("crossref_lit.json", "w"))
