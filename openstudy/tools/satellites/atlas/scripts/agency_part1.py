# Non-NASA, non-ESA findings (CSA, COMET/UCAR, JAXA terms, searched-but-none records).
# Writes agency_part1.json; ESA/EUMETSAT findings are added by agency_part2.py.
import json, sys
out_path = sys.argv[1]
SCR = sys.argv[2]
TODAY = '2026-10-10'
L = {
    'csa': {
        'name': 'Canadian Space Agency terms of use (non-commercial reproduction allowed, "3D model files" included)',
        'url': 'https://www.asc-csa.gc.ca/eng/terms.asp',
        'quote': [
            'In the context of this notice, the term "materials" includes text, photographs, graphics, videos, animations, 3D model files, PDFs and audio recordings. These materials are subject to the Copyright Act, and you may use and reproduce them according to the terms specified below.',
            'The CSA grants you permission to reproduce the materials on this site for personal, educational or informational non-commercial use, as indicated in the Copyright Act, so long as you meet the following conditions: You exercise due diligence in ensuring the accuracy of the materials reproduced. You acknowledge the CSA as the source of the material ("© Canadian Space Agency", "Credit: Canadian Space Agency", "@csa_asc", etc.). You do not use the materials in such a way as to imply any association with or endorsement from the CSA. You do not use the materials in a deliberately misleading or defamatory context. You do not use the materials for partisan or political purposes.',
        ],
        'rules': 'Non-commercial only (openstudy.id qualifies); credit "Credit: Canadian Space Agency"; no implied association or endorsement; commercial use needs written permission (info@asc-csa.gc.ca).',
        'usable': True, 'checked': TODAY,
    },
    'unlicensed_partner': {
        'name': 'No licence stated (Sketchfab "no licence", not downloadable); uploader is a mission partner',
        'url': 'https://sketchfab.com/3d-models/cosmic-2-satellite-66c3164d353640cfbf5bd6c938c082d1',
        'quote': ['Sketchfab lists no licence and the model is not downloadable. Description: "Credit: The COMET Program / UCP".'],
        'rules': 'Ask the uploader for a copy and written permission.',
        'contact': 'The COMET Program, UCAR Community Programs (https://www.comet.ucar.edu/); COMET/UCAR terms of use not checked (search budget ran out)',
        'usable': False, 'checked': TODAY,
    },
    'jaxa': {
        'name': 'JAXA website terms of use (for any future permission request; JAXA publishes no 3D satellite models found)',
        'url': 'https://global.jaxa.jp/policy.html',
        'quote': ['"you may use the Materials without obtaining permission of the copyright holder (JAXA) to the extent that your use is for the purpose of press (media) activity/scientific research/educational activity/ and/or private use"', 'Credit: "Provided by Japan Aerospace Exploration Agency (JAXA)" or "Courtesy of JAXA"; if space is limited, "Provided by JAXA" or "JAXA".'],
        'rules': 'Credit "Provided by Japan Aerospace Exploration Agency (JAXA)" or "JAXA".',
        'contact': 'Public Affairs Department, JAXA, Ochanomizu sola city, 4-6 Kandasurugadai, Chiyoda-ku, Tokyo 101-8008',
        'usable': None, 'checked': TODAY,
    },
}
S = {
    'csa_rcm': {
        'key': 'csa_rcm', 'provider': 'Canadian Space Agency (multimedia gallery, 3D printing)',
        'page_url': 'https://www.asc-csa.gc.ca/eng/multimedia/search/image/9790',
        'download_url': 'https://www.asc-csa.gc.ca/stl/RCM_OnePiece_1-50_v01.STL', 'format': 'STL',
        'files': [{'name': 'RCM_OnePiece_1-50_v01.STL', 'bytes': 572884, 'sha256': '877e8e48bd102d7b4ea3be591e8be461aa344e687d2254c5b069e282e2460fc8'}],
        'bytes': 572884, 'local': SCR + '/csa_rcm/RCM_OnePiece_1-50_v01.STL', 'inspect': {'triangles': 11456, 'stl': 'binary'},
        'triangles': 11456, 'licence': 'csa', 'credit': '3D model: Canadian Space Agency ("Credit: Canadian Space Agency")',
        'note': 'Page title "3D printing – A model Canada\'s RADARSAT Constellation Mission": "Download this file to print your own 3D miniature model of a spacecraft of the RADARSAT Constellation (.STL). Scale: 1:50. Size: 13.3 cm × 4.4 cm × 7.0 cm." One piece, binary STL, 11,456 triangles, no colours or textures.',
        'conversion': 'STL to GLB: import (1:50 print scale, 13.3 cm long; rescale), weld vertices, add plain materials (no colours in the file), Draco or meshopt; 11,456 triangles, well under 1 MB.',
    },
    'comet_cosmic2': {
        'key': 'comet_cosmic2', 'provider': 'Sketchfab, uploader "COMET_Team" (The COMET Program, UCAR)',
        'page_url': 'https://sketchfab.com/3d-models/cosmic-2-satellite-66c3164d353640cfbf5bd6c938c082d1',
        'download_url': None, 'format': 'Sketchfab viewer only (not downloadable)', 'files': [], 'bytes': None, 'local': None,
        'inspect': None, 'triangles': 35936, 'licence': 'unlicensed_partner', 'credit': 'Credit: The COMET Program / UCP (as stated in the description)',
        'note': 'Published 2021-03-10; 35,936 faces; no licence; not downloadable.',
        'conversion': 'Needs the source file from COMET first; then convert to GLB with Draco/meshopt (35,936 faces, small).',
    },
}
ALL_SEARCH = 'NASA 3D Resources (science.nasa.gov and GitHub), NASA Eyes on the Earth model list, Sketchfab API name search (CC-licensed and agency uploads)'
def none(ids, where, note=None):
    for i in ids:
        A[i] = {'cands': [], 'status': 'none found', 'searched': ALL_SEARCH + '; ' + where, 'notes': note}
