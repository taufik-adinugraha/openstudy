# TR-2c's rice statement: a source that is not Antara copy

Research note for the trade case revamp, check TR-2c ("Do the import records match the official 'no imports' statements, on their own terms?"; spec `cases/trade-complexity/spec/revamp-2026-10.md`, record `cases/trade-complexity/data/checks/TR-2c.json`). Written 1 December 2026. Nothing in the spec, the check record or the pages was changed.

## Answer

1. **A source exists, on the same terms.** The President's press bureau states it in its own release of 7 January 2026, published on the Ministry of State Secretariat's site:
   - «Kenaikan produksi tersebut menghasilkan surplus beras sebesar 3,52 juta ton, sehingga Indonesia tidak melakukan impor beras konsumsi sepanjang tahun 2025.»
   - English (ours): "The rise in production gave a rice surplus of 3.52 million tonnes, so Indonesia did not import consumption rice throughout 2025."
2. **Same goods, same year, same claim.** The words are those TR-2c quoted, without "sama sekali" ("at all"). The lines, months, base and result of TR-2c do not change.
3. **The speaker changes.** TR-2c credits Bapanas. This sentence is in the bureau's own voice, in its release on the President's announcement; no person is quoted saying it.
4. **The sentence TR-2c quoted is not Bapanas's wording.** It is the Antara wire's paraphrase of what Bapanas's deputy said. Bapanas's own releases make the same point, but no sentence in them puts "beras konsumsi" and 2025 together (section 3).
5. **One limit, unchanged by the swap.** Bapanas counts Japonica rice, which is recorded under HS 1006.30.99, as special rice, not consumption rice. 1006.30.99 is the only line TR-2c counts as consumption rice (section 4).

## 1. The statement TR-2c used, and why it needs a new source

- TR-2c's record, `statements.rice`: «Indonesia sama sekali tidak melakukan impor beras konsumsi sepanjang tahun 2025» (Bapanas, as reported by Republika on 6 January 2026).
- The terms TR-2c set for it:
  - **lines:** those under 1006.30 other than glutinous, fragrant or parboiled rice; broken rice (1006.40) is left out. After Amendment 1 this is 1006.30.99 alone;
  - **months:** January–December 2025;
  - **base:** the same months' average over 2023 and 2024, on the same line;
  - **result:** 74,976.5 t recorded, 2.24% of the base: "Consistent with the record".
