# ESA / EUMETSAT / Printables findings, merged onto agency_part1.json -> agency.json
import json, sys, os
p1, insp_path, out_path, SCR = sys.argv[1:5]
d = json.load(open(p1))
insp = {os.path.abspath(k): v for k, v in json.load(open(insp_path)).items()}
L, S, A = d['licences'], d['sources'], d['assign']
TODAY = '2026-10-10'
L['esa_visuals'] = {
    'name': 'ESA Earth Online Visuals terms and conditions (non-commercial download and copy only; no redistribution, display or derivative works without ESA\'s prior written authorisation)',
    'url': 'https://visuals.earth.esa.int/terms-and-conditions',
    'quote': [
        'The Earth Online Visuals website presents 3D models of ESA satellites and visualises satellite data on 3D models of the globe.',
        'The contents of ESA\'s Earth Online Visuals website are intended for non-commercial use. ESA grants permission to users to visit the site, and to download and copy information, images, documents and materials from the website for non-commercial use. ESA does not grant the right to resell or redistribute any information, documents, images or material from its website or to compile or create derivative works from material on its website.',
        'Copyright in the material must be recognised by an appropriate on-screen credit in a form such as "European Space Agency - ESA".',
        'You may not modify, publish, transmit, participate in the transfer or sale of, reproduce, create derivative works from, distribute, perform, display or in any way exploit any of the content, software, material or services, in whole or in part, without obtaining prior written authorisation. In order to obtain authorisation to display or use any content of the ESA Earth Online Visuals website, please make a request for authorisation through our TellUS service.',
    ],
    'rules': 'Hosting, converting or displaying the models on openstudy.id needs ESA\'s prior written authorisation (owner\'s rule: record as "needs permission"). Credit if granted: "European Space Agency - ESA". Models made "in partnership with designdata.de for the European Space Agency" (Sketchfab copy by AndreiNastasa).',
    'contact': 'ESA TellUS service, https://esatellus.service-now.com/csp (linked from the terms page). For ESA images: spaceinimages@esa.int.',
    'usable': False, 'checked': TODAY,
}
L['eumetsat'] = {
    'name': 'EUMETSAT website terms of use (personal, non-commercial download and copy; any other use needs EUMETSAT\'s authorisation)',
    'url': 'https://www.eumetsat.int/about-us/terms-use',
    'quote': [
        'Unless otherwise noted, you may download and copy content from the EUMETSAT website(s) for your own personal and non-commercial use. For any other use of the content, you must request authorisation from EUMETSAT. When using content of the EUMETSAT website(s), you are required to credit it appropriately as EUMETSAT property or the property of the credited provider. For EUMETSAT property, the copyright credit should read “©EUMETSAT [year]”.',
        'Unless otherwise noted, content available on EUMETSAT\'s Learning Zone is available under a Creative Commons Attribution-Share Alike 3.0 IGO License (CC BY-SA 3.0 IGO). [The 3D models are on news/satellite pages, not in the Learning Zone.]',
    ],
    'rules': 'Publishing the models on openstudy.id is not "own personal use": ask EUMETSAT. Credit if granted: "©EUMETSAT [year]". The satellites were built by ESA and industry, so EUMETSAT may need to clear it with ESA; also ask whether embedding EUMETSAT\'s own viewer page would be acceptable.',
    'contact': 'EUMETSAT contact form, https://www.eumetsat.int/contact-us (query type "Enquiry"); post: Eumetsat Allee 1, D-64295 Darmstadt, Germany',
    'usable': False, 'checked': TODAY,
}
L['cc_by_nc'] = {
    'name': 'Creative Commons Attribution-NonCommercial (as labelled on Printables)', 'url': 'https://creativecommons.org/licenses/by-nc/4.0/',
    'quote': ['Printables licence field: "Creative Commons — Attribution — Noncommercial" (CC-BY-NC); version not stated on the API record (Printables uses the 4.0 licences).'],
    'rules': 'Allowed on openstudy.id because the site is non-commercial (owner\'s rule: CC BY-NC is fine there with attribution). Credit the author, link the licence, say we converted and coloured it.',
    'usable': True, 'checked': TODAY,
}
L['cc_by_sa'] = {
    'name': 'Creative Commons Attribution-ShareAlike (as labelled on Printables)', 'url': 'https://creativecommons.org/licenses/by-sa/4.0/',
    'quote': ['Printables licence field: "Creative Commons — Attribution — Share Alike" (CC-BY-SA).'],
    'rules': 'Credit the author, link the licence, note changes; our converted GLB must be offered under the same licence.',
    'usable': True, 'checked': TODAY,
}
L['ccby_unverified'] = {
    'name': 'CC BY on Sketchfab, but the uploader does not say where the model comes from',
    'url': 'https://sketchfab.com/3d-models/envisat-65b0ec49681a44f68dfc8bd4efe95839',
    'quote': ['Sketchfab licence "CC Attribution", downloadable (needs a Sketchfab login); the description is Wikipedia text and states no source. The same uploader posts other satellites (ALOS, Swarm, SMOS) with no licence.'],
    'rules': 'Not counted as usable: the CC BY grant may not be the uploader\'s to give. Usable only if the owner accepts that risk or the uploader confirms it is their own work.',
    'usable': False, 'checked': TODAY,
}

