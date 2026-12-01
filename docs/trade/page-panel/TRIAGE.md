# Trade page: the panel's findings, sorted (1 December 2026)

Five reports in this folder, read in full by the main session: statistician (st), editor (ed), reader (rd),
indonesian (id) and fairness (fa). All five say "not ready".
- **Sound:** the arithmetic (every recomputed figure matches its record, every chart starts at zero), the quotes (all
  312 pieces in their saved copies word for word), and the treatment of companies (none named with an allegation).
- **Wrong:** what several numbers are made to mean, the uneven outcome of the claims rule, and the length.

## A. Must fix now (no owner decision needed)

**A1. The answer says no more than the checks allow** (st, ed M7, rd #1, id M7).
- "Did hilirisasi pay off? In export earnings and in jobs, yes" goes beyond every check's allowed wording. TR-4b is the
  middle outcome; TR-7b counts all manufacturing jobs in three provinces; TR-7a was not run.
- Rewrite the lead, the short answers, "The answer" and the article's standfirst in the spec's wording. Carry the
  question into the article's standfirst (ed M7).
- Keep "does not say whether hilirisasi is good policy".

**A2. "Mostly"** (st, ed M6, rd).
- The top three groups are 38% of exports and 43% of imports. Say "the largest groups are …", with the shares.

**A3. The fuel bill** (st).
- "Mostly price" holds only year to year (TR-2b's rule: 14 of 17 years). Over 2008–2025, volumes added US$17.4 bn and
  prices took off US$9.7 bn.
- Say both, plainly, in the spec's wording.

**A4. Chart titles and sentences that are false as written.**
- "Oil and gas: a surplus until 2011": 2008 was a deficit (st).
- The palm oil sentence and its heading (st, rd): Indonesia's refined share stayed 6.3 points below Malaysia's.
  "33.1 points" is the gap between the two changes. The heading claims a cause.
- "18 figures that name a year" (st): 13 unscored figures also name one.
- The 2019 world nickel share is an estimate on another tonnage (st).

**A5. The claims as shown.**
- **Who said it (fa M2, ed M2, id M3):** a reporter's or outlet's sentence is attributed to its outlet, never to the
  official. Jokowi's "US$20,8 miliar" and "US$30 miliar" are CNBC Indonesia's text; Seto's figures are detik's. Where
  an official's words are paraphrased, write "as reported by <outlet>".
- **All quotes shown** (fa M6, id M1): `Claims.astro` renders `c.quotes.slice(0, 1)`. Show every quoted piece, so
  reasons and caveats refer to words on the page.
- **The record beside** (fa M5, rd #2, st, id M2): every entry whose text promises a record shows it from
  `claims.json` / `claims_vs_records.json`.
- **Floors** (fa M3, ed M4, st, rd): the Explore claim tool shows "more than US$30 / 40 billion" as floors, not exact
  figures.
- **Mismatched reasons** (st, rd): a reason belongs to the figure it explains, as with the Bahlil "target for 2040"
  under a 2026 quote.
- **INDEF's "jobs fell 0.9%"** (fa M8, ed M5, rd #3, id M5): TR-7b does not measure it. Show it as "not tested", with
  TR-7b's record beside it and a sentence saying they count different things.
- **"These 10" check-covered claims** include one whose check (TR-7a) was not run (st). Move it to "not tested".
- **IWIP's "quote"** is web code (`data-to-value=…`) (rd). Show the figure as the company page states it, in words,
  or leave it out.
- **The US agreement quote** (id M6): credit it to the agreement's own text, not the White House fact sheet. Say that
  whether it covers nickel ore is open.
- **Muhaimin's quote** (fa M7): Katadata has "ilegal" and Hukumonline's saved copy of the same answer has "legal".
  Show both, each with its outlet, or leave the claim out. Never pick one silently.
- **Tesla** (fa M9) in a campaign spokesman's quote: decision 7. Cut the name with a bracketed ellipsis and a note
  ("[a carmaker]"), or leave the quote out.
- **Role lines are uneven** (id): only Ganjar carries a party label. Give every campaign figure the same form
  (role in the 2024 campaign) and no party labels.

**A6. No Antara copy** (fa M4).
- The Bapanas rice statement, "as reported by Republika on 6 January 2026", comes from a page ending "sumber :
  Antara". It is also reported speech with no named speaker.
- Replace it with Bapanas's own release if a saved copy exists. Otherwise leave it out, on the story and in the
  article's TR-2c.

**A7. History links** (ed M8, rd).
- Three history sentences link to sources that do not hold them: China to the oil-and-gas table, two World Bank
  sentences to the fuel-share feed. Each sentence must link to its own source in `history.md`.

**A8. Internal codes and markup on the page** (rd, id): "same report as A-10", «data-to-value="91000"» and any check
code. Our rule: nothing written to ourselves.

**A9. "The ministry's 3.3 times"** (id M8).
- Kemenperin's 3.3 was an example («misal») of a price ratio before costs. Describe it as the source does: "the
  plan's mark of 3.3 times, from the industry ministry's example of how much more processed nickel sells for than
  ore".
- The mark itself is frozen.

**A10. TR-4b's ore count is not shown to be on one basis** (st #1, ed M3).
- ESDM's 2025 report gives 313.67 Mt and says its figures come from smelters integrated with mining permits; 2024's
  was 176.08 Mt. Nickel mined rose 12.6% (USGS) and nickel-chain exports 12.3%.
- The result stays as computed. The page must not state "not in 2025" as firm: say plainly that the ore count is
  uncertain and show both directions. With the minister's 220 Mt for 2023 (claim G-24), 2023 is 3.13; with ore
  growing as nickel mined did, 2025 is 3.58.
- How the lead words this follows the owner's answer to D2 below. Until then, state the computed outcome with the
  caveat.

## B. Should fix: length and order (all)

**B1. The claims chapter** (ed S1, rd).
- One table of the dated nickel-export figures, with rows that open.
- Fold the check-covered claims, and the not-tested claims by theme.
- Show each claim once. Say why 123 claims make 153 entries ("some claims give more than one figure").
- Every folded entry gets its English translation, which is on record (id, rd).

**B2. History** (ed S2).
- Each turning-point period is one line that opens.
- Cut the "three tries" table, which repeats the sentences above it.

**B3. Move method passages to the article** (ed S3, rd): "Two sets of records", and the not-run explanations, keeping
one plain line on the story.

**B4. "The answer" above the claims** (rd). Remove its duplicated paragraph. Label the hopeful fact so a reader sees
it.

**B5. The other SHOULDs in the five reports.**
- Glosses: Bapanas, Kemenperin, BKPM, smelter, HPAL, NPI, matte, MHP.
- Product names that mislead: "dates", "trout", "hair-nets".
- The rattan period "1979–2012", which reads as ended.
- "1950–1966 Independence", which misdates it.
- "Tariffs and new agreements", which gives no tariff.
- The 2025 ratio's ore price and tonnage, so a reader can follow 2.26.
- The jobs section: which park is in which province, per-province counts, and Harita's 45.5% from North Maluku
  beside IMIP's 92% from Sulawesi.

## C. Gaps an Indonesian reader asked about (id)

These are outside the eight questions. Add one plain line saying what the study does not cover:
- bauxite, copper and tin;
- foreign workers;
- state revenue;
- smelter ownership.

Link the GDP study for households near the smelters (decision 9). Wheat goes in the food chapter's imports if BPS's
records on disk hold it; otherwise it goes in the same "not covered" line.

## D. For the owner (wait for the answers; do not apply)

- **D1. Uneven ticks** (fa M1, st #2, ed M1).
  - Six of the seven figures shown as "neither within 5%" equal a single BPS count in the study's own records:
    - Jokowi's US$20.9 bn and CNBC's US$20.8 bn for 2021, and Bahlil's US$3.3 bn for 2017: all of chapter 72;
    - Airlangga's US$9.73 bn for 2025: chapter 75;
    - SOAS's US$22 bn for 2023: the IMF's set.
  - Faisal Basri and the IMF get the tick because they named their codes. Amendment 3 compares unnamed claims only with
    the chain and with the chain plus chapter 72.
  - Options:
    - (a) keep the rule and show the matching single count beside the claim, with no verdict word;
    - (b) a declared Amendment 6: an unnamed claim also "matches BPS's count of <set>" when within 5% of a standard
      single BPS count (chapter 72, chapter 75, the IMF's set), naming what that set holds. The first outcomes stay in
      the record.
- **D2. TR-4b's lead wording** (A10).
- **D3. The 12 undecided figures and two readings**, sent to the owner earlier:
  - the 2014 book;
  - spans as averages;
  - floors matching when above;
  - ore in count (a);
  - K-09's 2023 figure as an estimate.
- **D4. The TR-7a quarter count.** The "7 quarters" came from the mislabelled SEKI file; with correct labels it is 10.
  The outcome is unchanged (40 needed). The fix is a reader fix, declared and dated; it is the main session's, not a
  decision.
