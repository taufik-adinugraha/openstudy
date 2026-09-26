"""Sources record: every static layer this case reads, with its licence and citation (checked 2026-09-26).

Citation strings are written for readers (the technical page may show them). Download details (dates, bytes,
checksums) are written by static_layers.py to data/static/manifest.json.
"""

SOURCES = {
    "geoboundaries_idn_adm2": {
        "name": "geoBoundaries gbOpen, Indonesia, second-level districts (ADM2)",
        "url": "https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM2/",
        "licence": "CC BY 3.0 IGO",
        "cite": "Runfola et al. 2020, PLOS ONE 15(4):e0231866; boundaries from BPS-Statistics Indonesia, WFP and "
                "OCHA ROAP (2020)",
    },
    "ghsl_built_s_2020_3ss": {
        "name": "GHSL GHS-BUILT-S R2023A, built-up surface, epoch 2020, 3 arc-seconds (WGS84)",
        "url": "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
               "GHS_BUILT_S_E2020_GLOBE_R2023A_4326_3ss/V1-0/",
        "licence": "CC BY 4.0",
        "cite": "Pesaresi & Politis 2023, GHS-BUILT-S R2023A, European Commission Joint Research Centre, "
                "doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA",
    },
    "io_lulc": {
        "name": "Impact Observatory annual land use and land cover, 10 m, v02 (2017, 2020, 2023)",
        "url": "https://registry.opendata.aws/io-lulc/ (s3://io-10m-annual-lulc)",
        "licence": "CC BY 4.0",
        "cite": "Karra et al. 2021, IGARSS, doi:10.1109/IGARSS47720.2021.9553499; Impact Observatory, Microsoft and Esri",
    },
    "gedtm30": {
        "name": "Global Ensemble Digital Terrain Model 30 m (GEDTM30) v1.2",
        "url": "https://s3.opengeohub.org/global/dtm/v1.2/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif",
        "licence": "CC BY 4.0",
        "cite": "Ho et al. 2025, PeerJ 13:e19673, doi:10.7717/peerj.19673; data doi:10.5281/zenodo.18887460",
        "note": "Heights are metres above EGM2008, although the file carries a 0.1 scale factor.",
    },
    "open_buildings_temporal": {
        "name": "Google Open Buildings 2.5D Temporal v1 (building presence, fractional count and height, 2016-2023)",
        "url": "https://storage.googleapis.com/open-buildings-temporal-data/v1/",
        "licence": "CC BY 4.0 and ODbL v1.0 (the user's choice)",
        "cite": "Sirko et al. 2023, arXiv:2310.07833; Google Research Open Buildings",
    },
    "osm_industrial": {
        "name": "OpenStreetMap land use tagged industrial (landuse=industrial)",
        "url": "https://overpass-api.de/api/interpreter",
        "licence": "ODbL 1.0",
        "cite": "OpenStreetMap contributors, extracted through the Overpass API",
    },
    "worldpop_r2025a": {
        "name": "WorldPop Global2 R2025A, constrained population counts, 100 m, 2020",
        "url": "https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2020/",
        "licence": "CC BY 4.0",
        "cite": "WorldPop, University of Southampton, Global2 R2025A, doi:10.5258/SOTON/WP00839",
    },
    "natural_earth_10m": {
        "name": "Natural Earth 1:10m coastline and land polygons (v5.1)",
        "url": "https://naciscdn.org/naturalearth/10m/physical/",
        "licence": "Public domain",
        "cite": "Natural Earth, naturalearthdata.com",
    },
}
