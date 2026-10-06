**Verdict: major revision.** As written, I would not let my agency's staff take part. The problems are in how the gateway, the trial and the data are designed, and each one has a workable fix.

**My three most important points**

1. **The person who signs at 2 a.m. is the wrong person (critical).** In the first phase the human gateway is "a trained member of the project team". That person has no legal authority over warnings, no stated response time and no stated hydrological competence, yet the proposal calls them "accountable". Before they even see a release, the data steward may hold back "river gauges that jump", which is exactly what a gauge does in a fast flood. Any open auditor flag also blocks release. In the worst hour, the system will either stay silent or arrive late.
2. **The alerts collide with the law and the chain of command (critical).** In Viet Nam, everyone working in disaster prevention must use the latest bulletin of the national forecasting system. Forecast information must be in Vietnamese, and forecasters outside the national system need a licence (Law 90/2015/QH13, Articles 21, 25 and 27). In Indonesia, weather and seasonal information services belong to BMKG alone (Law 31/2009, Article 36). The proposal never tests its river forecasts against the official ones and has no rule for when the two disagree.
3. **The trial asks my staff to receive flood warnings during the real flood season and not act on them (critical).** That is unsafe if the system is right, and it contradicts the proposal's own plan to "measure how quickly staff act on alerts". Trial messages sent through our usual channels will leak as unofficial warnings, and none of the staff time is costed.

---

## Who I am, and how I read this

I read this as the duty officer who would receive the alerts. That might be at a provincial civil defence command or a regional hydro-meteorological station in central Viet Nam, or at a river-basin office (BBWS), BPBD or BMKG in Indonesia. After handover, I would also be the person expected to sign releases. I judged five things: whether I would trust and use it, the work it adds, alert fatigue, who the gateway really is, and conflicts with our legal mandates and chain of command. I also looked at the language, at whether data sharing is realistic, and at what the trial asks of my staff.

I treat the deliberate choices as given: no team or budget yet, a one-year first phase, an English-only assistant, and basins chosen at set-up. I raise one of them only where it creates a serious risk.

## The 2 a.m. test

The proposal's own example river shows the problem. At 02:00 on 30 October 2025, the Thu Bon at Câu Lâu peaked at 5.62 m, 0.14 m above the 1964 record (AHA Centre flash update, reference 5). The reservoirs upstream were releasing heavily (issue 7). Here is that night run through the proposal's design:

- **01:00.** A new hourly reading at Câu Lâu jumps sharply. The data steward is built to catch "river gauges that jump", so it "holds it back and flags the person on duty" (Section 5.1).
- **01:05.** The models run. They were trained on "daily river and rain gauge data" (Section 6.1), so they cannot say what hour the water crosses alarm level 3.
- **01:10.** The analyst drafts a briefing. One of four AI auditors flags "overclaiming" or "implausible rise". The panel may never "let anything with an open flag go out" (Section 5.1), so the draft goes back to be redrafted (Figure 3).
- **01:15.** The person on duty is a project team member, probably at home and asleep. The proposal gives no deadline for sign-off and no escalation rule. It measures "how long flags wait" but sets no limit.
- **Meanwhile,** the official bulletin from the national system has gone out, and by law it is the one my staff must use. If the project's alert arrives later with a different number, my trial staff now hold two forecasts. They have been told not to act on one of them, and they are asked to record "what they would have done".

In the hour that matters, the design either stays silent or adds a second message that conflicts with the official one and cannot be acted on. Neither helps me.

---

## Issues

### 1. The human gateway: wrong person, no authority, no clock (critical)

**Quotes.**
- Section 5.3: "During the first phase, the person on duty is a trained member of the project team on a published roster, with a named backup; after handover, the agency that runs the system names its own."
- Section 5.3: "That person is accountable for what goes out, and the officials who act on it stay accountable for their decisions, as they are today."
- Section 5.2: "When a flood is building, it repeats as often as new data arrive, and the person on duty signs each release."
- Section 5.1 (how the person on duty is tested): "How long flags wait, how many prove real, and how many errors get past."

**Why it is a problem.**
- **Authority.** A project employee has no legal place in either country's warning chain. Calling them "accountable" gives accountability without authority. The UN report the proposal itself relies on warns against exactly this.
- **Competence.** Reviewing "the auditor panel's findings and every flag" for a river in flood takes a hydrological forecaster who knows that river and its reservoirs. "Trained" is never defined.
- **Clock.** The proposal sets no maximum time to sign off and no hours of cover. It has no rule for when neither the person on duty nor the backup answers. It measures how long flags wait but sets no limit. In a building flood, a release can come every hour, which is a whole night of decisions for one person.
- **It does not test what would go live.** Phase 1 tests a gateway staffed by the project. Live use would have one staffed by the agency. The March 2028 checkpoint therefore cannot validate the arrangement that would go live.
- **Staffing.** A seat covered around the clock needs roughly four to five people per country (168 hours a week), before leave and sickness. Both seasons together run from September to March. For scale, England's Environment Agency uses about 200 Flood Warning Duty Officers for about 3,000 flood alerts a year.

**Evidence.**
- The ITU, UNDRR, WMO and IFRC report (2026, reference 69), Section 5.3.4, p. 118: "The presence of a human reviewer is insufficient if authority is ambiguous or if institutional incentives encourage automatic reliance on model recommendations. Accountability requires that decision authority be explicit, documented, and subject to oversight."
- Same report, Section 5.4, p. 119: "Human oversight must therefore be substantive rather than symbolic. Decision-makers require both the authority and the capacity to interrogate model outputs, understand uncertainty ranges, and override automated recommendations." Also: "Institutions must define who validates models before operational use, who monitors performance over time, who has authority to suspend use if reliability degrades."
- Same report, Box 15, p. 86 (England): "the roughly 200 Flood Warning Duty Officers responsible for issuing timely, accurate, and actionable alerts"; "All alerts must still be reviewed and approved by a Flood Warning Duty Officer before dissemination". There, the duty officer belongs to the authority that issues the warning, not to a supplier.
- PDF: https://www.itu.int/en/ITU-D/Emergency-Telecommunications/Documents/2026/EW4All/AI-EW4All-Report_%20final.pdf

