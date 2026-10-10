# Builds models.json and models.md for the satellite atlas 3D-model survey.
# usage: python3 -I build_models.py <inventory.json> <work_dir> <models_root> <agency_records.json> <out_dir>
import json, os, sys, hashlib, datetime, collections

inv_path, work, models_root, agency_path, out_dir = sys.argv[1:6]
inv = json.load(open(inv_path))
insp = {}
for f in ('inspect_nasa.json', 'inspect_eyes.json', 'inspect_goesr.json'):
    for k, v in json.load(open(os.path.join(work, f))).items():
        insp[os.path.abspath(k)] = v
eyes_dl = json.load(open(os.path.join(work, 'eyes_dl.json')))
agency = json.load(open(agency_path))  # licences, sources and records from the ESA and Asia/other surveys

TODAY = '2026-10-10'
SCR = models_root

# ---------------------------------------------------------------- licences
NASA_GUIDE_URL = 'https://www.nasa.gov/nasa-brand-center/images-and-media/'
LICENCES = {
    'nasa': {
        'name': 'NASA Images and Media Usage Guidelines (NASA content, not subject to copyright in the US)',
        'url': NASA_GUIDE_URL,
        'quote': [
            'NASA content – images, audio, video, and media files used in the rendition of 3-dimensional models, such as texture maps and polygon data in any format – generally are not subject to copyright in the United States. You may use this material for educational or informational purposes, including photo collections, textbooks, public exhibits, computer graphical simulations and Internet Web pages. This general permission extends to personal Web pages.',
            'News outlets, schools, and text-book authors may use NASA content without needing explicit permission, subject to compliance with these guidelines. NASA content used in a factual manner that does not imply endorsement may be used without needing explicit permission. NASA should be acknowledged as the source of the material.',
            'The NASA Insignia, Logotype, identifiers, and imagery are not in the public domain.',
        ],
        'hub_quote': 'NASA 3D Resources (https://science.nasa.gov/3d-resources/): "All of these assets are free to download and use. They are also mirrored on GitHub. Refer to the NASA Images and Media Usage Guidelines." GitHub README (https://github.com/nasa/NASA-3D-Resources): "These assets are free and without copyright."',
        'rules': 'Credit NASA; use factually; do not imply NASA endorsement; do not use the NASA insignia/logotype as our own branding.',
        'checked': TODAY,
    },
    'nasa_eyes': {
        'name': 'Not stated for the model files (NASA\'s Eyes on the Earth web asset, made by the NASA/JPL Eyes team)',
        'url': 'https://eyes.nasa.gov/apps/earth/',
        'quote': [
            'No model-specific terms found: the files are loaded by the Eyes app from https://eyes.nasa.gov/assets/static/models/ and are not offered as downloads; the Eyes FAQ (https://science.nasa.gov/eyes/faq/) says nothing about reuse.',
            'Likely covered by NASA\'s media guidelines, which explicitly include "files used in the rendition of 3-dimensional models, such as texture maps and polygon data in any format" (' + NASA_GUIDE_URL + '); the same NASA/JPL artists\' models (Kumanchik, Lopez, Garcia) are published in NASA 3D Resources, one of them (Aquarius (B)) credited "NASA/JPL/Eyes on the Solar System".',
            'JPL Image Use Policy (https://www.jpl.nasa.gov/jpl-image-use-policy) covers "images and video on JPL public web sites", not 3D models: "Unless otherwise noted, images and video on JPL public web sites (public sites ending with a jpl.nasa.gov address) may be used for any purpose without prior permission". Credit there: "Courtesy NASA/JPL-Caltech."',
        ],
        'rules': 'Ask before use: request confirmation (or publication in NASA 3D Resources) from the NASA 3D Resources team, arc-special-proj@lists.nasa.gov (address given in the GitHub README).',
        'contact': 'arc-special-proj@lists.nasa.gov (NASA 3D Resources team, NASA Ames); Eyes team via https://science.nasa.gov/eyes/',
        'checked': TODAY,
    },
}
LICENCES.update(agency.get('licences', {}))

# ---------------------------------------------------------------- model sources (NASA side, verified here)
GH = 'https://github.com/nasa/NASA-3D-Resources/tree/master/3D%20Models/'
RAW = 'https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/'
SCI = 'https://science.nasa.gov/3d-resources/'
EYES = 'https://eyes.nasa.gov/assets/static/models/'

def q(s):
    import urllib.parse
    return urllib.parse.quote(s)

def nasa3d(key, folder, fname, page_slug, source_credit, updated, kind='3D Models', note=None):
    local_dir = os.path.join(SCR, 'nasa3d_' + key)
    path = os.path.join(local_dir, fname)
    i = insp.get(path, {})
    return {
        'key': key, 'provider': 'NASA 3D Resources', 'page_url': SCI + page_slug + '/',
        'download_url': RAW + q(f'{kind}/{folder}/{fname}'), 'repo_url': GH.replace('3D%20Models', q(kind)) + q(folder),
        'format': 'STL' if fname.endswith('.stl') else 'GLB', 'files': [{'name': fname, 'bytes': i.get('bytes'), 'sha256': i.get('sha256')}],
        'bytes': i.get('bytes'), 'local': path, 'inspect': i, 'licence': 'nasa',
        'credit': (f'3D model: {source_credit}, NASA 3D Resources' if source_credit.startswith('NASA/') else '3D model: NASA, NASA 3D Resources'),
        'source_credit': source_credit, 'page_date': updated, 'note': note,
    }

def eyes(key, sc_dir, fname, label):
    d = eyes_dl['eyes_' + key]
    path = os.path.join(SCR, 'eyes_' + key, fname)
    i = insp.get(path, {})
    return {
        'key': 'eyes_' + key, 'provider': "NASA's Eyes on the Earth (web asset)", 'page_url': 'https://eyes.nasa.gov/apps/earth/',
        'download_url': EYES + f'{sc_dir}/{fname}', 'format': 'glTF (+ .bin + textures)',
        'files': [{'name': f[0], 'bytes': f[1], 'sha256': f[2]} for f in d['files']], 'bytes': d['total_bytes'],
        'local': os.path.join(SCR, 'eyes_' + key), 'inspect': i, 'licence': 'nasa_eyes',
        'credit': '3D model: NASA/JPL-Caltech (NASA\'s Eyes) — only once use is confirmed',
        'eyes_label': label,
    }

S = {}
def add(m): S[m['key']] = m; return m