def glb_src(key, provider, page, url, local, licence, credit, note=None):
    i = insp.get(os.path.abspath(local), {})
    S[key] = {'key': key, 'provider': provider, 'page_url': page, 'download_url': url, 'format': 'GLB',
              'files': [{'name': os.path.basename(local), 'bytes': i.get('bytes'), 'sha256': i.get('sha256')}], 'bytes': i.get('bytes'),
              'local': os.path.join(SCR, os.path.relpath(local, 'atlas_models')), 'inspect': i, 'licence': licence, 'credit': credit, 'note': note}

ESA_PAGE = 'https://visuals.earth.esa.int/satellites/'
for slug, x, low in [('aeolus', 'Aeolus', 0.78), ('biomass', 'Biomass', 0.85), ('cryosat', 'Cryosat', 0.64), ('earthcare', 'EarthCare', 1.77), ('envisat', 'Envisat', 0.78),
                     ('flex', 'FLEX', 0.65), ('goce', 'GOCE', 0.79), ('smos', 'SMOS', 1.57), ('swarm', 'SWARM', 1.06)]:
    glb_src('esa_' + slug, 'ESA Earth Online Visuals (web asset)', ESA_PAGE + slug, f'https://visuals.earth.esa.int/models/high-res/{x}-transformed.glb',
            f'atlas_models/esa_visuals_{x.lower()}/{x}-transformed.glb', 'esa_visuals', 'If authorised: "European Space Agency - ESA"',
            f'High-res file shown; a low-res copy is at /models/low-res/{x}-transformed.glb (about {low} MB, size reported by the ESA survey agent, not downloaded). Nodes are named per instrument, so instruments can be highlighted.')
EU = 'https://www-cdn.eumetsat.int/'
glb_src('eum_mtgi', 'EUMETSAT website (Google model-viewer embed)', 'https://www.eumetsat.int/meteosat-third-generation-imager-2-mtg-i2', EU + 'files/MTGI/MTGI.glb', 'atlas_models/eumetsat_mtgi/MTGI.glb', 'eumetsat', 'If authorised: "©EUMETSAT [year]"', 'Labelled "Interactive 3D MTG-I2 model"; also embedded on https://www.eumetsat.int/our-satellites/meteosat-series. Low-poly (node "MTGIlowpo").')
glb_src('eum_mtgs', 'EUMETSAT website (Google model-viewer embed)', 'https://www.eumetsat.int/meteosat-third-generation-sounder-1-and-copernicus-sentinel-4', EU + 'files/MTGS/MTGS.glb', 'atlas_models/eumetsat_mtgs/MTGS.glb', 'eumetsat', 'If authorised: "©EUMETSAT [year]"', 'Viewer hotspots "Sentinel-4 UVN" and "IRS".')
glb_src('eum_sga', 'EUMETSAT website (Google model-viewer embed)', 'https://www.eumetsat.int/metop-second-generation-a1-and-copernicus-sentinel-5', EU + 'files/SGA-Brealtime/SGA/sga.glb', 'atlas_models/eumetsat_sga/sga.glb', 'eumetsat', 'If authorised: "©EUMETSAT [year]"', 'Viewer hotspots IASI-NG, RO, METimage, S5-UVNS, MWS, 3MI.')
glb_src('eum_s3', 'EUMETSAT website (Google model-viewer embed)', 'https://www.eumetsat.int/launch-copernicus-sentinel-3c', EU + 'files/s3/S3.glb', 'atlas_models/eumetsat_s3/S3.glb', 'eumetsat', 'If authorised: "©EUMETSAT [year]"', 'One Sentinel-3 model shown for 3C; differences between units not checked.')
glb_src('eum_s6', 'EUMETSAT website (Google model-viewer embed)', 'https://www.eumetsat.int/copernicus-sentinel-6b', EU + 'files/s6/S6.glb', 'atlas_models/eumetsat_s6/S6.glb', 'eumetsat', 'If authorised: "©EUMETSAT [year]"', 'Labelled "Interactive Sentinel-6B model"; 237k triangles, 9.8 MB.')