- The Republika page (https://ekonomi.republika.co.id/berita/t8fbn3451/indonesia-raih-swasembada-beras-2025-stok-awal-2026-tertinggi-sepanjang-sejarah) ends "sumber : Antara". It is Antara wire copy, which the owner's rule excludes. The page now leaves the rice outcome out.

## 2. The source: the President's press bureau, 7 January 2026

- **Who:** Biro Pers, Media, dan Informasi Sekretariat Presiden (BPMI Setpres), the press bureau of the Presidential Secretariat. The release ends with its credit, "(BPMI Setpres)".
- **Where:** the Ministry of State Secretariat's site.
- **Title:** «Swasembada Pangan 2025: Tonggak Sejarah Kemandirian Pangan Indonesia».
- **Date:** the page is dated Rabu, 07 Januari 2026 (Wednesday 7 January 2026). It reports the harvest in Karawang at which the President announced food self-sufficiency that day.
- **URL:** https://www.setneg.go.id/baca/index/swasembada_pangan_2025_tonggak_sejarah_kemandirian_pangan_indonesia
- Saved: `food/setneg_20260107_swasembada_tonggak_sejarah.html`
- Quote [saved]: «Kenaikan produksi tersebut menghasilkan surplus beras sebesar 3,52 juta ton, sehingga Indonesia tidak melakukan impor beras konsumsi sepanjang tahun 2025.»
  - English (ours): "The rise in production gave a rice surplus of 3.52 million tonnes, so Indonesia did not import consumption rice throughout 2025."
- The sentence before it [saved]: «Produksi beras nasional tahun 2025 mencapai 34,71 juta ton, meningkat 4,09 juta ton atau 13,36 persen dibandingkan tahun 2024.»
  - English (ours): "National rice production in 2025 reached 34.71 million tonnes, up 4.09 million tonnes or 13.36 percent on 2024."
- The occasion [saved]: «Momentum bersejarah tersebut ditandai melalui Panen Raya dan Pengumuman Swasembada Pangan Nasional Tahun 2025 di Kabupaten Karawang, Provinsi Jawa Barat, Rabu (07/01/2026)»
  - English (ours): "The historic moment was marked by the Harvest and the Announcement of National Food Self-Sufficiency for 2025 in Karawang Regency, West Java, on Wednesday 7 January 2026."
- **The same release on the President's site:** https://presidenri.go.id/siaran-pers/swasembada-pangan-2025-tonggak-sejarah-kemandirian-pangan-indonesia/ (found by search). The site answered curl and the fetch tool with a Cloudflare browser check (HTTP 403), so it was not read or saved. The State Secretariat's copy is the saved one.

**How it was checked that this is not Antara copy**
- The saved page does not contain "antara" in any case: no Antara credit, no "sumber: Antara", no "(ANTARA)" dateline.
- The release closes with its own credit, "(BPMI Setpres)". It is the government's release, not a news agency's story.

**Its terms against TR-2c's**

| | TR-2c's statement (Antara's wording) | This source |
|---|---|---|
| Goods | «beras konsumsi» | «beras konsumsi» |
| Period | «sepanjang tahun 2025» | «sepanjang tahun 2025» |
| Claim | «sama sekali tidak melakukan impor» | «tidak melakukan impor» |
| Speaker | Bapanas, in Antara's words | the President's press bureau, in its own voice |
| Lines | 1006.30.99 (TR-2c's listing) | not named |

- The terms match: consumption rice, the whole of 2025 (January–December), no imports.
- Two points of wording:
  - "Sama sekali" ("at all") is not there. TR-2c's 5% allowance is the check's own rule and does not depend on those words.
  - The sentence gives a cause ("sehingga", "so"): the surplus. TR-2c tests only the "no imports" part.

## 3. Bapanas's own words (the speaker TR-2c named)

Antara's sentence is not in Bapanas's own release. Bapanas's two January releases make the same point, but no sentence in them puts "beras konsumsi" and 2025 together.

**Press release 002/R-BAPANAS/I/2026, 5 January 2026** (posted 6 January 2026). This is the release behind the "three indicators". Speaker: I Gusti Ketut Astawa, Bapanas's Deputy for Food Availability and Stabilisation, in a remote interview ("telewicara") in Jakarta on Monday 5 January 2026.
- URL: https://badanpangan.go.id/blog/post/indonesia-raih-swasembada-beras-bapanas-ungkap-tiga-indikatornya
- Saved: `food/bapanas_20260105_sp002_tiga_indikator.html`
- Release number [saved]: «002/R-BAPANAS/I/2026»
- Bapanas's opening [saved]: «Kebutuhan konsumsi beras sebagai pangan pokok strategis masyarakat Indonesia sudah mampu dipenuhi dari pasokan hasil kerja keras petani Indonesia sendiri. Tak ada impor sepanjang 2025.»
  - English (ours): "Indonesians' need for rice to eat, a strategic staple, has been met from the supply grown by the hard work of Indonesia's own farmers. No imports throughout 2025."
- Ketut's first indicator [saved]: «Pertama, kita tahun ini tidak melakukan importasi beras lagi.»
  - English (ours): "First, this year we no longer imported rice." Said on 5 January 2026; the release's opening puts it in 2025.
- Ketut, next [saved]: «Apalagi sekarang secara tegas Bapak Presiden dan Bapak Kepala Bapanas jelas mengatakan tidak ada impor beras konsumsi.»
  - English (ours): "All the more so now that the President and the Head of Bapanas have said firmly that there are no consumption rice imports."
- **Terms:** the first indicator says "rice", not consumption rice. "Consumption rice" comes in the next quote, with no year. "Throughout 2025" is in Bapanas's opening. The release carries TR-2c's terms only across separate sentences; Antara's single sentence combines them.

**Press release 001/R-BAPANAS/I/2026, 2 January 2026** (posted 5 January 2026). Speaker: the same deputy, in Jakarta on Friday 2 January 2026.
- URL: https://badanpangan.go.id/blog/post/indonesia-swasembada-beras-stok-awal-tahun-2026-meningkat-203-persen-dalam-2-tahun
- Saved: `food/bapanas_20260102_sp001_stok_awal_2026.html`
- Release number [saved]: «001/R-BAPANAS/I/2026»
- Ketut [saved]: «Sesuai arahan Bapak Kepala Bapanas Andi Amran Sulaiman, Indonesia tidak perlu impor beras konsumsi di tahun 2026. Ini melanjutkan komitmen pemerintah dalam mendukung petani Indonesia karena tahun 2025 juga tidak ada impor.»
  - English (ours): "As the Head of Bapanas, Andi Amran Sulaiman, has directed, Indonesia does not need to import consumption rice in 2026. This continues the government's commitment to supporting Indonesia's farmers, as in 2025 there were no imports either."
- **Terms:** consumption rice and 2025 are both there, but 2025 is tied to consumption rice only by "juga" ("either"). Of Bapanas's sentences that say "beras konsumsi", this comes closest. If the owner wants Bapanas as the speaker, both sentences would be quoted together.
- The same release, in its own voice [saved]: «Pada tahun 2025 lalu pun, Indonesia tidak ada melakukan impor beras umum yang sebelumnya pernah ditugaskan ke Perum Bulog untuk penguatan stok CBP.»
  - English (ours): "In 2025, too, Indonesia did not import general rice, which had earlier been assigned to Perum Bulog to build up the government reserve."
  - "Beras umum" (general rice) is Bapanas's other name for consumption rice (section 4), so this sentence comes close to TR-2c's terms. But its words are not "beras konsumsi", and the Indonesian clause about Bulog can also be read as narrowing it to the imports Bulog had been assigned. The press bureau's sentence has neither problem.

**Outlets' own reports of the 5 January statement (checked, not used, not saved)**
- CNN Indonesia, 6 January 2026, "Bapanas Beber Tiga Indikator RI Sukses Swasembada Beras" (https://www.cnnindonesia.com/ekonomi/20260106133243-92-1314066/bapanas-beber-tiga-indikator-ri-sukses-swasembada-beras). It works from Bapanas's official statement ("keterangan resmi"), with the same quotes as release 002. Its only Antara mark is a photo credit ("ANTARA FOTO/Dedhez Anggara"). Bapanas's own release is the better source.
- Republika, 6 January 2026, "Bapanas Klaim Indonesia Sudah Swasembada Beras pada 2025, Ini Tiga Indikatornya" (https://ekonomi.republika.co.id/berita/t8fnys423/bapanas-klaim-indonesia-sudah-swasembada-beras-pada-2025-ini-tiga-indikatornya). This is a different page from the Antara one: Republika's own report, with a REPUBLIKA.CO.ID dateline, a named Republika reporter and no "sumber" line. Its only "antara" is inside "danantara", in an image file name. Its own sentence names consumption rice but gives no year. Its quotes follow release 002, with small differences of wording ("impor" where the release has "importasi").

## 4. The lines: what Bapanas counts as consumption rice

Bapanas's release of 2 December 2025 names the three kinds of rice in the 2025 commodity balance, with their HS codes.
- **Press release 452/R-BAPANAS/XII/2025, 2 December 2025** (posted 3 December 2025). Speaker: Indra Wijayanto, Bapanas's Director of Food Availability, in Jakarta on Monday 1 December 2025.
- URL: https://badanpangan.go.id/blog/post/ri-tidak-impor-beras-konsumsi-atau-beras-umum
- Saved: `food/bapanas_20251202_sp452_beras_konsumsi_umum.html`
- Release number [saved]: «452/R-BAPANAS/XII/2025»
- Indra [saved]: «Pertama, beras konsumsi atau beras umum. Tahun ini kita tidak impor itu. Kedua adalah beras menir untuk kebutuhan seperti industri tepung beras dan bihun. Ketiga, beras khusus seperti Basmati atau Hom Mali»
  - English (ours): "First, consumption rice, or general rice. This year we are not importing it. Second, broken rice for uses such as the rice-flour and rice-vermicelli industry. Third, special rice such as Basmati or Hom Mali."
- Special rice [saved]: «Adapun dalam penetapan NK telah diatur jenis beras khusus yang dapat dilakukan pengadaan dari luar negeri, antara lain beras Basmati dengan Harmonized System Code atau kode HS 10063050, Hom Mali dengan kode HS 10063040, Japonica dengan kode HS 10063099, dan beras setengah masak dengan kode HS 10063091. Total kuota 18 ribu ton»
  - English (ours): "The commodity balance sets the kinds of special rice that may be bought abroad, among them Basmati (HS 10063050), Hom Mali (HS 10063040), Japonica (HS 10063099) and parboiled rice (HS 10063091). The total quota is 18 thousand tonnes."
  - "Antara lain" here is Indonesian for "among others".
- Industrial rice [saved]: «Sementara beras industri yang ditetapkan dalam NK mengacu pada beras industri kode HS 10064090»
  - English (ours): "Industrial rice in the commodity balance means industrial rice under HS 10064090."
- **What this means for TR-2c**
  - TR-2c already leaves out Basmati, Hom Mali, parboiled rice and broken rice (1006.40), as Bapanas does.
  - Japonica is the difference. Bapanas counts it as special rice, yet it falls under 1006.30.99, the one line TR-2c counts as consumption rice. The line holds rice the statement does not cover.
  - So the 74,976.5 t that TR-2c counted on 1006.30.99 in 2025 may include Japonica. These sources do not say how much. Leaving it out could only lower the 2.24%, so "Consistent with the record" cannot change. A page sentence "BPS recorded X t on these lines" would still include it.
  - The spec already lists this kind of gap among TR-2c's limits: "Tariff lines may not match the statement's scope."
- This release came with a month of 2025 still to go, so it is not used for the full-year statement.

## 5. Not the same terms: other official wording

- **President Prabowo, 5 January 2026,** at the national Christmas celebration, Tennis Indoor Senayan, Jakarta. Release credited "(BPMI Setpres/Humas Kemensetneg)", dated Senin, 05 Januari 2026.
  - URL: https://www.setneg.go.id/baca/index/di_puncak_natal_nasional_2025_presiden_prabowo_umumkan_indonesia_capai_swasembada_beras
  - Saved: `food/setneg_20260105_natal_nasional_swasembada_beras.html`
  - Quote [saved]: «Tahun 2025, kita tidak impor beras sama sekali. Tahun 2025.»
  - English (ours): "In 2025 we did not import rice at all. In 2025."
  - The President's own words cover all rice, broken and special rice included. That is wider than TR-2c's lines, so they cannot stand in for its statement.
- **Bapanas, 16 April 2026,** press release 234/R-BAPANAS/IV/2026 (posted 17 April 2026), in its own voice.
  - URL: https://badanpangan.go.id/blog/post/indonesia-capai-swasembada-plus-stok-pangan-nasional-aman-hadapi-el-nino
  - Saved: `food/bapanas_20260416_sp234_swasembada_plus.html`
  - Release number [saved]: «234/R-BAPANAS/IV/2026»
  - Quote [saved]: «Untuk beras sepanjang tahun 2025 tidak ada impor karena produksi setahun mencapai 34,69 juta ton telah dapat memenuhi kebutuhan konsumsi tahunan sebesar 31,16 juta ton.»
  - English (ours): "For rice, there were no imports throughout 2025, because the year's production of 34.69 million tonnes met the year's consumption needs of 31.16 million tonnes."
  - It says "rice", not consumption rice, so it is also wider than TR-2c's terms. The production figure differs from the January releases (34.71 million tonnes).

## 6. The leads in the repo

- **`docs/elnino-rice/research/harvest.md` 3.5, Kontan, 7 January 2026** (https://nasional.kontan.co.id/news/resmi-umumkan-swasembada-beras-prabowo-target-4-tahun-bisa-dilakukan-1-tahun). Kontan's own report ("KONTAN.CO.ID - KARAWANG"); its only Antara mark is a photo credit ("ANTARAFOTO/Adiwinata Solihin"). It quotes the President on self-sufficiency but has no sentence about imports, so it cannot carry the statement. Not saved.
- **The "three tests" in the same section** are quoted from the Republika page that is Antara copy (t8fbn3451). Section 3 above gives Bapanas's own words for them.
- **`docs/trade/research/fuel-food.md`** (sections 4 and 6) points to harvest.md 3.5 for rice and holds no other source for the statement.

## 7. Aside: feed corn (TR-2c's corn part)

- The same Bapanas release of 16 April 2026 says, in its own voice, that feed corn was not imported in 2025:
  - Saved: `food/bapanas_20260416_sp234_swasembada_plus.html`
  - Quote [saved]: «Kondisi tanpa impor juga ada di jagung pakan. Setelah tahun 2024 sempat ada impor jagung pakan, sepanjang 2025 dipastikan tidak ada impor lagi.»
  - English (ours): "Feed corn was also free of imports. After feed corn was imported in 2024, it is confirmed that there were no more imports throughout 2025."
- These are the release's own words, not a minister's quoted statement, and they were found after the run. Under the spec, TR-2c's corn part stays "not run". This is recorded only in case the owner amends it.

## 8. If the owner swaps the source

This is a change to the frozen spec's quoted statement and its attribution, so it is an amendment for the owner; nothing was edited here.
- **What would change:** the quoted words and the credit. For example: «Indonesia tidak melakukan impor beras konsumsi sepanjang tahun 2025» (the President's press bureau, BPMI Setpres, release on the national food self-sufficiency announcement, 7 January 2026, State Secretariat site).
- **What would not change:** the lines, months, base, the 5% mark and the result (74,976.5 t, 2.24% of the base).
- **With Bapanas kept as the speaker:** quote both sentences of release 001 (section 3); the year is then tied to consumption rice only by "juga".
- **Either way:** the Japonica point in section 4 belongs beside the result.

## Saved copies

- **Folder:** `cases/trade-complexity/data/research-2026-11-30/food/`, git-ignored like the other saved copies (`cases/*/data/*`). The `Saved:` paths above are relative to `cases/trade-complexity/data/research-2026-11-30/`.
- **Manifest:** `food/manifest.json` gives each file's URL, fetch time (UTC), size, sha256 and the result of its Antara search.
- **Fetched:** 1 December 2026, 02:26–02:30 UTC, with plain curl (curl's own user-agent, no cookies, no login).
- **Six files,** 354,872 bytes in all.
- **Antara search:** every file was searched for "antara" in any case. The two State Secretariat files and Bapanas's releases 001 and 234 have none. The three hits in releases 002 and 452 are the Indonesian word ("selisih lebih antara", the difference between; "antara lain", among others).
- **Quote check:** the claims folder's script, `cases/trade-complexity/data/research-2026-11-30/claims/scripts/check_quotes.py`, was run on this note with `cases/trade-complexity/data/research-2026-11-30` as its base. Result: 18 quotes checked, 0 not found.
- **The other way round:** the same script was given Antara's sentence («Indonesia sama sekali tidak melakukan impor beras konsumsi sepanjang tahun 2025») against Bapanas's releases 001 and 002 and the press bureau's release. It is in none of them, and neither is the shorter «impor beras konsumsi sepanjang» in release 002.

## Sources

| # | Source | Date | URL | Saved copy | Used for |
|---|---|---|---|---|---|
| 1 | BPMI Setpres, "Swasembada Pangan 2025: Tonggak Sejarah Kemandirian Pangan Indonesia" (State Secretariat site) | 2026-01-07 | https://www.setneg.go.id/baca/index/swasembada_pangan_2025_tonggak_sejarah_kemandirian_pangan_indonesia | `food/setneg_20260107_swasembada_tonggak_sejarah.html` | the statement, on TR-2c's terms |
| 2 | Bapanas press release 002/R-BAPANAS/I/2026, the three indicators | 2026-01-05 | https://badanpangan.go.id/blog/post/indonesia-raih-swasembada-beras-bapanas-ungkap-tiga-indikatornya | `food/bapanas_20260105_sp002_tiga_indikator.html` | Bapanas's own words behind the Antara sentence |
| 3 | Bapanas press release 001/R-BAPANAS/I/2026, stock at the start of 2026 | 2026-01-02 | https://badanpangan.go.id/blog/post/indonesia-swasembada-beras-stok-awal-tahun-2026-meningkat-203-persen-dalam-2-tahun | `food/bapanas_20260102_sp001_stok_awal_2026.html` | the closest Bapanas wording ("juga"; "beras umum") |
| 4 | Bapanas press release 452/R-BAPANAS/XII/2025, consumption, special and industrial rice | 2025-12-02 | https://badanpangan.go.id/blog/post/ri-tidak-impor-beras-konsumsi-atau-beras-umum | `food/bapanas_20251202_sp452_beras_konsumsi_umum.html` | what "consumption rice" covers; Japonica under 10063099 |
| 5 | BPMI Setpres/Humas Kemensetneg, the President at the national Christmas celebration | 2026-01-05 | https://www.setneg.go.id/baca/index/di_puncak_natal_nasional_2025_presiden_prabowo_umumkan_indonesia_capai_swasembada_beras | `food/setneg_20260105_natal_nasional_swasembada_beras.html` | wider wording (all rice) |
| 6 | Bapanas press release 234/R-BAPANAS/IV/2026, "swasembada plus" | 2026-04-16 | https://badanpangan.go.id/blog/post/indonesia-capai-swasembada-plus-stok-pangan-nasional-aman-hadapi-el-nino | `food/bapanas_20260416_sp234_swasembada_plus.html` | wider wording (all rice); feed corn aside |
| 7 | President's site, same release as 1 | 2026-01-07 | https://presidenri.go.id/siaran-pers/swasembada-pangan-2025-tonggak-sejarah-kemandirian-pangan-indonesia/ | not saved (HTTP 403, browser check) | — |
| 8 | CNN Indonesia, the three indicators | 2026-01-06 | https://www.cnnindonesia.com/ekonomi/20260106133243-92-1314066/bapanas-beber-tiga-indikator-ri-sukses-swasembada-beras | not saved | checked: Bapanas's statement, Antara photo credit only |
| 9 | Republika (own report, t8fnys423), the three indicators | 2026-01-06 | https://ekonomi.republika.co.id/berita/t8fnys423/bapanas-klaim-indonesia-sudah-swasembada-beras-pada-2025-ini-tiga-indikatornya | not saved | checked: no year in its own sentence |
| 10 | Kontan, the announcement in Karawang | 2026-01-07 | https://nasional.kontan.co.id/news/resmi-umumkan-swasembada-beras-prabowo-target-4-tahun-bisa-dilakukan-1-tahun | not saved | checked: no sentence about imports |