add(nasa3d('aqua-a', 'Aqua (A)', 'Aqua (A).glb', 'aqua-a', 'NASA/Kevin K. Lane', '2025-03-21', note='The science.nasa.gov page\'s download button links to Aquarius (A).glb by mistake; use the GitHub file.'))
add(nasa3d('aqua-b', 'Aqua (B)', 'Aqua (B).glb', 'aqua-b', 'NASA/Brian E. Kumanchik; NASA/Christian A. Lopez', '2025-03-21'))
add(nasa3d('aqua-c', 'Aqua (C)', 'Aqua (C).glb', 'aqua-c', 'NASA/Christopher R. Meaney', '2025-03-21', note='Materials are named per instrument (AIRS, AMSR-E, AMSU, ...), so instruments can be highlighted.'))
add(nasa3d('aquarius-a', 'Aquarius (A)', 'Aquarius (A).glb', 'aquarius-a', 'NASA/Christopher R. Meaney', '2025-03-25'))
add(nasa3d('aquarius-b', 'Aquarius (B)', 'Aquarius (B) (unfurled).glb', 'aquarius-b', 'NASA/JPL/Eyes on the Solar System', '2025-03-25', note='Also a "compact" variant (3.62 MB).'))
add(nasa3d('aura-a', 'Aura (A)', 'Aura (A).glb', 'aura-a', 'NASA/Ames Research Center', '2025-03-25'))
add(nasa3d('aura-b', 'Aura (B)', 'Aura (B).glb', 'aura-b', 'NASA/Brian E. Kumanchik; NASA/Christian A. Lopez', '2025-03-25'))
add(nasa3d('aura-c', 'Aura (C)', 'Aura (C).glb', 'aura-c', 'NASA/Christopher M. Garcia', '2025-03-25'))
add(nasa3d('aura-d', 'Aura (D)', 'Aura (D).glb', 'aura-d', 'NASA/Christopher R. Meaney', '2025-03-25'))
add(nasa3d('cloud-aerosol-lidar-and-infrared-pathfinder-satellite-calipso', 'Cloud-Aerosol Lidar and Infrared Pathfinder Satellite (CALIPSO)', 'Cloud-Aerosol Lidar and Infrared Pathfinder Satellite (CALIPSO).glb', 'cloud-aerosol-lidar-and-infrared-pathfinder-satellite-calipso', 'NASA/Christopher M. Garcia', '2025-03-25'))
add(nasa3d('cloudsat-a', 'CloudSat (A)', 'CloudSat (A).glb', 'cloudsat-a', 'NASA/Matthew J. Garcia', '2025-03-25'))
add(nasa3d('cloudsat-b', 'CloudSat (B)', 'CloudSat (B).glb', 'cloudsat-b', 'NASA/Christopher R. Meaney', '2025-03-25'))
add(nasa3d('cloudsat-c', 'CloudSat (C)', 'CloudSat (C).glb', 'cloudsat-c', 'NASA/Kevin K. Lane', '2025-03-25'))
add(nasa3d('cyclone-global-navigation-satellite-system-cygnss', 'Cyclone Global Navigation Satellite System (CYGNSS)', 'Cyclone Global Navigation Satellite System (CYGNSS).glb', 'cyclone-global-navigation-satellite-system-cygnss', 'NASA (no individual credit on the page)', '2025-03-26'))
add(nasa3d('deep-space-climate-observatory-dscovr-triana', 'Deep Space Climate Observatory (DSCOVR) (Triana)', 'Deep Space Climate Observatory (DSCOVR) (Triana).glb', 'deep-space-climate-observatory-dscovr-triana', 'NASA (no individual credit on the page)', '2025-03-26'))
add(nasa3d('earth-observing-1-eo-1', 'Earth Observing-1 (EO-1)', 'Earth Observing-1 (EO-1).glb', 'earth-observing-1-eo-1', 'NASA/Christian A. Lopez; NASA/Christopher M. Garcia', '2025-03-26'))
add(nasa3d('geostationary-operational-environmental-satellites', 'Geostationary Operational Environmental Satellites', 'Geostationary Operational Environmental Satellites.glb', 'geostationary-operational-environmental-satellites', 'NASA/Christopher R. Meaney', '2025-03-27', note='An earlier-generation GOES (single solar wing, long magnetometer boom; materials named "Goes2-..."); NASA does not say which series. Not the GOES-R series.'))
add(nasa3d('global-precipitation-measurement', 'Global Precipitation Measurement', 'Global Precipitation Measurement.glb', 'global-precipitation-measurement', 'NASA/Christopher R. Meaney', '2025-03-27'))
add(nasa3d('gravity-recovery-and-climate-experiment-grace-a', 'Gravity Recovery and Climate Experiment (GRACE) (A)', 'Gravity Recovery and Climate Experiment (GRACE) (A).glb', 'gravity-recovery-and-climate-experiment-grace-a', 'NASA/Brian E. Kumanchik; NASA/Christian A. Lopez', '2025-03-27', note='Very simple (3.5k triangles, untextured).'))
add(nasa3d('gravity-recovery-and-climate-experiment-grace-b', 'Gravity Recovery and Climate Experiment (GRACE) (B)', 'Gravity Recovery and Climate Experiment (GRACE) (B).glb', 'gravity-recovery-and-climate-experiment-grace-b', 'NASA/Christopher M. Garcia', '2025-03-27'))
add(nasa3d('ice-clouds-and-land-elevation-satellite-icesat-a', 'Ice, Clouds, and Land Elevation Satellite (ICESat) (A)', 'Ice, Clouds, and Land Elevation Satellite (ICESat) (A).glb', 'ice-clouds-and-land-elevation-satellite-icesat-a', 'NASA/Ames Research Center', '2025-03-31'))
add(nasa3d('ice-clouds-and-land-elevation-satellite-icesat-b', 'Ice, Clouds, and Land Elevation Satellite (ICESat) (B)', 'Ice, Clouds, and Land Elevation Satellite (ICESat) (B).glb', 'ice-clouds-and-land-elevation-satellite-icesat-b', 'NASA/Christopher M. Garcia', '2025-04-03'))
add(nasa3d('ice-clouds-and-land-elevation-satellite-2-icesat-2-a', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (A)', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (A).glb', 'ice-clouds-and-land-elevation-satellite-2-icesat-2-a', 'NASA/Christopher R. Meaney', '2025-04-03'))
add(nasa3d('ice-clouds-and-land-elevation-satellite-2-icesat-2-b', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (B)', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (B).glb', 'ice-clouds-and-land-elevation-satellite-2-icesat-2-b', 'NASA/Brian E. Kumanchik', '2025-04-03'))
add(nasa3d('ice-clouds-and-land-elevation-satellite-2-icesat-2-c', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (C)', 'Ice, Clouds, and Land Elevation Satellite-2 (ICESat-2) (C).glb', 'ice-clouds-and-land-elevation-satellite-2-icesat-2-c', 'NASA/Christopher R. Meaney', '2025-04-03'))
add(nasa3d('international-space-station-iss-a', 'International Space Station (ISS) (A)', 'International Space Station (ISS) (A).glb', 'international-space-station-iss-a', 'NASA/Ames Research Center', '2025-04-07'))
add(nasa3d('international-space-station-iss-b', 'International Space Station (ISS) (B)', 'International Space Station (ISS) (B).glb', 'international-space-station-iss-b', 'NASA/Michael D. Carbajal', '2025-04-07', note='Untextured; an older Maya-made station model (material names such as "soyuz_blinn"), configuration not checked against today\'s ISS; the hosted instruments are not modelled.'))
add(nasa3d('jason-1', 'Jason 1', 'Jason 1.glb', 'jason-1', 'NASA/Christian A. Lopez', '2025-04-07'))
add(nasa3d('jason-continuity-of-service-sentinel-6', 'Jason Continuity of Service (Sentinel-6)', 'Jason Continuity of Service (Sentinel-6).glb', 'jason-continuity-of-service-sentinel-6', 'NASA/Matthew J. Garcia', '2025-04-07'))
add(nasa3d('landsat-4-and-5', 'Landsat 4 and 5', 'Landsat 4 and 5.glb', 'landsat-4-and-5', 'NASA/Ross K. Walter', '2025-05-27'))
add(nasa3d('landsat-7', 'Landsat 7', 'Landsat 7.glb', 'landsat-7', 'NASA/Christopher M. Garcia', '2025-04-07'))
add(nasa3d('landsat-8', 'Landsat 8', 'Landsat 8.glb', 'landsat-8', 'NASA/Christopher R. Meaney', '2025-04-07'))
add(nasa3d('landsat-9-print', 'Landsat 9', 'Landsat 9.stl', 'landsat-9', 'NASA (no individual credit on the page)', '2025-05-01', kind='3D Printing', note='3D-printing model: three parts (solar array, left and right halves of the spacecraft); geometry only, no materials or textures.'))
add(nasa3d('ocean-surface-topography-mission-ostm-jason-2', 'Ocean Surface Topography Mission (OSTM Jason-2)', 'Ocean Surface Topography Mission (OSTM Jason-2).glb', 'ocean-surface-topography-mission-ostm-jason-2', 'NASA/Kevin K. Lane', '2025-04-11'))
add(nasa3d('orbiting-carbon-observatory-oco-2', 'Orbiting Carbon Observatory (OCO) 2', 'Orbiting Carbon Observatory (OCO) 2.glb', 'orbiting-carbon-observatory-oco-2', 'NASA/Christopher R. Meaney', '2025-04-11'))
add(nasa3d('polar-operational-environmental-satellite-poes', 'Polar Operational Environmental Satellite (POES)', 'Polar Operational Environmental Satellite (POES).glb', 'polar-operational-environmental-satellite-poes', 'NASA/Christopher R. Meaney', '2025-04-14', note='A generic NOAA POES (Advanced TIROS-N bus); NASA does not say which spacecraft.'))
add(nasa3d('quick-scatterometer-quikscat', 'Quick Scatterometer (QuikSCAT)', 'Quick Scatterometer (QuikSCAT).glb', 'quick-scatterometer-quikscat', 'NASA/Kevin K. Lane', '2025-04-14'))
add(nasa3d('radar-satellite-1-radarsat-1', 'Radar Satellite-1 (RADARSAT-1)', 'Radar Satellite-1 (RADARSAT-1).glb', 'radar-satellite-1-radarsat-1', 'NASA/Christopher R. Meaney', '2025-04-14'))
add(nasa3d('solar-radiation-and-climate-experiment-sorce', 'Solar Radiation and Climate Experiment (SORCE)', 'Solar Radiation and Climate Experiment (SORCE).glb', 'solar-radiation-and-climate-experiment-sorce', 'NASA (credit not checked: the science.nasa.gov page for SORCE returned 404 on 2026-10-10; GitHub copy used)', None))
add(nasa3d('space-systems-loral-ssl-1300', 'Space Systems Loral (SSL-1300)', 'Space Systems Loral (SSL-1300).glb', 'space-systems-loral-ssl-1300', 'NASA/Christopher R. Meaney', '2025-04-15', note='A generic SS/L 1300 communications satellite, not Intelsat 40E; no TEMPO instrument.'))
add(nasa3d('suomi-national-polar-orbiting-partnership-suomi-npp', 'Suomi National Polar-orbiting Partnership (Suomi NPP)', 'Suomi National Polar-orbiting Partnership (Suomi NPP).glb', 'suomi-national-polar-orbiting-partnership-suomi-npp', 'NASA/Brian E. Kumanchik; NASA/Christian A. Lopez', '2025-04-15'))
add(nasa3d('terra', 'Terra', 'Terra.glb', 'terra', 'NASA/Christian A. Lopez', '2025-04-15', note='Defect: the GLB (assimp export) points to two external .tga textures ("..\\\\Terra.fbm\\\\...") that are not in the repository, so it renders untextured or with load errors; Terra.fbx (2.67 MB, downloaded too) has the same missing textures.'))
add(nasa3d('topex-poseidon', 'TOPEX-Poseidon', 'TOPEX-Poseidon.glb', 'topex-poseidon', 'NASA/Christopher R. Meaney', '2025-04-15'))
add(nasa3d('tropical-rainfall-measuring-mission-trmm', 'Tropical Rainfall Measuring Mission (TRMM)', 'Tropical Rainfall Measuring Mission (TRMM).glb', 'tropical-rainfall-measuring-mission-trmm', 'NASA/Christian A. Lopez', '2025-04-16'))
# Terra.fbx file record
S['terra']['files'].append({'name': 'Terra.fbx', 'bytes': 2798464, 'sha256': '5c469714db6aefe6134b119855bc96ce322e4fee4ee60463f63ca48b44f4fed8'})

gi = insp.get(os.path.join(SCR, 'nasa_goes-r', 'GOES-R.glb'), {})
add({'key': 'nasa-goes-r', 'provider': 'NASA Science, GOES mission page', 'page_url': 'https://science.nasa.gov/mission/goes-spacecraft-3d-model/',
     'download_url': 'https://assets.science.nasa.gov/content/dam/science/missions/goes/spacecraft/3dmodel/GOES-R.glb', 'format': 'GLB',
     'files': [{'name': 'GOES-R.glb', 'bytes': gi.get('bytes'), 'sha256': gi.get('sha256')}], 'bytes': gi.get('bytes'),
     'local': os.path.join(SCR, 'nasa_goes-r', 'GOES-R.glb'), 'inspect': gi, 'licence': 'nasa',
     'credit': '3D model: NASA (GOES spacecraft 3D model, science.nasa.gov)', 'source_credit': 'none given for the model; the labelled renderings on the same page are credited "Rendering: Lockheed Martin"',
     'note': 'The page says the labelled images show the GOES-R/S/T design without CCOR (the coronagraph flown only on GOES-U = GOES-19); the model has the same instrument set (nodes ABI, GLM, SUVI_EXIS, SEIS, Boom). No model credit is given; node names ("GOES_R_2011_exp") suggest a 2011 engineering-derived model.'})

add(eyes('grace_fo', 'sc_grace_fo', 'graceFO.gltf', 'GRACE-FO 1/2'))
add(eyes('landsat_9', 'sc_landsat_9', 'Landsat9.gltf', 'Landsat 9'))
add(eyes('nisar', 'sc_nisar', 'Nisar.gltf', 'NISAR'))
add(eyes('noaa_20', 'sc_noaa_20', 'noaa20.gltf', 'NOAA 20'))
add(eyes('noaa_21', 'sc_noaa_21', 'noaa21.gltf', 'NOAA 21'))
add(eyes('pace', 'sc_pace', 'pace.gltf', 'PACE'))
add(eyes('prefire', 'sc_prefire', 'prefire.gltf', 'PREFIRE-1/2'))
add(eyes('sentinel_6', 'sc_sentinel_6', 'Sentinel6.gltf', 'Sentinel-6 Michael Freilich and Sentinel-6B'))
add(eyes('smap', 'sc_smap', 'SMAP.gltf', 'SMAP'))
add(eyes('swot_v2', 'sc_swot_v2', 'swot.gltf', 'SWOT'))
add(eyes('tempo', 'sc_tempo', 'tempo.gltf', 'TEMPO (host Intelsat 40E with the instrument)'))
add(eyes('tropics', 'sc_tropics', 'tropics.gltf', 'TROPICS-01/03/05/06/07'))
add(eyes('iss', 'sc_iss', 'ISS_stationary.gltf', 'ISS, with named nodes "Ecostress", "EMIT", "OCO3", "COWVR_TEMPEST", "45 RapidScat" (no GEDI, SAGE III, TSIS-1, LIS or CLARREO nodes)'))
add(eyes('terra', 'sc_terra', 'Terra.gltf', 'Terra'))
add(eyes('ostm', 'sc_ostm', 'ostm.gltf', 'Jason-1, OSTM/Jason-2 and Jason-3 (Eyes uses this one model for all three)'))
add(eyes('sac_d', 'sc_sac_d', 'aquarius.gltf', 'Aquarius (SAC-D)'))

for k, m in agency.get('sources', {}).items():
    S[k] = m

# ---------------------------------------------------------------- assignments (NASA side)
# fit: exact | twin | same series | sister | similar | host platform
A = {}
def assign(ids, cands, notes=None):
    for i in ids if isinstance(ids, list) else [ids]:
        A[i] = {'cands': cands, 'notes': notes}

GOESR = ('nasa-goes-r', 'same series', 'GOES-R series model (GOES-R/S/T/U share one design); NASA says the R/S/T design lacks CCOR, which flies only on GOES-U')
assign('goes-19', [('nasa-goes-r', 'same series', 'GOES-R series design; GOES-19 (GOES-U) also carries the CCOR-1 coronagraph, which this model does not show')])
assign(['goes-18', 'goes-16', 'goes-17'], [GOESR])
assign('ews-g2', [('geostationary-operational-environmental-satellites', 'similar', 'an earlier-generation GOES model of unstated series; EWS-G2 is the former GOES-15 (GOES-N/O/P series, Boeing 601 bus). Label it "a GOES of the generation before GOES-R", not "EWS-G2"')],
       'Generation of the NASA GOES model not confirmed (looks like GOES-N/O/P: one solar wing and a long magnetometer boom, no solar sail visible).')
assign('tempo', [('eyes_tempo', 'host platform', 'Intelsat 40E with TEMPO, as shown in NASA Eyes'), ('space-systems-loral-ssl-1300', 'similar', 'generic SS/L 1300 bus, the platform family of Intelsat 40E (TEMPO\'s host); not Intelsat 40E and no TEMPO')],
       'TEMPO is an instrument on a commercial satellite: any model shows the host.')
assign(['suomi-npp'], [('suomi-national-polar-orbiting-partnership-suomi-npp', 'exact', 'Suomi NPP')])
assign('noaa-20', [('eyes_noaa_20', 'exact', 'NOAA-20 (JPSS-1)'), ('suomi-national-polar-orbiting-partnership-suomi-npp', 'sister', 'Suomi NPP: same Ball BCP-2000 bus and the same instrument suite as NOAA-20; label it as Suomi NPP')])
assign('noaa-21', [('eyes_noaa_21', 'exact', 'NOAA-21 (JPSS-2, Northrop Grumman bus, different from Suomi NPP/NOAA-20)')], 'No usable NOAA-21 model: the Suomi NPP model is a different bus.')
assign(['noaa-15', 'noaa-18', 'noaa-19'], [('polar-operational-environmental-satellite-poes', 'same series', 'generic NOAA POES (Advanced TIROS-N series); the instrument set differs slightly between NOAA-15 (AMSU-B) and NOAA-18/19 (MHS)')])
assign(['prefire-1', 'prefire-2'], [('eyes_prefire', 'exact', 'PREFIRE CubeSat (both identical)')])
assign('landsat-8', [('landsat-8', 'exact', 'Landsat 8')])
assign('landsat-9', [('landsat-9-print', 'exact', 'Landsat 9 (3D-print model: shape only, no colours)'), ('eyes_landsat_9', 'exact', 'Landsat 9, textured'), ('landsat-8', 'sister', 'Landsat 8, near-identical design')])
assign(['landsat-4', 'landsat-5'], [('landsat-4-and-5', 'exact', 'Landsat 4 and 5 (identical design)')])
assign('landsat-7', [('landsat-7', 'exact', 'Landsat 7')])
assign('terra', [('terra', 'exact', 'Terra (textures missing in NASA\'s file)'), ('eyes_terra', 'exact', 'Terra, textured')])
assign('aqua', [('aqua-b', 'exact', 'Aqua'), ('aqua-a', 'exact', 'Aqua'), ('aqua-c', 'exact', 'Aqua, materials named per instrument'), ])
assign('amsr-e', [('aqua-c', 'host platform', 'Aqua, the host; this variant names the AMSR-E materials ("AMSR-E Detector Drum", ...) so the instrument can be highlighted'), ('aqua-b', 'host platform', 'Aqua')])
assign('eo-1', [('earth-observing-1-eo-1', 'exact', 'EO-1')])
ISSB = ('international-space-station-iss-b', 'host platform', 'the ISS, host of the instrument; the instrument itself is not modelled')
ISSE = ('eyes_iss', 'host platform', 'the ISS with this instrument as a named node')
assign(['ecostress', 'emit', 'oco-3', 'cowvr'], [ISSB, ISSE], 'An ISS-hosted instrument: any model shows the station. The Eyes ISS has the instrument as a named part (could be highlighted) but its terms are unconfirmed and it is 26.7 MB.')
assign(['gedi', 'sage-iii-iss', 'tsis-1', 'lis-on-iss', 'clarreo-pathfinder'], [ISSB], 'An ISS-hosted instrument: the model shows the station only; no model of the instrument found.')
assign('aura', [('aura-b', 'exact', 'Aura'), ('aura-a', 'exact', 'Aura'), ('aura-c', 'exact', 'Aura'), ('aura-d', 'exact', 'Aura')])
assign('oco-2', [('orbiting-carbon-observatory-oco-2', 'exact', 'OCO-2')])
assign('pace', [('eyes_pace', 'exact', 'PACE')])
assign('dscovr', [('deep-space-climate-observatory-dscovr-triana', 'exact', 'DSCOVR (the former Triana spacecraft, as flown)')])
assign('calipso', [('cloud-aerosol-lidar-and-infrared-pathfinder-satellite-calipso', 'exact', 'CALIPSO')])
assign('cloudsat', [('cloudsat-c', 'exact', 'CloudSat'), ('cloudsat-b', 'exact', 'CloudSat'), ('cloudsat-a', 'exact', 'CloudSat')])
assign(['tropics-03', 'tropics-05', 'tropics-06', 'tropics-07', 'tropics-pathfinder'], [('eyes_tropics', 'exact', 'TROPICS CubeSat (constellation members identical; Eyes uses the same model for the Pathfinder, TROPICS-01)')])
assign('sorce', [('solar-radiation-and-climate-experiment-sorce', 'exact', 'SORCE')])
assign('nisar', [('eyes_nisar', 'exact', 'NISAR')])
assign('gpm-core-observatory', [('global-precipitation-measurement', 'exact', 'GPM Core Observatory')])
assign('sentinel-6-michael-freilich', [('jason-continuity-of-service-sentinel-6', 'exact', 'Sentinel-6 (Jason-CS) design'), ('eyes_sentinel_6', 'exact', 'Sentinel-6 Michael Freilich')])
assign('sentinel-6b', [('jason-continuity-of-service-sentinel-6', 'twin', 'Sentinel-6 (Jason-CS) design; Sentinel-6B is the identical second satellite'), ('eyes_sentinel_6', 'twin', 'Eyes uses the same model for Sentinel-6B')])
assign('jason-3', [('ocean-surface-topography-mission-ostm-jason-2', 'sister', 'OSTM/Jason-2: Jason-3 was built to the same design on the same Proteus bus; label it as Jason-2\'s design'), ('eyes_ostm', 'sister', 'Eyes shows Jason-3 with the OSTM/Jason-2 model')])
assign('swot', [('eyes_swot_v2', 'exact', 'SWOT')])
assign(['smap', 'smap-radar'], [('eyes_smap', 'exact', 'SMAP (the radar was one of SMAP\'s two instruments)')])
assign('icesat-2', [('ice-clouds-and-land-elevation-satellite-2-icesat-2-b', 'exact', 'ICESat-2'), ('ice-clouds-and-land-elevation-satellite-2-icesat-2-a', 'exact', 'ICESat-2'), ('ice-clouds-and-land-elevation-satellite-2-icesat-2-c', 'exact', 'ICESat-2 (750k triangles)')])
assign('icesat', [('ice-clouds-and-land-elevation-satellite-icesat-b', 'exact', 'ICESat'), ('ice-clouds-and-land-elevation-satellite-icesat-a', 'exact', 'ICESat')])
assign([f'cygnss-fm0{n}' for n in (1, 2, 3, 4, 5, 7, 8)], [('cyclone-global-navigation-satellite-system-cygnss', 'twin', 'CYGNSS microsatellite (all eight built alike)')])
assign(['grace-fo-1', 'grace-fo-2'], [('eyes_grace_fo', 'exact', 'GRACE-FO (both identical)'), ('gravity-recovery-and-climate-experiment-grace-b', 'similar', 'GRACE, the predecessor: same overall shape and layout, different spacecraft; label it as GRACE')],
       'The usable model is the predecessor GRACE; the exact GRACE-FO model is in Eyes (terms unconfirmed).')
assign(['grace-1', 'grace-2'], [('gravity-recovery-and-climate-experiment-grace-b', 'twin', 'GRACE (the two satellites are identical)'), ('gravity-recovery-and-climate-experiment-grace-a', 'twin', 'GRACE, simple')])
assign('topex-poseidon', [('topex-poseidon', 'exact', 'TOPEX/Poseidon')])
assign('jason-1', [('jason-1', 'exact', 'Jason-1')])
assign('ostm-jason-2', [('ocean-surface-topography-mission-ostm-jason-2', 'exact', 'OSTM/Jason-2'), ('eyes_ostm', 'exact', 'OSTM/Jason-2, KTX2 textures')])
assign('quikscat', [('quick-scatterometer-quikscat', 'exact', 'QuikSCAT')])
assign('trmm', [('tropical-rainfall-measuring-mission-trmm', 'exact', 'TRMM')])
assign('aquarius-sac-d', [('aquarius-b', 'exact', 'SAC-D with the Aquarius instrument (deployed)'), ('aquarius-a', 'exact', 'SAC-D with Aquarius')])
assign('radarsat-1', [('radar-satellite-1-radarsat-1', 'exact', 'RADARSAT-1 (NASA-made model)')])
assign('seasat', [], 'No Seasat model found in NASA 3D Resources, NASA Eyes or Sketchfab. Not checked: Smithsonian 3D (3d.si.edu, CC0) for the NASM Seasat-1 display model (its API certificate had expired and the search budget ran out).')

for i, r in agency.get('assign', {}).items():
    if i in A and A[i]['cands']:
        # keep NASA candidates first, append agency ones
        A[i]['cands'] += [tuple(c) for c in r.get('cands', [])]
        if r.get('notes'): A[i]['notes'] = ((A[i]['notes'] or '') + ' ' + r['notes']).strip()
    else:
        A[i] = {'cands': [tuple(c) for c in r.get('cands', [])], 'notes': r.get('notes'), 'status_override': r.get('status'), 'searched': r.get('searched')}

# ---------------------------------------------------------------- conversion advice
def human(n):
    if n is None: return None
    return f'{n/1e6:.2f} MB' if n >= 1e6 else f'{n/1e3:.0f} KB'

def conversion(m):
    i = m.get('inspect') or {}
    fmt = m['format']; b = m.get('bytes') or 0; tris = i.get('triangles') or m.get('triangles')
    ext = i.get('extensionsUsed') or []
    imgs = i.get('images') or []
    if fmt == 'STL':
        return f'STL to GLB: import, merge the parts, weld vertices, add plain materials (the STL has no colours or textures), Draco or meshopt; {tris:,} triangles, so well under 1 MB.'
    steps = []
    if fmt.startswith('glTF'):
        steps.append('pack .gltf + .bin + textures into one GLB')
    if fmt.split()[0] in ('OBJ', '3DS', 'FBX', 'BLEND', 'USDZ', 'DAE', 'MAX', 'C4D', 'LWO', 'STEP', 'SKP'):
        steps.append(f'convert {fmt} to glTF (Blender import; check materials, scale and axes)')
    fallback = 0
    if 'EXT_texture_webp' in ext:
        fallback = sum((x.get('bytes') or 0) for x in imgs if (x.get('mime') or '') != 'image/webp')
    draco = 'KHR_draco_mesh_compression' in ext or 'EXT_meshopt_compression' in ext
    broken = m['key'] == 'terra'
    if broken:
        steps.append('remove the two broken external .tga texture references (or take the textures from the Eyes Terra model if NASA confirms its use)')
    if fmt == 'GLB' and b <= 3_000_000 and draco and not broken and (not tris or tris <= 300000):
        extra = f'; optional: drop the PNG/JPEG fallback copies of the WebP textures (saves about {fallback/1e6:.1f} MB)' if fallback > 100_000 else ''
        return f'Usable as is: already a Draco-compressed GLB of {human(b)} ({tris:,} triangles); the page loader needs the Draco decoder{extra}.'
    if fallback > 100_000:
        steps.append(f'drop the PNG/JPEG fallback copies beside the WebP textures (about {fallback/1e6:.1f} MB) or re-encode all textures to KTX2')
    elif i.get('textures') or m.get('textures'):
        steps.append('re-encode textures to WebP or KTX2 at 1024\u20132048 px')
    if not draco:
        steps.append('Draco or meshopt geometry compression')
    if tris and tris > 300000:
        steps.append(f'decimate ({tris:,} triangles) to about 100\u2013200k')
    est = f' Now {human(b)}; target \u2264 3 MB.' if b > 3_000_000 else (f' Now {human(b)}.' if b else '')
    if not steps:
        return f'None needed ({human(b)}).'
    t = '; '.join(steps)
    return t[0].upper() + t[1:] + '.' + est

# ---------------------------------------------------------------- build records
recs = []
for s in inv['satellites']:
    sid = s['id']
    a = A.get(sid, {'cands': [], 'notes': None})
    cands = []
    for c in a['cands']:
        key, fit, rep = c[0], c[1], c[2]
        m = S.get(key)
        if m is None:
            print('MISSING source', key, 'for', sid); continue
        lic = LICENCES.get(m['licence'], {})
        usable = m['licence'] in ('nasa',) or lic.get('usable') is True
        cands.append({
            'fit': fit, 'represents': rep, 'usable': usable, 'model_key': key, 'provider': m['provider'],
            'model_page': m.get('page_url'), 'download_url': m.get('download_url'), 'mirror_url': m.get('repo_url'),
            'format': m['format'], 'bytes': m.get('bytes'), 'size': human(m.get('bytes')),
            'files': m.get('files'), 'local_copy': m.get('local'),
            'triangles': (m.get('inspect') or {}).get('triangles') or m.get('triangles'),
            'textures': (m.get('inspect') or {}).get('textures') if m.get('inspect') else m.get('textures'),
            'gltf_extensions': (m.get('inspect') or {}).get('extensionsUsed'),
            'generator': (m.get('inspect') or {}).get('generator'),
            'licence': m['licence'], 'credit': m.get('credit'), 'source_credit': m.get('source_credit'),
            'model_notes': m.get('note'), 'conversion': m.get('conversion') or conversion(m),
        })
    usable = [c for c in cands if c['usable']]
    if a.get('status_override') and not usable:
        status = a['status_override']
    elif usable:
        status = 'usable'
    elif cands:
        status = 'needs permission'
    else:
        status = 'none found'
    primary = usable[0] if usable else (cands[0] if cands else None)
    alts = [c for c in cands if c is not primary]
    rec = {
        'id': sid, 'name': s['name'], 'list': s['list'], 'owner': s['owner'], 'host': s.get('host'),
        'status': status,
        'fit': primary['fit'] if primary else None,
        'represents': primary['represents'] if primary else None,
        'model': primary, 'alternatives': alts,
        'permission': None, 'notes': a.get('notes'),
    }
    if primary and not primary['usable']:
        L = LICENCES.get(primary['licence'], {})
        rec['permission'] = {'ask': L.get('contact'), 'why': L.get('rules')}
    if a.get('searched'): rec['searched'] = a['searched']
    srcs = set()
    for c in cands:
        if c.get('model_page'): srcs.add(c['model_page'])
        if c.get('download_url'): srcs.add(c['download_url'])
        srcs.add(LICENCES.get(c['licence'], {}).get('url') or '')
    for u in agency.get('assign', {}).get(sid, {}).get('sources', []): srcs.add(u)
    rec['sources'] = sorted(x for x in srcs if x)
    recs.append(rec)

out = {
    'built': TODAY, 'inventory': 'openstudy/tools/satellites/source/inventory.json (as_of ' + inv.get('as_of', '?') + ', revised ' + inv.get('revised', '?') + ')',
    'scope': 'One record per satellite in the inventory (operating, retired, upcoming). status: usable = a model with stated terms that allow our use; needs permission = a model exists but its owner must say yes first (ESA policy, or terms not stated); none found.',
    'fit_values': {'exact': 'this satellite', 'twin': 'an identical sibling (same design)', 'same series': 'a model of the series design, not this unit', 'sister': 'a closely related satellite (same bus/design family); label it with the sister\'s name', 'similar': 'a different satellite of similar look (predecessor or platform family); label it as such', 'host platform': 'the satellite or station that carries this instrument'},
    'downloads_dir': SCR, 'downloads_note': 'Originals only; untrusted data; nothing converted. Each source in its own folder.',
    'licences': LICENCES,
    'counts': {},
    'satellites': recs,
}
c = collections.Counter(r['status'] for r in recs)
out['counts'] = {'satellites': len(recs), **c}
json.dump(out, open(os.path.join(out_dir, 'models.json'), 'w'), indent=1, ensure_ascii=False)
print(out['counts'])

# ---------------------------------------------------------------- models.md
def group(owner):
    o = owner
    rules = [('NOAA', 'NOAA'), ('NASA', 'NASA'), ('USGS', 'USGS/NASA (Landsat)'), ('United States', 'USGS/NASA (Landsat)'), ('U.S.', 'US Dept. of Defense'),
             ('EUMETSAT', 'EUMETSAT'), ('ESA', 'ESA'), ('Japan Meteorological', 'JMA'), ('JAXA', 'JAXA'), ('Joint project of JAXA', 'JAXA'),
             ('Korea', 'Korea (KMA/KARI/MSIT)'), ('Republic of Korea', 'Korea (KMA/KARI/MSIT)'), ('China', 'China (CMA/CNSA/NSOAS)'),
             ('International Research Center of Big Data', 'China (CMA/CNSA/NSOAS)'), ('ISRO', 'ISRO'), ('CNES', 'CNES'), ('Canad', 'Canada (CSA)'),
             ('Government of Canada', 'Canada (CSA)'), ('Federal Republic of Germany', 'Germany (DLR/GFZ)'), ('Germany', 'Germany (DLR/GFZ)'),
             ('Italian', 'Italy (ASI)'), ('Brazil', 'Brazil (INPE)'), ('CONAE', 'Argentina (CONAE)'), ('Russian', 'Russia'), ('Taiwan', 'Taiwan (TASA) with NOAA'),
             ('Sweden', 'Sweden'), ('Denmark', 'Denmark'), ('Carbon Mapper', 'Private'), ('MethaneSAT', 'Private'), ('UVSQ', 'France (UVSQ-LATMOS)')]
    for k, v in rules:
        if o.startswith(k): return v
    return 'Other'

R = out['satellites']
for r in R: r['agency_group'] = group(r['owner'])
json.dump(out, open(os.path.join(out_dir, 'models.json'), 'w'), indent=1, ensure_ascii=False)

def esc(s): return (s or '').replace('|', '\\|').replace('\n', ' ')
md = []
n = len(R); cu = c.get('usable', 0); cp = c.get('needs permission', 0); cn = c.get('none found', 0)
fits = collections.Counter(r['fit'] for r in R if r['status'] == 'usable')
md.append('# 3D models for the satellite atlas: survey')
md.append('')
md.append(f'Built {TODAY} from `openstudy/tools/satellites/source/inventory.json` (as of {inv.get("as_of")}, revised {inv.get("revised")}). Full records, licence quotes, file hashes and sources: `models.json` (same folder). Originals (untrusted, unconverted) are in the session scratchpad, one folder per source: `{SCR}`.')
md.append('')
md.append(f'**{cu} of {n} satellites have a usable model; {cp} have a model that needs the owner\'s permission; {cn} have none.**')
md.append('')
md.append('"Usable" means stated terms allow a non-commercial educational site to show it. It does not always mean a model of that exact satellite. Of the ' + str(cu) + ' usable: ' + ', '.join(f'{v} {k}' for k, v in fits.most_common()) + '. A "host platform" model shows the satellite or station that carries the instrument (for example the ISS for ECOSTRESS); "similar" ones must be labelled with the satellite they really show.')
md.append('')
exact_like = sum(v for k, v in fits.items() if k in ('exact', 'twin', 'same series'))
md.append(f'Strictly the satellite itself or an identical twin/series design: {exact_like}.')
md.append('')
md.append('## By agency')
md.append('')
md.append('| Agency (owner) | Satellites | Usable | Needs permission | None found |')
md.append('|---|---:|---:|---:|---:|')
byg = collections.defaultdict(collections.Counter)
for r in R: byg[r['agency_group']][r['status']] += 1
for g, cc in sorted(byg.items(), key=lambda x: (-sum(x[1].values()), x[0])):
    md.append(f'| {g} | {sum(cc.values())} | {cc.get("usable", 0)} | {cc.get("needs permission", 0)} | {cc.get("none found", 0)} |')
md.append(f'| **All** | **{n}** | **{cu}** | **{cp}** | **{cn}** |')
md.append('')
md.append('Agency = the first owner named in the inventory (joint missions count under the first-named agency).')
md.append('')

# usable models table, grouped by model
md.append('## Usable models and the conversion each needs')
md.append('')
md.append('Target: one compressed GLB of at most about 3 MB per model, lazy-loaded. Most NASA files are already Draco-compressed GLBs (the page\'s three.js loader needs the Draco decoder); many also carry PNG/JPEG copies beside their WebP textures (EXT_texture_webp fallbacks) that can be dropped. Nothing has been converted.')
md.append('')
md.append('| Model (source) | Format, size | Triangles | Used for (fit) | Conversion to a compressed GLB \u2264 3 MB | Credit line |')
md.append('|---|---|---:|---|---|---|')
bym = collections.OrderedDict()
for r in R:
    if r['status'] == 'usable':
        k = r['model']['model_key']
        bym.setdefault(k, {'m': r['model'], 'sats': []})['sats'].append(f"{r['id']} ({r['fit']})")
for k, v in bym.items():
    m = v['m']
    tri = m['triangles']
    tri = ', '.join(f'{a}: {b:,}' for a, b in tri.items()) if isinstance(tri, dict) else (f'{tri:,}' if tri else '')
    md.append(f"| [{esc(k)}]({m['model_page']}) ({esc(m['provider'])}) | {esc(m['format'])}, {m['size'] or '?'} | {tri} | {esc(', '.join(v['sats']))} | {esc(m['conversion'])} | {esc(m['credit'])} |")
md.append('')

md.append('## Needs permission')
md.append('')
md.append('| Satellites | Model | Format, size | Ask |')
md.append('|---|---|---|---|')
byp = collections.OrderedDict()
for r in R:
    if r['status'] == 'needs permission':
        k = r['model']['model_key']
        byp.setdefault(k, {'m': r['model'], 'sats': [], 'ask': (r.get('permission') or {}).get('ask')})['sats'].append(r['id'])
for k, v in sorted(byp.items(), key=lambda kv: (kv[1]['m']['provider'], kv[0])):
    m = v['m']
    md.append(f"| {esc(', '.join(v['sats']))} | [{esc(k)}]({m['model_page']}) ({esc(m['provider'])}) | {esc(m['format'])}, {m['size'] or 'n/a'} | {esc(v['ask'])} |")
md.append('')
md.append('Three requests would cover almost all of these: **ESA** (TellUS; nine Earth Online Visuals models), **EUMETSAT** (contact form; MTG-I, MTG-S, Metop-SG A1, Sentinel-3, Sentinel-6B), and **NASA** (arc-special-proj@lists.nasa.gov) to confirm that the NASA Eyes models may be reused like the 3D Resources ones, or to publish them there. NASA\'s media guidelines already name "polygon data in any format", so the NASA answer is likely yes; until it comes, they are listed here, not as usable.')
md.append('')
eyes_better = [r['id'] for r in R if r['status'] == 'usable' and any(a['model_key'].startswith('eyes_') and a['fit'] in ('exact', 'twin') for a in r['alternatives']) and r['fit'] not in ('exact', 'twin')]
if eyes_better:
    md.append('If NASA confirms the Eyes models, these usable-but-approximate entries get an exact model: ' + ', '.join(eyes_better) + '.')
    md.append('')

md.append('## None found')
md.append('')
nf = collections.defaultdict(list)
for r in R:
    if r['status'] == 'none found': nf[r['agency_group']].append(r['id'])
for g, ids in sorted(nf.items(), key=lambda x: (-len(x[1]), x[0])):
    md.append(f'- **{g}** ({len(ids)}): ' + ', '.join(ids))
md.append('')
md.append('For these the plan\'s fallback applies: the agency\'s official picture where its licence allows, or a labelled diagram.')
md.append('')

eyes_gain = [r['id'] for r in R if r['status'] == 'needs permission' and r['model']['model_key'].startswith('eyes_')]
md.append('## What a yes would add')
md.append('')
md.append(f'- NASA confirming the Eyes models: {len(eyes_gain)} more usable, all exact ({", ".join(eyes_gain)}), plus exact models for noaa-20 and grace-fo-1/2 and textured ones for terra and landsat-9.')
esa_gain = [r['id'] for r in R if r['status'] == 'needs permission' and r['model']['model_key'].startswith('esa_')]
eum_gain = [r['id'] for r in R if r['status'] == 'needs permission' and r['model']['model_key'].startswith('eum_')]
md.append(f'- ESA: {len(esa_gain)} ({", ".join(esa_gain)}).')
eum_host = sum(1 for r in R if r['id'] in eum_gain and r['fit'] == 'host platform')
md.append(f'- EUMETSAT: {len(eum_gain)} ({", ".join(eum_gain)}); {eum_host} of them are instruments shown on their host satellite.')
md.append('- COMET/UCAR: 5 (the COSMIC-2 satellites).')
md.append('')
md.append('## Licences and credit lines')
md.append('')
md.append('- **NASA** (3D Resources, GOES page): ' + NASA_GUIDE_URL + ' — "' + LICENCES['nasa']['quote'][0] + '" and "' + LICENCES['nasa']['quote'][1] + '" Also: "' + LICENCES['nasa']['quote'][2] + '" Credit line used here: "3D model: NASA/<artist>, NASA 3D Resources"; the page must not imply NASA endorsement.')
md.append('- **Canadian Space Agency** (RCM STL): https://www.asc-csa.gc.ca/eng/terms.asp — "materials" includes "3D model files"; "The CSA grants you permission to reproduce the materials on this site for personal, educational or informational non-commercial use ... You acknowledge the CSA as the source of the material (“© Canadian Space Agency”, “Credit: Canadian Space Agency” ...). You do not use the materials in such a way as to imply any association with or endorsement from the CSA."')
md.append('- **Printables Sentinel-1** (ormstont): CC BY-NC (non-commercial is fine for openstudy.id); credit the author, link the licence, say it was converted and coloured.')
md.append('- **ESA** (Earth Online Visuals): https://visuals.earth.esa.int/terms-and-conditions — "ESA does not grant the right to resell or redistribute ... or to compile or create derivative works"; "You may not modify, publish, ... display ... without obtaining prior written authorisation ... please make a request for authorisation through our TellUS service." Credit if granted: "European Space Agency - ESA".')
md.append('- **EUMETSAT**: https://www.eumetsat.int/about-us/terms-use — "you may download and copy content ... for your own personal and non-commercial use. For any other use of the content, you must request authorisation from EUMETSAT." Credit if granted: "©EUMETSAT [year]".')
md.append('- **NASA Eyes models**: no model-specific terms; see "Needs permission".')
md.append('')
md.append('## Uncertain')
md.append('')
for u in [
    'EWS-G2: NASA\'s older GOES model does not say which generation it shows. It looks like one solar wing and a long magnetometer boom; this survey reads it as GOES-N/O/P (GOES-15\'s series), a second pass as possibly GOES-I/M. Compare with photos before labelling; it is recorded as "similar".',
    'GOES-16 to 19: the GOES-R.glb on NASA\'s GOES page carries no model credit, and the labelled renderings beside it are credited "Rendering: Lockheed Martin". It is treated as NASA content (nothing marks it as third-party), but the source of the geometry is not stated. It lacks the CCOR coronagraph that GOES-19 carries.',
    'NASA 3D Resources licence wording: the hub and README say the assets are free to use and "without copyright", but the repository\'s meta.json says "license": "NASA Open Source Agreement Version 1.3" (a software licence). The NASA media guidelines, which name 3D model data, are the operative terms here.',
    'Sister and similar stand-ins: noaa-20 shows Suomi NPP (same bus and instruments); jason-3 shows OSTM/Jason-2 (same design; NASA Eyes does the same); grace-fo-1/2 show GRACE (predecessor); tempo shows a generic SS/L 1300 satellite (its host\'s platform family, not Intelsat 40E); noaa-15/18/19 share one generic POES model; the nine ISS-hosted instruments show the ISS only. Each must be labelled with what it really shows.',
    'Terra: NASA\'s Terra.glb (and Terra.fbx) refer to two .tga textures that are not in the repository, so it renders untextured until those references are removed. The Eyes Terra model is textured but needs NASA\'s confirmation.',
    'SORCE: the science.nasa.gov page returned 404 on 2026-10-10, so the artist credit was not read; the GitHub copy was used.',
    'The aqua-a page on science.nasa.gov links its download button to Aquarius (A).glb by mistake.',
    'Some NASA textures may carry the NASA insignia (not checked). NASA\'s guidelines say the insignia is not in the public domain; a faithful model is factual use, but do not reuse the logo elsewhere on the page.',
    'Printables Sentinel-1 (CC BY-NC): a hobbyist 3D-print design; the author does not name a source, so it is taken as the author\'s own work. It has two bodies (A/B and C/D, the latter with AIS antennas, per the ESA survey agent).',
    'Envisat: a CC BY Sketchfab model (tashtego) exists but states no source, and the same uploader posts unlicensed satellites; it is listed as an alternative, not counted as usable. Another CC BY Envisat (uperesito) was taken from the Celestia Motherlode.',
    'ESA and EUMETSAT do not say who owns the copyright in their models (ESA\'s were made with designdata.de). EUMETSAT may need ESA to agree. Both could be asked whether embedding their own viewer pages would be acceptable instead of self-hosting.',
    'The Sketchfab account named "NASA" is a Sketchfab community-generated profile ("This is a community-generated profile"), not an official NASA account; its CC BY-NC labels were ignored in favour of NASA\'s own files.',
    'Search gaps (the session\'s web-search budget ran out): ESA Multimedia "3D model" items, SentiWiki and sentinels.copernicus.eu (Sentinel-2, -5P, Metop, MSG may still have something); COMET/UCAR\'s terms; Thingiverse (API needs a token) and Cults3D (blocked); Smithsonian 3D (CC0; possible Seasat-1 display model).',
]:
    md.append('- ' + u)
md.append('')
open(os.path.join(out_dir, 'models.md'), 'w').write('\n'.join(md) + '\n')
print('md lines', len(md))