**Fix.**
- The person on duty should be the partner agency's own duty forecaster, on the agency's existing shift. In Viet Nam, that means the regional hydro-meteorological station. In Indonesia, it means the BBWS flood-forecasting operator for rivers and BMKG for rain.
- The project provides an on-call engineer who can repair the system but can release nothing.
- State a time budget: for example, the forecaster sees any forecast that crosses an alarm level within 10 minutes of the model run.
- State an escalation rule: the backup is called after 15 minutes, and nothing is ever released automatically.
- Accountability for bulletins and warnings stays with the agency under national law. The project is accountable, as an institution, for its software and data processing.

Replacement wording is at the end of this review.

### 2. Two forecasts in one operations room: legal mandates and the chain of command (critical)

**Quotes.**
- Section 5: "The agencies with that duty make every decision, and no agent issues a public warning."
- Section 5.1, alert agent: "Sends each staff member the warnings for their own area and duty, at the time their agency sets, by the channel they use, with the reason and the track record".
- Section 5.1, analyst: "how it compares with the official warnings".

**Why it is a problem.** Promising not to issue public warnings does not settle this, because the alerts to staff are themselves forecasts and warnings.

*Viet Nam:*
- Article 27(2) requires everyone in disaster prevention to use the latest bulletin of the national system, so my staff cannot lawfully act on the project's alerts.
- Article 25 requires a licence for any organisation outside the national system that forecasts or warns. The Minister licenses foreign organisations.
- Article 21(3) requires forecast and warning information to be conveyed in Vietnamese.

*Indonesia:*
- Article 36(1) of Law 31/2009 reserves meteorological and climatological information services for BMKG. Those services include weather forecasts and seasonal forecasts (Article 32) and warnings of extreme weather and climate (Article 33).
- The project's rain forecasts one to ten days ahead and its season outlooks duplicate products BMKG already issues: impact forecasts up to 10 days ahead, down to village level (reference 24).
- River forecasts are the job of the river-basin offices, such as the BBWS Citarum flood forecasting system the proposal cites (reference 30).

*No rule for disagreement.* Suppose the alert says the river will pass alarm level 3 four hours before the official bulletin says it will. What does my staff member do? The proposal is silent.

