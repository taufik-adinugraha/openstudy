"""Facts from outside the study, set beside its night-light measurements on the main page. They answer the
questions the satellite pictures raise but cannot answer alone:
  - what Indonesia does about light pollution (the Bosscha Observatory's rules, the planned Timau dark-sky park);
  - how bright the sky over Bosscha and over Mount Timau measures on the ground (the sky map's ground truth);
  - what other countries do (laws in Europe, Chile, Spain's La Palma, South Korea);
  - where the certified dark-sky places are;
  - what light pollution does (sea turtles, insects, pollination, corals, health, the stars we can see, star lore);
  - how much electricity street lights use;
  - how bright Indonesia's sky was in the 2016 world atlas;
  - how dark Bali goes on Nyepi while the power stays on;
  - what the official electrification ratio counts;
  - why lit fishing boats come and go with the moon;
  - when the satellites pass over (the main page's "about half past one");
  - the night-light products themselves (collection, DOIs, and NASA's note on the older satellite's sensor);
  - why one population map is not used, and BPS's own national growth figures, set beside the study's sums;
  - how the data service behind the technical page's economics comparison is reached since June 2026;
  - what earlier work found, for the technical page to set beside the study's own results.

Each figure is quoted from its source, with the link, here and nowhere else. The page prints from the JSON this
writes; the few shares, totals and ratios it prints (street lighting's part of PLN's sales, the number of certified
dark-sky places, dark-moon boats against bright-moon boats, the stars a child still sees at 18 against those at birth)
are worked out below from quoted figures, and every share is said as a percentage, never as a fraction. None of these
facts is a check of the study, and none is in its freeze. Each fact is cited to the first-hand source wherever it
could be opened: the paper, the law or the statistics book itself, not a report about it.

QUOTES holds every quote verbatim, with an English translation when the source is not in English, and the name of
the saved copy of the source text in data/raw/sources/ (git-ignored; the copies are on the laptop). Each fact points
at its quotes by key. `--check` confirms that each quote is in its saved text word for word (whitespace collapsed,
case kept), that every figure typed in a fact appears in that fact's quotes, and that DarkSky's directory lists
exactly the countries typed here, so the claim that none is in Southeast Asia rests on the whole list.

Writes web/src/data/context.json.

    python3 pipeline/context.py            # write the JSON
    python3 pipeline/context.py --check    # confirm the quotes against the saved texts
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
OUT = CASE / "web" / "src" / "data" / "context.json"
TEXTS = CASE / "data" / "raw" / "sources"

SOURCES = [
    # Indonesia's rules, the Bosscha Observatory and Timau
    {"id": "detik-bosscha-2023", "name": "detikJabar (Whisnu Pradana), Seabad Observatorium Bosscha dan ancaman polusi cahaya, "
     "1 February 2023", "url": "https://www.detik.com/jabar/berita/d-6545032/seabad-observatorium-bosscha-dan-ancaman-polusi-cahaya",
     "what": "The head of the Bosscha Observatory, Premana W. Premadi, on Indonesia having no specific rule on light pollution",
     "terms": "Cited"},
    {"id": "perda-jabar-2-2016", "name": "Province of West Java, Regional Regulation 2/2016 on controlling the North Bandung area "
     "(Peraturan Daerah Provinsi Jawa Barat Nomor 2 Tahun 2016), 10 August 2016, from BPK's legal database",
     "url": "https://peraturan.bpk.go.id/Download/169179/33_Perda%20No%202%20Tahun%202016.pdf",
     "what": "Article 30: lighting rules for the zone around the Bosscha Observatory", "terms": "Law; cited"},
    {"id": "pasal-perda-jabar-2-2016", "name": "Pasal.id, PERDA Nomor 2 Tahun 2016 (West Java), read 17 October 2026",
     "url": "https://pasal.id/peraturan/perda/perda-prov-jawa-barat-2-2016",
     "what": "The West Java regulation's listed legal status", "terms": "Cited"},
    {"id": "perpres-45-2018", "name": "President of Indonesia, Presidential Regulation 45/2018 on the spatial plan for the Bandung "
     "basin urban area (Peraturan Presiden Nomor 45 Tahun 2018), from BPK's legal database",
     "url": "https://peraturan.bpk.go.id/Download/76449/Perpres%20Nomor%2045%20Tahun%202018.PDF",
     "what": "Article 99: the 2.5 km radius around the Bosscha Observatory", "terms": "Law; cited"},
    {"id": "bpk-perpres-45-2018", "name": "BPK legal database (JDIH BPK), record of Presidential Regulation 45/2018, read 17 October 2026",
     "url": "https://peraturan.bpk.go.id/Details/85639/perpres-no-45-tahun-2018",
     "what": "When Presidential Regulation 45/2018 was enacted, and that it is in force", "terms": "Cited"},
    {"id": "perda-kbb-2-2024", "name": "West Bandung Regency, Regional Regulation 2/2024 on the regency's spatial plan for 2024-2044 "
     "(Peraturan Daerah Kabupaten Bandung Barat Nomor 2 Tahun 2024), 27 August 2024, from BPK's legal database",
     "url": "https://peraturan.bpk.go.id/Download/377765/Perda%20Kab.%20Bandung%20Barat%20Nomor%202%20Tahun%202024.pdf",
     "what": "Article 85: lighting rules for homes within 2.5 km of the Bosscha Observatory", "terms": "Law; cited"},
    {"id": "kompas-kbb-2025", "name": "Kompas.com, Bosscha terganggu polusi cahaya, Pemkab Bandung Barat siapkan aturan baru, "
     "22 November 2025", "url": "https://bandung.kompas.com/read/2025/11/22/173336878/bosscha-terganggu-polusi-cahaya-pemkab-bandung-barat-siapkan-aturan-baru",
     "what": "West Bandung's regent promises a regulation on lighting near the Bosscha Observatory", "terms": "Cited"},
    {"id": "brin-wibowo-2025", "name": "Wibowo, A. R. R. (2025), Kajian kebijakan langit gelap untuk pembangunan berkelanjutan, in "
     "T. Djamaluddin & F. Nuraeni (eds.), Keantariksaan untuk Masyarakat dan Kemajuan Bangsa: Konsep dan Kebijakan, pp. 97-122, "
     "Penerbit BRIN, doi:10.55981/brin.1592.c1498",
     "url": "https://penerbit.brin.go.id/press/catalog/download/1592/1336/33850?inline=1",
     "what": "The planned Timau dark-sky park, and the Kuaha'in stars (which the chapter cites to a 2018 book on the observatory, "
             "Mumpuni et al.)", "terms": "Cited"},
    {"id": "brin-nuraeni-2025", "name": "Nuraeni, F. (2025), Konsep dan kebijakan keantariksaan Indonesia menuju kemandirian antariksa "
     "untuk kemajuan masyarakat dan bangsa, in the same BRIN book, pp. 259-273, doi:10.55981/brin.1592.c1504",
     "url": "https://penerbit.brin.go.id/press/catalog/download/1592/1342/33856?inline=1",
     "what": "The Timau dark-sky park as a planned step in Indonesia's space policy", "terms": "Cited"},
    {"id": "detik-bosscha-2024", "name": "detikJabar, Lampu sorot hiburan malam ganggu pengamatan Observatorium Bosscha, 18 July 2024",
     "url": "https://www.detik.com/jabar/berita/d-7441668/lampu-sorot-hiburan-malam-ganggu-pengamatan-observatorium-bosscha",
     "what": "Searchlights from an entertainment venue in Lembang spoil a night's telescope data", "terms": "Cited"},
    {"id": "setkab-timau-2018", "name": "Cabinet Secretariat of Indonesia (Sekretariat Kabinet), Pemerintah akan segera bangun "
     "Observatorium Nasional di Amfoang, Kupang, NTT, 10 July 2018 (a release of the research ministry's public relations office)",
     "url": "https://setkab.go.id/pemerintah-akan-segera-bangun-observatorium-nasional-di-amfoang-kupang-ntt/",
     "what": "The launch of the Timau observatory's site on 9 July 2018, with the area around it named a dark-sky national park",
     "terms": "Cited"},
    {"id": "detik-timau-2019", "name": "detikInet (Rachmatunnisa), RI siapkan Taman Nasional Langit Gelap & teleskop terbesar di Asia "
     "Tenggara, 12 November 2019", "url": "https://inet.detik.com/science/d-4780955/ri-siapkan-taman-nasional-langit-gelap-teleskop-terbesar-di-asia-tenggara",
     "what": "In November 2019 LAPAN's head describes the area as the future site of a dark-sky national park, and the telescope "
             "as the largest in Southeast Asia", "terms": "Cited"},
    {"id": "itb-timau-2026", "name": "Institut Teknologi Bandung, Engineering first light teleskop Timau 3,8 meter menggunakan kamera "
     "Trioptika pita rgi, 1 April 2026", "url": "https://itb.ac.id/berita/detail/63372/engineering-first-light-teleskop-timau-38-meter-menggunakan-kamera-trioptika-pita-rgi",
     "what": "The Timau 3.8 m telescope's first test with light from the sky", "terms": "Cited"},
    {"id": "cnn-timau-2026", "name": "CNN Indonesia, BRIN kebut Observatorium Timau, diklaim terbesar di Asia Tenggara, May 2026",
     "url": "https://www.cnnindonesia.com/teknologi/20260508134302-199-1356520/brin-kebut-observatorium-timau-diklaim-terbesar-di-asia-tenggara",
     "what": "How far the Timau telescope's construction had got in May 2026", "terms": "Cited"},
    # The sky measured on the ground at the two observatories: the sky map's only ground truth (check C-R6)
    {"id": "priyatikanto-2023", "name": "Priyatikanto, R., Mumpuni, E. S., Hidayat, T., Saputra, M. B., Murti, M. D., Rachman, A. & "
     "Yatini, C. Y. (2023), Characterization of Timau National Observatory using limited in situ measurements, Monthly Notices "
     "of the Royal Astronomical Society 518(3): 4073-4083, doi:10.1093/mnras/stac3349 (published online 6 December 2022; "
     "abstract read on arXiv:2211.08918)", "url": "https://arxiv.org/abs/2211.08918",
     "what": "The night sky's brightness over Mount Timau, measured on the ground with a sky meter", "terms": "Cited"},
    {"id": "herdiwijaya-2020", "name": "Herdiwijaya, D., Satyaningsih, R., Luthfiandari, Prastyo, H. A., Arumaningtyas, E. P., "
     "Sulaeman, M., Setiawan, A. & Yulianti, Y. (2020), Measurements of sky brightness at Bosscha Observatory, Indonesia, "
     "Heliyon 6(8): e04635, doi:10.1016/j.heliyon.2020.e04635", "url": "https://doi.org/10.1016/j.heliyon.2020.e04635",
     "what": "The night sky's brightness over the Bosscha Observatory, measured on the ground with sky meters from 2011 to 2018",
     "terms": "CC BY 4.0"},
    # Laws abroad
    {"id": "slovenia-2007", "name": "Government of Slovenia, Uredba o mejnih vrednostih svetlobnega onesnaževanja okolja (decree on "
     "limit values for light pollution), Uradni list RS 81/2007, consolidated text, via Tax-Fin-Lex, read 17 October 2026",
     "url": "https://www.tax-fin-lex.si/dokument/podrobnosti/ae_9ed9bfbf-0ed4-485e-8d9e-169771c33be5",
     "what": "Slovenia's limits on upward light and on electricity for public lighting", "terms": "Law; cited"},
    {"id": "croatia-2019", "name": "Croatian Parliament, Zakon o zaštiti od svjetlosnog onečišćenja (Act on Protection from Light "
     "Pollution), Narodne novine 14/2019, 7 February 2019", "url": "https://narodne-novine.nn.hr/clanci/sluzbeni/2019_02_14_271.html",
     "what": "Croatia's limits on upward light and colour temperature", "terms": "Law; cited"},
    {"id": "france-2018", "name": "France, Arrêté du 27 décembre 2018 relatif à la prévention, à la réduction et à la limitation "
     "des nuisances lumineuses, as published by AIDA (INERIS), read 17 October 2026",
     "url": "https://aida.ineris.fr/reglementation/arrete-271218-relatif-a-prevention-a-reduction-a-limitation-nuisances-lumineuses",
     "what": "France's switch-off hours, upward-light and colour-temperature limits", "terms": "Law; cited"},
    {"id": "chile-ds1-2022-decree", "name": "Chile, Ministry of the Environment, Decreto Supremo No. 1 of 5 January 2022, "
     "establishing the emission standard for artificial light from outdoor lighting (Establece norma de emisión de luminosidad "
     "artificial generada por alumbrados de exteriores), Diario Oficial No. 43.679, 18 October 2023 (CVE 2391423)",
     "url": "https://www.diariooficial.interior.gob.cl/publicaciones/2023/10/18/43679/01/2391423.pdf",
     "what": "Chile's national standard on outdoor lighting: where it applies, its limit on light sent upward, and which "
             "lighting must be off from midnight to 7 a.m.", "terms": "Law; cited"},
    {"id": "chile-ds1-2022", "name": "Ministry of the Environment of Chile (J. Salas Castillo), Nueva norma lumínica D.S. N°1/2022 "
     "MMA, presentation, September 2024, Internet Archive copy of 9 August 2025",
     "url": "https://web.archive.org/web/20250809103250/https://luminica.mma.gob.cl/wp-content/uploads/2024/09/01-Nueva-Norma-Luminica.pdf",
     "what": "The ministry's own summary of the standard: its blue-light limits in figures, when the time limit began, and when "
             "Chile first regulated lighting", "terms": "Cited"},
    {"id": "spain-ley-31-1988", "name": "Spain, Ley 31/1988 sobre protección de la calidad astronómica de los observatorios del "
     "Instituto de Astrofísica de Canarias, Boletín Oficial del Estado no. 264, 3 November 1988",
     "url": "https://www.boe.es/boe/dias/1988/11/03/pdfs/A31451-31455.pdf",
     "what": "The 1988 law protecting the Canary Islands' observatories from outdoor light", "terms": "Law; cited"},
    {"id": "korea-2012", "name": "Republic of Korea, Act on the Prevention of Light Pollution due to Artificial Lighting, Act No. 11261, "
     "1 February 2012 (amended 2016), English text via FAOLEX", "url": "https://faolex.fao.org/docs/pdf/kor167257.pdf",
     "what": "South Korea's national law on light pollution", "terms": "Law; cited"},
    {"id": "czech-mzp", "name": "Czech Ministry of the Environment (MŽP), Informace pro Vládu ČR o problematice světelného znečištění "
     "(information for the government on light pollution), 2017", "url": "https://mzp.gov.cz/sites/default/files/tiskove-zpravy/ma_SZ.pdf",
     "what": "How the Czech Republic's 2002 light-pollution provisions came and went", "terms": "Cited"},
    {"id": "czech-201-2012", "name": "Czech Republic, Act 201/2012 Coll. on air protection, via Zákony pro lidi",
     "url": "https://www.zakonyprolidi.cz/cs/2012-201", "what": "The act that replaced the 2002 air protection act",
     "terms": "Law; cited"},
    {"id": "germany-bnatschg", "name": "Germany, Federal Nature Conservation Act (Bundesnaturschutzgesetz), consolidated text, last "
     "amended 30 September 2026, read 17 October 2026", "url": "https://www.gesetze-im-internet.de/bnatschg_2009/BJNR254210009.html",
     "what": "Germany's light-pollution section (§ 41a), not yet in force, and its ban on new lighting in nature reserves",
     "terms": "Law; cited"},
    # Certified dark-sky places
    {"id": "darksky-directory", "name": "DarkSky International, International Dark Sky Places, all places (directory), Internet "
     "Archive copy of 6 October 2026", "url": "https://web.archive.org/web/20261006174825/https://darksky.org/what-we-do/international-dark-sky-places/all-places/",
     "what": "Certified dark-sky places by type and by country", "terms": "Cited"},
    {"id": "darksky-places", "name": "DarkSky International, International Dark Sky Places, Internet Archive copy of 4 October 2026",
     "url": "https://web.archive.org/web/20261004180916/https://darksky.org/what-we-do/international-dark-sky-places/",
     "what": "DarkSky's own summary count of its places", "terms": "Cited"},
    {"id": "nps-organ-pipe-2026", "name": "US National Park Service, Organ Pipe Cactus National Monument dark sky park announcement, "
     "15 May 2026", "url": "https://home.nps.gov/orpi/learn/news/orpi-dark-sky-park-announcement.htm",
     "what": "What the dark-sky places programme is, and another count of its places", "terms": "US government publication; cited"},
    # Effects
    {"id": "kkp-ran-penyu", "name": "Ministry of Marine Affairs and Fisheries (KKP), Rencana Aksi Nasional (RAN) Konservasi Penyu "
     "2016-2020, via FAOLEX", "url": "https://faolex.fao.org/docs/pdf/INS209683.pdf",
     "what": "Sea-turtle species in Indonesian waters", "terms": "Cited"},
    {"id": "cms-res-13-5", "name": "Convention on Migratory Species, Resolution 13.5 (Rev.COP15), CMS International Light Pollution "
     "Guidelines for Migratory Species, adopted March 2026",
     "url": "https://www.cms.int/sites/default/files/document/2026-05/cms_cop15_res.13.5_rev.cop15_cms-international-light-pollution-guidelines_e_0.pdf",
     "what": "What artificial light does to nesting turtles and hatchlings", "terms": "Cited"},
    {"id": "iosea-2008", "name": "IOSEA Marine Turtle MoU Secretariat, fact sheet, June 2008",
     "url": "https://saiga.cms.int/sites/default/files/document/MT_IO5_INF07_Fact_Sheet-June2008.pdf",
     "what": "Indonesia signed the Indian Ocean and South-East Asia marine turtle memorandum", "terms": "Cited"},
    {"id": "owens-2020", "name": "Owens, A. C. S. et al. (2020), Light pollution is a driver of insect declines, Biological "
     "Conservation 241: 108259, doi:10.1016/j.biocon.2019.108259",
     "url": "https://doi.org/10.1016/j.biocon.2019.108259",
     "what": "How many insects drawn to a lamp die: a rough estimate the review takes from earlier work, among it Eisenbeis, G., "
             "Artificial night lighting and insects: attraction of insects to streetlamps in a rural setting in Germany, in "
             "C. Rich & T. Longcore (eds.), Ecological Consequences of Artificial Night Lighting, Island Press, 2006, pp. 281-304",
     "terms": "Cited"},
    {"id": "knop-2017", "name": "Knop, E., Zoller, L., Ryser, R., Gerpe, C., Hörler, M. & Fontaine, C. (2017), Artificial light at "
     "night as a new threat to pollination, Nature 548: 206-209, doi:10.1038/nature23288 (abstract, and Nature's summary on the "
     "paper's page)", "url": "https://doi.org/10.1038/nature23288",
     "what": "Lamps at night cut night-time visits by pollinators, and a plant's fruit", "terms": "Cited"},
    {"id": "unibe-2017", "name": "University of Bern, Light pollution as a new threat to pollination, media release on Knop et al. "
     "(2017), August 2017",
     "url": "https://mediarelations.unibe.ch/media_releases/2017_e/media_releases_2017/light_pollution_as_a_new_threat_to_pollination/index_eng.html",
     "what": "Where the pollination experiment was run, with which lamps and on which plant", "terms": "Cited"},
    {"id": "davies-2023", "name": "Davies, T. W., Levy, O., Tidau, S., de Barros Marangoni, L. F., Wiedenmann, J., D'Angelo, C. & "
     "Smyth, T. (2023), Global disruption of coral broadcast spawning associated with artificial light at night, Nature "
     "Communications 14: 2511, doi:10.1038/s41467-023-38070-y", "url": "https://www.nature.com/articles/s41467-023-38070-y",
     "what": "Corals on lit reefs spawn on different nights", "terms": "CC BY 4.0"},
    {"id": "ama-2016-report", "name": "American Medical Association, Council on Science and Public Health, Report 2-A-16: Human and "
     "environmental effects of light emitting diode (LED) community lighting, 2016",
     "url": "https://www.ama-assn.org/sites/ama-assn.org/files/corp/media-browser/public/about-ama/councils/Council%20Reports/council-on-science-public-health/a16-csaph2.pdf",
     "what": "The recommendation of 3000 K or lower for outdoor lighting, and how much blue light LEDs give", "terms": "Cited"},
    {"id": "ama-2016-release", "name": "American Medical Association, AMA adopts guidance to reduce harm from high intensity street "
     "lights, 14 June 2016", "url": "https://www.ama-assn.org/press-center/ama-press-releases/ama-adopts-guidance-reduce-harm-high-intensity-street-lights",
     "what": "When the AMA adopted the guidance", "terms": "Cited"},
    {"id": "lai-2021", "name": "Lai, K. Y., Sarkar, C., Ni, M. Y., Cheung, L. W. T., Gallacher, J. & Webster, C. (2021), Exposure to "
     "light at night (LAN) and risk of breast cancer: a systematic review and meta-analysis, Science of the Total Environment "
     "762: 143159, doi:10.1016/j.scitotenv.2020.143159 (abstract, PubMed 33131852)",
     "url": "https://pubmed.ncbi.nlm.nih.gov/33131852/",
     "what": "Breast-cancer risk and light at night, a review of 14 studies of light indoors and outdoors",
     "terms": "Cited"},
    {"id": "iarc-2019", "name": "International Agency for Research on Cancer, IARC Monographs Meeting 124: Night Shift Work, "
     "questions and answers, 5 July 2019", "url": "https://www.iarc.who.int/wp-content/uploads/2019/07/QA_Monographs_Volume124.pdf",
     "what": "What IARC's 2019 classification is about", "terms": "Cited"},
    {"id": "kyba-2023", "name": "Kyba, C. C. M., Altıntaş, Y. Ö., Walker, C. E. & Newhouse, M. (2023), Citizen scientists report "
     "global rapid reductions in the visibility of stars from 2011 to 2022, Science 379: 265-268, doi:10.1126/science.abq7781 "
     "(quoted from the accepted manuscript on GFZpublic)", "url": "https://doi.org/10.1126/science.abq7781",
     "what": "How fast the night sky is brightening, from people's star counts", "terms": "Cited"},
    {"id": "noirlab-2023", "name": "NSF NOIRLab, Stars disappear before our eyes, citizen scientists report (noirlab2302), "
     "19 January 2023", "url": "https://noirlab.edu/public/news/noirlab2302/",
     "what": "What the brightening means for the stars a child can see, and why satellites see less of it", "terms": "Cited"},
    {"id": "daldjoeni-1987", "name": "Daldjoeni, N. & Hidayat, B. (1987), Astronomical aspects of \"Pranotomongso\" of the 19th "
     "century Central Java, International Astronomical Union Colloquium 91: 249-252, doi:10.1017/S0252921100106128",
     "url": "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5167ED17B010FCC85DBE5B4398B0A017/S0252921100106128a.pdf/astronomical-aspects-of-pranotomongso-of-the-19th-century-central-java.pdf",
     "what": "Stars in the Javanese farming calendar (pranata mangsa)", "terms": "Cited"},
    {"id": "rasyid-2021", "name": "Rasyid, A. A., Hidayat, T. & Orchiston, W. (2021), Star patterns in Mandar navigation, in "
     "Exploring the History of Southeast Asian Astronomy, Springer, pp. 549-564, doi:10.1007/978-3-030-62777-5_18 (abstract)",
     "url": "https://link.springer.com/chapter/10.1007/978-3-030-62777-5_18",
     "what": "The stars Mandar seafarers steered by, and that most young seafarers no longer know them", "terms": "Cited"},
    {"id": "bps-neraca-energi-2025", "name": "BPS (Statistics Indonesia), Neraca Energi Indonesia 2020-2024 (Energy Balances of "
     "Indonesia 2020-2024), catalogue 6204001, 31 December 2025, Table 20",
     "url": "https://www.bps.go.id/id/publication/2025/12/31/08fbe1e409d6fe8a83688144/energy-balances-of-indonesia-2020-2024.html",
     "what": "Electricity sold for public street lighting in 2024 (a preliminary figure)", "terms": "Cited"},
    {"id": "esdm-statistik-2024", "name": "Ministry of Energy and Mineral Resources (ESDM), Directorate General of Electricity, "
     "Statistik Ketenagalistrikan 2024 (edition 38)",
     "url": "https://gatrik.esdm.go.id/gatrik/gatrik-api//storage/migrasi/download_index/files/91fa8-buku-statistik-ketenagalistrikan-2024.pdf",
     "what": "All electricity PLN sold in 2024", "terms": "Cited"},
    # Sky brightness
    {"id": "falchi-2016", "name": "Falchi, F., Cinzano, P., Duriscoe, D., Kyba, C. C. M., Elvidge, C. D., Baugh, K., Portnov, B. A., "
     "Rybnikova, N. A. & Furgoni, R. (2016), The new world atlas of artificial night sky brightness, Science Advances 2(6): "
     "e1600377, doi:10.1126/sciadv.1600377", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4928945/",
     "what": "Shares of Indonesians, and of Indonesia's land, under each level of artificial sky glow from 2014 satellite data",
     "terms": "CC BY-NC; cited"},
    # Nyepi
    {"id": "karang-2021", "name": "Karang, I. W. G. A., Ceria, A. & Lynham, J. (2021), Detecting religion from space: Nyepi Day in "
     "Bali, Remote Sensing Applications: Society and Environment 24: 100608, doi:10.1016/j.rsase.2021.100608 (abstract as "
     "posted by UHERO, University of Hawaii, and the Crossref record)", "url": "https://doi.org/10.1016/j.rsase.2021.100608",
     "what": "How much of Bali's night light goes out on Nyepi", "terms": "Cited"},
    {"id": "detik-bali-pln-2024", "name": "detikBali, Beban puncak listrik saat Nyepi di Bali 919 MW, tak ada pemadaman, 5 March 2024",
     "url": "https://www.detik.com/bali/bisnis/d-7226222/beban-puncak-listrik-saat-nyepi-di-bali-919-mw-tak-ada-pemadaman",
     "what": "How much Bali's electricity demand falls on Nyepi, in PLN's words", "terms": "Cited"},
    # Industry, and the Moon
    {"id": "iwip-about", "name": "PT Indonesia Weda Bay Industrial Park (IWIP), About IWIP, the company's own website, read "
     "6 November 2026", "url": "https://iwip.co.id/en/about-iwip/",
     "what": "Where the Weda Bay industrial park is, and that it is built on nickel", "terms": "Cited"},
    {"id": "usno-moon-phases", "name": "U.S. Naval Observatory, Astronomical Applications Department, Phases of the Moon and "
     "Percent of the Moon Illuminated, read 6 November 2026", "url": "https://aa.usno.navy.mil/faq/moon_phases",
     "what": "How much of the Moon's face is lit at new moon and at full moon", "terms": "Cited"},
    {"id": "nasa-moon-phases", "name": "NASA Science, Moon Phases, read 6 November 2026",
     "url": "https://science.nasa.gov/moon/moon-phases/",
     "what": "Moonlight is reflected sunlight; at new moon the Moon's night side faces Earth", "terms": "Cited"},
    # Electricity access
    {"id": "esdm-lkj-2024", "name": "Ministry of Energy and Mineral Resources (ESDM), Directorate General of Electricity, Laporan "
     "Kinerja (performance report) 2024",
     "url": "https://www.esdm.go.id/assets/media/content/content-laporan-kinerja-ditjen-ketenagalistrikan-tahun-2024.pdf",
     "what": "The 2024 electrification ratio and the solar lamp kits it counts", "terms": "Cited"},
    {"id": "lumban-gaol-2019", "name": "Lumban-Gaol, J., Arhatin, R. E., Syah, A. F., Kushardono, D., Lubis, J. T., Amanda, N. D., "
     "Amanda, Y. & Octavia, W. (2019), Distribusi kapal ikan pada fase bulan gelap dan terang berdasarkan data sensor VIIRS di "
     "Laut Jawa, Jurnal Kelautan Nasional 14(3), doi:10.15578/jkn.v14i3.7569 (abstract, from the Crossref record and from the "
     "Internet Archive's copy of the journal's page of 10 May 2026; the journal's own site no longer answers)",
     "url": "https://web.archive.org/web/20260510143846/https://ejournal-balitbang.kkp.go.id/index.php/jkn/article/view/7569",
     "what": "Lit fishing boats in the Java Sea on dark and bright moon nights, by the paper's abstract", "terms": "Cited"},
    # When the satellites pass, and how the economics comparison's data service is reached
    {"id": "nasa-eo-night-lights-2012", "name": "NASA Earth Observatory, Night Lights 2012 Map, read 6 November 2026",
     "url": "https://science.nasa.gov/earth/earth-observatory/night-lights-2012-map-79765/",
     "what": "When the Suomi NPP satellite, which carries the VIIRS instrument, passes over each place: at roughly 1:30 a.m. and "
             "1:30 p.m.", "terms": "Cited"},
    {"id": "nesdis-noaa20-2017", "name": "NOAA NESDIS (National Environmental Satellite, Data, and Information Service), How "
     "many New Year's Eves will NOAA's satellites celebrate?, 29 December 2017",
     "url": "https://www.nesdis.noaa.gov/news/how-many-new-years-eves-will-noaas-satellites-celebrate",
     "what": "When the NOAA-20 satellite, whose pictures make the study's monthly record, passes over each place: at about 1:30 "
             "a.m. and 1:30 p.m. local time", "terms": "US government publication; cited"},
    # The night-light products themselves, a population map the study does not use, and BPS's own national figures
    {"id": "laads-vnp46a4", "name": "NASA LAADS DAAC, product VNP46A4: VIIRS/NPP Lunar BRDF-Adjusted Nighttime Lights Yearly L3 "
     "Global 15 arc second Linear Lat Lon Grid, version 2.0, by the NASA VIIRS Land Science Investigator-led Processing System "
     "(2025), doi:10.5067/VIIRS/VNP46A4.002 (product page read 19 November 2026)", "url": "https://doi.org/10.5067/VIIRS/VNP46A4.002",
     "what": "NASA's own description of the Suomi NPP yearly night-light product, and of what changed in version 2.0",
     "terms": "NASA open data; cited"},
    {"id": "worldpop-r2025a", "name": "WorldPop, Global Demographic Data, public release R2025A V1 (release statement), September 2025",
     "url": "https://data.worldpop.org/repo/prj/Global_2015_2030/R2025A/doc/Global2_Release_Statement_R2025A_v1.pdf",
     "what": "What WorldPop's population maps are modelled from: night-time lights are among the inputs", "terms": "Cited"},
    {"id": "bps-growth-2025", "name": "BPS (Statistics Indonesia), Ekonomi Indonesia tahun 2025 tumbuh 5,11 persen, Berita Resmi "
     "Statistik (official statistics release), 5 February 2026",
     "url": "https://www.bps.go.id/id/pressrelease/2026/02/05/2546/ekonomi-indonesia-tahun-2025-tumbuh-5-11-persen.html",
     "what": "BPS's national figure for economic growth in 2025, and Java's share of the economy", "terms": "Cited"},
    {"id": "bps-growth-2020", "name": "BPS (Statistics Indonesia), Ekonomi Indonesia 2020 turun sebesar 2,07 persen (c-to-c), Berita "
     "Resmi Statistik (official statistics release), 5 February 2021",
     "url": "https://www.bps.go.id/id/pressrelease/2021/02/05/1811/ekonomi-indonesia-2020-turun-sebesar-2-07-persen--c-to-c-.html",
     "what": "BPS's national figure for the fall in the economy in 2020", "terms": "Cited"},
    {"id": "eog-register", "name": "Earth Observation Group (EOG), Payne Institute, Colorado School of Mines, EOG Account Registration, "
     "read 6 November 2026", "url": "https://eogdata.mines.edu/products/register/",
     "what": "Since 1 June 2026, programmatic access to EOG's data only for paid subscribers", "terms": "Cited"},
    # Earlier work the technical page sets beside the study's own results
    {"id": "kyba-2017", "name": "Kyba, C. C. M., Kuester, T., Sánchez de Miguel, A., Baugh, K., Jechow, A., Hölker, F., Bennie, J., "
     "Elvidge, C. D., Gaston, K. J. & Guanter, L. (2017), Artificially lit surface of Earth at night increasing in radiance and "
     "extent, Science Advances 3(11): e1701528, doi:10.1126/sciadv.1701528 (full text read on PubMed Central)",
     "url": "https://doi.org/10.1126/sciadv.1701528",
     "what": "How the world's lit area and its light grew from 2012 to 2016, measured by the same kind of instrument, and how "
             "light and its change rank with GDP across countries", "terms": "CC BY-NC; cited"},
    {"id": "duriscoe-2018", "name": "Duriscoe, D. M., Anderson, S. J., Luginbuhl, C. B. & Baugh, K. E. (2018), A simplified model of "
     "all-sky artificial sky glow derived from VIIRS Day/Night band data, Journal of Quantitative Spectroscopy and Radiative "
     "Transfer 214: 133-145, doi:10.1016/j.jqsrt.2018.04.028 (the published version, read in NOAA's repository)",
     "url": "https://repository.library.noaa.gov/view/noaa/21007",
     "what": "A sky-glow model of the same kind as the study's sky map: the satellite's light around a place, weighted by distance",
     "terms": "CC BY 4.0; cited"},
    {"id": "prastyo-2019", "name": "Prastyo, H. A. & Herdiwijaya, D. (2019), Spatial analysis of light pollution dynamics around "
     "Bosscha Observatory and Timau National Observatory based on VIIRS-DNB satellite images, Journal of Physics: Conference "
     "Series 1231: 012002, doi:10.1088/1742-6596/1231/1/012002", "url": "https://doi.org/10.1088/1742-6596/1231/1/012002",
     "what": "The light around the same two observatories, from the same kind of satellite data, 2013 to 2017",
     "terms": "CC BY 3.0; cited"},
    {"id": "rossi-hansberg-2025", "name": "Rossi-Hansberg, E. & Zhang, J. (2026), Local GDP estimates around the world, Journal of "
     "Urban Economics 154: 103871, doi:10.1016/j.jue.2026.103871 (figures from the abstract of the open version, NBER Working "
     "Paper 33458, doi:10.3386/w33458, February 2025)", "url": "https://www.nber.org/papers/w33458",
     "what": "Yearly GDP estimates on a global grid from 2012, from many indicators besides night lights", "terms": "Cited"},
]


def q(key: str, source: str, file: str, quote: str, en: str | None = None) -> dict:
    d = {"key": key, "source": source, "quote": quote, "file": file}
    if en:
        d["en"] = en
    return d


# Every quote, verbatim from the saved copy of its source (data/raw/sources/<file>). Collapsing whitespace is the only
# normalisation the check allows: odd spellings, line-break artefacts and typos in the sources are kept as they are,
# and a sentence broken by a page or line number is quoted in pieces.
QUOTES = [
    # --- Industry, and the Moon
    q("iwip-location", "iwip-about", "iwip-about-2026-11-06.txt",
      "Indonesia Weda Bay Industrial Park (IWIP) is an integrated industrial area for heavy metal processing located in Lelilef "
      "Village, Weda District, Central Halmahera Regency, North Maluku Province."),
    q("iwip-nickel", "iwip-about", "iwip-about-2026-11-06.txt", "To build world-class Nickel based industrial park"),
    q("moon-new-unlit", "usno-moon-phases", "usno-moon-phases-2026-11-06.txt",
      "New Moon - The Moon's unilluminated side is facing the Earth. The Moon is not visible (except during a solar eclipse)."),
    q("moon-percent", "usno-moon-phases", "usno-moon-phases-2026-11-06.txt",
      "At New Moon the percent illuminated is 0; at First and Last Quarters it is 50%; and at Full Moon it is 100%."),
    q("moon-reflected", "nasa-moon-phases", "nasa-moon-phases-2026-11-06.txt",
      'The Moon does not make its own light. "Moonlight" is actually reflected sunlight.'),
    q("moon-new-night-side", "nasa-moon-phases", "nasa-moon-phases-2026-11-06.txt",
      "New Moon This is the invisible phase of the Moon, with the illuminated side of the Moon facing the Sun and the night side "
      "facing Earth."),
    # --- Indonesia's rules
    q("premadi-2023", "detik-bosscha-2023", "detik-bosscha-2023.txt",
      "Di Indonesia belum ada aturan khusus, meskipun sebenarnya sudah ada peraturan gubernur dan presiden tentang perlindungan "
      "terkait observatorium. Hanya saja turunannya belum sampai pada regulasi menekan polusi cahaya",
      "In Indonesia there is no specific rule yet, although there are in fact governor's and presidential regulations on "
      "protecting the observatory. It is just that the rules that follow from them do not yet go as far as curbing light pollution"),
    q("premadi-who", "detik-bosscha-2023", "detik-bosscha-2023.txt", "Kepala Observatorium Bosscha Premana W. Premadi",
      "The head of the Bosscha Observatory, Premana W. Premadi"),
    q("premadi-date", "detik-bosscha-2023", "detik-bosscha-2023.txt", "Rabu, 01 Feb 2023", "Wednesday, 1 February 2023"),
    q("jabar-title", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "PEDOMAN PENGENDALIAN KAWASAN BANDUNG UTARA SEBAGAI KAWASAN STRATEGIS PROVINSI JAWA BARAT",
      "Guidelines for controlling the North Bandung Area as a strategic area of West Java Province"),
    q("jabar-zone", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "radius 2,5 (dua koma lima) kilometer dari Observatorium Bosscha.",
      "a radius of 2.5 (two point five) kilometres from the Bosscha Observatory."),
    q("jabar-lamp-types", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "pembatasan jenis lampu yang dipergunakan untuk penerangan luar, lampu hias, atau lampu iklan;",
      "limits on the kinds of lamps used for outdoor lighting, decorative lights or advertising lights;"),
    q("jabar-shield", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "diwajibkan untuk melindungi lampu-lampu luar agar tidak menyebar ke langit;",
      "outdoor lamps must be shielded so that their light does not spread into the sky;"),
    q("jabar-searchlights", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "larangan penggunaan lampu-lampu sorot di luar rumah dan pada papan reklame;",
      "a ban on using searchlights outside houses and on billboards;"),
    q("jabar-hours", "perda-jabar-2-2016", "perda-jabar-2-2016.txt",
      "pembatasan waktu penggunaan penerangan, yaitu waktu menyalakan lampu hanya pada periode tertentu di malam hari;",
      "limits on when lighting is used, that is, lamps are switched on only at certain times of the night;"),
    q("jabar-date", "perda-jabar-2-2016", "perda-jabar-2-2016.txt", "pada tanggal 10 Agustus 2016", "on 10 August 2016"),
    q("jabar-status", "pasal-perda-jabar-2-2016", "pasal-perda-jabar-2-2016.txt", "saat ini berstatus Berlaku.",
      "currently has the status: in force."),
    q("jabar-status-unreviewed", "pasal-perda-jabar-2-2016", "pasal-perda-jabar-2-2016.txt", "Diproses, belum ditinjau",
      "Processed, not yet reviewed"),
    q("perpres-zone", "perpres-45-2018", "perpres-45-2018.txt",
      "ketentuan lain untuk kawasan Observatorium Boscha meliputi: 1. ditetapkan dengan radius 2,5 (dua koma lima) kilometer dari "
      "Observatorium Boscha; dan 2. ketentuan teknis lebih lanjut diatur sesuai dengan ketentuan peraturan perundang-undangan.",
      "other provisions for the Bosscha Observatory area are: 1. it is set as a radius of 2.5 (two point five) kilometres from "
      "the Bosscha Observatory; and 2. further technical provisions are set under the laws and regulations in force."),
    q("perpres-enacted", "bpk-perpres-45-2018", "bpk-perpres-45-2018.txt", "Tanggal Penetapan 06 Juni 2018",
      "Date enacted: 6 June 2018"),
    q("perpres-status", "bpk-perpres-45-2018", "bpk-perpres-45-2018.txt", "Status Berlaku", "Status: in force"),
    q("kbb-title", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "RENCANA TATA RUANG WILAYAH KABUPATEN BANDUNG BARAT TAHUN 2024-2044",
      "Spatial plan of West Bandung Regency, 2024-2044"),
    q("kbb-zone", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "Untuk Kawasan permukiman perkotaan dan permukiman perdesaan yang berada pada radius 2,5 (dua koma lima) kilometer dari "
      "KSN Teropong Bintang Bosscha",
      "For urban and rural settlement areas within a radius of 2.5 (two point five) kilometres of the Bosscha Observatory "
      "national strategic area"),
    q("kbb-lamp-types", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "Membatasi jenis lampu yang dipergunakan untuk penerangan luar, lampu hias, atau lampu iklan;",
      "Limiting the kinds of lamps used for outdoor lighting, decorative lights or advertising lights;"),
    q("kbb-shield", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "Pada radius 2 (dua) kilometer dari Teropong Bintang Bosscha diwajibkan untuk melindungi lampu-lampu luar agar tidak "
      "menyebar ke langit;",
      "Within a radius of 2 (two) kilometres of the Bosscha Observatory, outdoor lamps must be shielded so that their light "
      "does not spread into the sky;"),
    q("kbb-searchlights", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "Membatasi penggunaan lampu-lampu sorot diluar rumah dan pada papan reklame;",
      "Limiting the use of searchlights outside houses and on billboards;"),
    q("kbb-hours", "perda-kbb-2-2024", "perda-kbb-2-2024.txt",
      "Membatasi waktu penggunaan penerangan, yaitu waktu menyalakan lampu hanya pada periode tertentu di malam hari;",
      "Limiting when lighting is used, that is, lamps are switched on only at certain times of the night;"),
    q("kbb-date", "perda-kbb-2-2024", "perda-kbb-2-2024.txt", "pada tanggal 27 Agustus 2024", "on 27 August 2024"),
    q("kbb-promise", "kompas-kbb-2025", "kompas-kbb-2025.txt",
      "Karena itu nanti akan ada regulasi, termasuk sosialisasi ke pelaku wisata dan masyarakat",
      "That is why there will be a regulation, together with outreach to tourism businesses and the public"),
    q("kbb-promise-who", "kompas-kbb-2025", "kompas-kbb-2025.txt", "Bupati Bandung Barat Jeje Richie Ismail",
      "West Bandung Regent Jeje Richie Ismail"),
    q("kbb-promise-date", "kompas-kbb-2025", "kompas-kbb-2025.txt", "Sabtu (22/11/2025)", "Saturday (22/11/2025)"),
    q("kbb-first-step", "kompas-kbb-2025", "kompas-kbb-2025.txt",
      "Untuk tahap awal, Pemkab Bandung Barat menyiapkan lima rekomendasi penataan cahaya.",
      "As a first step, the West Bandung government is preparing five recommendations on lighting."),
    q("kbb-promise-plans", "kompas-kbb-2025", "kompas-kbb-2025.txt",
      "Beberapa di antaranya adalah penggunaan cahaya berwarna warm, pembatasan waktu penggunaan lampu sorot hingga pukul 22.00, "
      "serta pengaturan arah pencahayaan agar tidak mengarah ke langit.",
      "Some of them are using warm-coloured light, limiting searchlights to 10 p.m., and aiming lighting so that it does not "
      "point at the sky."),
    # --- Bosscha's sky and Timau's, measured on the ground (first-hand: the two papers)
    q("bosscha-sky-moonless", "herdiwijaya-2020", "herdiwijaya-2020.txt",
      "From 1692 nightly records, we found that the average brightness on moonless nights reached the 19.70 ± 0.84 and 19.01 ± "
      "0.88 astronomical magnitudes per square arcsecond (mpass), with median values of 19.73 mpass and 19.03 mpass for the AM "
      "and PM periods, respectively."),
    q("bosscha-sky-years", "herdiwijaya-2020", "herdiwijaya-2020.txt",
      "for seven years from 2011 to 2018, using a portable photometer pointed at the zenith."),
    q("bosscha-sky-am-pm", "herdiwijaya-2020", "herdiwijaya-2020.txt",
      "We then divided every night into PM and AM periods and determined the average sky brightness within 4 h before (PM) and "
      "after (AM) local midnight."),
    q("bosscha-sky-new-moon", "herdiwijaya-2020", "herdiwijaya-2020.txt",
      "After selecting data for the 3 days before and after the new-Moon phase"),
    q("timau-sky-sqm", "priyatikanto-2023", "priyatikanto-2023.txt",
      "Based on the data acquired in 470 nights, we obtain a background sky brightness of $\\mu_0=21.86\\pm0.38$ "
      "magnitude/arcsec$^2$."),
    q("timau-sky-meter", "priyatikanto-2023", "priyatikanto-2023.txt",
      "sky brightness data from the Sky Quality Meter (SQM) have been available for almost two years."),
    q("timau-sky-title", "priyatikanto-2023", "priyatikanto-2023.txt",
      "Characterisation of Timau National Observatory using limited in-situ measurements"),
    # --- the 2024 searchlights, Timau
    q("searchlight-venue", "detik-bosscha-2024", "detik-bosscha-2024.txt",
      "Lampu sorot dari salah satu pusat hiburan masyarakat di kawasan Lembang membuat pengamatan bintang di Observatorium "
      "Bosscha lumpuh",
      "Searchlights from one of the public entertainment venues in the Lembang area have paralysed star observation at the "
      "Bosscha Observatory"),
    q("searchlight-night", "detik-bosscha-2024", "detik-bosscha-2024.txt",
      "Bosscha mengunggah efek lampu sorot yang terjadi pada Sabtu (13/7) itu terhadap hasil peneropongan di All Sky Camera dan "
      "teleskop.",
      "Bosscha posted what the searchlights did on Saturday (13/7) to the images from its All Sky Camera and telescope."),
    q("searchlight-data", "detik-bosscha-2024", "detik-bosscha-2024.txt",
      "Lampu sorot mengkontaminasi tangkapan instrumen pengamatan, mengakibatkan hampir keselurahan data pengamatan yang diambil "
      "dari teleskop tidak bisa digunakan",
      "The searchlights contaminated what the observing instruments recorded, so that almost all of the observation data taken "
      "with the telescope could not be used"),
    q("searchlight-date", "detik-bosscha-2024", "detik-bosscha-2024.txt", "Kamis, 18 Jul 2024", "Thursday, 18 July 2024"),
    q("timau-site-2018", "setkab-timau-2018", "setkab-timau-2018.txt",
      "Hal tersebut diungkapkan Thomas Djamaluddin, Kepala LAPAN pada acara Pencanangan Situs Observatorium Nasional pertama milik "
      "LAPAN di Amfoang pada Senin, (9/7).",
      "So said Thomas Djamaluddin, head of LAPAN, at the launch of the site of LAPAN's first national observatory, in Amfoang on "
      "Monday (9/7)."),
    q("timau-park-2018", "setkab-timau-2018", "setkab-timau-2018.txt",
      "Pada Kawasan di sekitar Observatorium juga ditetapkan sebagai Taman Nasional Langit Gelap, yang akan menjadi situs "
      "pariwisata khas Kabupaten Kupang bagi wisatawan yang ingin menikmati keindahan langit di malam hari.",
      "The area around the observatory is also designated a Dark Sky National Park, which will be a tourist site special to Kupang "
      "regency for visitors who want to enjoy the beauty of the night sky."),
    q("timau-park-2018-date", "setkab-timau-2018", "setkab-timau-2018.txt", "Dipublikasikan pada 10 Juli 2018",
      "Published on 10 July 2018"),
    q("timau-lapan-2019", "detik-timau-2019", "detik-timau-2019.txt",
      "Lembaga Penerbangan dan Antariksa Nasional (LAPAN) sedang membangun observatorium nasional di Timau, Amfoang, Kabupaten "
      "Kupang, Nusa Tenggara Timur.",
      "The National Institute of Aeronautics and Space (LAPAN) is building a national observatory at Timau, Amfoang, Kupang "
      "regency, East Nusa Tenggara."),
    q("timau-park-2019", "detik-timau-2019", "detik-timau-2019.txt",
      "wilayah tempat observatorium ini nantinya akan jadi destinasi Taman Nasional Langit Gelap pertama di Indonesia.",
      "the area where this observatory stands will become Indonesia's first dark-sky national park destination."),
    q("timau-park-2019-date", "detik-timau-2019", "detik-timau-2019.txt", "Selasa, 12 Nov 2019", "Tuesday, 12 November 2019"),
    q("timau-lapan-head", "detik-timau-2019", "detik-timau-2019.txt", "Kepala LAPAN Thomas Djamaluddin",
      "LAPAN head Thomas Djamaluddin"),
    q("timau-telescope-size", "detik-timau-2019", "detik-timau-2019.txt",
      "disebutkan Djamal bahwa observatorium di Timau ini akan menjadi rumah bagi teleskop terbesar di Asia Tenggara, dengan "
      "diameter 3,8 meter",
      "Djamal said the Timau observatory will be home to the largest telescope in Southeast Asia, 3.8 metres across"),
    q("timau-park-planned", "brin-wibowo-2025", "brin-wibowo-2025.txt",
      "juga telah direncanakan untuk menjadi kawasan taman langit gelap nasional yang mengikuti standar Asosiasi Langit Gelap "
      "Internasional (IDA)",
      "has also been planned to become a national dark-sky park following the standards of the International Dark-Sky "
      "Association (IDA)"),
    q("timau-park-to-be-built", "brin-wibowo-2025", "brin-wibowo-2025.txt",
      "taman langit gelap yang direncanakan akan dibangun di sekitar wilayah Observatorium Nasional Timau",
      "the dark-sky park that is planned to be built around the Timau National Observatory"),
    q("timau-park-policy", "brin-nuraeni-2025", "brin-nuraeni-2025.txt",
      "langkah strategis yang direncanakan adalah menjadikan kawasan di sekitar observatorium Timau menjadi kawasan taman langit "
      "gelap yang membatasi pencahayaan buatan sesuai dengan standar Asosiasi Langit Gelap Internasional (IDA)",
      "the strategic step planned is to make the area around the Timau observatory a dark-sky park that limits artificial "
      "lighting to the standards of the International Dark-Sky Association (IDA)"),
    q("timau-first-light", "itb-timau-2026", "itb-timau-2026.txt",
      "Pada tanggal 27 Maret kamera Trioptika rgi dipasang dan langsung diujikan dengan mengarahkan teleskop ke Bulan dan "
      "planet Jupiter.",
      "On 27 March the Trioptika rgi camera was mounted and tested at once by pointing the telescope at the Moon and the "
      "planet Jupiter."),
    q("timau-first-light-passed", "itb-timau-2026", "itb-timau-2026.txt",
      "Teleskop telah melewati fase engineering first light dengan baik.",
      "The telescope has passed the engineering first light stage well."),
    q("timau-first-light-year", "itb-timau-2026", "itb-timau-2026.txt",
      "Tanggal 24-30 Maret 2026 menjadi momen penting bagi teleskop besar berdiameter 3,8 meter di Gunung Timau.",
      "24-30 March 2026 was an important moment for the large 3.8-metre telescope on Mount Timau."),
    q("timau-science-light", "itb-timau-2026", "itb-timau-2026.txt",
      "Kita nantikan babak berikutnya menuju scientific first light yang diharapkan pada bulan Juni-Juli tahun ini.",
      "We look forward to the next stage, scientific first light, expected in June-July this year."),
    q("timau-built", "cnn-timau-2026", "cnn-timau-2026.txt",
      "Arif mengatakan perkembangan pembangunan teleskop telah mencapai sekitar 95 persen.",
      "Arif said the telescope's construction had reached about 95 percent."),
    q("timau-built-who", "cnn-timau-2026", "cnn-timau-2026.txt", "ujar Kepala BRIN Arif Satria dalam keterangannya, Kamis (7/5).",
      "said BRIN head Arif Satria in a statement on Thursday (7/5)."),
    # --- Laws abroad
    q("si-upward", "slovenia-2007", "slovenia-2007.txt",
      "Za razsvetljavo, ki je vir svetlobe po tej uredbi, se uporabljajo svetilke, katerih delež svetlobnega toka, ki seva "
      "navzgor, je enak 0%.",
      "Lighting that is a light source under this decree uses luminaires whose share of light radiated upwards is 0%."),
    q("si-energy", "slovenia-2007", "slovenia-2007.txt",
      "Letna poraba elektrike vseh svetilk, ki so na območju posamezne občine vgrajene v razsvetljavo občinskih cest in "
      "razsvetljavo javnih površin, ki jih občina upravlja, izračunana na prebivalca s stalnim ali začasnim prebivališčem v tej "
      "občini, ne sme presegati ciljne vrednosti 44,5 kWh.",
      "The yearly electricity use of all luminaires in a municipality's road lighting and in the lighting of public areas it "
      "manages, per permanent or temporary resident, must not exceed the target value of 44.5 kWh."),
    q("si-in-force", "slovenia-2007", "slovenia-2007.txt", "VELJAVNOST: od 22.9.2007", "IN FORCE: from 22.9.2007"),
    q("si-current", "slovenia-2007", "slovenia-2007.txt", "Status čistopisa na današnji dan, 17.10.2026: AKTUALEN.",
      "Status of the consolidated text today, 17.10.2026: current."),
    q("hr-title", "croatia-2019", "croatia-2019.txt", "NN 14/2019 (7.2.2019.), Zakon o zaštiti od svjetlosnog onečišćenja",
      "Official Gazette 14/2019 (7.2.2019), Act on Protection from Light Pollution"),
    q("hr-lamp", "croatia-2019", "croatia-2019.txt",
      "čiji udio svjetlosnog toka iznad horizontalne ravnine mora biti 0,0 %, uz maksimalnu koreliranu temperaturu boje do "
      "najviše 3000 K",
      "whose share of light above the horizontal plane must be 0.0%, with a correlated colour temperature of at most 3000 K"),
    q("hr-beams", "croatia-2019", "croatia-2019.txt",
      "Zabranjeno je: 1. rabiti svjetlosne snopove bilo kakve vrste ili oblika usmjerene prema nebu ili prema prirodnom vodnom "
      "tijelu",
      "It is forbidden: 1. to use light beams of any kind or shape aimed at the sky or at a natural body of water"),
    q("hr-protected", "croatia-2019", "croatia-2019.txt",
      "u zaštićenim područjima, radi očuvanja ekosustava i bioraznolikosti, postavljati svjetiljke korelirane temperature boje "
      "svjetlosti iznad 2200 K te osvijetljene oglasne ploče",
      "in protected areas, to preserve ecosystems and biodiversity, to install luminaires with a correlated colour temperature "
      "above 2200 K, or lit billboards"),
    q("hr-in-force", "croatia-2019", "croatia-2019.txt", "a stupa na snagu 1. travnja 2019.",
      "and comes into force on 1 April 2019."),
    q("fr-title", "france-2018", "france-2018.txt",
      "Arrêté du 27/12/18 relatif à la prévention, à la réduction et à la limitation des nuisances lumineuses",
      "Order of 27/12/18 on preventing, reducing and limiting light nuisance"),
    q("fr-windows", "france-2018", "france-2018.txt",
      "Les éclairages de vitrines de magasins de commerce ou d'exposition sont éteints à 1 heure du matin au plus tard ou 1 heure "
      "après la cessation de l'activité si celle-ci est plus tardive et sont allumées à 7 heures du matin au plus tôt",
      "Shop and showroom window lighting is switched off by 1 a.m. at the latest, or 1 hour after business ends if that is "
      "later, and switched on no earlier than 7 a.m."),
    q("fr-upward", "france-2018", "france-2018.txt",
      "au-dessus de l'horizontale est strictement inférieure à 1 %, en agglomération et hors agglomération.",
      "above the horizontal is strictly below 1%, inside and outside built-up areas."),
    q("fr-colour", "france-2018", "france-2018.txt",
      "la température de couleur ne dépasse pas la valeur maximale de 3 000 K en agglomération et hors agglomération.",
      "the colour temperature does not exceed 3,000 K, inside and outside built-up areas."),
    q("cl-title", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "ESTABLECE NORMA DE EMISIÓN DE LUMINOSIDAD ARTIFICIAL GENERADA POR ALUMBRADOS DE EXTERIORES",
      "Establishes the emission standard for artificial light from outdoor lighting"),
    q("cl-number", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt", "Núm. 1.- Santiago, 5 de enero de 2022.",
      "No. 1. Santiago, 5 January 2022."),
    q("cl-published", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt", "Núm. 43.679 | Miércoles 18 de Octubre de 2023",
      "No. 43,679 | Wednesday 18 October 2023"),
    q("cl-scope", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "Artículo 2. Ámbito Territorial. La presente norma de emisión se aplicará en todo el territorio nacional.",
      "Article 2. Territorial scope. This emission standard applies to the whole of the national territory."),
    q("cl-hours-decorative", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "4. Límite horario. El alumbrado ornamental y decorativo deberá ser apagado entre las 00:00 horas y las 07:00 horas. "
      "Excepcionalmente, el alumbrado ornamental y decorativo podrá mantenerse encendido, por más del tiempo señalado, durante "
      "el desarrollo de actividades debidamente autorizadas por el Delegado Presidencial Regional",
      "4. Time limit. Ornamental and decorative lighting must be switched off between 00:00 and 07:00. Exceptionally, it may "
      "stay on for longer during activities duly authorised by the Regional Presidential Delegate"),
    q("cl-hours-sports", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "El alumbrado deportivo y recreacional deberá ser apagado entre las 00:00 horas y las 07:00 horas. Excepcionalmente, "
      "durante el desarrollo de actividades tales como eventos masivos desarrollados en los recintos deportivos y recreacional, "
      "debidamente autorizados por el Delegado Presidencial Regional o el municipio respectivo",
      "Sports and recreational lighting must be switched off between 00:00 and 07:00. Exceptionally, during activities such as "
      "mass events at sports and recreational venues, duly authorised by the Regional Presidential Delegate or the "
      "municipality"),
    q("cl-hours-advertising", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "Adicionalmente, todos los avisos y letreros luminosos e iluminados deberán ser apagados a partir de las 00:00 horas y "
      "hasta las 07:00 horas.",
      "In addition, all luminous and lit advertisements and signs must be switched off from 00:00 until 07:00."),
    q("cl-in-force", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "Artículo 20. La presente norma entrará en vigencia una vez transcurridos 12 meses desde su publicación en el Diario "
      "Oficial.",
      "Article 20. This standard comes into force 12 months after its publication in the Official Gazette."),
    q("cl-upward-decree", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "1.2. Una distribución de intensidad luminosa de 0 candelas, para un ángulo gama mayor a 90°, por cada 1.000 lúmenes de "
      "luminaria.",
      "1.2. A luminous intensity of 0 candelas, at gamma angles above 90° (above the horizontal), per 1,000 lumens of the "
      "luminaire."),
    q("cl-upward-which", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "Artículo 5. Límites para alumbrado peatonal, vehicular e industrial.",
      "Article 5. Limits for pedestrian, road and industrial lighting."),
    q("cl-spectrum-decree", "chile-ds1-2022-decree", "chile-ds1-2022-decree.txt",
      "3.1. En las Áreas de Protección Especial, las luminarias, no podrán exceder los valores de la Tabla 2. 3.2. En el resto "
      "del territorio nacional, las luminarias, no podrán exceder los valores de la Tabla 3.",
      "3.1. In Special Protection Areas, luminaires may not exceed the values of Table 2. 3.2. In the rest of the national "
      "territory, luminaires may not exceed the values of Table 3."),
    q("cl-upward", "chile-ds1-2022", "chile-ds1-2022.txt", "Restricción emisión al hemisferio superior",
      "Limit on light sent into the upper hemisphere"),
    q("cl-blue", "chile-ds1-2022", "chile-ds1-2022.txt", "Restricción al espectro azul 7% nacional 1% APE",
      "Limit on blue light: 7% nationally, 1% in special protection areas"),
    q("cl-hours-from", "chile-ds1-2022", "chile-ds1-2022.txt", "Restricción Horaria Desde el 19 de Octubre de 2024",
      "Time limit: from 19 October 2024"),
    q("cl-1999", "chile-ds1-2022", "chile-ds1-2022.txt",
      "La Norma Lumínica en Chile se dicta el año 1999 para proteger la Observación Astronómica",
      "Chile's lighting standard was first issued in 1999 to protect astronomical observation"),
    q("es-title", "spain-ley-31-1988", "spain-ley-31-1988.txt",
      "LEY 31/1988, de 31 de octubre, sobre Protección de la Calidad Astronómica de los Observatorios del Instituto de "
      "Astrofísica de Canarias.",
      "LAW 31/1988 of 31 October on protecting the astronomical quality of the observatories of the Canary Islands "
      "Astrophysics Institute."),
    q("es-la-palma", "spain-ley-31-1988", "spain-ley-31-1988.txt",
      "la isla de La Palma quedarán sujetos a las limitaciones establecidas en la presente Ley.",
      "the island of La Palma shall be subject to the limits set in this Law."),
    q("es-horizon", "spain-ley-31-1988", "spain-ley-31-1988.txt", "deberán evitar la emisión de luz por encima del horizonte",
      "must avoid sending light above the horizon"),
    q("kr-act", "korea-2012", "korea-2012.txt", "Act No. 11261, Feb. 1, 2012"),
    q("kr-in-force", "korea-2012", "korea-2012.txt",
      "This Act shall enter into force one year after the date of its promulgation."),
    q("kr-definition", "korea-2012", "korea-2012.txt",
      "means a condition in which excessive light resulted from inappropriate use of artificial lighting or light leaked to the "
      "outside of its illumination field disturbs the healthy and pleasant lives of citizens or causes harm to the environment"),
    q("cz-first", "czech-mzp", "czech-mzp.txt",
      "čímž se ČR stala první zemí světa s celostátní zákonnou úpravou týkající se světelného znečištění",
      "making the Czech Republic the first country in the world with a nationwide legal rule on light pollution"),
    q("cz-never", "czech-mzp", "czech-mzp.txt",
      "Konkrétní opatření měla být součástí zvláštního prováděcího předpisu, k jehož vydání ovšem nikdy nedošlo.",
      "The specific measures were to be set in a separate implementing regulation, which was never issued."),
    q("cz-cut-back", "czech-mzp", "czech-mzp.txt",
      "Další novelizací zákona byly části týkající se světelného znečištění postupně zrušeny z důvodu absence věcného a "
      "právního vztahu.",
      "Later amendments of the act gradually repealed the parts on light pollution, because they had no real or legal link "
      "to it."),
    q("cz-replaced", "czech-mzp", "czech-mzp.txt",
      "Zákon č. 86/2002 Sb. byl nahrazen zákonem č. 201/2012 Sb., o ochraně ovzduší, který již o problematice světelného "
      "znečištění nehovoří",
      "Act No. 86/2002 was replaced by Act No. 201/2012 on air protection, which no longer deals with light pollution"),
    q("cz-repeal", "czech-201-2012", "czech-201-2012.txt",
      "Zrušuje se: 1. Zákon č. 86/2002 Sb., o ochraně ovzduší a o změně některých dalších zákonů (zákon o ochraně ovzduší).",
      "Repealed: 1. Act No. 86/2002 on air protection and amending certain other acts (Air Protection Act)."),
    q("cz-effective", "czech-201-2012", "czech-201-2012.txt", "Tento zákon nabývá účinnosti dnem 1. září 2012",
      "This Act takes effect on 1 September 2012"),
    q("de-41a", "germany-bnatschg", "germany-bnatschg.txt", "§ 41a (zukünftig in Kraft)", "§ 41a (comes into force in future)"),
    q("de-41a-2021", "germany-bnatschg", "germany-bnatschg.txt",
      "(Einfügung § 41a) tritt entgegen Art. 4 Abs. 1 gem. Art. 4 Abs. 3 G v. 18.8.2021 I 3908 zukünftig in Kraft",
      "(insertion of § 41a) comes into force in future, under Art. 4(3) and not Art. 4(1) of the Act of 18.8.2021"),
    q("de-41a-light", "germany-bnatschg", "germany-bnatschg.txt",
      "zum Schutz von Tieren und Pflanzen wild lebender Arten vor nachteiligen Auswirkungen von Lichtimmissionen 1. Grenzwerte "
      "für Lichtemissionen, die von Beleuchtungen im Sinne von § 41a Absatz 1 Satz 1 und 2 nicht überschritten werden dürfen, "
      "festzulegen",
      "to protect wild animals and plants from the harm done by light: 1. to set limits on light emissions that lighting under "
      "§ 41a(1), sentences 1 and 2, must not exceed"),
    q("de-reserves", "germany-bnatschg", "germany-bnatschg.txt",
      "In Naturschutzgebieten ist im Außenbereich nach § 35 des Baugesetzbuches die Neuerrichtung von Beleuchtungen an Straßen "
      "und Wegen sowie von beleuchteten oder lichtemittierenden Werbeanlagen verboten.",
      "In nature reserves outside built-up areas (as defined in § 35 of the Building Code), putting up new lighting on roads "
      "and paths, and new lit or light-emitting advertising, is banned."),
    q("de-amended", "germany-bnatschg", "germany-bnatschg.txt", "Zuletzt geändert durch Art. 2 G v. 30.9.2026 I Nr. 286",
      "Last amended by Art. 2 of the Act of 30.9.2026 (Federal Law Gazette I No. 286)"),
    # --- DarkSky places (the per-type and per-country counts are added below, from DARKSKY_TYPES and DARKSKY_COUNTRIES)
    q("ds-archive", "darksky-directory", "darksky-directory-2026-10-06.txt", "web.archive.org/web/20261006174825"),
    q("ds-programme", "nps-organ-pipe-2026", "nps-organ-pipe-2026.txt",
      "The International Dark Sky Places Program was founded in 2001 as a non-regulatory and voluntary program to encourage "
      "communities, parks, and protected areas around the world to preserve and protect dark sites through responsible "
      "lighting practices and public education."),
    q("ds-places-22", "darksky-places", "darksky-places-2026-10-04.txt",
      "There are now over 160,000 square kilometers of protected land and night skies in 22 countries on 6 continents"),
    # --- Effects: sea turtles
    q("turtle-title", "kkp-ran-penyu", "kkp-ran-penyu.txt", "RENCANA AKSI NASIONAL (RAN) KONSERVASI PENYU",
      "National Action Plan (RAN) for Sea Turtle Conservation"),
    q("turtle-species", "kkp-ran-penyu", "kkp-ran-penyu.txt",
      "Enam dari tujuh spesies penyu yang ada di dunia dapat ditemukan diwilayah perairan Indonesia,",
      "Six of the world's seven sea-turtle species can be found in Indonesian waters,"),
    q("turtle-nesting", "kkp-ran-penyu", "kkp-ran-penyu.txt",
      "empatspesies diantaranya bahkan melakukan aktivitas peneluran di sepanjang wilayah pesisir Indonesia.",
      "and four of these species even nest along Indonesia's coasts."),
    q("turtle-light", "cms-res-13-5", "cms-res-13-5.txt",
      "including avoidance by marine turtles of nesting on beaches that are artificially lit, and death of marine turtle "
      "hatchlings by drawing them to artificial lights away from the ocean"),
    q("turtle-cms-adopted", "cms-res-13-5", "cms-res-13-5.txt",
      "Adopted by the Conference of the Parties at its 15th Meeting (Campo Grande, March 2026)"),
    q("turtle-iosea", "iosea-2008", "iosea-2008.txt", "Indonesia (31.03.05)"),
    q("turtle-iosea-name", "iosea-2008", "iosea-2008.txt",
      "Indian Ocean – South-East Asian Marine Turtle Memorandum of Understanding"),
    # --- Effects: insects, pollination, corals
    q("insects-estimate", "owens-2020", "owens-2020.txt", "Some estimates suggest that one"),
    q("insects-third", "owens-2020", "owens-2020.txt",
      "third of insects attracted to stationary artificial light sources die before morning, either through exhaustion or "
      "predation"),
    q("insects-cited-to", "owens-2020", "owens-2020.txt", "(Eisenbeis, 2006; Frank, 2006; Yoon et al., 2010)"),
    q("insects-eisenbeis", "owens-2020", "owens-2020.txt",
      "Eisenbeis, G., 2006. Artificial night lighting and insects: attraction of insects to streetlamps in a rural setting in "
      "Germany. In: Rich, C., Longcore, T. (Eds.), Ecological Consequences of Artificial Night Lighting. Island Press, "
      "Washington, D.C, pp. 281–304."),
    q("pollination-paper-visits", "knop-2017", "knop-2017-nature.txt",
      "In artificially illuminated plant–pollinator communities, nocturnal visits to plants were reduced by 62% compared to "
      "dark areas."),
    q("pollination-paper-fruits", "knop-2017", "knop-2017-nature.txt",
      "Notably, this resulted in an overall 13% reduction in fruit set of a focal plant even though the plant also received "
      "numerous visits by diurnal pollinators."),
    q("pollination-paper-where", "knop-2017", "knop-2017-nature.txt",
      "Eva Knop and colleagues put this theory to the test in a field experiment in Switzerland."),
    q("pollination-visits", "unibe-2017", "knop-2017-unibe.txt",
      "on meadows with experimentally set up street lights, the nocturnal pollination visits were 62% lower than in the unlit "
      "areas"),
    q("pollination-fruits", "unibe-2017", "knop-2017-unibe.txt", "the average number of fruits per plants was around 13% lower"),
    q("pollination-where", "unibe-2017", "knop-2017-unibe.txt", "as the study in the Bernese Prealps shows"),
    q("pollination-plant", "unibe-2017", "knop-2017-unibe.txt",
      "The team investigated a total of 100 cabbage thistles, which were growing on five meadows experimentally illuminated with "
      "LED street lamps, and five meadows without artificial light."),
    q("coral-title", "davies-2023", "davies-2023.txt",
      "Global disruption of coral broadcast spawning associated with artificial light at night"),
    q("coral-what", "davies-2023", "davies-2023.txt",
      "Coral broadcast spawning events - in which gametes are released on certain nights predictably in relation to lunar cycles"),
    q("coral-spawning", "davies-2023", "davies-2023.txt",
      "For the majority of genera, corals exposed to light pollution are spawning between one and three days closer to the full "
      "moon compared to those on unlit reefs."),
    q("coral-records", "davies-2023", "davies-2023.txt",
      "we analyze a global dataset of 2135 spawning observations from the 21st century"),
    q("coral-risk", "davies-2023", "davies-2023.txt",
      "Advancing the timing of mass spawning could decrease the probability of gamete fertilization and survival"),
    # --- Effects: health
    q("ama-3000k", "ama-2016-report", "ama-2016-report.txt",
      "That our AMA encourage the use of 3000K or lower lighting for outdoor installations such"),
    q("ama-blue-policy", "ama-2016-report", "ama-2016-report.txt",
      "That our AMA encourage minimizing and controlling blue-rich environmental lighting by"),
    q("ama-warmer", "ama-2016-report", "ama-2016-report.txt",
      "eye still perceives the light as “white,” but it is slightly warmer in tone, and has about 21% of its"),
    q("ama-4000k-blue", "ama-2016-report", "ama-2016-report.txt",
      "Twenty-nine percent of the spectrum of 4000K LED lighting is"),
    q("ama-adopted", "ama-2016-release", "ama-2016-release.txt",
      "AMA adopts guidance to reduce harm from high intensity street lights"),
    q("ama-adopted-date", "ama-2016-release", "ama-2016-release.txt", "Jun 14, 2016"),
    q("lai-rr", "lai-2021", "lai-2021.txt",
      "Participants in the highest LAN exposure category were associated with higher risk of breast cancer in reference to those "
      "in the lowest (SRR: 1.12; 95% CI: 1.06-1.18; I2 = 39% for outdoor LAN"),
    q("lai-studies", "lai-2021", "lai-2021.txt", "A total 14 studies"),
    q("lai-indoor-outdoor", "lai-2021", "lai-2021.txt",
      "We included all observational human studies wherein the exposure variable was LAN measured in indoor and outdoor "
      "environments, and the outcome was breast cancer."),
    q("lai-rr-indoor", "lai-2021", "lai-2021.txt", "and SRR: 1.13; 95%CI: 1.05-1.21; I2 = 19% for indoor LAN)."),
    q("lai-countries", "lai-2021", "lai-2021.txt", "across seven countries"),
    q("lai-grade", "lai-2021", "lai-2021.txt",
      "The final rate of confidence in the body of evidence generated was graded as 'moderate' based on GRADE guideline."),
    q("iarc-2a", "iarc-2019", "iarc-2019-qa.txt",
      "the final conclusion is that night shift work is probably carcinogenic to humans (Group 2A)."),
    q("iarc-defined", "iarc-2019", "iarc-2019-qa.txt",
      "The Working Group defined night shift work as work, including transmeridian air travel, during the regular sleeping hours "
      "of the general population."),
    # --- Effects: the stars we can see
    q("kyba-rate", "kyba-2023", "kyba-2023.txt",
      "We find that the change in the number of visible stars reported by Globe at Night participants is equivalent to a 9.6% "
      "per year annual increase in sky brightness, averaged over the locations of"),
    q("kyba-years", "kyba-2023", "kyba-2023.txt",
      "Citizen scientists report global rapid reductions in the visibility of stars from 2011 to 2022."),
    q("noirlab-child", "noirlab-2023", "noirlab-2023.txt",
      "At this rate of change, a child born in a location where 250 stars were visible would be able to see only abound 100 by "
      "the time they turned 18"),
    q("noirlab-where", "noirlab-2023", "noirlab-2023.txt",
      "They focused on data from Europe and North America, since these regions had a sufficient distribution of observations "
      "across the land area as well as throughout the decade studied."),
    q("noirlab-developing", "noirlab-2023", "noirlab-2023.txt",
      "The paper notes that the sky is likely brightening more quickly in developing countries, where satellite observations "
      "indicate the prevalence of artificial lighting is growing at a higher rate."),
    q("noirlab-satellites", "noirlab-2023", "noirlab-2023.txt",
      "This is much greater than the roughly 2% per year global increase in surface brightness measured by satellites."),
    q("noirlab-blue", "noirlab-2023", "noirlab-2023.txt",
      "there are no current instruments monitoring the whole Earth that can detect wavelengths shorter than 500 nanometers"),
    q("noirlab-led", "noirlab-2023", "noirlab-2023.txt",
      "White LEDs, now increasingly commonly used in high-efficiency outdoor lighting, have a peak in emission between 400 and "
      "500 nanometers."),
    q("noirlab-blue-reason", "noirlab-2023", "noirlab-2023.txt",
      "This could be one of the reasons behind the discrepancy between satellite measurements and the sky conditions reported by"),
    q("falchi-dnb-blue", "falchi-2016", "falchi-2016.txt",
      "The DNB is sensitive to light in the range 0.5 to 0.9 μm, so its sensitivity spans out into the near-infrared region, "
      "beyond the range of the human eye, whereas it leaves out the blue and violet parts of the visible spectrum."),
    # --- Effects: star lore
    q("java-guide", "daldjoeni-1987", "daldjoeni-1987.txt",
      "functions well as a practical guide for agricultural activities for the rural peasants in Central Java."),
    q("java-1855", "daldjoeni-1987", "daldjoeni-1987.txt", "has been chosen as it is well documented since 1855."),
    q("java-stars", "daldjoeni-1987", "daldjoeni-1987.txt",
      "the Belt of Orion) and Bintang Wuluh (Pleaides and, probably, includes Eta Tauri) are"),
    q("java-luku", "daldjoeni-1987", "daldjoeni-1987.txt", "Almost always, bintang Luku"),
    q("java-season", "daldjoeni-1987", "daldjoeni-1987.txt", "employed to note the beginning of the season."),
    q("java-fields", "daldjoeni-1987", "daldjoeni-1987.txt",
      "that when the Orion's belt is invisible work in the fields ceases and its morning rise (in December) indicates the "
      "beginning of the agricultural years."),
    q("timau-kuahain", "brin-wibowo-2025", "brin-wibowo-2025.txt",
      "Penduduk lokal di sekitar Gunung Timau mengetahui waktu untuk mulai bercocok tanam dengan melihat terbitnya empat bintang "
      "yang dalam bahasa daerah disebut Kuaha’in.",
      "Local people around Mount Timau know when to start planting by watching four stars rise, called Kuaha'in in the local "
      "language."),
    q("timau-kuahain-stars", "brin-wibowo-2025", "brin-wibowo-2025.txt",
      "Keempat bintang ini diduga adalah bintang Capella, Betelgeuse, Sirius, dan Procyon",
      "These four stars are thought to be Capella, Betelgeuse, Sirius and Procyon"),
    q("mandar-where", "rasyid-2021", "rasyid-2021.txt",
      "A neighbouring ethnic group in West Sulawesi, the Mandar, also had a strong seafaring tradition. Like their Bugis "
      "counterparts, they relied upon the stars in their navigation."),
    q("mandar-ten", "rasyid-2021", "rasyid-2021.txt",
      "In this chapter, we identify and describe ten different stars or star patterns that were used in Mandar navigation"),
    q("mandar-fading", "rasyid-2021", "rasyid-2021.txt", "They are presently unknown to most young Mandar seafarers."),
    # --- Street lighting's electricity
    q("pju-table", "bps-neraca-energi-2025", "bps-neraca-energi-2020-2024.txt",
      "Listrik yang Dijual Menurut Jenis Pelanggan (GWh), 2022–2024 20 Table Electricity Sold by Type of Customer (GWh), "
      "2022–2024"),
    q("pju-gwh", "bps-neraca-energi-2025", "bps-neraca-energi-2020-2024.txt",
      "4. Penerangan Jalan Umum / 3 582 3 615 3 528 Street Lighting",
      "4. Public street lighting: 3,582 (2022), 3,615 (2023), 3,528 (2024)"),
    q("pju-columns", "bps-neraca-energi-2025", "bps-neraca-energi-2020-2024.txt", "2022 2023 2024* Type of Power Plant"),
    q("pju-preliminary", "bps-neraca-energi-2025", "bps-neraca-energi-2020-2024.txt",
      "* Angka Sementara/ Preliminary Figures"),
    q("pln-sales", "esdm-statistik-2024", "esdm-statistik-2024.txt", "Penjualan tenaga listrik PLN tahun 2024 sebesar 306.219.424 MWh",
      "PLN's electricity sales in 2024 were 306,219,424 MWh"),
    # --- Sky atlas
    q("falchi-row", "falchi-2016", "falchi-2016.txt", "Indonesia 7.0 93.0 83.2 64.5 24.8 6.3 60.9 39.1 17.7 6.4 0.6 0.1"),
    q("falchi-table", "falchi-2016", "falchi-2016.txt",
      "Table 2. Percentages of population and area under the specified artificial sky brightness (μcd/m2)."),
    q("falchi-columns", "falchi-2016", "falchi-2016.txt",
      "Brightness (μcd/m2) ≤1.7 >1.7 >14 >87 >688 >3000 ≤1.7 >1.7 >14 >87 >688 >3000 Population (%) Area (%)"),
    q("falchi-polluted", "falchi-2016", "falchi-2016.txt",
      "live under light-polluted skies (that is, where artificial sky brightness at the zenith is >14 μcd/m2)"),
    q("falchi-levels", "falchi-2016", "falchi-2016.txt",
      "from 8 to 50% above natural nighttime brightness (14 to 87 μcd/m2; green); from 50% above natural to the level of light "
      "under which the Milky Way is no longer visible (87 to 688 μcd/m2; yellow); from Milky Way loss to estimated cone "
      "stimulation (688 to 3000 μcd/m2; red); and very high nighttime light intensities, with no dark adaption for human eyes "
      "(>3000 μcd/m2; white)"),
    q("falchi-pristine", "falchi-2016", "falchi-2016.txt",
      "(i) Up to 1% above the natural light (0 to 1.7 μcd/m2)—pristine sky"),
    q("falchi-no-adapt", "falchi-2016", "falchi-2016.txt",
      "(vi) Very high nighttime light intensities (>3000 μcd/m2)—night adaptation is no longer possible for human eyes"),
    q("falchi-natural", "falchi-2016", "falchi-2016.txt",
      "We chose 22.0 mag/arcsec2, corresponding to 174 μcd/m2, as a typical brightness of the night sky background"),
    q("falchi-2014", "falchi-2016", "falchi-2016.txt",
      "At the time of the creation of the atlas, the EOG had completed processing of 6 months of DNB data from 2014: May, June, "
      "September, October, November, and December."),
    q("falchi-1am", "falchi-2016", "falchi-2016.txt",
      "As a reminder, the results presented here are computed for 1 a.m. observations to match satellite overpasses, implying "
      "that the situation in the early evening is even worse."),
    q("falchi-world", "falchi-2016", "falchi-2016.txt",
      "We found that about 83% of the world’s population and more than 99% of the U.S. and European populations live under "
      "light-polluted skies"),
    q("falchi-world-mw", "falchi-2016", "falchi-2016.txt",
      "Due to light pollution, the Milky Way is not visible to more than one-third of humanity"),
    q("falchi-mag-scale", "falchi-2016", "falchi-2016.txt",
      "This level corresponds to an approximate total sky brightness of between 20.6 and 20.0 mag/arcsec2 (0.6 to 1.1 mcd/m2)."),
    # --- Nyepi
    q("nyepi-drop", "karang-2021", "uhero-nyepi.txt",
      "We find that total top-of-atmosphere radiance on the Indonesian island of Bali decreases by close to 100% during the Hindu "
      "holiday of Nyepi, relative to counterfactual islands."),
    q("nyepi-title", "karang-2021", "uhero-nyepi.txt", "Detecting religion from space: Nyepi Day in Bali"),
    q("nyepi-crossref-title", "karang-2021", "crossref-karang-2021.txt", "Title: Detecting religion from space: Nyepi Day in Bali"),
    q("nyepi-authors", "karang-2021", "crossref-karang-2021.txt",
      "Authors: Karang, I Wayan Gede Astawa; Ceria, Alemarie; Lynham, John"),
    q("nyepi-pln-drop", "detik-bali-pln-2024", "detik-bali-pln-2024.txt",
      "setiap perayaan Nyepi rata-rata terjadi penurunan beban puncak listrik berkisar 35 persen",
      "at each Nyepi the peak electricity load falls, on average, by around 35 percent"),
    q("nyepi-pln-who", "detik-bali-pln-2024", "detik-bali-pln-2024.txt", "Manager Komunikasi PT PLN (Persero) UID Bali, I Made Arya",
      "PLN Bali's communications manager, I Made Arya"),
    q("nyepi-power-on", "detik-bali-pln-2024", "detik-bali-pln-2024.txt",
      "Dia memastikan tidak ada pemadaman listrik saat Nyepi, kecuali lampu jalan yang biasanya akan dipadamkan oleh Dinas "
      "Perhubungan setempat.",
      "He confirmed there are no power cuts during Nyepi, except for street lights, which the local transport office usually "
      "switches off."),
    q("nyepi-nusa-penida", "detik-bali-pln-2024", "detik-bali-pln-2024.txt",
      "Untuk Nusa Penida, Arya melanjutkan, biasanya listrik dipadamkan selama Nyepi sesuai kesepakatan bersama.",
      "On Nusa Penida, Arya went on, the power is usually switched off during Nyepi by common agreement."),
    q("nyepi-2024-forecast", "detik-bali-pln-2024", "detik-bali-pln-2024.txt",
      "PT PLN (Persero) UID Bali memprediksi beban puncak listrik di Bali saat Nyepi mendatang, 11 Maret 2024, mencapai 919 "
      "megawatt (MW). Sedangkan, beban puncak tertinggi setrum yang pernah terjadi selama 2024 di Pulau Dewata sebesar 1.107 MW.",
      "PLN Bali expects Bali's peak electricity load on the coming Nyepi, 11 March 2024, to reach 919 megawatts (MW). The "
      "highest peak so far in 2024 on the island was 1,107 MW."),
    q("nyepi-pln-date", "detik-bali-pln-2024", "detik-bali-pln-2024.txt", "Selasa, 05 Mar 2024", "Tuesday, 5 March 2024"),
    # --- Electrification
    q("re-ratio", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "Rasio Elektrifikasi (RE) Nasional sebesar 99,83%, dengan rincian RE PLN sebesar 98,45%, RE Non PLN sebesar 0,98% dan "
      "RE LTSHE sebesar 0,39%.",
      "a national electrification ratio of 99.83%, made up of 98.45% from PLN, 0.98% from other suppliers and 0.39% from "
      "LTSHE solar lamps."),
    q("re-q4", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "Realisasi Triwulan IV tahun 2024 dari RE dan RD Nasional ditetapkan pada 5 Februari 2025 di Jakarta. Rasio "
      "Elektrifikasi nasional meningkat menjadi 99,83%",
      "The national ratios for the fourth quarter of 2024 were set on 5 February 2025 in Jakarta. The national electrification "
      "ratio rose to 99.83%"),
    q("re-households", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "dengan total rumah tangga berlistrik nasional berjumlah 85.844.540 rumah tangga.",
      "with 85,844,540 households with electricity in total."),
    q("re-q3", "esdm-lkj-2024", "esdm-lkj-2024.txt", "Pada Triwulan III tahun 2024, RE Nasional meningkat menjadi 99,82%",
      "In the third quarter of 2024 the national electrification ratio rose to 99.82%"),
    q("re-ltshe-q3", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "dan 338.569 rumah tangga masih bergantung pada Lampu Tenaga Surya Hemat Energi (LTSHE)",
      "and 338,569 households still rely on energy-saving solar lamps (LTSHE)"),
    q("re-ltshe-what", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "Program ini merupakan inisiatif Kementerian ESDM yang dilaksanakan pada tahun 2017-2019 untuk memberikan akses penerangan "
      "bagi masyarakat di wilayah Tertinggal, Terdepan, dan Terluar (3T).",
      "This programme is an initiative of the energy ministry, carried out in 2017-2019, to give lighting to people in "
      "underdeveloped, frontier and outermost (3T) areas."),
    q("re-ltshe-life", "esdm-lkj-2024", "esdm-lkj-2024.txt", "sistem LTSHE memiliki umur pakai sekitar tiga hingga lima tahun",
      "LTSHE systems last about three to five years"),
    q("re-ltshe-state", "esdm-lkj-2024", "esdm-lkj-2024.txt",
      "Dengan demikian, saat ini sebagian besar perangkat LTSHE yang telah didistribusikan diperkirakan telah melewati masa "
      "operasionalnya atau mengalami penurunan kinerja.",
      "So most of the LTSHE kits handed out are now estimated to be past their working life or to be working less well."),
    q("re-ltshe-batteries", "esdm-lkj-2024", "esdm-lkj-2024.txt", "Namun, baterai sistem LTSHE telah melewati umur pakai",
      "However, the LTSHE systems' batteries have passed their service life"),
    q("re-ltshe-broken", "esdm-lkj-2024", "esdm-lkj-2024.txt", "sehingga sebagian besar diperkirakan tidak lagi berfungsi",
      "so most are estimated to no longer work"),
    # --- Fishing boats
    q("boats-counts", "lumban-gaol-2019", "crossref-lumban-gaol-2019.txt",
      "jumlah rata-rata kapal penangkap ikan menggunakan lampu untuk operasi penangkapan ikan di fase bulan terang badalah 230 "
      "unit sedangkan fase bulan gelap adalah 1.118 unit",
      "the average number of fishing boats using lamps to fish was 230 in the bright-moon phase and 1,118 in the dark-moon "
      "phase"),
    q("boats-data", "lumban-gaol-2019", "crossref-lumban-gaol-2019.txt",
      "Kami menggunakan data harian sensor satelit Visible Infrared Imaging Radiometer Suite (VIIRS) Day/Night Band (DNB) untuk "
      "pemetaan distribusi kapal-kapal ikan yang menggunakan cahaya untuk operasi penangkapan ikan selama periode 2015-2017 di "
      "Laut Jawa.",
      "We used daily data from the VIIRS Day/Night Band satellite sensor to map fishing boats that use light to fish, over "
      "2015-2017 in the Java Sea."),
    q("boats-significant", "lumban-gaol-2019", "crossref-lumban-gaol-2019.txt",
      "Analisis statistik uji-t menunjukkan ada perbedaan yang signifikan secara statistik antara rata-rata jumlah kapal ikan pada "
      "fase bulan terang dan bulan gelap.",
      "A t-test shows a statistically significant difference between the average numbers of fishing boats in the bright-moon and "
      "dark-moon phases."),
    q("boats-published", "lumban-gaol-2019", "crossref-lumban-gaol-2019.txt", "Published: 2019-10-16"),
    # --- When the satellites pass
    q("eo-overpass", "nasa-eo-night-lights-2012", "nasa-eo-night-lights-2012-2026-11-06.txt",
      "NPP flies over any given point on Earth’s surface twice each day at roughly 1:30 a.m. and 1:30 p.m."),
    q("eo-npp", "nasa-eo-night-lights-2012", "nasa-eo-night-lights-2012-2026-11-06.txt",
      "Suomi National Polar-orbiting Partnership (Suomi NPP) satellite"),
    q("eo-viirs", "nasa-eo-night-lights-2012", "nasa-eo-night-lights-2012-2026-11-06.txt",
      "the “day-night band” of the Visible Infrared Imaging Radiometer Suite"),
    q("noaa20-overpass", "nesdis-noaa20-2017", "nesdis-noaa20-2017.txt",
      "NOAA-20 generally makes two passes over each location on Earth each day (24 hour period), at approximately ~1:30am local "
      "time and ~1:30pm local time"),
    # --- The night-light products, in NASA's own description
    q("bm-snpp-degraded", "laads-vnp46a4", "laads-vnp46a4-2026-11-19.txt",
      "The SNPP DNB experienced degradation after launch, whereas the NOAA-20 and NOAA-21 DNB have remained stable. In v2.0, the "
      "yearly DNB spectral response functions are applied to the SNPP Black Marble product."),
    q("bm-collection", "laads-vnp46a4", "laads-vnp46a4-2026-11-19.txt",
      "ArchiveSet(s): 5200 Collection: NPP and JPSS1 VIIRS data 2.0 (ArchiveSet 5200)"),
    # --- A population map the study does not use
    q("worldpop-lights", "worldpop-r2025a", "worldpop-r2025a-release-statement.txt",
      "These factors are classified into two distinct categories: firstly, continuous variables such as topographic elevation and "
      "slope, climatic variables and intensity of night-time lights."),
    q("worldpop-release", "worldpop-r2025a", "worldpop-r2025a-release-statement.txt", "Public release R2025A V1"),
    # --- BPS's own national figures
    q("bps-2025-growth", "bps-growth-2025", "bps-growth-2025.txt",
      "Ekonomi Indonesia tahun 2025 tumbuh sebesar 5,11 persen, lebih tinggi dibandingkan capaian tahun 2024 yang mengalami "
      "pertumbuhan sebesar 5,03 persen",
      "Indonesia's economy grew by 5.11 percent in 2025, more than in 2024, when it grew by 5.03 percent"),
    q("bps-2025-java", "bps-growth-2025", "bps-growth-2025.txt",
      "Selama tahun 2025, kelompok provinsi di Pulau Jawa mendominasi ekonomi Indonesia secara spasial dengan kontribusi mencapai "
      "56,93 persen",
      "In 2025 the provinces of Java dominated Indonesia's economy by region, with a share of 56.93 percent"),
    q("bps-2025-date", "bps-growth-2025", "bps-growth-2025.txt", "Tanggal Rilis : 5 Februari 2026", "Release date: 5 February 2026"),
    q("bps-2020-growth", "bps-growth-2020", "bps-growth-2020.txt", "Ekonomi Indonesia 2020 Turun sebesar 2,07 Persen (c-to-c)",
      "Indonesia's economy fell by 2.07 percent in 2020 (the year against the year before)"),
    q("bps-2020-date", "bps-growth-2020", "bps-growth-2020.txt", "Tanggal Rilis : 5 Februari 2021", "Release date: 5 February 2021"),
    # --- The economics comparison's data service, in its own notice
    q("eog-paid", "eog-register", "eog-register-2026-11-06.txt",
      "Effective June 1 2026 EOG is limiting programmatic access via OpenID Client to paid subscribers."),
    q("eog-free-account", "eog-register", "eog-register-2026-11-06.txt",
      "Users will need to register a free account with verified e-mail address to access EOG's resources."),
    q("eog-fee", "eog-register", "eog-register-2026-11-06.txt",
      "Non-commercial users can request programmatic access to the global data for a nominal fee."),
    # --- Earlier work
    q("kyba17-radiometer", "kyba-2017", "kyba-2017.txt",
      "We use the first-ever calibrated satellite radiometer designed for night lights"),
    q("kyba17-viirs", "kyba-2017", "kyba-2017.txt",
      "The Visible Infrared Imaging Radiometer Suite Day-Night Band (VIIRS DNB) came online just as outdoor use of "
      "light-emitting diode (LED) lighting began in earnest"),
    q("kyba17-growth", "kyba-2017", "kyba-2017.txt",
      "from 2012 to 2016, Earth’s artificially lit outdoor area grew by 2.2% per year, with a total radiance growth of 1.8% per "
      "year. Continuously lit areas brightened at a rate of 2.2% per year."),
    q("kyba17-asia", "kyba-2017", "kyba-2017.txt",
      "With few exceptions, growth in lighting occurred throughout South America, Africa, and Asia."),
    q("kyba17-threshold", "kyba-2017", "kyba-2017.txt",
      "The area change analysis measured the total area that was lit above a certain radiance threshold in 2012 and 2016."),
    q("kyba17-cut", "kyba-2017", "kyba-2017.txt", "based on a cut of 5 nWcm −2 sr −1"),
    q("kyba17-october", "kyba-2017", "kyba-2017.txt",
      "The DNB cloud-free monthly composites for the month of October in 2012–2016 were downloaded from NOAA"),
    q("kyba17-annual", "kyba-2017", "kyba-2017.txt",
      "Annual rates are calculated based on changes over the four year period, that is, A 2016 / A 2012 4 , where A 2016 is the "
      "lit area observed in 2016."),
    q("kyba17-levels", "kyba-2017", "kyba-2017.txt",
      "are correlated with per capita and national GDP (Spearman rank-order correlation coefficient of 0.76 and 0.85, "
      "respectively"),
    q("kyba17-change", "kyba-2017", "kyba-2017.txt",
      "However, the Spearman rank-order correlation between GDP and light change ( Fig. 4D ) was only 0.17 ( P = 0.05)."),
    q("duriscoe-method", "duriscoe-2018", "duriscoe-2018.txt",
      "The result, distanceweighted neighborhood sums of upward radiance around each observation point, have been calibrated "
      "with contemporaneous sky brightness measurements"),
    q("duriscoe-hemisphere", "duriscoe-2018", "duriscoe-2018.txt",
      "luminance over the hemisphere of the night sky, expressed as a ratio to the natural condition"),
    q("duriscoe-camera", "duriscoe-2018", "duriscoe-2018.txt",
      "Field data was collected with the U.S. National Park Service all-sky mosaicking CCD camera system"),
    q("duriscoe-sites", "duriscoe-2018", "duriscoe-2018.txt",
      "weighted sums were computed for each of the 24 observing sites from the contemporaneous monthly cloud-free composites. "
      "A linear regression of observed vs. predicted reveals an excellent correlation"),
    q("duriscoe-west", "duriscoe-2018", "duriscoe-2018.txt",
      "Observational data from 24 locations throughout the western United States were selected for model"),
    q("duriscoe-best", "duriscoe-2018", "duriscoe-2018.txt",
      "The model works best in protected areas distant from major cities"),
    q("duriscoe-led", "duriscoe-2018", "duriscoe-2018.txt",
      "namely white LED, this effect may lead to an under prediction of ALR for sites remote from the sources."),
    q("prastyo-area", "prastyo-2019", "prastyo-2019.txt",
      "light pollution in a radius of 20 km from Bosscha Observatory and at a radius of 90 km from the Timau National Observatory "
      "in 2013-2017 using VIIRS-DNB satellite imagery"),
    q("prastyo-south", "prastyo-2019", "prastyo-2019.txt",
      "The rate of increase in the extent of light pollution for the medium, high, and very high categories occurs south of the "
      "Bosscha Observatory, which is towards the city of Bandung."),
    q("prastyo-timau", "prastyo-2019", "prastyo-2019.txt",
      "the Timau National Observatory is still relatively ideal as a location for observing astronomical objects, but it is "
      "necessary to monitor the dynamics of light pollution in the direction of 207-215 degrees azimuth which leads to Kupang "
      "City."),
    q("rh-grid", "rossi-hansberg-2025", "rossi-hansberg-2025.txt",
      "We use high-resolution spatial data to build a novel global annual gridded GDP dataset at 1°, 0.5°, and 0.25° resolutions "
      "from 2012 onward."),
    q("rh-r2", "rossi-hansberg-2025", "rossi-hansberg-2025.txt",
      "Our random forest model trained on local and national GDP achieves an R² above 0.92 for GDP levels and above 0.62 for "
      "annual changes in regions left out of the training sample."),
    q("rh-indicators", "rossi-hansberg-2025", "rossi-hansberg-2025.txt",
      "By incorporating diverse indicators beyond population and nighttime lights"),
    q("rh-wp", "rossi-hansberg-2025", "rossi-hansberg-2025.txt",
      "Working Paper 33458 DOI 10.3386/w33458 Issue Date February 2025"),
    q("rh-published", "rossi-hansberg-2025", "nber-w33458-2026-11-19.txt", "Journal of Urban Economics, vol 154."),
]

# ------------------------------------------------------------------------------------------------------------------
# The facts. Figures typed under "figures" must each appear in the fact's quotes (checked); "written" gives the form a
# figure takes in the quote when the source spells it in words.

INDONESIA_RULES = {
    "national": {
        "year_said": 2023, "who": "Premana W. Premadi, head of the Bosscha Observatory", "found_none_by": "October 2026",
        "wording": "Indonesia has no national rule on light pollution. In 2023 the head of the Bosscha Observatory said there "
                   "was no specific rule: regional and presidential rules protect the observatory, but the rules that should "
                   "follow from them do not yet curb light pollution. We found no national rule since.",
        "source": "detik-bosscha-2023", "quotes": ["premadi-2023", "premadi-who", "premadi-date"]},
    "west_java_2016": {
        "law": "West Java Regional Regulation 2/2016 (Perda Jawa Barat 2/2016), Article 30", "enacted": "10 August 2016",
        "figures": {"radius_km": 2.5},
        "wording": "West Java's 2016 regulation for the North Bandung area sets lighting rules for the zone around the Bosscha "
                   "Observatory, out to 2.5 km: outdoor lamps must be shielded so their light does not spread into the sky, "
                   "searchlights are banned outside homes and on billboards, the kinds of outdoor, decorative and advertising "
                   "lamps are limited, and lamps may be on only at set times of the night. A legal database still lists it as "
                   "in force.",
        "sources": ["perda-jabar-2-2016", "pasal-perda-jabar-2-2016"],
        "quotes": ["jabar-title", "jabar-zone", "jabar-shield", "jabar-searchlights", "jabar-lamp-types", "jabar-hours",
                   "jabar-date", "jabar-status", "jabar-status-unreviewed"]},
    "presidential_2018": {
        "law": "Presidential Regulation 45/2018 (Perpres 45/2018) on the Bandung basin's spatial plan, Article 99",
        "enacted": "6 June 2018", "figures": {"radius_km": 2.5},
        "wording": "A 2018 presidential regulation on the Bandung basin's spatial plan sets the observatory's protected area at "
                   "2.5 km around it and leaves the technical rules to other regulations.",
        "sources": ["perpres-45-2018", "bpk-perpres-45-2018"],
        "quotes": ["perpres-zone", "perpres-enacted", "perpres-status"]},
    "west_bandung_2024": {
        "law": "West Bandung Regional Regulation 2/2024 (Perda Kabupaten Bandung Barat 2/2024), the regency's spatial plan for "
               "2024-2044, Article 85", "enacted": "27 August 2024",
        "figures": {"zone_km": 2.5, "shield_km": 2},
        "wording": "West Bandung's 2024 spatial plan repeats most of these rules for homes within 2.5 km of the observatory: "
                   "outdoor lamps within 2 km must be shielded, and searchlights and lighting hours are limited. The West Java "
                   "rule bans searchlights outright; this one limits them.",
        "source": "perda-kbb-2-2024",
        "quotes": ["kbb-title", "kbb-zone", "kbb-shield", "kbb-searchlights", "kbb-lamp-types", "kbb-hours", "kbb-date"]},
    "west_bandung_promise": {
        "date": "22 November 2025", "who": "Jeje Richie Ismail, Regent of West Bandung", "found_none_by": "October 2026",
        "figures": {"recommendations": 5, "searchlights_until_hour": 22}, "written": {"recommendations": "lima"},
        "wording": "In November 2025 the head of West Bandung regency promised a regulation on lighting near Bosscha. As a first "
                   "step the regency was preparing five recommendations, among them warm-coloured light, searchlights only "
                   "until 10 p.m., and lights aimed away from the sky. We found no such regulation by October 2026.",
        "source": "kompas-kbb-2025",
        "quotes": ["kbb-promise", "kbb-promise-who", "kbb-promise-date", "kbb-first-step", "kbb-promise-plans"]},
}
# The search behind "found none": pasal.id for "cahaya bandung barat", "polusi cahaya" (all three pages), "pencemaran
# cahaya" and "bosscha", and a web search, on 17 October 2026. None of the hits is a light-pollution rule; West Bandung's
# own legal database lists regent regulations up to No. 43 of 2026 but shows its search results only in a browser.

# The sky over the two observatories as meters on the ground read it. Bosscha's is one account, from the paper that
# reports it first-hand: averages on moonless nights (three days either side of new moon), after midnight (the
# satellite passes at about half past one) and before it, over the records of 2011 to 2018.
BOSSCHA = {
    "sky": {
        "years": "2011-2018", "unit": "magnitudes per square arcsecond", "moonless": "three days either side of new moon",
        "after_midnight": "the four hours after local midnight", "before_midnight": "the four hours before it",
        "figures": {"after_midnight_mag": 19.70, "after_midnight_sd": 0.84, "before_midnight_mag": 19.01,
                    "before_midnight_sd": 0.88, "nights": 1692},
        "written": {"after_midnight_mag": "19.70"},
        "wording": "Meters at the Bosscha Observatory averaged 19.70 ± 0.84 after midnight and 19.01 ± 0.88 before it, on "
                   "moonless nights from 2011 to 2018, in magnitudes per square arcsecond, where a bigger number means a darker "
                   "sky.",
        "source": "herdiwijaya-2020",
        "quotes": ["bosscha-sky-moonless", "bosscha-sky-years", "bosscha-sky-am-pm", "bosscha-sky-new-moon"]},
    "searchlights_2024": {
        "night": "13 July 2024", "reported": "18 July 2024",
        "wording": "On the night of 13 July 2024, searchlights from one entertainment venue in Lembang made almost all of the "
                   "data from the Bosscha Observatory's telescope that night unusable.",
        "source": "detik-bosscha-2024",
        "quotes": ["searchlight-venue", "searchlight-night", "searchlight-data", "searchlight-date"]},
}

TIMAU = {
    "sky": {
        "unit": "magnitudes per square arcsecond",
        "figures": {"mag": 21.86, "sd": 0.38, "nights": 470},
        "wording": "Over Mount Timau, a sky meter gave a background sky brightness of 21.86 ± 0.38 magnitudes per square "
                   "arcsecond, from 470 nights of records.",
        "source": "priyatikanto-2023", "quotes": ["timau-sky-sqm", "timau-sky-meter", "timau-sky-title"]},
    # `announced` is the day of the site's launch, as the research ministry's release gives it (published the day after);
    # the 2019 report is LAPAN's head still speaking of the park as something to come, not the start of the plan.
    "park": {
        "announced": "9 July 2018", "release_published": "10 July 2018", "still_future_site_reported": "12 November 2019",
        "still_planned_in": 2025,
        "wording": "On 9 July 2018 the space agency LAPAN launched the site of a national observatory on Mount Timau, in Kupang "
                   "regency, East Nusa Tenggara, and the research ministry's release said the area around it was also "
                   "designated a dark-sky national park. In November 2019 LAPAN's head still spoke of the area as the future "
                   "site of Indonesia's first dark-sky national park, and in BRIN's 2025 book the park is still a plan.",
        "sources": ["setkab-timau-2018", "detik-timau-2019", "brin-wibowo-2025", "brin-nuraeni-2025"],
        "quotes": ["timau-site-2018", "timau-park-2018", "timau-park-2018-date", "timau-lapan-2019", "timau-park-2019",
                   "timau-park-2019-date", "timau-park-planned", "timau-park-to-be-built", "timau-park-policy"]},
    "telescope": {
        "first_light": "27 March 2026", "science_light_expected": "June-July 2026", "built_said": "7 May 2026",
        "figures": {"mirror_m": 3.8, "built_pct": 95},
        "wording": "Timau's 3.8 m telescope, which LAPAN's head called the largest in Southeast Asia, took its first "
                   "test images, of the Moon and Jupiter, on 27 March 2026. In May 2026 BRIN's head said it was about 95% "
                   "built.",
        "sources": ["itb-timau-2026", "cnn-timau-2026", "detik-timau-2019"],
        "quotes": ["timau-first-light", "timau-first-light-passed", "timau-first-light-year", "timau-science-light",
                   "timau-built", "timau-built-who", "timau-lapan-head", "timau-telescope-size"]},
}

LAWS_ABROAD = [
    {"country": "Czech Republic", "year": 2002, "status": "ended 2012",
     "wording": "In 2002 the Czech Republic became the first country with a nationwide rule on light pollution, in its air "
                "protection act. The detailed rules were never issued, later amendments cut the provisions back, and what was "
                "left ended when a new air protection act replaced the old one in September 2012.",
     "sources": ["czech-mzp", "czech-201-2012"],
     "quotes": ["cz-first", "cz-never", "cz-cut-back", "cz-replaced", "cz-repeal", "cz-effective"]},
    {"country": "Slovenia", "year": 2007, "status": "in force",
     "figures": {"upward_pct": 0, "kwh_per_resident": 44.5},
     "wording": "Slovenia's 2007 decree requires lamps that send none of their light upwards (0%), and caps a municipality's "
                "street and public lighting at 44.5 kWh of electricity per resident a year.",
     "source": "slovenia-2007", "quotes": ["si-upward", "si-energy", "si-in-force", "si-current"]},
    {"country": "Croatia", "year": 2019, "status": "in force since 1 April 2019",
     "figures": {"upward_pct": 0.0, "max_kelvin": 3000, "protected_max_kelvin": 2200},
     "wording": "Croatia's 2019 law counts a lamp as environmentally acceptable only if it sends 0.0% of its light above the "
                "horizontal and its colour temperature is at most 3000 K. It bans light beams aimed at the sky or at natural "
                "waters, and in protected nature areas it bans lamps above 2200 K and lit billboards.",
     "source": "croatia-2019", "quotes": ["hr-title", "hr-lamp", "hr-beams", "hr-protected", "hr-in-force"]},
    {"country": "France", "year": 2018, "status": "in force",
     "figures": {"windows_off_by_hour": 1, "windows_on_from_hour": 7, "upward_pct_below": 1, "max_kelvin": 3000},
     "wording": "France's 2018 order makes shops switch off window lighting by 1 a.m. (or an hour after closing) and not switch "
                "it on before 7 a.m. New outdoor lamps must send less than 1% of their light above the horizontal, with a "
                "colour temperature of at most 3000 K.",
     "source": "france-2018", "quotes": ["fr-title", "fr-windows", "fr-upward", "fr-colour"]},
    {"country": "Chile", "year": 2022, "status": "published 18 October 2023; time limit from 19 October 2024",
     "figures": {"blue_pct_national": 7, "blue_pct_protected": 1},
     # The decree's own text gives the scope, the upward limit (Article 5) and the hours; its limits on the lamps' spectrum
     # are in two tables (Article 5, item 3), so the blue-light figures, like the first year of regulation, are given as the
     # ministry's own summary gives them.
     "wording": "Chile's national standard on outdoor lighting (DS 1/2022) covers the whole country. Street, path and industrial "
                "lamps may send no light above the horizontal (Article 5), and the limits on the colours a lamp may emit are "
                "set separately for special protection areas and for the rest of the country: by the environment ministry's "
                "own summary, blue light is limited to 7% nationally and 1% in special protection areas. Decorative, sports and "
                "advertising lighting must be off from midnight to 7 a.m. unless permitted. By the ministry's account, Chile "
                "first regulated lighting in 1999, to protect astronomy.",
     "sources": ["chile-ds1-2022-decree", "chile-ds1-2022"],
     "quotes": ["cl-title", "cl-number", "cl-published", "cl-scope", "cl-upward-which", "cl-upward-decree", "cl-spectrum-decree",
                "cl-hours-decorative", "cl-hours-sports", "cl-hours-advertising", "cl-in-force", "cl-upward", "cl-blue",
                "cl-hours-from", "cl-1999"]},
    {"country": "Spain (La Palma, Canary Islands)", "year": 1988, "status": "law of 31 October 1988",
     "wording": "Spain's 1988 law protecting the Canary Islands' observatories requires outdoor lights on the island of La "
                "Palma not to send light above the horizon.",
     "source": "spain-ley-31-1988", "quotes": ["es-title", "es-la-palma", "es-horizon"]},
    {"country": "South Korea", "year": 2012, "status": "in force a year after 1 February 2012",
     "wording": "South Korea passed a national law against light pollution from artificial lighting in February 2012; it took "
                "effect a year later.",
     "source": "korea-2012", "quotes": ["kr-act", "kr-in-force", "kr-definition"]},
    {"country": "Germany", "year": 2021, "status": "§ 41a not yet in force",
     "wording": "Germany added a section on outdoor lighting (§ 41a) to its nature protection law in 2021, under which limits "
                "on light emissions are to protect wild animals and plants, but it has not yet come into force. The same law "
                "bans new road lighting and lit advertising in nature reserves outside built-up areas.",
     "source": "germany-bnatschg", "quotes": ["de-41a", "de-41a-2021", "de-41a-light", "de-reserves", "de-amended"]},
]

# DarkSky International's directory, Internet Archive copy of 6 October 2026: the counts on its type and country filters,
# as printed there. Lodgings are approved, not certified, so the certified total leaves them out. The country list is the
# directory's whole list (the check confirms nothing is missing), so no Southeast Asian country means none is listed.
DARKSKY_TYPES = {"Parks": 142, "Communities": 65, "Community": 1, "Reserves": 27, "Sanctuaries": 24,
                 "Urban Night Sky Places": 19, "Lodging": 18}
DARKSKY_COUNTRIES = {
    "Australia": 10, "Austria": 3, "Brazil": 2, "Canada": 7, "Channel Islands": 1, "Chile": 2, "China": 3, "Chinese Taipei": 1,
    "Croatia": 2, "Denmark": 5, "Finland": 1, "France": 7, "Germany": 11, "Greece": 1, "Hungary": 3, "Ireland": 2, "Israel": 1,
    "Japan": 4, "Luxembourg": 1, "Mexico": 3, "Namibia": 1, "Netherlands": 3, "New Zealand": 10, "Niue": 2, "Norway": 1,
    "Pitcairn Islands": 1, "Poland": 1, "Saudi Arabia": 4, "South Africa": 2, "South Korea": 1, "Spain": 1, "Switzerland": 1,
    "U.K.": 23, "U.S.A.": 179}
SOUTHEAST_ASIA = ["Brunei", "Cambodia", "Indonesia", "Laos", "Lao", "Malaysia", "Myanmar", "Philippines", "Singapore",
                  "Thailand", "Timor-Leste", "Timor Leste", "East Timor", "Vietnam", "Viet Nam"]
QUOTES += [q(f"ds-type-{k}", "darksky-directory", "darksky-directory-2026-10-06.txt", f"{k} ({n})") for k, n in DARKSKY_TYPES.items()]
QUOTES += [q(f"ds-country-{k}", "darksky-directory", "darksky-directory-2026-10-06.txt", f"{k} ({n})")
           for k, n in DARKSKY_COUNTRIES.items()]

DARKSKY = {
    "as_of": "6 October 2026", "types": DARKSKY_TYPES, "countries": DARKSKY_COUNTRIES,
    "other_counts": {"darksky_places_page": "22 countries (4 October 2026)"},
    "figures": {"programme_founded": 2001, "places_page_countries": 22},
    "wording": "DarkSky International certifies places that protect their night sky, in a voluntary programme begun in 2001. "
               "In October 2026 its directory listed {n} certified places (and {lodging} approved lodgings) in {n_countries} "
               "countries and territories (its summary page counted 22 countries). None is in Southeast Asia.",
    "sources": ["darksky-directory", "darksky-places", "nps-organ-pipe-2026"],
    "quotes": ["ds-archive", "ds-programme", "ds-places-22"]
              + [f"ds-type-{k}" for k in DARKSKY_TYPES] + [f"ds-country-{k}" for k in DARKSKY_COUNTRIES],
}

EFFECTS = {
    "turtles": {
        "figures": {"species_indonesia": 6, "species_world": 7, "species_nesting": 4},
        "written": {"species_indonesia": "Enam", "species_world": "tujuh", "species_nesting": "empat"},
        "iosea_signed": "31 March 2005",
        "wording": "Six of the world's seven sea-turtle species live in Indonesian waters, and four of them nest on its coasts. "
                   "Turtles avoid nesting on lit beaches, and hatchlings die when lights draw them away from the sea. Indonesia "
                   "signed the Indian Ocean and South-East Asia marine turtle memorandum (IOSEA) in 2005. The Convention on "
                   "Migratory Species re-adopted its guidelines on light pollution in March 2026.",
        "sources": ["kkp-ran-penyu", "cms-res-13-5", "iosea-2008"],
        "quotes": ["turtle-title", "turtle-species", "turtle-nesting", "turtle-light", "turtle-cms-adopted", "turtle-iosea",
                   "turtle-iosea-name"]},
    "insects": {
        "share": "about a third", "rough_estimate": True,
        "origin": "Eisenbeis (2006)",
        "wording": "About 33% of the insects drawn to a fixed outdoor light die before morning, worn out or eaten. This is a "
                   "rough figure: the authors introduce it with \"some estimates suggest\" and take it from earlier work, "
                   "among it Eisenbeis (2006), a study of street lamps in rural Germany.",
        "source": "owens-2020", "quotes": ["insects-estimate", "insects-third", "insects-cited-to", "insects-eisenbeis"]},
    "pollination": {
        "figures": {"night_visits_lower_pct": 62, "fruits_lower_pct": 13, "thistles": 100},
        "wording": "In an experiment in the Bernese Prealps, in Switzerland, meadows lit by LED street lamps got 62% fewer "
                   "night-time visits from pollinating insects than dark meadows, and the cabbage thistles growing there set "
                   "about 13% fewer fruits.",
        # the figures are the paper's own; where the experiment was run, with which lamps and on which plant are in the
        # university's release. `source` is the paper, for a page that cites one source; `sources` lists both.
        "source": "knop-2017", "sources": ["knop-2017", "unibe-2017"],
        "quotes": ["pollination-paper-visits", "pollination-paper-fruits", "pollination-paper-where", "pollination-visits",
                   "pollination-fruits", "pollination-where", "pollination-plant"]},
    "coral": {
        "figures": {"days_min": 1, "days_max": 3, "spawning_records": 2135},
        "written": {"days_min": "one", "days_max": "three"},
        "wording": "Reef corals release their eggs and sperm together on set nights tied to the moon. On reefs lit at night, most "
                   "kinds of coral spawn one to three days closer to the full moon than on dark reefs (2,135 spawning records "
                   "worldwide). The authors say spawning earlier could lower the chance of fertilisation and survival. The paper "
                   "reports a link in the records, not a tested cause.",
        "source": "davies-2023", "quotes": ["coral-title", "coral-what", "coral-spawning", "coral-records", "coral-risk"]},
    "health": {
        "figures": {"relative_risk": 1.12, "ci_low": 1.06, "ci_high": 1.18, "studies": 14, "countries": 7, "ama_max_kelvin": 3000,
                    "blue_share_3000k_pct": 21, "blue_share_4000k_pct": 29},
        "written": {"blue_share_4000k_pct": "Twenty-nine", "countries": "seven"},
        "wording": "Bright outdoor light at night is linked with a slightly higher risk of breast cancer. A 2021 review of 14 "
                   "studies from seven countries, of light at night indoors and outdoors, found that women exposed to the most "
                   "outdoor light had about 12% higher risk than those "
                   "exposed to the least (relative risk 1.12; with 95% confidence, between 6% and 18% higher), and graded its "
                   "confidence in the evidence as moderate. This is a link, not proof that light causes cancer. The "
                   "International Agency for Research on Cancer found in 2019 that night shift work probably causes cancer; "
                   "that finding is about working through the night, not about street lights. In 2016 the American Medical "
                   "Association advised outdoor lighting of 3000 K or lower, which looks warmer and holds less blue light: "
                   "about 21% of it is blue, against 29% for 4000 K LEDs.",
        "sources": ["lai-2021", "iarc-2019", "ama-2016-report", "ama-2016-release"],
        "quotes": ["lai-rr", "lai-rr-indoor", "lai-indoor-outdoor", "lai-studies", "lai-countries", "lai-grade", "iarc-2a", "iarc-defined", "ama-3000k",
                   "ama-blue-policy", "ama-warmer", "ama-4000k-blue", "ama-adopted", "ama-adopted-date"]},
    "stars_fading": {
        "years": "2011-2022", "regions": "mostly Europe and North America",
        "figures": {"sky_brighter_pct_per_year": 9.6, "stars_at_birth": 250, "stars_at_18": 100, "age": 18,
                    "satellite_pct_per_year": 2, "satellite_blind_below_nm": 500},
        "wording": "Star counts sent in by members of the public show the night sky getting brighter by about 9.6% a year from "
                   "2011 to 2022. At that pace, a child who could see 250 stars where they were born would see about 100 by the "
                   "age of 18, down to about {kept:.0%} of them. The counts come mostly from Europe and North America; the authors expect skies in developing "
                   "countries to be brightening faster. Satellites measure a slower rise, about 2% a year, perhaps partly "
                   "because no satellite watching the whole Earth can see light bluer than 500 nanometres, where white LEDs "
                   "have a peak. The satellite instrument behind this study's night-light maps is one of them: it misses blue "
                   "and violet light.",
        "sources": ["kyba-2023", "noirlab-2023", "falchi-2016"],
        "quotes": ["kyba-rate", "kyba-years", "noirlab-child", "noirlab-where", "noirlab-developing", "noirlab-satellites",
                   "noirlab-blue", "noirlab-led", "noirlab-blue-reason", "falchi-dnb-blue"]},
    "star_lore": {
        "wording": "Farmers in Central Java timed their year by the stars, in a calendar called pranata mangsa (pranotomongso), "
                   "documented since 1855. Orion's belt (bintang Luku) and the Pleiades (bintang Wuluh) marked when seasons "
                   "began; when Orion's belt could not be seen, work in the fields stopped, and its rising in the morning sky in "
                   "December began the farming year. Around Mount Timau, local people know when to start planting by watching "
                   "four stars they call Kuaha'in rise, thought to be Capella, Betelgeuse, Sirius and Procyon. Star knowledge "
                   "like this is fading in places: the ten stars and star patterns that Mandar seafarers of West Sulawesi "
                   "steered by are now unknown to most young Mandar seafarers. None of these sources blames light pollution for "
                   "that.",
        "figures": {"mandar_star_patterns": 10}, "written": {"mandar_star_patterns": "ten"},
        "sources": ["daldjoeni-1987", "brin-wibowo-2025", "rasyid-2021"],
        "quotes": ["java-guide", "java-1855", "java-luku", "java-stars", "java-season", "java-fields", "timau-kuahain",
                   "timau-kuahain-stars", "mandar-where", "mandar-ten", "mandar-fading"]},
    "street_lighting": {
        "year": 2024, "preliminary": True, "figures": {"street_gwh": 3528, "pln_sold_mwh": 306219424},
        "wording": "Street lights used {gwh:,} GWh of PLN's electricity in {year} (BPS's preliminary figure), about {share:.1%} "
                   "of the {total:,.0f} GWh PLN sold.",
        "sources": ["bps-neraca-energi-2025", "esdm-statistik-2024"],
        "quotes": ["pju-table", "pju-columns", "pju-gwh", "pju-preliminary", "pln-sales"]},
}

# Falchi et al. 2016, Table 2, Indonesia's row: shares of people and of land under each level of artificial sky glow at
# the zenith, at 1 a.m., from 2014 satellite data. The levels are the paper's, in millionths of a candela per square
# metre; the natural night sky is taken as 174.
SKY_ATLAS = {
    "data_year": 2014, "hour": "1 a.m.",
    "figures": {"people_pristine_pct": 7.0, "people_polluted_pct": 83.2, "people_no_milky_way_pct": 24.8,
                "people_no_dark_adaptation_pct": 6.3, "land_polluted_pct": 17.7, "land_no_milky_way_pct": 0.6,
                "polluted_above": 14, "milky_way_lost_above": 688, "no_dark_adaptation_above": 3000, "natural": 174,
                "world_polluted_pct": 83},
    "levels": {"pristine": "artificial glow up to 1% of the natural sky", "polluted": "artificial glow above 8% of the natural sky",
               "no_milky_way": "the Milky Way can no longer be seen", "no_dark_adaptation": "eyes cannot fully adapt to the dark"},
    "wording": "In the 2016 world atlas of night-sky brightness, built from 2014 satellite data, 83.2% of Indonesians lived "
               "under light-polluted skies, where artificial light adds more than 8% to the natural glow of the night sky: "
               "about the same share as the world's people (83%). For 24.8% the Milky Way could no longer be seen from home, "
               "and 6.3% lived where the night is so bright that eyes cannot fully adapt to the dark. Only 7.0% lived under "
               "skies essentially free of artificial light. By land the picture is the other way round: 17.7% of Indonesia's "
               "land had polluted skies and 0.6% had lost the Milky Way. The atlas shows the sky at 1 a.m., when the satellite "
               "passes; earlier in the evening it is brighter still.",
    "source": "falchi-2016",
    "quotes": ["falchi-row", "falchi-table", "falchi-columns", "falchi-polluted", "falchi-levels", "falchi-pristine",
               "falchi-no-adapt", "falchi-natural", "falchi-2014", "falchi-1am", "falchi-world", "falchi-world-mw"],
}

NYEPI = {
    "figures": {"light_drop_pct": 100, "pln_peak_drop_pct": 35, "pln_2024_forecast_mw": 919, "pln_2024_highest_mw": 1107},
    "light": "close to 100%",
    # Both of PLN's statements in the one article, as PLN gave them: the peak falls by about 35% on an average Nyepi, and for
    # Nyepi 2024 it expected 919 MW against the year's highest by then, 1,107 MW (decisions of 6 November 2026, item 42).
    # The video and the main page read the three figures below; keep their keys.
    "wording": "On Nyepi, the Hindu day of silence in Bali, the island's light seen from space falls by close to 100%, measured "
               "against other islands as a yardstick. Yet the power is not cut: only street lights go off, usually switched off "
               "by the local transport office. On the island of Nusa Penida the power is usually cut during Nyepi by common "
               "agreement. PLN says Bali's peak electricity use falls by about 35% on an average Nyepi; for 2024 it expected "
               "919 MW, against 1,107 MW at the year's highest.",
    "sources": ["karang-2021", "detik-bali-pln-2024"],
    "quotes": ["nyepi-drop", "nyepi-title", "nyepi-crossref-title", "nyepi-authors", "nyepi-pln-drop", "nyepi-pln-who",
               "nyepi-power-on", "nyepi-nusa-penida", "nyepi-2024-forecast", "nyepi-pln-date"],
}

ELECTRIFICATION = {
    "as_of": "end of 2024 (set 5 February 2025)", "solar_kits_handed_out": "2017-2019",
    # the count of households on a kit is the third quarter's; their share of all households is the year-end's
    "solar_kits_counted": "third quarter of 2024",
    "figures": {"ratio_pct": 99.83, "pln_pct": 98.45, "other_suppliers_pct": 0.98, "solar_kit_pct": 0.39,
                "solar_kit_households_q3": 338569, "ratio_q3_pct": 99.82, "households_with_power": 85844540},
    "kits_state": "most estimated to no longer work",
    "wording": "The energy ministry put Indonesia's household electrification ratio at 99.83% at the end of 2024. That "
               "includes the households that still rely on a solar lamp kit (LTSHE) handed out in 2017-2019: 338,569 of them "
               "in the third quarter of 2024, and 0.39% of all households at the end of the year. The ministry itself says the "
               "kits last three to five years, so most are estimated to no longer work.",
    "source": "esdm-lkj-2024",
    "quotes": ["re-q4", "re-ratio", "re-households", "re-q3", "re-ltshe-q3", "re-ltshe-what", "re-ltshe-life",
               "re-ltshe-state", "re-ltshe-batteries", "re-ltshe-broken"],
}

BOATS = {
    "years": "2015-2017", "published": "16 October 2019",
    "figures": {"dark_moon_boats": 1118, "bright_moon_boats": 230},
    "wording": "Some fishing boats in the Java Sea use lamps to fish at night. Over 2015-2017, satellites counted on average "
               "{dark:,} lit boats on dark-moon nights against {bright:,} on bright-moon nights, {ratio:.1f} times as many.",
    "source": "lumban-gaol-2019", "quotes": ["boats-counts", "boats-data", "boats-significant", "boats-published"],
}

# The fastest-brightening regency's industrial park, in the park's own words
INDUSTRY = {
    "weda_bay": {
        "wording": "The Indonesia Weda Bay Industrial Park (IWIP) is in Lelilef Village, Weda District, Central Halmahera Regency, "
                   "North Maluku. The company describes it as an integrated industrial area for heavy metal processing, built to "
                   "be a nickel-based industrial park.",
        "source": "iwip-about", "quotes": ["iwip-location", "iwip-nickel"]},
}

# When moonlight is least: what the dark-sky finder's advice on the moon rests on
MOON = {
    "figures": {"lit_at_new_moon_pct": 0, "lit_at_full_moon_pct": 100},
    "wording": "Moonlight is sunlight reflected off the Moon. At new moon, the side of the Moon facing Earth is unlit: 0% of its "
               "disk is lit, against 100% at full moon.",
    "sources": ["usno-moon-phases", "nasa-moon-phases"],
    "quotes": ["moon-new-unlit", "moon-percent", "moon-reflected", "moon-new-night-side"],
}

# When the satellites pass over: the main page's "about half past one", in NOAA's words for NOAA-20, whose pictures make
# the monthly record, and in NASA's for Suomi NPP, whose pictures are used for the sky map's first year and the cross-check
OVERPASS = {
    "wording": "NOAA-20 and Suomi NPP, the satellites whose VIIRS instrument has the day-night band that sees lights at night, "
               "each pass over any given place twice a day, at roughly 1:30 a.m. and 1:30 p.m. local time.",
    "source": "nesdis-noaa20-2017", "sources": ["nesdis-noaa20-2017", "nasa-eo-night-lights-2012"],
    "quotes": ["noaa20-overpass", "eo-overpass", "eo-npp", "eo-viirs"]}

# The night-light products as NASA distributes them: one collection, each product with its own DOI. NASA's note on the
# older satellite's sensor matters where the study compares Suomi NPP's pictures across years (the sky map, check G-A4).
BLACK_MARBLE = {
    "collection": "Collection 2 (version 2.0)", "archive": "NASA LAADS DAAC",
    "products": {"VJ146A3": "10.5067/VIIRS/VJ146A3.002", "VJ146A4": "10.5067/VIIRS/VJ146A4.002",
                 "VNP46A4": "10.5067/VIIRS/VNP46A4.002", "VNP46A2": "10.5067/VIIRS/VNP46A2.002",
                 "VJ146A2": "10.5067/VIIRS/VJ146A2.002", "VJ246A2": "10.5067/VIIRS/VJ246A2.002"},
    "snpp_sensor": {
        "wording": "NASA notes that Suomi NPP's night-light sensor degraded after launch, while NOAA-20's has stayed stable, and "
                   "that version 2.0 of the product applies a correction to Suomi NPP's data year by year.",
        "source": "laads-vnp46a4", "quotes": ["bm-snpp-degraded", "bm-collection"]},
}

# A population map the study does not use, and why, in its makers' own description
POPULATION_MAPS = {
    "worldpop": {
        "release": "R2025A",
        "wording": "WorldPop's map (release R2025A) is not used, because night-time lights are one of the inputs its model uses "
                   "to place people.",
        "source": "worldpop-r2025a", "quotes": ["worldpop-lights", "worldpop-release"]},
}

# BPS's own national figures, set beside the study's sums over the regencies' accounts (which differ a little from them)
BPS_NATIONAL = {
    "growth_2025": {
        "released": "5 February 2026", "figures": {"growth_pct": 5.11},
        "wording": "BPS's national figure for economic growth in 2025 is 5.11%.",
        "source": "bps-growth-2025", "quotes": ["bps-2025-growth", "bps-2025-date"]},
    "growth_2020": {
        "released": "5 February 2021", "figures": {"fall_pct": 2.07},
        "wording": "BPS's national figure for 2020 is a fall of 2.07%.",
        "source": "bps-growth-2020", "quotes": ["bps-2020-growth", "bps-2020-date"]},
    "java_share_2025": {
        "released": "5 February 2026", "prices": "current prices", "figures": {"share_pct": 56.93},
        "wording": "By BPS's own figure, at current prices, Java's provinces made 56.93% of Indonesia's economy in 2025.",
        "source": "bps-growth-2025", "quotes": ["bps-2025-java", "bps-2025-date"]},
}

# The data service behind Gibson et al.'s night lights (the technical page's comparison with them), in its own notice: since
# 1 June 2026 programmatic access is for paid subscribers only, and other access needs a free account
EOG_ACCESS = {
    "since": "1 June 2026",
    "wording": "Since 1 June 2026, the Earth Observation Group has limited programmatic access to its data to paid subscribers; "
               "other access needs a free account.",
    "source": "eog-register", "quotes": ["eog-paid", "eog-free-account", "eog-fee"]}

# Earlier work the technical page engages, each finding as its paper gives it. The page writes its own sentences from these
# figures and fields; each wording says the same in full.
PRIOR_WORK = {
    "kyba_2017": {
        "years": "2012-2016", "month": "October",
        "figures": {"lit_area_pct_yr": 2.2, "radiance_pct_yr": 1.8, "stable_pct_yr": 2.2, "threshold_nw": 5,
                    "rho_levels": 0.85, "rho_change": 0.17},
        "wording": "Measured with the VIIRS day-night band, Earth's artificially lit outdoor area grew by 2.2% a year from 2012 to "
                   "2016, its total light by 1.8% a year, and areas lit throughout brightened by 2.2% a year; with few exceptions, "
                   "lighting grew throughout South America, Africa and Asia. The rates compare the cloud-free composites of October "
                   "2012 and October 2016, counting light above 5 nW/cm²/sr. Across countries, total light ranked closely with GDP "
                   "(Spearman 0.85), but the change in light only loosely with the change in GDP (0.17).",
        "source": "kyba-2017",
        "quotes": ["kyba17-radiometer", "kyba17-viirs", "kyba17-growth", "kyba17-asia", "kyba17-threshold", "kyba17-cut",
                   "kyba17-october", "kyba17-annual", "kyba17-levels", "kyba17-change"]},
    "duriscoe_2018": {
        "figures": {"sites": 24},
        "wording": "A simplified model of sky glow, for the brightness averaged over the whole sky, sums the satellite's upward light "
                   "around a place, weighted by distance, and is calibrated against all-sky camera measurements at 24 sites in the "
                   "western United States, with an excellent correlation. It works best in protected areas far from major cities, "
                   "and a switch to white LEDs may make it under-predict the glow at sites far from the lights.",
        "source": "duriscoe-2018",
        "quotes": ["duriscoe-method", "duriscoe-hemisphere", "duriscoe-camera", "duriscoe-sites", "duriscoe-west", "duriscoe-best",
                   "duriscoe-led"]},
    "prastyo_2019": {
        "years": "2013-2017",
        "figures": {"bosscha_km": 20, "timau_km": 90},
        "wording": "Mapped from VIIRS day-night band images within 20 km of the Bosscha Observatory and 90 km of Timau from 2013 to "
                   "2017, the brighter classes of light spread to the south of Bosscha, towards Bandung, while Timau's sky "
                   "was still relatively ideal for observing, with the direction of Kupang to be watched.",
        "source": "prastyo-2019", "quotes": ["prastyo-area", "prastyo-south", "prastyo-timau"]},
    "rossi_hansberg_2025": {
        "from_year": 2012,
        "figures": {"r2_levels": 0.92, "r2_changes": 0.62},
        "published": "Journal of Urban Economics 154 (2026)", "figures_from": "the abstract of the working-paper version",
        "wording": "A random-forest model, trained on local and national GDP and fed many indicators besides population and night "
                   "lights, estimates GDP every year from 2012 on a global grid; on regions left out of its training, it reaches R² "
                   "above 0.92 for GDP levels and above 0.62 for yearly changes.",
        "source": "rossi-hansberg-2025", "quotes": ["rh-grid", "rh-r2", "rh-indicators", "rh-wp", "rh-published"]},
}

# Plain meanings of the units the facts use, each from a source.
GLOSSARY = {
    "colour_temperature": {
        "wording": "Colour temperature, in kelvin (K), describes the colour of a light. Lower numbers mean warmer-looking light "
                   "with less blue in it: about 21% of the light of a 3000 K LED is blue, against 29% for a 4000 K LED.",
        "figures": {"blue_share_3000k_pct": 21, "blue_share_4000k_pct": 29}, "written": {"blue_share_4000k_pct": "Twenty-nine"},
        "source": "ama-2016-report", "quotes": ["ama-warmer", "ama-4000k-blue"]},
    "sky_brightness": {
        "wording": "Sky brightness is often given in magnitudes per square arcsecond. A bigger number means a darker sky: a "
                   "natural night sky is about 22, and a sky at 20.0 is about {times:.1f} times as bright as one at 20.6.",
        "figures": {"natural_mag": 22.0, "brighter_mag": 20.0, "darker_mag": 20.6},
        "source": "falchi-2016", "quotes": ["falchi-natural", "falchi-mag-scale"]},
}

GROUPS = {"indonesia_rules": INDONESIA_RULES, "bosscha": BOSSCHA, "timau": TIMAU, "laws_abroad": LAWS_ABROAD,
          "darksky": DARKSKY, "effects": EFFECTS, "sky_atlas": SKY_ATLAS, "nyepi": NYEPI,
          "electrification": ELECTRIFICATION, "boats": BOATS, "glossary": GLOSSARY,
          "industry": INDUSTRY, "moon": MOON, "overpass": OVERPASS, "eog_access": EOG_ACCESS, "prior_work": PRIOR_WORK,
          "black_marble": BLACK_MARBLE, "population_maps": POPULATION_MAPS, "bps_national": BPS_NATIONAL}


# ------------------------------------------------------------------------------------------------------------------
def _flat(s: str) -> str:
    return " ".join(s.split())


def _facts(node, path="") -> list[tuple[str, dict]]:
    """Every dict that carries quotes, with where it sits."""
    out = []
    if isinstance(node, dict):
        if "quotes" in node:
            out.append((path, node))
        for k, v in node.items():
            if k not in ("quotes", "figures", "written"):
                out += _facts(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out += _facts(v, f"{path}[{i}]")
    return out


def _forms(v) -> set[str]:
    """How a typed figure may be printed in a source: 1,118 or 1.118 or 1 118; 99.83 or 99,83."""
    if isinstance(v, bool):
        return set()
    if isinstance(v, int):
        f = f"{v:,}"
        return {str(v), f, f.replace(",", "."), f.replace(",", " ")}
    s = repr(float(v))
    return {s, s.replace(".", ",")}


def check() -> int:
    by_key = {}
    problems = []
    for d in QUOTES:
        if d["key"] in by_key:
            problems.append(f"quote key used twice: {d['key']}")
        by_key[d["key"]] = d
    source_ids = {s["id"] for s in SOURCES}
    if len(source_ids) != len(SOURCES):
        problems.append("a source id is used twice")

    # 1. each quote is in its saved text, word for word
    texts, found = {}, 0
    for d in QUOTES:
        if d["source"] not in source_ids:
            problems.append(f"{d['key']}: unknown source {d['source']}")
        if d["file"] not in texts:
            p = TEXTS / d["file"]
            texts[d["file"]] = _flat(p.read_text(encoding="utf-8")) if p.exists() else None
        text = texts[d["file"]]
        if text is None:
            problems.append(f"{d['key']}: missing text {d['file']}")
        elif _flat(d["quote"]) not in text:
            problems.append(f"{d['key']}: NOT FOUND in {d['file']}: {d['quote'][:90]}")
        else:
            found += 1
    unused = source_ids - {d["source"] for d in QUOTES}
    if unused:
        problems.append(f"sources with no quote: {sorted(unused)}")

    # 2. each fact's quotes exist and belong to its sources; each typed figure appears in its quotes
    n_figures = 0
    for path, fact in _facts(GROUPS):
        srcs = set(fact.get("sources", [])) | ({fact["source"]} if "source" in fact else set())
        if not srcs <= source_ids:
            problems.append(f"{path}: unknown source(s) {sorted(srcs - source_ids)}")
        quoted = []
        for key in fact["quotes"]:
            if key not in by_key:
                problems.append(f"{path}: unknown quote {key}")
            elif by_key[key]["source"] not in srcs:
                problems.append(f"{path}: quote {key} is from {by_key[key]['source']}, not one of this fact's sources")
            else:
                quoted.append(_flat(by_key[key]["quote"]))
        joined = " | ".join(quoted)
        for name, value in fact.get("figures", {}).items():
            n_figures += 1
            written = fact.get("written", {}).get(name)
            if written is not None:
                ok = written in joined
            else:
                ok = any(re.search(rf"(?<!\d){re.escape(f)}(?!\d)", joined) for f in _forms(value))
            if not ok:
                problems.append(f"{path}: figure {name}={value} is not in its quotes")

    # 3. DarkSky's directory: its filters list exactly the types and countries typed above
    html = texts.get("darksky-directory-2026-10-06.txt") or ""
    listed = dict(re.findall(r'<option value=\\"[^"\\]*\\">([^<]+?) \((\d+)\)<\\/option>', html))
    typed = {**{k: str(v) for k, v in DARKSKY_TYPES.items()}, **{k: str(v) for k, v in DARKSKY_COUNTRIES.items()}}
    if listed != typed:
        problems.append(f"DarkSky directory lists {len(listed)} options, typed here {len(typed)}; differing: "
                        f"{sorted(set(listed.items()) ^ set(typed.items()))[:6]}")
    for name in SOUTHEAST_ASIA:
        if name in listed or re.search(rf"\b{re.escape(name)} \(\d+\)", html):
            problems.append(f"DarkSky directory lists {name}")

    for p in problems:
        print("  PROBLEM", p)
    print(f"  {found} of {len(QUOTES)} quotes found verbatim in {sum(t is not None for t in texts.values())} saved texts; "
          f"{n_figures} typed figures checked against their quotes; DarkSky directory: {len(listed)} filter options, "
          f"none in Southeast Asia" + ("" if not problems else f"; {len(problems)} problem(s)"))
    return 1 if problems else 0


def _resolve(node):
    """The JSON copy: each fact's quote keys replaced by the quotes themselves (with translations, without file names)."""
    by_key = {d["key"]: d for d in QUOTES}
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            if k == "quotes":
                out[k] = [{x: by_key[key][x] for x in ("source", "quote", "en") if x in by_key[key]} for key in v]
            elif k == "written":
                continue
            else:
                out[k] = _resolve(v)
        return out
    if isinstance(node, list):
        return [_resolve(v) for v in node]
    return node