A = {}
none(['himawari-8', 'himawari-9'], 'JMA and JAXA sites', 'Sketchfab "Himawari" hits are unrelated.')
none(['gcom-w', 'gcom-c', 'gosat', 'gosat-2', 'gosat-gw', 'alos-2'], 'JAXA sites (global.jaxa.jp, fanfun.jaxa.jp, JAXA Digital Archives); JAXA terms recorded for a future request')
none(['alos'], 'JAXA sites', 'A third-party Sketchfab model exists (https://sketchfab.com/3d-models/alos-4dda43b00934434087a235c518516acf, user "tashtego", 3,468 faces) with no licence and no download; the uploader is not JAXA, so it is not a candidate.')
none(['geo-kompsat-2a', 'gems-on-geo-kompsat-2b', 'goci-ii-on-geo-kompsat-2b', 'coms-1', 'cas500-4'], 'KMA/NMSC and KARI sites')
none(['fy-4a', 'fy-4b', 'fy-4c', 'fy-2g', 'fy-2h', 'fy-3a', 'fy-3b', 'fy-3c', 'fy-3d', 'fy-3e', 'fy-3f', 'fy-3g', 'fy-3h', 'hy-2a', 'hy-2b', 'hy-2c', 'cfosat', 'sdgsat-1', 'mss-1a', 'mss-1b', 'cbers-4', 'cbers-4a'], 'CMA/NSMC, CNSA, CAST, NSOAS, INPE (CBERS) and CNES (CFOSAT) sites')
none(['insat-3d', 'insat-3dr', 'insat-3ds', 'resourcesat-1', 'resourcesat-2', 'resourcesat-2a', 'eos-06', 'oceansat-2', 'scatsat-1'], 'ISRO site')
none(['saral'], 'ISRO and CNES sites')
none(['venus', 'microcarb'], 'CNES site (its education page offers STL files of rockets and landers only, and a SWOT paper model)')
none(['scisat'], 'CSA multimedia gallery', 'Sketchfab "OEX SciSAT 2" is unrelated.')
none(['enmap'], 'DLR site', 'DLR\'s "EnMAP model" is a photo of a physical model; a Sketchfab "EnMap" by sebastianfluegel has no licence.')
none(['champ'], 'GFZ site')
none(['prisma'], 'ASI site')
none(['amazonia-1'], 'INPE site')
none(['odin'], 'SNSA/Swedish sites')
none(['orsted'], 'DTU and Danish sites', 'Only a physical 1:1 model at the DTU library.')
none(['uvsq-sat-ng'], 'LATMOS/UVSQ sites')
none(['elektro-l-no-2', 'elektro-l-no-4', 'arktika-m-no-1', 'arktika-m-no-2'], 'Roscosmos/Roshydromet/NPO Lavochkin sites')
none(['tanager-1'], 'Planet and Carbon Mapper sites')
none(['methanesat'], 'MethaneSAT/EDF sites', 'Sketchfab "MethaneSAT Exploration" (Fairworlds) has no licence, 2.78 M faces and may not show the spacecraft.')
none(['dmsp-f13', 'dmsp-f14', 'dmsp-f15', 'dmsp-f16', 'dmsp-f17', 'dmsp-f18', 'wsf-m1'], 'US Space Force and NOAA sites', 'DMSP Block 5D shares TIROS-N heritage with NOAA POES but looks different; do not use the POES model as a stand-in.')
for i in ['rcm-1', 'rcm-2', 'rcm-3']:
    A[i] = {'cands': [['csa_rcm', 'exact' if i == 'rcm-1' else 'twin', 'an RCM spacecraft (the three satellites are identical); 3D-print geometry, no colours']], 'notes': None,
            'sources': ['https://www.asc-csa.gc.ca/eng/terms.asp']}
for n in ['fm1', 'fm2', 'fm4', 'fm5', 'fm6']:
    A[f'cosmic-2-formosat-7-{n}'] = {'cands': [['comet_cosmic2', 'twin', 'a COSMIC-2 microsatellite (all six alike)']], 'status': 'needs permission',
                                     'notes': 'Nothing from TASA or NOAA. The only model is COMET/UCAR\'s Sketchfab upload with no licence and no download.'}
# extra notes merged into NASA records
A['swot'] = {'cands': [], 'notes': 'CNES offers only a SWOT paper model (PDF, Etalab-2.0 site licence): https://cnes.fr/sites/default/files/2024-06/cnes-maquette-en-papier-swot-planches.pdf', 'sources': ['https://cnes.fr/education/activites-manuelles']}
A['amsr-e'] = {'cands': [], 'notes': 'No JAXA model of AMSR-E.'}
A['ews-g2'] = {'cands': [], 'notes': 'A second survey pass read the NASA GOES preview as possibly the GOES-I/M series rather than GOES-N/O/P; compare with photos before labelling. NASA Eyes lists GOES-15 but has no model. A Celestia add-on "GOES-13 to 15" (celestia.mobi) states no licence.'}
A['aquarius-sac-d'] = {'cands': [], 'notes': 'NASA\'s SAC-C model is a different satellite. The Aquarius models show the SAC-D bus with the Aquarius reflector (read from previews; the page text does not say "SAC-D").'}
A['nisar'] = {'cands': [], 'notes': 'Nothing from ISRO. NASA\'s DESDynI model is a predecessor concept, not NISAR. Sketchfab copies by MechLab85 and Aniketfab.com have no licence.'}
json.dump({'licences': L, 'sources': S, 'assign': A}, open(out_path, 'w'), indent=1, ensure_ascii=False)
print(len(A))