**Evidence.**
- Viet Nam, Law on Hydro-Meteorology 90/2015/QH13, Chapter III, text as published on Wikisource (https://vi.wikisource.org/wiki/Lu%E1%BA%ADt_kh%C3%AD_t%C6%B0%E1%BB%A3ng_th%E1%BB%A7y_v%C4%83n_n%C6%B0%E1%BB%9Bc_C%E1%BB%99ng_h%C3%B2a_x%C3%A3_h%E1%BB%99i_ch%E1%BB%A7_ngh%C4%A9a_Vi%E1%BB%87t_Nam_2015/Ch%C6%B0%C6%A1ng_III):
  - Article 27(2): "Cơ quan, tổ chức, cá nhân trong hoạt động phòng, chống thiên tai phải sử dụng bản tin dự báo, cảnh báo thiên tai khí tượng thủy văn mới nhất do hệ thống dự báo, cảnh báo khí tượng thủy văn quốc gia ban hành." (Agencies, organisations and individuals in disaster prevention must use the latest hydro-meteorological disaster forecast and warning bulletins issued by the national system.)
  - Article 25(1): "Tổ chức, cá nhân hoạt động dự báo, cảnh báo khí tượng thủy văn phải có đủ điều kiện và được cơ quan quản lý nhà nước có thẩm quyền cấp giấy phép hoạt động dự báo, cảnh báo khí tượng thủy văn." (Organisations and individuals doing hydro-meteorological forecasting and warning must meet the conditions and be licensed.)
  - Article 25(5)(a): the Minister licenses "tổ chức, cá nhân nước ngoài hoạt động dự báo, cảnh báo khí tượng thủy văn tại Việt Nam" (foreign organisations and individuals forecasting and warning in Viet Nam).
  - The page lists amendments up to 2020. The ministry named in the law is now the Ministry of Agriculture and Environment (issue 20). A lawyer should confirm the current text.
- Indonesia, Law 31/2009, full text (https://jdih-old.kemenkeu.go.id/FullText/2009/31TAHUN2009UU.HTM), Article 36(1): "Pelayanan informasi meteorologi, klimatologi, dan geofisika sebagaimana dimaksud dalam Pasal 30 hanya dilakukan oleh Badan, kecuali ditentukan lain oleh undang-undang." (These information services are provided only by the Agency [BMKG], unless another law says otherwise.) Article 32 lists "prakiraan cuaca" (weather forecasts) and "prakiraan musim" (seasonal forecasts).
- BMKG (reference 24, opened): "prakiraan dampak hingga 10 hari ke depan yang diperbarui setiap 12 jam" (impact forecasts up to 10 days ahead, updated every 12 hours) and "hingga tingkat kelurahan/desa" (down to village level).
- WMO (reference 76, opened): "uphold the role of National Meteorological and Hydrological Services as the authoritative source of public warnings". Also: "there remain considerable gaps in the capability of AI systems to support forecasts and warnings of local high-impact weather systems and hydrological processes which must be addressed, tested and demonstrated for operational use."

**Fix.**
- Reposition the product as guidance for the mandated forecaster, not alerts to disaster staff. Forecasters already use GloFAS and ECMWF output in exactly this way.
- Make the national services full partners and the point of release. In Viet Nam, that is the hydro-meteorological forecasting system. In Indonesia, it is BMKG for rain and seasons, and the BBWS for rivers.
- Write a rule for disagreement. When the system and the official forecast differ by more than an agreed margin, the guidance goes to the duty forecaster with both numbers side by side. The forecaster decides, and the project never contacts disaster staff directly.
- Before set-up, get a written ruling on whether phase 1 needs a forecasting licence in Viet Nam, or run it under the national system's own mandate.

### 3. The trial: warnings in the flood season that staff must not act on (critical)

**Quotes.**
- Section 5.2: "In trial seasons, alerts go only to a small group of staff, marked as trials, who judge them without acting on them." Section 9 says the same: "Its warnings go only to a small group of agency staff, marked as trials, who judge them without acting on them."
- Section 3, RQ6: "measure how quickly staff act on alerts".
- Section 8: "whether staff read and acted on them".
- Figure 2: "Agency staff (human: decide and act: warn, send crews, evacuate)".
- Section 10: "Alerts arrive by the channels staff already use".

**Why it is a problem.**
- **Duty of care.** Trial staff are the same people running the real response. Suppose a trial alert says water will reach a commune six hours early and the official bulletin does not. I cannot sign an instruction telling my staff not to act on that. If they do act, the trial has produced an unofficial warning (issue 2).
- **Contradiction.** Action cannot be measured if staff are told not to act. RQ6 ("more used") cannot be answered, and the Section 8 claim cannot be met in phase 1.
- **Leakage.** "The channels staff already use" means Zalo in Viet Nam and WhatsApp in Indonesia, where messages are forwarded within seconds. A "trial" label does not survive a screenshot. Indonesia already spends effort debunking fake warnings that use BMKG's name. In Viet Nam, the authorities pursue unverified flood information on social media.
- **Workload in peak season.** Staff are asked to rate each output, record "what they would have done" and leave read logs every day from September to December in Viet Nam and from November to March in Indonesia. Even 15 minutes a day for 10 people over a 120-day season is about 300 staff-hours in our busiest months. The size of the trial group is never given.

**Evidence.**
- Liputan6 fact-check list (https://www.liputan6.com/cek-fakta/read/6438601/daftar-kabar-viral-peringatan-cuaca-ekstrem-yang-mencatut-bmkg-intip-faktanya, opened):
  - a fake "Squall Line" warning for New Year's Eve, dated 29 December 2025;
  - a fake warning dated 4 December 2025: "BMKG SEBUT BAHWA SIKLON 97S BERPOTENSI BESAR AKAN MENGEPUNG KEPULAUAN JAWA" (BMKG says cyclone 97S could surround Java).
- Nhân Dân headline: "Xử lý nghiêm các trường hợp đăng tải thông tin sai sự thật về tình hình mưa, lũ" (Strict action against people who post false information about rain and floods), https://nhandan.vn/xu-ly-nghiem-cac-truong-hop-dang-tai-thong-tin-sai-su-that-ve-tinh-hinh-mua-lu-post830360.html. I saw the headline in search results and did not open the article.

**Fix.** Replace live push alerts with three things:

1. **Shadow mode.** The system runs live, but its output goes only to a dashboard, not to messaging apps. The agency's duty forecaster watches it, and every screen is watermarked "research guidance, not an official forecast". The forecaster may use it, as they use GloFAS today. The measures become whether it changed the official bulletin, and whether that change was right.
2. **Off-season replay exercises with disaster staff.** Replay past floods (for central Viet Nam, the October–November 2020 and 2025 events) as tabletop drills. That is where "what would you have done" can be asked safely.
3. **A short debrief within a week of each real event.**

Also state the size of the trial group and the hours asked of each person. Either drop "acted on them" from Section 8 and "how quickly staff act" from RQ6, or redefine "act" as the forecaster's decision about the bulletin.

### 4. The AI checks can block or delay the warning in the worst hour (critical)

**Quotes.**
- Section 5.1, data steward: "river gauges that jump … It clears the data, or holds it back and flags the person on duty".
- Section 5.1, auditor panel, what it may never do: "Let anything with an open flag go out".
- Figure 3: "A draft that fails a check goes back to be redrafted".

**Why it is a problem.** In a fast flood, gauges really do jump. A rule that holds back jumping readings holds back the most important data at the most important time. A single false flag from one AI auditor ("overclaiming", "implausible") blocks the release until a person clears it. The redraft loop has no limit, and the proposal sets no time budget from the arrival of data to the forecaster's screen.

Warning systems normally pass data on with a flag rather than withhold it. This design does the opposite.

**Evidence.**
- AHA Centre flash update, 30 October 2025 (reference 5, opened): "At 0200H on 30 October, the Thu Bon River at Cau Lau Station reached a peak level of 5.62 m, surpassing the 1964 historical flood by 0.14 m."
- MRC Annual Mekong Flood Report 2014, pp. 17–18 (https://www.mrcmekong.org/wp-content/uploads/2024/08/Annual-Mekong-Flood-Report-2014.pdf, opened), on the Nam Khan and Nam Sane: "The water level at these stations rose 3.5-5.5 m in 12-24 hours."

**Fix.**
- In flood conditions, never withhold gauge data. Flag it, cross-check it against upstream gauges, rain and reservoir releases, and show the duty forecaster both the raw and the checked series.
- Add a fast path. When a forecast crosses an agreed level, a fixed-template message (numbers only, no language-model text) goes to the duty forecaster at once. The AI briefing follows when it is ready.
- On the fast path, auditor flags advise the forecaster but never block.
- Set and measure an end-to-end time budget (for example, at most 15 minutes from data arrival to the forecaster's screen), and test it in the replay exercises.

### 5. Data access is assumed, not secured (critical for feasibility)

**Quotes.**
- Section 6.2: "All data are free and open, except the agencies' own gauge records, which are used under data-sharing agreements."
- Section 7: "It is cheap to run and open. All its data are free".
- Section 6.1: "at least ten years of daily river and rain gauge data that the agencies can share for the project".
- Section 10: "Data agreements are signed at set-up. The forecasts can also run on satellite and global data alone".

**Why it is a problem.**
- **Live feeds are not the same as an archive.** The trial needs live hourly feeds from gauges and reservoirs every day of the season. The proposal only asks for historical daily records. Live feeds are much harder to get, because they involve system access, security and uptime.
- **There are fees.**
  - In Viet Nam, users of hydro-meteorological data pay fees. Only state agencies are exempt, and only for listed purposes (Article 32(4)–(5)).
  - In Indonesia, BMKG data carry non-tax revenue (PNBP) charges, with a zero rate for students who supply documents. Your own notes record that the online service gives "monthly resolution only, at most 2 stations, last 2 years".
  - Your notes also record that the Mekong River Commission's datasets are priced. "All its data are free" is wrong as written.
- **Cross-border permission.** In Viet Nam, giving hydro-meteorological data to foreign organisations or individuals outside a treaty needs permission from the competent authority (Article 48(2)). If the lead institution or the servers are in Indonesia, Vietnamese gauge data crossing the border need that permission. Two months of set-up (April–May 2027) is not realistic.
- **Several owners.** In Viet Nam, the gauge network belongs to the hydro-meteorological system, reservoir releases to the operators and the provincial command, and damage records to the disaster authority. That means three owners and three agreements.
- **The fallback is hollow.** If the system runs "on satellite and global data alone", it reproduces GloFAS and Flood Hub, which we already have. The trial would test nothing new.

**Evidence.**
- Law 90/2015/QH13, Chapter IV (Wikisource, same page family as above):
  - Article 32(4): "Cơ quan, tổ chức, cá nhân khai thác thông tin, dữ liệu khí tượng thủy văn phải trả phí theo quy định của pháp luật, trừ các trường hợp quy định tại khoản 5 Điều này." (Users must pay fees, except in the cases in clause 5.)
  - The fee schedule is Circular 197/2016/TT-BTC (https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=188048; title seen in search results, not opened).
- Law 90/2015/QH13, Chapter VIII, Article 48(2): "Việc trao đổi, cung cấp thông tin, dữ liệu khí tượng thủy văn … với tổ chức quốc tế, tổ chức, cá nhân nước ngoài không thuộc điều ước quốc tế mà Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên phải được phép của cơ quan nhà nước có thẩm quyền." (Exchange with foreign organisations or individuals outside a treaty needs permission from the competent state authority.)
- BMKG service FAQ (https://ptsp.bmkg.go.id/faq, opened): "Mahasiswa diberlakukan tarif nol rupiah dengan syarat kelengkapan sebagai berikut" (students are charged a zero tariff if they supply the following documents).
- Your own notes, `research/checkers/discharge.md`: "Fees under PP 47/2018"; online access is "monthly resolution only, at most 2 stations, last 2 years … Finer data only by request".

**Fix.**
- Start the agreements now, and get letters from the data owners themselves, not only the disaster authority, before submission.
- Budget the fees.
- Ask for at least five years of hourly records plus a live feed.
- Run the models inside the data owner's own systems or a national cloud, so that raw data never leave the country.
- Make the Article 48(2) permission a milestone with a go/no-go date (for example, 31 January 2027).
- Say plainly that if there is no live feed by June 2027, the Viet Nam season runs as a replay of past years only.
- Correct "All its data are free".

### 6. The benchmark that matters to me is missing: the official forecast (major)

**Quotes.**
- Section 6.5: "It is tested on years left out of its training, at each gauge, against GloFAS and Flood Hub at the same points, and against simply assuming that tomorrow's flow equals today's."
- Section 6.5: "Where it does not beat the global forecasts at a gauge, the system uses theirs."
- RQ3: "Does a machine-learning river-flow model beat the existing global forecasts in the pilot basins?"

**Why it is a problem.** My choice is never between this system and GloFAS. It is between this system and my own forecaster's bulletin. The first published comparison of machine learning against a real operational forecast found that forecasts made with forecasters in the loop beat the machine-learning models, both for river flow and for flood alerts.

The rule "the system uses theirs" could push GloFAS or Flood Hub forecasts to my staff even where both are worse than our bulletin. The season outlook is compared with "the agencies' own outlooks" (Section 6.3), so the river forecasts should be too.

**Evidence.**
- Tran et al. (2026), Geophysical Research Letters, doi:10.1029/2025GL118317. I read the preprint at https://www.osti.gov/pages/servlets/purl/3252733 and the Eos summary; the journal page was blocked (403). The authors include a scientist at VNU University of Science, Hanoi.
  - "previous studies have only evaluated performance through reanalysis or retrospective simulations compared to simplified baselines."
  - "forecasters-in-the-loop systems consistently outperform ML models in both general forecasts and flood alerting across lead times up to 96 hours, even when ML models use observed forcings".
  - The study covers California and Nevada, not Southeast Asia, but the lesson about the benchmark carries over.
- Viet Nam requires its national system to evaluate and archive its forecasts. Law 90/2015/QH13, Article 24(3)(h): "Đánh giá chất lượng dự báo, cảnh báo khí tượng thủy văn" (evaluate forecast and warning quality). Article 24(3)(i) requires archiving forecasts.
- Circular 46/2024/TT-BTNMT sets the national technical regulation QCVN 84:2024/BTNMT on evaluating forecast quality. It was issued on 30 December 2024 and took effect on 30 June 2025 (https://vanban.chinhphu.vn/?classid=1&docid=212619&orggroupid=4&pageid=27160, title and dates seen).

**Fix.**
- Make the agency's archived official forecasts the primary benchmark, at the same stations and lead times. Score them both by the national standard and by the proposal's own measures.
- Rewrite RQ3: "Does the model add skill over the official forecasts, and over GloFAS and Flood Hub?"
- Add a rule: anything that does not beat the official forecast at a station is not sent as an alert. It stays in the research record.

### 7. Reservoirs: "marked as less certain" is not good enough (major)

**Quotes.**
- Section 10: "Release plans are requested from dam operators at set-up. Where they are not shared, forecasts below the dams are marked as less certain".
- Section 6.1 uses the Thu Bon as its example of harm.

**Why it is a problem.** On the proposal's own example river, reservoir releases are a main driver of the flood. The Vu Gia–Thu Bon basin runs under a Prime Minister's procedure for operating its reservoirs together, covering A Vương, Đắk Mi 4, Sông Tranh 2, Sông Bung 4 and others. Releases are decided hour by hour, not set out in "plans at set-up". A forecast below these dams without live release data is not "less certain"; it is not usable.

**Evidence.**
- Decision 1865/QĐ-TTg (23 December 2019), the joint operating procedure for the Vu Gia–Thu Bon reservoirs (https://chinhphu.vn/default.aspx?pageid=27160&docid=198732; title seen, not opened).
- News headline, 26 October 2025: "Nước về hơn 4.000 m3/giây, thủy điện Sông Tranh 2 tăng xả lũ, hạ du lo ngập sâu" (Inflow above 4,000 m³/s: Sông Tranh 2 increases releases, people downstream fear deep flooding), https://tuoitre.vn/nld/thuy-dien-song-tranh-2-tang-xa-lu-ha-du-lo-ngap-sau-196251026155506394.htm (headline seen in search results, not opened).
- A search summary also reported releases on 29 October 2025 of 1,354 m³/s at A Vương, over 2,000 m³/s at Sông Bung 4 and 1,949 m³/s at Đắk Mi 4. I could not open its source.

**Fix.**
- Get live release and reservoir-level data, either through the provincial civil defence command, which receives operators' reports under the procedure, or from the operators directly. Treat releases as a forecast input.
- If those data are not available, do not issue forecasts below the dams, and say so.
- Otherwise, choose a pilot basin without large reservoirs.

### 8. Daily steps cannot tell me what time the water arrives (major)

**Quotes.**
- Section 6.1: "at least ten years of daily river and rain gauge data".
- Section 6.6: "arrival times come from routing the forecast flow down the river network".
- Section 11: floods in small, steep catchments "rise faster than daily forecasts allow".

**Why it is a problem.** My question at 2 a.m. is: what time will the water at Câu Lâu pass alarm level 3, and by how much? That needs water levels, hour by hour. The model forecasts daily flow.

In Viet Nam, alarm levels are water levels at named stations, set for 244 main stations by Decision 05/2020/QĐ-TTg. For Câu Lâu, a search summary gives 2.0, 3.0 and 4.0 m for levels 1 to 3; I could not open the annex. The lowest stations, such as Hội An, are also affected by the tide.

The proposal admits that floods in small, steep catchments rise faster than daily forecasts allow. Yet its size rule ("catchments under about 10,000 km²") selects exactly the steep rivers of central Viet Nam.

**Evidence.**
- Decision 05/2020/QĐ-TTg, "Quy định mực nước tương ứng với các cấp báo động lũ trên các sông thuộc phạm vi cả nước" (water levels for the flood alarm levels on rivers nationwide), https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=199001 (title seen, not opened).
- The 2025 peak arrived at 02:00 (AHA Centre, reference 5).

**Fix.**
- Require at least five years of hourly level and rain data for each pilot basin.
- Forecast water level at the official alarm stations in hourly steps, with the tide included at the lowest stations.
- Report the error in the time of crossing in hours.
- If hourly data cannot be had, describe phase 1 as "daily flow guidance" and drop "arrival times".

### 9. Language: unstated for alerts, and required by law in Viet Nam (major)

**Quotes.**
- Section 5.1, Q&A assistant: answers "in English, only from the record".
- Section 10: "Staff prefer to ask questions in their own language | In the first phase the assistant answers in English".
- Section 11: "English only, for now."

**Why it is a problem.** The English-only assistant is a deliberate choice, and I raise it for two reasons only.

First, the proposal never says what language the alerts, briefings and reports use, and it treats language as a matter of staff "preference". In Viet Nam, it is a legal requirement: forecast and warning information must be conveyed in Vietnamese (Article 21(3)), and foreign forecasters need Vietnamese-speaking staff or interpreters (Article 25(4)(c)).

Second, under pressure at night, staff will not work in English. Indonesia sits in the "low proficiency" band of the EF English Proficiency Index. The assistant's trial data will therefore reflect only the few staff who use English, and RQ6's results will not carry over to the rest.

**Evidence.**
- Law 90/2015/QH13, Article 21(3): forecast and warning information must be "dễ hiểu, dễ sử dụng, được chuyển tải bằng ngôn ngữ tiếng Việt" (easy to understand, easy to use, conveyed in Vietnamese).
- Article 25(4)(c), conditions for foreign forecasters: "Có nhân lực thông thạo tiếng Việt hoặc có phiên dịch phù hợp" (staff fluent in Vietnamese, or suitable interpreters).
- EF English Proficiency Index 2025, from search summaries, not opened:
  - Indonesia: 80th of 123, score 471, "low proficiency" (https://jakartaglobe.id/news/ef-report-indonesia-placed-80th-worldwide-in-english-proficiency-index).
  - Viet Nam: 64th, score 500, "moderate" (https://www.vietnam.vn/en/viet-nam-xep-64-toan-cau-ve-chi-so-thong-thao-tieng-anh).
- Reference 69, Section 4.2.1, p. 85: "While less flexible than generative AI, template-based systems offer greater reliability, transparency, and lower computational resources".

**Fix.**
- State that all alerts, briefings and reports are in Vietnamese and Bahasa Indonesia from day one. The proposal already uses fixed templates, so each template can be translated once and checked by agency staff.
- Keep the assistant in English if you must, but make it understand local place names and local-language questions.
- Label its trial results as covering English users only, and leave it out of the "more used" measures.

### 10. The alert-volume controls are backwards (major)

**Quotes.**
- Section 5.5: "Each agency sets which alerts its staff receive, and how many, so that warnings do not lose their force by coming too often [81]."
- Section 5.1: "at the time their agency sets".
- Section 5.2: "it repeats as often as new data arrive".
- Section 10: "Each agency sets its own alert thresholds and how many alerts its staff receive."

**Why it is a problem.**
- A cap on the number of alerts means the one that matters can be the one suppressed.
- "At the time their agency sets" reads like scheduled delivery. Flood alerts must go the moment a threshold is crossed.
- "Repeats as often as new data arrive" means hourly messages in a building flood. That is how fatigue sets in.
- The cry-wolf research the proposal cites [81] is about false alarms, and a cap does not reduce false alarms.

**Fix.**
- No caps on threshold alerts. Agencies choose thresholds, areas, and quiet hours for routine products only.
- Alert only on a change of state: a new level forecast to be crossed, a crossing time that moves by more than an agreed number of hours, or a change of risk level. Otherwise, update the dashboard silently.
- Agree a target for alerts per person per day with the agency before the trial. The proposal measures this but sets no target.

### 11. Use our scales, not a new one (major)

**Quote.** Section 7 table: "One open method that any country can run and check | Each country's own systems and scales | Results compare across borders".

**Why it is a problem.** Warnings on any scale other than the official one create a second language of danger. The official scales are the alarm water levels (Decision 05/2020/QĐ-TTg) and disaster risk levels (Decision 18/2021/QĐ-TTg) in Viet Nam, and the status levels the BBWS and BPBD already use in Indonesia. Section 6.5 already scores forecasts against "each agency's warning levels", which is right. The alerts must use those levels too.

**Fix.**
- Express every alert as the official level at the official station, plus the official risk level.
- Keep cross-border comparison for research scores only, and reword that table row.

### 12. The assistant skips the gateway when it matters most (major)

**Quotes.**
- Section 5.3: "The assistant's answers are the one exception to the gateway. They go straight to the staff member who asked, marked as AI answers with their sources; the auditors check every answer afterwards".
- Abstract: "A person signs off every release".

**Why it is a problem.** In a flood, "Why is this village on the list?" is an operational question, and a wrong answer can send a crew to the wrong place. "Afterwards" means after the decision has been made. The proposal's own source found that tools grounded in their own records were still wrong 17% to 33% of the time [78]. The abstract's "every release" is therefore not true.

**Fix.**
- While an alert is open for an area, the assistant answers questions about that area only with retrieved records and template text, or passes the question to the duty forecaster.
- Correct the abstract to say that the assistant's answers are the exception.

### 13. Logs of staff behaviour, named individuals and liability (major)

**Quotes.**
- Section 5.1: "logs whether each alert was read and what was done".
- Section 5.3: "Every release carries the name of the person who signed it" and "Anyone affected can ask why a warning was or was not given, and the log answers."
- Section 5.3: "a published roster".
- Section 6.9: "whether staff read each alert, how quickly, and what they would have done".

**Why it is a problem.**
- **Liability.** After a deadly flood, a log showing that a named officer read a trial alert at 02:14 and did nothing, because the trial told them not to act, will be used against that officer and against my agency. A published duty roster exposes junior project staff in the same way.
- **Personal data.** Read times and responses are personal data. Viet Nam's Personal Data Protection Law (91/2025/QH15, in force since 1 January 2026) requires an impact-assessment dossier before personal data are transferred abroad. In Indonesia, public-sector electronic systems must process and store data inside the country (Government Regulation 71/2019, Article 20(2)). That matters once an agency runs the system.
- **Who releases the logs?** "Anyone affected can ask" leaves that question open.

**Evidence.** Search summaries, not opened:
- Viet Nam's PDP law and its cross-border impact-assessment dossier: https://english.luatvietnam.vn/dan-su/law-on-personal-data-protection-law-no-91-2025-qh15-405135-d1.html
- Indonesia, Regulation 71/2019, Article 20(2): "Penyelenggara Sistem Elektronik Lingkup Publik wajib melakukan pengelolaan, pemrosesan, dan/atau penyimpanan Sistem Elektronik dan Data Elektronik di wilayah Indonesia" (public-sector system operators must manage, process and store electronic systems and data in Indonesia), https://pasal.id/peraturan/pp/pp-no-71-tahun-2019/pasal-20

**Fix.**
- The agency owns the logs and decides who sees them, under national law.
- Collect individual read times and responses only with written consent. Use them only in aggregate, never publish them, and never use them to assess staff.
- Outside the agency, sign releases by role; keep names inside.
- Do not publish rosters.
- Get a legal opinion on duty of care during the trial.

### 14. Publishing judgements on the agencies' own forecasts (major)

**Quotes.**
- Section 2 table: "We found no national flood service in ASEAN that publishes how accurate its forecasts have been."
- Section 6.3: tested "against climatology and the agencies' own outlooks".
- Section 7: "every result is published, misses included".
- Section 5: "Today that work falls on agency staff, who piece together rain readings, river levels, radar images and bulletins by hand, often at night as the water rises."

**Why it is a problem.**
- **The gap claim is narrow at best.** Viet Nam's national system is required by law to evaluate its forecasts and has a national technical regulation for doing so (issue 6). "We found no service that publishes" its accuracy, based on web pages read, will be heard as "they do not measure".
- **Publishing without consent.** A public scoreboard on which the agency's outlook loses, built from the agency's own data and published without its consent, is the fastest way to lose a partner. Most data agreements will forbid it.
- **"By hand" is unsupported.** The proposal itself cites BMKG's AI nowcasts and village-level forecasts [24], Viet Nam's machine learning [25] and the Citarum forecasting system [30]. The sentence will read as dismissive to the partners you need.

**Fix.**
- Acknowledge the national duty to evaluate forecasts, and use the national standard alongside your own measures.
- Agree in the data agreement what may be published about agency forecasts: publish jointly, with a review period for the agency.
- Keep the commitment to publish the project's own model scores in full, failures included.
- Source the "by hand" sentence or delete it.

### 15. Staff time and the round-the-clock gateway have no budget (major)

I know the budget is not drafted. The point is that the design creates costs the plan never mentions. Across Sections 5, 6.7, 6.9, 9, 10 and 12, the trial asks my staff to:

- sign up their channels;
- receive trial alerts day and night through the season;
- rate each output and record what they would have done;
- write question sets with the project;
- help design alerts and reports;
- provide data and reservoir information;
- be trained in February–March 2028, which is in the middle of Indonesia's season;
- become the human gateway after handover.

It also says "a sample is checked in the field" without saying by whom. Covering the gateway around the clock adds four to five full-time people per country (issue 1).

**Fix.**
- Add a table of what is asked of agency staff, in hours per person per week, by month.
- Pay for that time under national rules.
- Hold co-design and training off-season.
- Say that the project team does the field checks.

### 16. Agency data inside commercial AI services (major)

**Quote.** Section 5.5: "Agents can run on commercial or open-weight models; each task uses the cheapest model that passes its tests, agency data stay where their owners' agreements say".

**Why it is a problem.** An agent that reads gauge data and writes a briefing sends those data to the model provider's servers. If that is a commercial service abroad, the data have left the country. That brings in Article 48(2) in Viet Nam, the personal-data rules for staff details in the logs, and Regulation 71/2019 in Indonesia after handover. "The cheapest model that passes its tests" also means the provider could change in the middle of a season.

**Fix.**
- Run every agent that sees agency data or staff personal data on an open-weight model hosted in the country, on the agency's own servers or a national cloud. The alternative is an agreement that names the provider and the data region.
- Do not switch providers during a season.

### 17. After March 2028 (major)

**Quotes.**
- Section 9: "Handover and final report, February and March 2028. Code, methods and results are published openly, and agency staff are trained to run the system."
- Section 7: "It is cheap to run and open."
- Section 12: "Each task uses the cheapest model that passes its tests, and the costs are measured from the first trial and published."

**Why it is a problem.**
- Handover falls during the Indonesian trial season, just before the checkpoint.
- Live use waits for "a second phase if supported". Without that phase, we are left holding AI agents, models, satellite pipelines and a round-the-clock gateway with no budget.
- Our procurement rules make it hard to pay foreign-currency subscriptions.
- "Cheap" comes with no estimate.

**Fix.**
- Give a running-cost estimate per basin per month, covering computing, model calls and staff.
- Define a minimum version the agency can run without language models: scores, a dashboard and template alerts.
- Move Viet Nam's handover to January 2028, after its season, and Indonesia's to after March.
- Say who runs the system between March 2028 and a decision on a second phase.

### 18. Targets and the go-live decision belong to the agency (minor)

**Quotes.**
- Section 9: "the targets that each forecast and each agent must meet, published before any trial starts".
- Section 9: "Where they do, live use can start with the next flood season".

**Why it is a problem.** Targets written as statistical scores (Kling–Gupta efficiency, CRPS) do not tell me whether a forecast is good enough to act on. Whether to go live is the agency's call, not something that follows automatically from a checkpoint.

**Fix.**
- Have the agency co-sign targets in operational terms: for example, the maximum false alarms per season at each alarm level and the maximum timing error in hours.
- State that the agency decides whether to go live.

### 19. The "track record" in a trial year (minor)

**Quotes.**
- Section 10: "Every alert shows its track record".
- Section 5.1: "with the reason and the track record".

**Why it is a problem.** In phase 1 there is no operational record, only past-year tests. Those overstate live skill, because real operations bring late and missing data. At a single station, floods above alarm level 3 happen a few times a year, so "how often warnings like this were right" rests on two or three cases.

**Fix.**
- Label it as a test on past years (for example, "tested on 2015–2025").
- Show counts, such as "right in 2 of 3 past cases".
- Switch to the live record as it builds up.

### 20. Benefits to people are claimed for the trial year (minor)

**Quotes.**
- Section 8: "People living along the pilot rivers: earlier and better-targeted warnings and preparation, delivered through the agencies with the duty to warn."
- Section 8: "From forecasts to action: each alert reaches the person responsible for an area".

**Why it is a problem.** In phase 1, no alert can be acted on, so people receive nothing until a second phase.

**Fix.** Begin these lines with "In a second phase, if the checkpoint is passed:".

### 21. Viet Nam's 2025 reorganisation is missing (minor)

**Why it is a problem.** Several changes in 2025 are not reflected:

- On 1 March 2025, the environment and agriculture ministries merged into the Ministry of Agriculture and Environment, and the hydro-meteorological general department became a department within it.
- Decision 1585/QĐ-TTg (23 July 2025) merged the national disaster steering committee into the National Civil Defence Steering Committee.
- On 1 July 2025, Quảng Nam merged into Đà Nẵng and the district level of government was abolished.

These changes affect who signs agreements, who receives alerts "for their own area" (now the new communes), and how past damage records, kept by old districts and communes, are matched to new boundaries when forecasts are checked.

**Evidence** (headlines and summaries seen in search results; not opened):
- Dân trí, 7 March 2025, "Tổng cục Khí tượng Thủy văn trở thành Cục, giảm 6 đơn vị" (the hydro-meteorological general department becomes a department, with six fewer units), https://dantri.com.vn/thoi-su/tong-cuc-khi-tuong-thuy-van-tro-thanh-cuc-giam-6-don-vi-20250307101922008.htm
- Decision 1585/QĐ-TTg: https://luatvietnam.vn/co-cau-to-chuc/quyet-dinh-1585-qd-ttg-thu-tuong-chinh-phu-406441-d1.html
- Đà Nẵng government portal on the merger: https://danang.gov.vn/en/w/ngay-1-7-cong-bo-sap-nhap-thanh-pho-da-nang-va-tinh-quang-nam-va-to-chuc-chinh-quyen-ia-phuong-hai-cap

**Fix.**
- Describe partners by their current roles.
- Draw alert areas on the new commune boundaries.
- Build a table matching old units to new ones for the damage records.

---

## What would make me refuse to take part

- An instruction to my staff not to act on information about imminent danger, with no route through the official forecaster.
- Alerts reaching my disaster staff directly from a system outside the national forecasting system.
- A project employee, not my agency, controlling releases to my staff and claiming accountability for them.
- Gauge data, or my staff's personal data, leaving the country or entering a commercial AI service without the permissions the law requires.
- Publication of scores for my agency's forecasts, or of my staff's response times, without our agreement.
- Alerts in English, or on scales other than our official levels.
- Trial messages pushed into our operational Zalo or WhatsApp groups.
- No budget for my staff's time, and no plan for who runs and pays for the system after March 2028.

## What would make me say yes

- The product is guidance for our duty forecaster, shown on a dashboard in our language and on our official levels, and our forecaster decides whether it changes our bulletin.
- The gateway is our own forecaster on our existing shift. The project provides an on-call engineer who cannot release anything.
- A fast path with a set time budget. Gauge jumps are flagged, never held back. AI text never delays the numbers.
- Tests on past years against our own archived bulletins, scored by our national standard as well as yours, before any trial.
- Replays of past floods off-season, shadow mode in season, and debriefs after events.
- Data stay in the country on our systems, and any transfer abroad is approved in writing. Agents that touch our data run on in-country models.
- Staff time is costed and paid. The trial group's size and hours are stated.
- A handover that leaves us a version we can run without language models and without foreign subscriptions.

## Suggested wording

**Section 5.3, second paragraph (the gateway):**

> "The person on duty is the partner agency's own duty forecaster, on the agency's existing shift; the project never staffs the gateway. The project provides an on-call engineer who can repair the system but cannot release anything. A forecast that crosses an agreed level reaches the duty forecaster within 10 minutes of the model run as a fixed-format message, numbers only; the written briefing follows. If neither the forecaster nor the named backup responds within 15 minutes, the system escalates to the agency's supervisor; it never releases anything on its own. Official bulletins and warnings remain the agency's, under national law; the project is accountable, as an institution, for its software and data processing."

**Sections 5.2 and 9 (the trial):**

> "In the trial seasons the system runs live in shadow mode: its guidance appears only on a dashboard used by the partner agency's duty forecaster, marked 'research guidance, not an official forecast', and is never sent through messaging apps. We measure whether the guidance changed an official bulletin and whether the change was right. Disaster staff take part in replay exercises on past floods before the season, and in a debrief within a week of each event."

**Section 6.5 (the benchmark):**

> "It is tested … against the agency's archived official forecasts at the same stations and lead times, scored by the national standard and by the measures below, and against GloFAS, Flood Hub and persistence. Where it does not beat the official forecast at a station, it is not used for alerts there."

**Section 5.5 (alert volume):**

> "Agencies set alert thresholds and areas. Alerts are sent only when the forecast state changes (a level newly forecast to be crossed, or a crossing time that moves by more than an agreed number of hours); threshold alerts are never capped or delayed."

**Section 10 (reservoirs):**

> "Live release data are obtained through the provincial command or the operators before the trial. Without them, no forecast is issued below the dams, and the briefing says so."

**Section 10 (data):**

> "Agreements with each data owner, covering live feeds, fees and any transfer abroad, are a milestone with a go/no-go date of 31 January 2027; models run on the data owner's or a national system; if no live feed exists by June 2027, that country's season runs as a replay of past years only."

**Section 12, "Who is accountable":**

> "The agency's duty forecaster decides what the agency issues, and the agency is accountable for its bulletins and warnings, as today. The project is accountable for its software, its data processing and the guidance it provides. No AI is accountable."

---

## Sources I checked

**Opened, with what I found there:**

- Viet Nam, Law on Hydro-Meteorology 90/2015/QH13, Chapters III, IV and VIII, on Wikisource (from https://vi.wikisource.org/wiki/Lu%E1%BA%ADt_kh%C3%AD_t%C6%B0%E1%BB%A3ng_th%E1%BB%A7y_v%C4%83n_n%C6%B0%E1%BB%9Bc_C%E1%BB%99ng_h%C3%B2a_x%C3%A3_h%E1%BB%99i_ch%E1%BB%A7_ngh%C4%A9a_Vi%E1%BB%87t_Nam_2015, subpages Chương_III, Chương_IV and Chương_VIII). Articles 21(3), 24(3)(h)–(i), 25, 27, 32(4)–(5), 47 and 48 are quoted above. The page lists amendments up to 2020; a lawyer should confirm the current text.
- Indonesia, Law 31/2009, full text: https://jdih-old.kemenkeu.go.id/FullText/2009/31TAHUN2009UU.HTM (Articles 30–36 and 43). I found no criminal penalty for breaching Article 36, so I describe it as a mandate, not an offence.
- BMKG impact-based forecasting news item (reference 24): up to 10 days ahead, village level, nowcasts 1–6 hours ahead, mass text messages.
- BMKG service FAQ, zero tariff for students: https://ptsp.bmkg.go.id/faq
- ITU, UNDRR, WMO and IFRC (2026), reference 69, full PDF: Section 5.3.4 (pp. 117–118), Section 5.4.1, Section 4.2.1 (p. 85) and Box 15 (p. 86).
- WMO press release, reference 76.
- Tran et al. (2026), preprint (OSTI) and Eos summary. The journal page was blocked (HTTP 403).
- AHA Centre flash update, 30 October 2025 (reference 5): Bach Ma "3,211 mm" from 1900H 26 October to 0700H 30 October; Câu Lâu 5.62 m at 0200H. Both confirm the proposal's background figures.
- MRC Annual Mekong Flood Report 2014: "rose 3.5-5.5 m in 12-24 hours".
- Liputan6 fact-check list of fake warnings using BMKG's name, from December 2025.
- Circular 46/2024/TT-BTNMT (QCVN 84:2024/BTNMT): title and dates on the government portal.

**Seen only as titles or search summaries (not opened):**

- Circular 197/2016/TT-BTC (fees)
- Decision 05/2020/QĐ-TTg (alarm levels; the Câu Lâu values)
- Decision 1865/QĐ-TTg (reservoir operation)
- Decision 1585/QĐ-TTg (steering committee merger)
- The 2025 reorganisation news items
- The reservoir-release news items
- EF English Proficiency Index 2025 figures
- Viet Nam's PDP Law 91/2025/QH15
- Indonesia's Regulation 71/2019, Article 20
- The Nhân Dân headline

**Could not check:** the national hydro-meteorological portal (kttvqg.gov.vn) did not resolve, and the journal page for Tran et al. (2026) returned 403. I did not bypass any block or login.

**Your own files:** `research/checkers/discharge.md`, for BMKG fees and online limits.