s1dir = os.path.join(SCR, 'printables_sentinel-1_1100764')
s1files = [('S1AB_Spacecraft_Body_Gold.stl', 4839784, 'd6d3c89b201b2b3ab052d136cba0963d857573a148f81608a96eadeff765848e', 96794),
           ('S1CD_Spacecraft_Body_Gold.stl', 4803384, '0c584d0e8f4ae46f08dc6e706b7273bbee633dff106ff6ec0c284c06432fe9c0', 96066),
           ('SAR_Structure_Gold.stl', 66084, 'ff77f620e713bda8b786854243fec4a28fa1ae92a7def4e70a4c78def8bf4487', 1320),
           ('SAR_Support_Silver.stl', 35684, '0453f72920aa638f2f3a340a2fe6ff906da942306aaf4f429e7ebb4609ff6d65', 712),
           ('SAR_Tiles_White.stl', 101484, '7031bf35ccac7a04ad6dbc955ff6bfabff297157a69fda9e5c3bae84a3b2860d', 2028),
           ('Solar_Array_Wing_pY.stl', 23884, '4deb7bfbbcb6c29aa5a89f686301c75356b3e641a2c592aa7995bb28c3b16fa4', 476),
           ('Solar_Array_Wing_mY.stl', 23284, 'fd6def53c1b7e684c0a8cc67fb2ca96f32985f658fe407849e49fc372bad3368', 464)]
S['printables_s1'] = {
    'key': 'printables_s1', 'provider': 'Printables (uploader "ormstont"), model 1100764',
    'page_url': 'https://www.printables.com/model/1100764-sentinel-1-model-164-scale',
    'download_url': 'Per-file links from the Printables GraphQL mutation getDownloadLink (printId 1100764); no login needed on 2026-10-10',
    'format': 'STL (multi-part)', 'files': [{'name': f, 'bytes': b, 'sha256': h, 'triangles': t} for f, b, h, t in s1files],
    'bytes': sum(f[1] for f in s1files), 'local': s1dir, 'inspect': None,
    'triangles': {'A/B assembly': 96794 + 1320 + 712 + 2028 + 476 + 464, 'C/D assembly': 96066 + 1320 + 712 + 2028 + 476 + 464},
    'licence': 'cc_by_nc', 'credit': '3D model: "Sentinel-1 Model (1:64 Scale)" by ormstont (Printables), CC BY-NC; converted to GLB and coloured by openstudy.id',
    'note': 'Published 2024-12-10. "A 1:64 scale model of the Copernicus Sentinel-1 (A/B or C/D) spacecraft. Split to allow multicolour printing." Two body variants: S1AB and S1CD (the C/D body adds the AIS antennas, per the ESA survey agent). Display stand not downloaded. The author does not say the shape comes from ESA files; it looks like the author\'s own print design. No colours or textures; part names give the colours (gold, silver, white).',
    'conversion': 'STL parts to one GLB per variant (A/B and C/D): import body + SAR structure, support and tiles + both solar wings, assign the colours named in the file names (gold foil, silver, white), weld, Draco or meshopt; about 101k triangles, so about 1–2 MB. Rescale from 1:64 print scale.',
}
S['printables_s6'] = {
    'key': 'printables_s6', 'provider': 'Printables (uploader "Valentin" / orbital_layers), models 1478233 (1:25) and 1486954 (1:64)',
    'page_url': 'https://www.printables.com/model/1478233-sentinel-6-esa-mission-for-the-eu-copernicus-progr',
    'download_url': None, 'format': 'STL (multi-part, about 50 parts at 1:25)', 'files': [], 'bytes': None, 'local': None, 'inspect': None,
    'licence': 'cc_by_sa', 'credit': '3D model: "Sentinel 6 ... 1:25 model" by Valentin (Printables), CC BY-SA',
    'note': 'Not downloaded (NASA\'s textured Sentinel-6 model is the better primary). The author says it "was prepared based on pictures of the spacecraft found on the internet, and in particular on the ESA website", i.e. modelled from photos, not ESA files. Published 2025-11-19.',
    'conversion': 'Many STL parts to GLB with colours from the part-name prefixes; ShareAlike applies to the result.',
}
S['sketchfab_envisat_tashtego'] = {
    'key': 'sketchfab_envisat_tashtego', 'provider': 'Sketchfab (uploader "tashtego")', 'page_url': 'https://sketchfab.com/3d-models/envisat-65b0ec49681a44f68dfc8bd4efe95839',
    'download_url': 'Sketchfab download (needs a logged-in account); not downloaded', 'format': 'Sketchfab (glTF/original on download)', 'files': [], 'bytes': None,
    'local': None, 'inspect': None, 'triangles': 6797, 'licence': 'ccby_unverified', 'credit': 'If used: "Envisat" by tashtego (Sketchfab), CC BY 4.0',
    'note': 'Published 2015-10-14, 6,797 faces. Another CC BY Envisat by "uperesito" says it was "downloaded from The Celestia Motherlode" and converted, so that one is not clean either.',
    'conversion': 'Download via a Sketchfab account (glTF offered), then Draco/meshopt; small.',
}

