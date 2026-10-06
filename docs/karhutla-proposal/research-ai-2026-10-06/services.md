# What existing fire and haze services already do (checked 6 October 2026)

This note covers only what public pages say. "None mentioned" means the page I opened says nothing about the feature. It does not prove the feature is missing. I read 29 pages: four app-store listings were read with curl because the fetch tool cut them short. Five more pages were blocked, and I did not get around any bot check. Section 4 has the quotes, keyed by source code (A1, I4 and so on), with each page's date where it shows one.

## 1. Table

| Service (what users get) | Pushed alerts: to whom; before or after fire | Chatbot or AI assistant | AI/ML use | Publishes its own accuracy or checks | Sources |
|---|---|---|---|---|---|
| **ASEAN Fire Alert Tool** (MAHFSA; ASEAN Secretariat and IFAD; data from ASMC and MetMalaysia). App with a map of hotspots, FDRS, wind, rain, temperature, humidity and haze | **Yes, after detection.** Anyone can register, "particularly ASEAN Member States and land managers". Users pick up to 20 areas of interest and get one push a day, at about 19:00 GMT+8, for hotspots in those areas. FDRS "fire risk notifications" (a forecast, so before fire) are *displayed on the app's main page* for the user's location. The page does not say these are pushed | None mentioned | None mentioned | No accuracy figures. Users can mark a hotspot within 5 km as a "true fire occurrence or false alarm"; the results are not published | A1, A2 |
| **ASMC haze alerts** (Alert Levels 0–3 for Southern and Northern ASEAN) | None mentioned. The alerts page names no subscription, e-mail list or push channel. A level is set from observed hotspots and smoke plus forecast weather. Level 3 for Southern ASEAN was activated on 26 Aug 2026 | None mentioned | None mentioned | None | A3 |
| **ASEAN Haze Portal** (hazeportal.asean.org): "reports, research findings and real-time information" | Could not check: the site is behind a bot check | Could not check | Could not check | Could not check | A2, A4 |
| **SiPongi+** (Indonesia, Ministry of Forestry): hotspot maps and data, updates on fire handling; Android app (50K+ installs, updated 23 Sep 2026) | None mentioned | None mentioned | None mentioned. An ANTARA opinion piece describes Indonesian monitoring as satellite hotspot systems (SiPongi, BMKG) | No figures. It says every hotspot "perlu diverifikasi melalui groundcheck" (needs checking on the ground) | I1, I2, I10 |
| **BMKG SPARTAN** (Indonesia): web map that "estimates the level of danger of forest and land fires, as well as the spread of fire" | None mentioned. The menu offers data download, maps, a blog and a login | None mentioned | None mentioned | None | I3 |
| **Info BMKG app** (Indonesia): fire potential and hotspots. Since 2019 it has had GeoHotspot, smoke imagery, and daily and monthly fire potential | Notifications cover only "gempabumi, peringatan dini cuaca, dan siaran pers BMKG" (earthquakes, weather warnings, press releases). **Fire and hotspots are not on the list** | No chatbot. A "Voice Command" gives weather, earthquake and air-quality information, not fire | None mentioned | None | I4 |
| **BNPB InaRISK Personal** (Indonesia): the hazard level for a place, with recommended actions | None mentioned on the official page, which does not name forest fire | None mentioned | None mentioned | None | I5 |
| **BencanaBot** (Indonesia; run by Yayasan Peta Bencana with BNPB support): residents send disaster reports by chat, and the reports are mapped on PetaBencana.id for agencies and responders | Not an alert service | **Yes, an AI chatbot** on WhatsApp, Telegram, Twitter and Facebook. It collects reports and does not answer forecast questions. The article names no fire or haze use | The chatbot | None | I6 |
| **BRIN** (Indonesia's national research agency) | None described | None | **Yes.** It already uses AI for early and hotspot detection with the Ministry of Forestry, and will "terus perbarui dengan AI yang semakin canggih" (keep updating with more advanced AI; 25 Sep 2026) to support the new peat and mangrove agency, BPGMN | None | I7 |
| **Hotama Technologies AI** (local developer; given free for West Kalimantan, Aug 2026; the receiving agency is not named): fire-risk maps and a Peat Fire Vulnerability Index | None described | None | **Yes**, AI predictive analysis. It claims projections "hingga 24 bulan ke depan" (up to 24 months ahead) | No accuracy figures. The article says it can only work if agencies share data | I8 |
| **PTPN IV PalmCo GeoPalm Dashboard** (Indonesian state plantation company, Sep 2026): one central hotspot map, with tracking of follow-up | Not described | None | **Yes.** It combines AI, satellite hotspot data and maps for early detection | Hotspots are treated as an early sign and "harus diverifikasi langsung oleh personel di lapangan" (must be checked in person in the field). No figures | I9 |
| **MetMalaysia FDRS** (Malaysia and Southeast Asia): daily maps of FFMC, DMC, DC, ISI, BUI and FWI; KMZ download; aimed at policy-makers | None mentioned | None mentioned | None mentioned | None | M1 |
| **MyIPU, now MyJAS EQMS** (Malaysia, Department of Environment): latest Air Pollutant Index readings, a trend chart for the nearest station, a map, announcements | Push alerts are not among the listed features | None mentioned | None mentioned | None | M2 |
| **NEA myENV** (Singapore): latest PSI and hourly PM2.5 | **Yes, to the public.** "Receive alerts on ... haze" (the page says "push" only for heavy-rain alerts). It does not say whether haze alerts follow readings or forecasts | None mentioned | None mentioned | None | SG1 |
| **GISTDA Faipa** (Thailand): hotspot map with location and size, searchable by area. Separately, GISTDA models a seasonal fire outlook | **Yes, after detection.** Hotspot alerts by sub-district, district and province go to agencies such as the Department of Disaster Prevention and Mitigation, to volunteer groups and to residents | None | Not stated. The outlook uses a "geoinformatics system to generate models" | None | T1, T2 |
| **Burn Check** (Pollution Control Department, GISTDA and the Thai Health Promotion Foundation; 17 northern provinces in 2022) and **FireD** (Chiang Mai University): farmers ask permission to burn | FireD: officials contact the farmer three days before the burn to say whether it is approved or delayed. This is a person contacting a farmer before any fire, not an automatic alert. Burn Check: not described | None | None mentioned | No accuracy figures. FireD handled 14,000+ requests in 2024. Burn Check had approved none as of Feb 2022 | T3, T4 |
| **FireWatch Việt Nam** (Forest Protection Department, version 2.0, 2008) and the **national 5-level fire danger warnings** (Department of Forestry and Forest Protection) | FireWatch: web lists of satellite fire points; no push mentioned. Danger warnings (weather-driven, before fire) are announced: for example, a red Level V alert for 37 areas on 28 Apr 2025. No push channel is mentioned | None | None mentioned | None | V1, V2 |
| **Viet Nam provincial systems**: Tuyên Quang (2019), Gia Lai (built 2018–2020), Lai Châu (2026) | **Yes.** Tuyên Quang sends smartphone alerts to ranger leaders when fire points are detected (after fire). Gia Lai sends automatic e-mail or SMS to registered contacts when a fire is detected (after), **and e-mails the fire-risk level automatically to registered addresses (before fire)**. Lai Châu's cameras send e-mail, SMS and Zalo alerts on smoke or flame (after). Lai Châu also forecasts danger levels and notifies communes and forest owners | None | **Lai Châu: 7 AI cameras** (optical and thermal) detect smoke and fire automatically | None | V3, V4, V5 |
| *Global:* **Cal Fire chatbot** (California, US; running by July 2025) | No alerts | **Yes, a generative-AI chatbot** for the public, built by Citibot. It answers from Cal Fire's website and ReadyForWildfire.org. It cannot give evacuation orders, and once gave an out-of-date containment figure | Generative AI | About four staff tested it before launch. No published accuracy | G1 |
| *Global:* **ECMWF Probability of Fire (PoF)** (Copernicus) | Not an alert service | None mentioned | **Yes.** Machine learning forecasts where fires will occur, up to ten days ahead. The products "are distributed to the Copernicus Emergency Management Service, and accessible to ECMWF Member States" | Skill claims from research: places fires better than FWI, and adding data "improves up to 30% the model's predictive skill" | G2, G3 |
| *Global:* **WildfireGPT** (Argonne National Laboratory, University of Pennsylvania) | n/a | "a prototype LLM agent" that retrieves sources before answering | LLM | Two case studies with one domain expert | G4 |
| *Global:* **CWFIS (Canada), EFFIS (EU), AFDRS (Australia), US national services** | Pages not opened | My searches found no LLM assistant or AI agent announced for any of them. This is absence of evidence only | n/a | n/a | none |

## 2. Claims the proposal can make

These are true of the public pages I read. "Found no" is not the same as "does not exist", so keep the wording "we found no".

1. **"We found no fire or haze service in ASEAN that publishes how often its warnings or danger ratings came true."**
   *Evidence:* nothing on hit rates, false-alarm rates or verification figures in ASMC (A3), MetMalaysia FDRS (M1), BMKG SPARTAN (I3), SiPongi+ (I1), Info BMKG (I4), the ASEAN Fire Alert Tool (A1), Faipa (T1, T2), FireWatch Việt Nam (V1) or myENV (SG1).
   *Close:* the ASEAN Fire Alert Tool collects user verdicts of "true fire occurrence or false alarm" but publishes none (A1). The MAHFSA story says its data are "accurate to avoid false alarms or missing hotspots" but gives no figures (A2). Hotama claims 24-month projections with no accuracy figures (I8).

2. **"We found no fire or haze service in ASEAN with a chatbot or AI assistant that answers questions about fire danger, hotspots or haze."**
   *Evidence:* none of the official pages mention one (A1, A3, M1, M2, SG1, I1, I3, I4, I5, T1, T2, V1).
   *Close:* BencanaBot is an AI chatbot on WhatsApp and Telegram, supported by BNPB. It takes disaster reports from residents; it does not answer forecast questions, and the article names no fire or haze use (I6). Info BMKG's "Voice Command" gives weather, earthquake and air-quality information, not fire (I4). Not checked: Singapore's government-wide "Ask Jamie" virtual assistant (search results only).

3. **"We found no fire or haze service in ASEAN that publicly describes automated checks on incoming data, or any review of forecasts before release."**
   *Evidence:* the pages I opened have no such text.
   *Close:* hotspots are checked by hand on the ground. SiPongi+ says every hotspot "perlu diverifikasi melalui groundcheck" (I1). ASEAN Fire Alert Tool users verify hotspots (A1). PTPN IV sends field staff to check them (I9). Caveat: internal quality control may simply not be described on public pages.

4. **"We found no national or regional fire or haze service in ASEAN that pushes forecast, before-fire danger alerts to agency staff. The national and regional pushes we found are hotspot alerts after detection (ASEAN Fire Alert Tool, Faipa) or haze and weather alerts to the public (myENV, Info BMKG)."**
   *Close (this is why the claim must say "national or regional"):*
   - The ASEAN Fire Alert Tool *displays* FDRS-based "fire risk notifications" in the app. The page does not say they are pushed (A1).
   - Gia Lai province (Viet Nam) automatically e-mails the fire-risk level to registered addresses. That system was built in 2018–2020, and its status today is unknown (V4).
   - Lai Châu forecasts danger levels and notifies communes and forest owners. The alerts it pushes come from its cameras (V5).
   - FireD officials contact farmers three days before a requested burn (T3).

5. **"We found no AI fire forecast in ASEAN that a national agency runs and whose skill is published."**
   *Evidence:* BRIN's AI is for detection and is being upgraded, with no skill figures (I7). Hotama's donated AI prediction gives no accuracy figures (I8). PTPN IV and Lai Châu use AI to detect fires, not to forecast them (I9, V5).
   *Close:* Hotama (a private forecast, skill unpublished). Outside ASEAN, ECMWF's machine-learning PoF publishes skill in research papers (G3).

6. **"We found no service, in ASEAN or elsewhere, that combines four things: a fire forecast, alerts pushed before fire to the staff responsible for an area, a published record of how often warnings came true, and an assistant that answers staff questions."**
   *Evidence:* the rows above. Cal Fire's chatbot answers the public but sends no forecasts or alerts and has no published accuracy (G1). ECMWF PoF has no assistant (G2, G3). WildfireGPT is a prototype (G4).

**Claims the proposal must NOT make**, because a service already does it:
- **"No ASEAN service pushes targeted fire alerts."** False. The ASEAN Fire Alert Tool pushes alerts for areas each user picks (A1); see also Faipa (T1, T2), Tuyên Quang (V3), Gia Lai (V4) and Lai Châu (V5). Agency staff can already register for hotspot alerts in their own areas.
- **"No ASEAN service warns before fires."** False. MetMalaysia publishes FDRS daily (M1). SPARTAN estimates danger (I3). Info BMKG shows daily and monthly fire potential (I4). ASMC alert levels use forecast weather (A3). Viet Nam has a 5-level danger warning (V2), and Gia Lai e-mails fire-risk levels (V4). Lai Châu forecasts danger levels (V5). The ASEAN Fire Alert Tool shows FDRS risk in the app (A1).
- **"AI is not used for fires in Indonesia or ASEAN."** False: BRIN (I7), Hotama (I8), PTPN IV GeoPalm (I9), Lai Châu's AI cameras (V5).
- **"Indonesian disaster management has no AI chatbot."** False: BencanaBot (I6).
- **"No fire agency uses an LLM or generative-AI chatbot."** False: Cal Fire (G1).
- **"Machine-learning fire forecasting is new" or "we are first".** Unsafe: ECMWF's ML forecasts go to the Copernicus Emergency Management Service and to ECMWF Member States (G3).
- **"Haze alerts are not pushed to the public."** False: myENV (SG1).
- **"Nobody checks hotspots against the ground."** False: A1, I1, I9.

## 3. Surprising or important

1. **The ASEAN Fire Alert Tool is the closest existing service.** It already sends alerts for areas users choose (up to 20 each) and collects their true-fire or false-alarm verdicts on hotspots. It runs on ASMC and MetMalaysia data. But it pushes once a day, at about 19:00, and only for hotspots already detected; its FDRS forecast is shown inside the app (A1). The proposal should build on it or feed it, not present itself as the first targeted alert. If its operators share the user verdicts, they could serve as ground truth.
2. **A provincial system in Viet Nam already pushes a forecast.** Gia Lai e-mails the fire-risk level automatically to registered addresses ("cấp cảnh báo nguy cơ cháy cũng được tự động gửi đến địa chỉ Email đã đăng ký"). It was a project from Dec 2018 to Mar 2020, and its status today is unknown (V4).
3. **Info BMKG shows fire potential and hotspots but sends no fire notifications.** Its notifications cover earthquakes, weather warnings and press releases only (I4). This is a documented gap the proposal can point to.
4. **Cal Fire's generative-AI chatbot is the nearest operational precedent for an assistant, and its failures are on record.** It gave an out-of-date containment figure, it cannot give evacuation orders, and about four staff tested it before launch (G1). That supports the proposal's emphasis on grounded answers, adversarial review and published checks.
5. **Indonesia's AI announcements are recent and unproven.** BRIN (25 Sep 2026), Hotama (30 Aug 2026) and PTPN IV (19 Sep 2026) all announced AI this year. Most of it is detection; Hotama's forecasts claim 24 months ahead with no validation. None publishes accuracy. BRIN's upgrade is meant to serve the newly formed BPGMN, which could be a user or partner (I7).
6. **The current haze season is serious.** ASMC activated Alert Level 3 for Southern ASEAN on 26 Aug 2026 (A3).
7. **Burn-permit apps in northern Thailand show the human side.** As of Feb 2022, Burn Check (17 provinces) had approved none of its requests (T4). FireD handled more than 14,000 requests in 2024; officials contact each farmer three days before the burn (T3).
8. **Some pages could not be read:**
   - hazeportal.asean.org is behind a Sucuri bot check (HTTP 307 challenge). I did not get around it.
   - The voi.id BRIN article and the anl.gov WildfireGPT article returned 403.
   - The infopublik.id SPARTAN article returned 502.
   - kiemlam.org.vn refused HTTPS, so I read it over plain HTTP.

**Leads I did not verify.** I saw these only in search-result snippets; open them before citing anything:
- BRIN's "GEOMIMO" / "Qmimo" AI platform for fire points and at-risk areas (CNBC Indonesia, Aug 2026; Kalimantan Post, Sep 2026).
- ITB's "FORMS" digital twin, which uses AI to model fire spread and smoke.
- BMKG's AI weather prediction with Tomorrow Indonesia (2025).
- BMKG's Telegram bot @BMKGbot, for weather.
- The Ministry of Forestry's Posko Karhutla WhatsApp line, which takes incoming reports.
- SPARTAN's range of "up to seven days ahead".
- Polda Riau's "Dashboard Lancang Kuning" hotspot dashboard, used by police, the governor's office and BPBD.
- Singapore's "Ask Jamie" assistant.
- A "MAHFSA programme closing" event (Landscape Alliance). If MAHFSA has closed, the Fire Alert Tool's upkeep is a question.
- HazeMY, an unofficial site with a 3-hour PM2.5 forecast and plain health advice.

## 4. Sources and quotes

**A1** ASEAN Fire Alert Tool, About. https://aseanfirealert.org/?page_id=47 (no date shown)
- "The ASEAN Fire Alert Tool is a comprehensive mobile application designed for public user in the ASEAN region, particularly ASEAN Member States and land managers."
- "Users can select their Area of Interest (AOI) to receive push notifications alerts when hotspots are detected within their chosen areas." / "Users can create up to 20 AOIs, and it can be updated regularly."
- "you will receive a Push Notification message as an alert to you, once a day at approximately 1900hrs (GMT+8)."
- "Fire risk notifications will be displayed on the Mobile App Main Page, based on the user's current location." / "These alerts are aligned with the Fire Danger Rating System (FDRS) information to provide early warning to users."
- "The Interactive Map integrates multiple datasets, including hotspots, FDRS, wind direction, rainfall, temperature, humidity and current haze situation."
- "User can verify hotspot that fall inside AOI or any hotspot that are nearer within 5km radius from the Hotspot coordinate." / "Verification serve to seek validation on the hotspot is true fire occurrence or false alarm."
- "The information are available from the ASEAN Specialised Meteorological Centre (ASMC) and the Malaysian Meteorological Department (MET Malaysia)."
- "The MAHFSA (Measurable Action for Haze-Free Sustainable Land Management in Southeast Asia) Programme is a collaborative five-year initiative between the ASEAN Secretariat and the International Fund for Agricultural Development (IFAD)."
- The page does not mention AI or a chatbot.

**A2** CIFOR-ICRAF Forests News, Robert Finlayson, 26 Nov 2025. https://www.forestsnews.org/153586/southeast-asia-haze-free-future-mahfsa
- "The Tool provides early detection for more rapid responses; supports communities' preparedness; and has accessible data in real time that is accurate to avoid false alarms or missing hotspots."
- "The Portal provides a single entry point for researchers, policy makers and civil society to learn, share and act. The portal hosts reports, research findings and real-time information to help guide policy and on-the-ground action."

**A3** ASMC Alerts. https://asmc.asean.org/asmc-alerts/ (latest entry 26 Aug 2026)
- "When assessing the risk of transboundary haze occurrence, ASMC takes into consideration factors including forecast of meteorological conditions (rainfall and prevailing winds, etc), smoke haze density, and hotspot counts and location."
- Level 3: "High risk of severe transboundary haze in the region. Significant and persistent hotspot activities with widespread moderate to dense smoke haze observed over 2 or more consecutive days; Dry weather persisting; Prevailing winds blowing smoke haze from the hotspots towards neighbouring ASEAN countries."
- "26 Aug 2026 - Level 3 - Activation of Alert Level 3 for the Southern ASEAN Region"
- The page has no text on subscriptions, push alerts, AI, chatbots or verification.

**A4** hazeportal.asean.org: the home page and the Fire Alert Tool publication page both returned HTTP 307 from "Sucuri/Cloudproxy", a bot check. Not bypassed.

**I1** Ministry of Forestry, "Cek Informasi Terbaru Karhutla Kemenhut di Sini!", Monday 7 Sep 2026. https://www.kehutanan.go.id/news/cek-informasi-terbaru-karhutla-kemenhut-di-sini
- "SiPongi+ merupakan Sistem Pemantauan Karhutla milik Kementerian Kehutanan (Kemenhut). Layanan ini menyajikan data dan informasi hotspot terkini serta informasi penanganan Karhutla terupdate." (SiPongi+ is the ministry's fire monitoring system; it gives current hotspot data and fire-handling updates.)
- "Satu kejadian kebakaran dapat terdeteksi sebagai beberapa hotspot. Karena itu, setiap indikasi tetap perlu diverifikasi melalui groundcheck dan pemantauan kondisi aktual di lapangan." (One fire can show as several hotspots, so every sign must be checked on the ground.)
- The page does not mention notifications, AI, chatbots or accuracy.

**I2** Google Play, "SiPongi" by "SiPongi KLHK", updated 23 Sep 2026, 50K+ downloads. https://play.google.com/store/apps/details?id=id.go.menlhk.sipongi
- The full description: "Sistem Monitoring Karhutla".

**I3** BMKG SPARTAN. https://spartan.bmkg.go.id/ (no date shown)
- "Early Warning System that estimates the level of danger of forest and land fires, as well as the spread of fire when a fire occurs." / "This system can be utilized for monitoring, prevention and disaster mitigation of forest and land fires"
- Menu: Download Data, Static Data, Map Interactive, Map Static, Blog, Contact Us, Login. The page has no text on alerts, AI or accuracy.

**I4** App Store, "Info BMKG" by Badan Meteorologi, Klimatologi dan Geofisika; latest version dated 29 Dec 2025. https://apps.apple.com/id/app/info-bmkg/id1114372539
- "9. Cuaca Kebakaran Hutan dan Lahan / Menyajikan informasi mengenai potensi kebakaran hutan & lahan dan titik panas (hotspot)" (fire potential and hotspots)
- "14. Notifikasi / Memberikan notifikasi untuk gempabumi, peringatan dini cuaca, dan siaran pers BMKG" (notifications for earthquakes, weather early warnings and BMKG press releases)
- "19. Voice Command / Menyajikan informasi cuaca, gempa, dan kualitas udara melalui perintah suara" (weather, earthquake and air quality by voice command)
- Version 1.6 (22 Nov 2019): "Penambahan informasi Sistem Aplikasi Cuaca untuk Kebakaran Hutan dan Lahan (Sancakarla) yang terdiri atas: • GeoHotspot • Citra Sebaran Asap • Potensi Karhutla dalam jangka waktu harian dan bulanan" (added GeoHotspot, smoke imagery, and daily and monthly fire potential)

**I5** BNPB InaRISK Personal. https://inarisk.bnpb.go.id/inariskapps (no date shown)
- "aplikasi yang berisikan informasi tingkat bahaya suatu wilayah dan dilengkapi dengan rekomendasi aksi untuk melakukan antisipasinya secara partisipatif" (hazard level for an area, with recommended actions)
- The page does not mention push alerts, forest fire, or AI.

**I6** BNPB, "Masyarakat Indonesia Praktikkan Kesiapsiagaan Melalui Chatbot AI", 7 May 2024. https://bnpb.go.id/berita/masyarakat-indonesia-praktikkan-kesiapsiagaan-melalui-chatbot-ai
- "Pada Hari Kesiapsiagaan Bencana (HKB) yang jatuh pada 26 April lalu, masyarakat berkesempatan untuk menggunakan perangkat artificial intelligent (AI)."
- "Kegiatan ... diinisiasi oleh Yayasan Peta Bencana yang didukung Badan Nasional Penanggulangan Bencana (BNPB) dalam bentuk kompetisi simulasi pelaporan bencana secara real time dengan chatbot kemanusiaan Indonesia, BencanaBot."
- "Bot adalah chatbot online - yang kini telah terintegrasi dengan WhatsApp, Telegram, Twitter, dan Facebook - yang dapat menjangkau penduduk di daerah terdampak bencana dan membantu mereka mengirimkan laporan bencana secara real-time." (It helps residents send disaster reports in real time.)
- "Laporan-laporan ini dipetakan pada platform sumber terbuka dan gratis, PetaBencana.id, dan digunakan untuk membantu lembaga pemerintah dan penanggap pertama dalam melakukan respons dan pemulihan."

**I7** detik.com, 25 Sep 2026. https://news.detik.com/berita/d-8678204/cegah-karhutla-brin-bakal-perbarui-teknologi-ai-untuk-deteksi-dini-hotspot
- "Badan Riset dan Inovasi Nasional (BRIN) akan memperbarui teknologi kecerdasan buatan (AI) untuk memperkuat deteksi dini kebakaran hutan dan lahan (karhutla)."
- BRIN head Arif Satria: "Selama ini kami juga sudah melakukan itu dan bekerja sama dengan Kementerian Kehutanan. Sekarang ini kita akan terus perbarui dengan AI yang semakin canggih untuk bisa mengantisipasi kebakaran hutan lebih dini lagi." (We already do this with the Ministry of Forestry; we will keep updating it with more advanced AI.)
- "BRIN diminta untuk mendukung keberadaan dan peran dari badan ini, khususnya dalam hal bagaimana kita melakukan deteksi dini dan deteksi hotspot." ("this agency" is BPGMN)

**I8** IKN Time, 30 Aug 2026. This is a smaller regional outlet and the only source for this item. https://www.ikntime.com/2026/08/hotama-technologies-serahkan-sistem-ai.html
- Headline: "Hotama Technologies Serahkan Sistem AI Prediksi Karhutla Gratis untuk Perkuat Mitigasi Bencana di Kalimantan Barat"
- "Pengembang asal Kalimantan Barat tersebut menghibahkan sistem kecerdasan buatan atau artificial intelligence yang dirancang khusus untuk memprediksi potensi kebakaran hutan dan lahan di wilayah tersebut."
- "Istimewanya, teknologi ini diklaim memiliki kemampuan proyeksi hingga 24 bulan ke depan." (claimed projection up to 24 months ahead)
- "Salah satu komponen paling krusial dalam sistem ini adalah kehadiran fitur bernama Peat Fire Vulnerability Index atau indeks kerentanan kebakaran gambut."
- "Walaupun teknologi ini dihibahkan secara cuma-cuma, keberhasilan operasional sistem ini sepenuhnya bergantung pada kolaborasi aktif lintas sektoral."

**I9** Pelita, Saturday 19 Sep 2026. This is a smaller outlet. https://www.pelita.co/news/ptpn-iv-palmco-integrasikan-deteksi-dini-dan-pelacakan-penanganan-karhutla-melalui-geopalm-dashboard/
- "mengintegrasikan kecerdasan buatan atau Artificial Intelligence (AI), data satelit pemantau hotspot, dan informasi geospasial untuk mendukung deteksi dini sekaligus pelacakan tindak lanjut"
- "PalmCo menempatkan data hotspot sebagai peringatan awal, bukan sebagai konfirmasi terjadinya kebakaran."
- "setiap indikasi yang muncul tetap harus diverifikasi langsung oleh personel di lapangan"

**I10** ANTARA, opinion piece by Dr. Joko Rurianto, 7 Sep 2026. https://www.antaranews.com/berita/5729373/ai-melawan-api-masa-depan-mitigasi-karhutla-di-indonesia
- "Selama ini sistem pemantauan karhutla di Indonesia telah memanfaatkan satelit melalui platform seperti SiPongi dan pemantauan hotspot BMKG."

**M1** MetMalaysia, FDRS Malaysia. https://www.met.gov.my/en/iklim/fdrs-malaysia/ (no date shown)
- "Since then, Malaysian Meteorological Department (MET Malaysia) has been producing SEA Fire Danger Rating products on a daily basis."
- "The products of FDRS can be used to predict fire behavior and can be used as a guide to policy-makers in developing actions to protect life, property and the environment."
- "FWI is an indicator of fire intensity and fire hazard that combines the ISI parameter and the BUI parameter."
- The maps are shown on the web, with a "Google Earth Compatible" KMZ file. The page has no text on alerts, AI or accuracy.

**M2** Google Play, "MyJAS EQMS" by the Department of Environment, NRES; updated 5 Oct 2026; 100K+ downloads. This is the listing for the former MyIPU app. https://play.google.com/store/apps/details?id=app.eqmp.my.apimsv2
- "MyJAS EQMS is a more improved version of the latter MyIPU, serving as one-stop for all updates about the latest environmental quality status in Malaysia..."
- "Latest Environmental Index reading and trending chart of monitoring station near to user's location." / "Online map view of the latest API reading for all CAQM, CRWQM, MRWQM and MMWQM stations in Malaysia." / "Announcement on the environmental quality of Malaysia."

**SG1** NEA, myENV. https://www.nea.gov.sg/myenv (no date shown)
- "View the latest PSI and hourly PM2.5 information"
- "Receive alerts on environmental situations such as earthquakes, drain water levels, flash floods, lightning and haze"
- "receive push-notification alerts when heavy rain occurs"

**T1** The Nation Thailand, 12 Jan 2024. https://www.nationthailand.com/thailand/general/40034624
- "The app uses data from satellites to detect hot spots in real time." / "It can then send alerts to users, such as government agencies, volunteer groups, and members of the public."
- "The GISTDA is continuing to develop its application called FAIPA, 'Forest Fire' in English, to notify hotspots at the sub-district, district, and provincial levels, using real-time or near real-time satellite data for primary users, including agencies like the Department of Disaster Prevention and Mitigation, volunteer groups, and local residents."
- "The analysis is carried out using a geoinformatics system to generate models, incorporating daily accumulated hotspots over the past 10 years, historical wildfire areas, weekly moisture difference index, ... and phenomena like El Niño."

**T2** Google Play, "Faipa (ไฟป่า)" by GISTDA; updated 10 Feb 2025; 5K+ downloads. https://play.google.com/store/apps/details?id=org.gistda.hotspot.mobile
- "Track and notify Hotspot Monitoring & Mapping and notify Hotspots in near real-time. You can search for information according to the desired area. and display basic Hotspot information"

**T3** Grist, Zach Bernsten and Carmela Guaglianone, 12 Jul 2024. https://grist.org/international/fired-app-system-targeted-solution-to-agricultural-burning-in-thailand/
- "Using the data accumulated through FireD, local officials can then approve or reject requests depending on the existing atmospheric conditions."
- "Officials contact the farmer directly three days ahead of their burn to let them know if their request is approved or delayed, and to discuss the wildfire mitigation techniques they plan to use."
- "In 2024, FireD fielded more than 14,000 burn requests, covering nearly 155,000 acres"

**T4** Mongabay, Sheryl Lee Tian Tong, 28 Feb 2022. https://news.mongabay.com/2022/02/for-fire-ravaged-northern-thailand-theres-now-an-app-to-battle-the-blaze/
- "Called Burn Check, the app requires farmers to submit applications to the provincial authorities for approval before they can burn land for agriculture."
- "A collaborative effort involving three local organizations — the Thai Pollution Control Department, the Geo-Informatics and Space Technology Development Agency and the Thai Health Promotion Foundation, Burn Check is currently being used by 17 provinces in northern Thailand."
- "At present, none of the requests submitted through Burn Check have been approved."

**V1** FireWatch Việt Nam introduction, "Phiên bản 2.0, 2008". http://www.kiemlam.org.vn/firewatchvn/GioithieuFireWatchVN.aspx (HTTPS was refused, so I read it over HTTP)
- "Hệ thống theo dõi cháy rừng trực tuyến của Cục Kiểm lâm (gọi tắt là FireWatch Việt Nam) là một hệ thống tự động phát hiện sớm các điểm cháy (hotspots) trên toàn lãnh thổ Việt Nam từ dữ liệu ảnh MODIS và AVHRR..." (an automatic system for early detection of fire points from satellites)
- "Cập nhật tức thời (real-time) thông tin về các điểm cháy phát hiện được từ dữ liệu vệ tinh."
- "Cung cấp, cập nhật danh mục điểm cháy, thông tin cháy chi tiết (gồm tên vệ tinh, ngày giờ, tọa độ địa lý, thuộc đơn vị hành chính đến cấp xã, cường độ cháy và diện tích ảnh hưởng) cho 5 phiên ảnh gần nhất."
- The page has no text on SMS, AI or accuracy.

**V2** Báo Chính phủ (the government news site), 28 Apr 2025. https://baochinhphu.vn/canh-bao-do-ve-chay-rung-tai-37-khu-vuc-nam-bo-va-tay-nguyen-102250428182653865.htm
- "Ngày 28/4, Cục Lâm nghiệp và Kiểm lâm (Bộ Nông nghiệp và Môi trường) đã phát đi cảnh báo đỏ cấp V, mức cực kỳ nguy hiểm, đối với 37 khu vực rừng tại Nam Bộ và Tây Nguyên."
- "Ngoài ra, dữ liệu cập nhật từ Hệ thống Quản lý cháy rừng, mất rừng cho thấy 40 khu vực khác tại Nam Bộ và Tây Nguyên đang ở mức cảnh báo cấp IV."
- "Việt Nam đã áp dụng hệ thống cảnh báo cháy rừng theo 5 cấp độ." (Viet Nam uses a 5-level forest fire warning system.)

**V3** VietnamPlus, 29 May 2019. https://www.vietnamplus.vn/ap-dung-canh-bao-chay-rung-tren-dien-thoai-cua-lanh-dao-kiem-lam-post571792.vnp
- "lực lượng kiểm lâm tỉnh Tuyên Quang đã áp dụng hệ thống cảnh báo sớm cháy rừng trên điện thoại thông minh"
- Recipients: "các lãnh đạo Chi cục Kiểm lâm, lãnh đạo các Hạt, các Trạm kiểm lâm"
- "khi có thông tin về điểm cháy, lực lượng kiểm lâm đều được cảnh báo sớm" (when fire points are reported, rangers are alerted)

**V4** Gia Lai forest-loss and forest-fire monitoring system; project period Dec 2018 to Mar 2020. https://giamsatrunggialai.ifee.edu.vn/GioiThieu
- "khi đám cháy được phát hiện hệ thống sẽ tự động gửi thông tin cảnh báo đến địa chỉ Email hoặc số điện thoại di động được đăng ký trong hệ thống" (when a fire is detected, alerts go automatically to registered e-mails and phones)
- "cấp cảnh báo nguy cơ cháy cũng được tự động gửi đến địa chỉ Email đã đăng ký trong hệ thống" (the fire-risk warning level is also e-mailed automatically to registered addresses)
- "Tự động xây dựng bản đồ cảnh báo nguy cơ cháy rừng dựa vào điều kiện thời tiết ... bằng phương pháp Nesterov"
- "do Sở Khoa học và Công nghệ tỉnh Gia Lai quản lý và Viện Sinh thái rừng và Môi trường là đơn vị được giao nhiệm vụ chủ trì thực hiện"

**V5** VTV, 24 Apr 2026. https://vtv.vn/lai-chau-dung-la-chan-so-giu-rung-xanh-100260423120444089.htm
- "Lắp đặt 07 camera AI (quang học và nhiệt) giám sát 24/7, bao phủ khoảng 79.128 ha (8,72% diện tích tự nhiên toàn tỉnh)."
- "Giám sát cháy rừng bằng camera AI, tự động phát hiện khói, lửa, gửi cảnh báo qua email, SMS, Zalo."
- "Dự báo cấp cháy rừng, phân vùng trọng điểm cháy." (fire danger level forecasts and zoning of fire hotspots)
- "tăng cường khai thác dữ liệu thuộc hệ thống phát hiện sớm cháy rừng để kịp thời thông báo tới UBND các xã, phường, các đơn vị chủ rừng để triển khai các biện pháp phòng ngừa..."

**G1** CalMatters, Malena Carollo, 9 Jul 2025 (updated 10 Jul 2025). https://calmatters.org/economy/technology/2025/07/cal-fire-chatbot/
- "It was built by Citibot, a South Carolina-based company that sells AI-powered chatbots for local government agencies across the country." It is described as using "generative artificial intelligence tools" and as one that "uses the Cal Fire website and the agency's ReadyForWildfire.org to generate answers."
- "It can tell users about topics such as active wildfires, the agency, fire preparedness tips and Cal Fire's programs."
- "Currently, the chatbot is unable to provide information about evacuation orders associated with fires."
- "When asked if the Ranch Fire, a 4,293-acre fire in San Bernardino County, was contained, the chatbot said that the 'latest' update as of June 10 showed the fire was 50% contained."
- "Sanchez said he and his team of about four people tested the chatbot before it went out by submitting questions they expected the public to ask."

**G2** ECMWF science blog, Joe McNorton, 6 Mar 2024. https://www.ecmwf.int/en/about/media-centre/science-blog/2024/machine-learning-ignites-wildfire-forecasting
- "a new tool, known as Probability of Fire, or PoF, which uses machine learning techniques to effectively forecast fire occurrence globally at high resolution, up to ten days in advance"

**G3** EurekAlert, ECMWF news release, 1 Apr 2025. https://www.eurekalert.org/news-releases/1078556
- "These new products are distributed to the Copernicus Emergency Management Service, and accessible to ECMWF Member States."
- "ECMWF has been producing fire danger forecasts since 2018 as part of the Copernicus Emergency Management Service (CEMS) led by the Joint Research Centre of the European Commission."
- "Including all data sources improves up to 30% the model's predictive skill from only including weather."
- The word "operational" does not appear. There is no mention of chatbots or LLMs.

**G4** arXiv 2402.07877v1, "WildfireGPT", 12 Feb 2024 (University of Pennsylvania and Argonne). https://arxiv.org/html/2402.07877v1 (the anl.gov article returned 403)
- "a prototype LLM agent"; "an LLM agent designed to transform user queries into actionable insights on wildfire risks", with Retrieval-Augmented Generation.
- Intended users: "researchers, engineers, urban planners, emergency managers, and infrastructure operators."