def main() -> None:
    certified = sum(n for k, n in DARKSKY_TYPES.items() if k != "Lodging")
    darksky = _resolve(DARKSKY)
    darksky.update(certified=certified, lodging=DARKSKY_TYPES["Lodging"], n_countries=len(DARKSKY_COUNTRIES),
                   southeast_asia=0)
    darksky["wording"] = DARKSKY["wording"].format(n=certified, lodging=DARKSKY_TYPES["Lodging"],
                                                   n_countries=len(DARKSKY_COUNTRIES))

    st = EFFECTS["street_lighting"]
    total_gwh = st["figures"]["pln_sold_mwh"] / 1000
    share = st["figures"]["street_gwh"] / total_gwh
    effects = _resolve(EFFECTS)
    effects["street_lighting"].update(pln_sold_gwh=total_gwh, share=share)
    effects["street_lighting"]["wording"] = st["wording"].format(gwh=st["figures"]["street_gwh"], year=st["year"], share=share,
                                                                 total=total_gwh)

    sf = EFFECTS["stars_fading"]
    effects["stars_fading"]["wording"] = sf["wording"].format(kept=sf["figures"]["stars_at_18"] / sf["figures"]["stars_at_birth"])
    nyepi = _resolve(NYEPI)

    b = BOATS["figures"]
    ratio = b["dark_moon_boats"] / b["bright_moon_boats"]
    boats = _resolve(BOATS)
    boats.update(ratio=ratio)
    boats["wording"] = BOATS["wording"].format(dark=b["dark_moon_boats"], bright=b["bright_moon_boats"], ratio=ratio)

    # how many times as bright the brighter of the glossary's two skies is: each magnitude is a factor of 10^0.4
    glossary = _resolve(GLOSSARY)
    gs = GLOSSARY["sky_brightness"]
    times = 10 ** (0.4 * (gs["figures"]["darker_mag"] - gs["figures"]["brighter_mag"]))
    glossary["sky_brightness"]["wording"] = gs["wording"].format(times=times)

    out = {
        "indonesia_rules": _resolve(INDONESIA_RULES),
        "bosscha": _resolve(BOSSCHA),
        "timau": _resolve(TIMAU),
        "laws_abroad": _resolve(LAWS_ABROAD),
        "darksky": darksky,
        "effects": effects,
        "sky_atlas": _resolve(SKY_ATLAS),
        "nyepi": nyepi,
        "electrification": _resolve(ELECTRIFICATION),
        "boats": boats,
        "industry": _resolve(INDUSTRY),
        "moon": _resolve(MOON),
        "overpass": _resolve(OVERPASS),
        "eog_access": _resolve(EOG_ACCESS),
        "prior_work": _resolve(PRIOR_WORK),
        "black_marble": _resolve(BLACK_MARBLE),
        "population_maps": _resolve(POPULATION_MAPS),
        "bps_national": _resolve(BPS_NATIONAL),
        "glossary": glossary,
        "sources": SOURCES,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"  wrote {OUT.name}: {len(SOURCES)} sources, {len(QUOTES)} quotes; street lighting {share:.2%} of PLN's sales; "
          f"{certified} certified dark-sky places, none in Southeast Asia; {ratio:.1f} times as many lit boats on dark-moon nights")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    main()