def put(ids, cands, notes=None, status=None, sources=None):
    for i in ids:
        A[i] = {'cands': cands, 'notes': notes, 'status': status, 'sources': sources or []}
ESA_NOTE = 'ESA\'s official model; ask ESA through TellUS (one request can cover all nine ESA Visuals models).'
put(['aeolus'], [['esa_aeolus', 'exact', 'Aeolus']], ESA_NOTE)
put(['biomass'], [['esa_biomass', 'exact', 'Biomass']], ESA_NOTE)
put(['cryosat-2'], [['esa_cryosat', 'exact', 'CryoSat-2 (ESA page titled "CryoSat")']], ESA_NOTE)
put(['earthcare'], [['esa_earthcare', 'exact', 'EarthCARE (ESA\'s model of the ESA–JAXA satellite)']], ESA_NOTE + ' Nothing from JAXA. The Sketchfab "Earth Care Satellite" by AndreiNastasa (no licence) is the same ESA/designdata.de model.')
put(['envisat'], [['esa_envisat', 'exact', 'Envisat'], ['sketchfab_envisat_tashtego', 'exact', 'Envisat (third-party, CC BY, source unstated)']], ESA_NOTE + ' A CC BY Sketchfab Envisat exists but its provenance is unstated (see alternatives).')
put(['flex'], [['esa_flex', 'exact', 'FLEX (pre-launch design)']], ESA_NOTE)
put(['goce'], [['esa_goce', 'exact', 'GOCE']], ESA_NOTE)
put(['smos'], [['esa_smos', 'exact', 'SMOS']], ESA_NOTE)
put(['swarm-a', 'swarm-b', 'swarm-c'], [['esa_swarm', 'twin', 'a Swarm satellite (the three are identical)']], ESA_NOTE)
EU_NOTE = 'EUMETSAT\'s model; ask EUMETSAT (and ask whether ESA must also agree).'
put(['meteosat-12'], [['eum_mtgi', 'twin', 'the MTG-I design (shown by EUMETSAT for MTG-I2; Meteosat-12 is MTG-I1)']], EU_NOTE)
put(['mtg-i2'], [['eum_mtgi', 'exact', 'MTG-I2']], EU_NOTE)
put(['mtg-s1'], [['eum_mtgs', 'exact', 'MTG-S1']], EU_NOTE)
put(['copernicus-sentinel-4'], [['eum_mtgs', 'host platform', 'MTG-S1 carrying the Sentinel-4 UVN (a viewer hotspot marks it)']], EU_NOTE)
put(['metop-sga1'], [['eum_sga', 'exact', 'Metop-SG A1']], EU_NOTE)
put(['sentinel-5a', 'iasi-ng', '3mi'], [['eum_sga', 'host platform', 'Metop-SG A1, the host (viewer hotspots mark the instrument)']], EU_NOTE)
put(['sentinel-3a', 'sentinel-3b', 'sentinel-3c'], [['eum_s3', 'same series', 'a Sentinel-3 satellite (one model for the series)']], EU_NOTE)
# Sentinel-6: NASA model stays primary; add EUMETSAT and Printables as alternatives
A['sentinel-6b'] = {'cands': [['eum_s6', 'exact', 'Sentinel-6B (EUMETSAT\'s model)'], ['printables_s6', 'twin', 'Sentinel-6 design, modelled from photos (CC BY-SA)']], 'notes': None, 'sources': []}
A['sentinel-6-michael-freilich'] = {'cands': [['eum_s6', 'twin', 'Sentinel-6B, identical twin'], ['printables_s6', 'exact', 'Sentinel-6 design, modelled from photos (CC BY-SA)']], 'notes': None, 'sources': []}
S1N = 'Third-party print model with an explicit CC BY-NC licence; ESA\'s Copernicus Sentinel app has "a 3D model of each satellite" (https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Highlights/At_your_fingertips) that cannot be downloaded; could be added to the TellUS request.'
put(['sentinel-1a', 'sentinel-1b'], [['printables_s1', 'exact', 'Sentinel-1 A/B body variant']], S1N)
put(['sentinel-1c', 'sentinel-1d'], [['printables_s1', 'exact', 'Sentinel-1 C/D body variant (adds the AIS antennas)']], S1N)
ESA_SEARCH = 'NASA 3D Resources, NASA Eyes model list, Sketchfab API (incl. the official ESA account, which has only a 67P/Rosetta model), Printables API, ESA Earth Online Visuals, ESA SCIFLEET and Expedition Home model pages, EUMETSAT satellite pages, copernicus.eu'
NONE_NOTE = 'No agency or clean third-party model found. ESA\'s Copernicus Sentinel app shows models but they cannot be downloaded; ask in the TellUS request. The ESA survey agent\'s web-search allowance ran out before ESA Multimedia, SentiWiki and sentinels.copernicus.eu were searched.'
for i in ['sentinel-2a', 'sentinel-2b', 'sentinel-2c', 'sentinel-5p']:
    A[i] = {'cands': [], 'status': 'none found', 'searched': ESA_SEARCH, 'notes': NONE_NOTE}
for i in ['meteosat-7', 'meteosat-8', 'meteosat-9', 'meteosat-10', 'meteosat-11']:
    A[i] = {'cands': [], 'status': 'none found', 'searched': ESA_SEARCH, 'notes': 'EUMETSAT\'s Meteosat Second Generation page has no 3D embed.'}
for i in ['metop-a', 'metop-b', 'metop-c']:
    A[i] = {'cands': [], 'status': 'none found', 'searched': ESA_SEARCH, 'notes': 'EUMETSAT\'s Metop page has no 3D embed. Sketchfab "Metop" (erkin.yaron, CC BY-NC-SA) is a room scan; aevp\'s MetOp-A has no licence.'}
A['arctic-weather-satellite'] = {'cands': [], 'status': 'none found', 'searched': ESA_SEARCH, 'notes': 'EUMETSAT\'s EPS-Sterna page has no 3D embed.'}
for i in ['phisat-2', 'proba-v', 'ers-1', 'ers-2', 'hydrognss-1', 'hydrognss-2']:
    A[i] = {'cands': [], 'status': 'none found', 'searched': ESA_SEARCH, 'notes': None}
A['seasat'] = {'cands': [], 'status': 'none found', 'searched': 'NASA 3D Resources, NASA Eyes model list, Sketchfab API, web search', 'notes': 'Not checked: Smithsonian 3D (3d.si.edu, CC0 digitisations) for the National Air and Space Museum\'s Seasat-1 display model (catalogue A19840051000): the 3D API\'s TLS certificate had expired and the web-search budget ran out.'}
json.dump(d, open(out_path, 'w'), indent=1, ensure_ascii=False)
print('assign', len(A), 'sources', len(S), 'licences', len(L))
