"""El Niño is back. Will Indonesia's rice harvest shrink, or just arrive late? The El Niño video, rebuilt in November 2026 on the
explainer kit in the fire video's style (one moving world per chapter, no slides), from the direction in
docs/elnino-rice/video-direction-2026-11.md. The case's one main page sets the order: the owner's nine questions (how strong, how it
reaches the fields, less or later, when the rains come, prices, the buffers, who loses, satellites, the decades). Story first, with
the teaser opening (the owner, 2026-10-18): the questions people ask, the premise, three teasers that hold back the reason, the promise.
Each teaser is paid off in its chapter: the strongest ever (strength.6), where the rice went (harvest.4), why many farm families do
not gain (who.4 to who.7). Figures by id from figures.json (make_figures.py, from the pack that pack.py builds from the case's
records; verify.py checks the pack again); the verdicts the narration states are asserted against it.

The case's word rules, kept in every line:
- the El Niño index is named wherever a value is said (NOAA's official relative index, or the traditional one); "the
  highest", "a new high" and "on record" only of the traditional index, the one on which it holds;
- never "shortage", "crisis" or "failure" about national supply;
- BMKG's figures only as the page quotes them, with their dates; no retail prices; no collaborator named;
- the 2027 checks: what will be checked and when, never a result;
- every result as lib/claims.js and the spec's claim table allow, the failed and cannot-tell ones too.

Left out on purpose:
- where in Indonesia El Niño bites hardest, that dry-season rain follows El Niño more than wet-season rain, and that
  mill-gate prices sit above the retail ceiling: the page holds all three back (their saved sources failed the check);
- the daily watch on the rains and its check (it ended on 26 October 2026: process, not story);
- check ids, pass marks and tallies (they live in the article): the trust lines say what was compared, in plain words;
- for length: BPS's projection for October–November 2026 (in the pack, pot26_*), the planting window, the Dipole's six
  weeks above its line, the 2018 correction of BPS's figures, the stock definitions.

Warnings left in place, because they are right: every month named is a dated fact from a record (a statement's date, a
check's scoring month, a span such as "January to April"), never a stand-in for a season.

Numbers said as words, each backed by a claim below: "more than two and a half times", "more than one and a half times",
"nearly every one", "almost zero", "second" (the official index's rank), "two months" (the published delay, naylor_months),
"about a week" and "two weeks" (the study's check G-K2), "about a fifth" (the crop year's make-up), "stronger" (the official index,
2026 against 2023), "half" (E-1b's pass mark, Amendment 2).

History: the wording review of 27 October 2026 (33 changes, approved as a whole: bridges between chapters, plainer words, and
one hopeful thread from the case's own records, "late, mostly not lost", set up in harvest.4 and landed in close.2); then the
November review (docs/elnino-rice/review-2026-11.md): 20 lines changed or added, approved by the owner on 7 November 2026 word
for word as the direction words them (strength.3, the new strength.5 [the direction's 4b], the new In-short lines, harvest.2,
harvest.4's ending, the new harvest.6 [5b], rains.3, rains.4, prices.2, prices.3, buffers.1, buffers.2, decades.2). The kit
numbers lines by their place in a chapter, so the two optional lines shift the later strength and harvest lines by one; their
recorded takes moved with them (voice/, same text, same voice and settings). On 8 November 2026 the owner approved six more,
word for word, after the reviewer panel: strength.9, harvest.2, harvest.4, harvest.9, you.2 and close.2 ("partly later, partly
less", with the crop year and the study's own check; the hopeful fact now Bulog's stock); then harvest.8 with E-1b's Amendment 2 (in
tonnes, against 2025: does May to December bring back at least half of January to April's gap?).
"""
import re
from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.2, gap=0.5)  # the owner's pauses (2026-11-05): never squeezed to meet the cap
# Recorded 27 October 2026 as approved, and the November changes line by line with the same voice and settings (Patrick reads
# the many dates and figures at about 13.5 characters a second).
s.length(780, 996)                                  # about 16:37 with the 8 s opening, as the owner allowed (2026-11-08); 996 since the six lines approved on 19 November 2026 (about 16:41 with the opening, reported to the owner)
about, n, pct, lit, word, year, text = s.about, s.n, s.pct, s.lit, s.word, s.year, s.text

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def date(fid):
    """'14 October 2026' from a figure held as '2026-10-14': the day, month and year all read from the figure."""
    y, m, d = (int(x) for x in str(s.f(fid)).split("-"))
    return s._mark(f"{d} {MONTHS[m - 1]} {y}")


def dm(fid):
    """'10 November' from '2026-11-10', where the sentence leaves the year out."""
    y, m, d = (int(x) for x in str(s.f(fid)).split("-"))
    return s._mark(f"{d} {MONTHS[m - 1]}")


def day(fid):
    """'21' from '2026-10-21', for 'the weeks centred on 21 and 28 October 2026'."""
    return s._mark(str(int(str(s.f(fid)).split("-")[2])))


def ym(fid):
    """'June 2027' from a figure held as '2027-06' (or a full date)."""
    y, m = str(s.f(fid)).split("-")[:2]
    return s._mark(f"{MONTHS[int(m) - 1]} {y}")


def inside_net():
    """'2005', the survey year, read from the net-buyer record's own words, not typed."""
    m = re.search(r"from the (\d{4}) national household survey", str(s.f("net_text")))
    assert m, "the net-buyer record no longer names its survey year"
    return lit(m.group(1), "the survey year inside the figure net_text")


def has(fid, *words):
    return all(w in str(s.f(fid)) for w in words)


def pnum(fid):
    """A share held as a fraction, said as the bare number before 'to … percent' ('25 to 35 percent')."""
    return s._mark(f"{s.f(fid) * 100:.0f}")


def calc(value, digits, why):
    """A number worked out from figures of the pack (each checked by verify.py), the way the page works it out."""
    return lit(f"{value:.{digits}f}", why)


# ── worked out from the pack's figures, as the page does ──
JAVA = ("jakarta", "west_java", "central_java", "yogyakarta", "east_java", "banten")
java23, java24 = (sum(s.f(f"j{y}_{k}") for k in JAVA) for y in (23, 24))
rest23, rest24 = s.f("j23_indonesia") - java23, s.f("j24_indonesia") - java24
java_fall, rest_rise = (1 - java24 / java23) * 100, (rest24 / rest23 - 1) * 100
year24 = s.f("f24_season") + 1                     # the harvest year after the late season of 2023

# ── the verdicts the narration states ──
s.expect("G-K1", "pass")             # the warmer the Pacific, the later Java's rains, in nearly every regency
s.expect("G-K4", "fail")             # the harvest forecast did worse than a three-year average: scenarios instead
s.expect("E-1a", "pending")          # 2027's peak month: what will be checked and when, no result
s.expect("E-1b", "pending")          # 2027, later or less: the same
s.expect("G-K10", "pending")         # the onset outlook, scored by 30 April 2027
s.expect("G-K5", "fail")             # how much of a price rise comes from abroad cannot be told
s.expect("G-K8", "pending")          # pumps: may not be possible to check
s.expect("G-K9", "pending")          # reserves: checked once this season's prices and harvest are in
s.expect("E-3_2024", "no sign")      # rain-fed provinces did not clearly lose more in January–April 2024
s.expect("E-4", "earlier")           # with El Niño and the Dipole held fixed, slightly earlier, not later
s.expect("G-K2", "fail")             # the 2023/24 main harvest came only about a week later, short of the two weeks required

# ── wording the lines rest on ──
s.claim(year24 == 2024 and s.f("f20_season") + 1 == 2020, "the two late-season harvests are no longer 2024 and 2020")
s.claim(s.f("weekly_record") is True and s.f("weekly_prev") < s.f("weekly_v"), "the latest week is no longer the highest on the traditional weekly index")
s.claim(str(s.f("weekly_d")).startswith("2026-10"), "the new high on the weekly index was no longer in October 2026")
# the November lines (approved 7 November 2026), each on its record
# strength.3 (approved 19 November 2026) names the one week of the high: the case's record now keeps it as the peak, and later weeks fell back
s.claim(s.f("weekly_d") == "2026-10-28" and s.f("weekly_latest_v") < s.f("weekly_v"), "the weekly high is no longer the week centred on 28 October 2026")
s.claim(str(s.f("weekly_prev_d")).startswith("2015-11") and s.f("weekly_prev") == 3.0, "the previous weekly high is no longer 3.0 in November 2015")
s.claim(s.f("roni_aso_2026") < s.f("roni_aso_1997") and s.f("roni_above") == 1997, "August–October 2026 is no longer behind 1997's on the official index")
s.claim(has("noaa_text", "October–December", "since 1950"),
        "NOAA's expectation is no longer for October–December against every El Niño since 1950 ('by December')")
s.claim(has("stock_to_may_text", "until May 2027") and str(s.f("stock_to_may_date")).startswith("2026-06"), "the minister's 'until May 2027' of June 2026 changed")
s.claim(s.f("sep26_month") == "2026-09" and s.f("sep26_mt") < s.f("sep25_mt"), "September 2026 no longer came in below September 2025")
s.claim(s.f("outlook_weeks") == 7, "the outlook's delay is no longer about seven weeks")
s.claim(s.f("e1a_when") == "2027-06" and s.f("e1b_when") == "2028-02", "the two tests are no longer due in June 2027 and February 2028")
s.claim(s.f("e1b_amended") == "2026-11-08" and s.f("e1b_pass_share") == 0.5 and s.f("e1b_ref_year") == 2025,
        "E-1b is no longer Amendment 2's test: half of the gap against 2025")
s.claim((s.f("e1b_short_from"), s.f("e1b_short_to"), s.f("e1b_back_from"), s.f("e1b_back_to")) == (1, 4, 5, 12),
        "E-1b no longer sets January–April's shortfall against what May–December brings back")
s.claim(s.f("roni_rank") == 2 and s.f("roni_above_n") == 1 and s.f("roni_above") == 1997, "1997 is no longer the one July–September higher than 2026's on the official index")
s.claim(max(s.f("roni_2015"), s.f("roni_2023")) < s.f("roni_2026") < s.f("roni_1997"), "2015 and 2023 are no longer below 2026 on the official index, or 1997 above it")
s.claim(has("relative_text", "1 February 2026", "minus the average over the whole tropics"), "NOAA's official index is no longer the relative one, from February 2026")
s.claim("2026" in s.figs["roni_2026"]["label"] and has("noaa_text", "since 1950", "October–December"), "NOAA's chance is no longer for October–December 2026, against every El Niño since 1950")
s.claim(has("iod_text", "cooler than normal", "drier") and has("iod_expect_text", "positive Dipole to develop"), "the Dipole wording changed")
s.claim(has("iod_now_text", "positive Dipole was under way") and s.f("iod_date") == "2026-11-19", "the Bureau no longer said on 19 November 2026 that a positive Dipole was under way")
s.claim(has("noaa_text", "about 60%") and s.f("noaa_date") == "2026-11-12", "NOAA's chance is no longer 'about 60%' of 12 November 2026")
s.claim(has("walker_text", "rising, rainy side"), "Indonesia is no longer on the rising, rainy side of the loop")
s.claim(has("naylor_delay_text", "postpones the main rice harvest") and s.f("naylor_months") == 2, "the published delay is no longer 'as much as two months'")
s.claim(has("bmkg_rule_text", "ten-day period", "followed by the next two"), "BMKG's rule is no longer one ten-day period followed by two more")
s.claim(s.f("g1_share") > 0.95, "the pattern no longer holds in 'nearly every' regency")
s.claim(abs(s.f("f20_year")) < 0.005, "the whole of 2020 was no longer flat")
s.claim(min(s.f("apr_mar_2020"), s.f("apr_mar_2024")) > 1.5, "April no longer brought 'more than one and a half times' March's harvest in 2020 and 2024")
s.claim(round(s.f("f24_back") * 100) == 75, "May–December 2024 no longer made up about 75 percent of the January–April fall")
s.claim(sum(s.f(f"apr_mar_{y}") < 1 for y in range(2018, 2027)) >= 5 and
        all(s.f(f"apr_mar_{y}") < 1.01 for y in range(2018, 2027) if y not in (2020, 2024)),
        "March is no longer the bigger month in most years, or April beat March clearly in a year other than 2020 and 2024")
s.claim(has("fao_text", "In April 1998", "less land planted with rice", "switched to maize") and str(s.f("fao_date")).startswith("1998-04"), "the 1997/98 wording changed")
s.claim(s.f("g4_years") == 3, "the forecast no longer lost to the average of the last three years")
s.claim(s.f("scen_from_year") == 2026, "the scenarios no longer start from 2026")
s.claim(has("bmkg_begun_text", "small part of Bogor"), "BMKG's report no longer says only a small part of Bogor")
s.claim(s.f("bmkg_nov") + s.f("bmkg_dec") > s.f("bmkg_zones") / 2, "November and December no longer cover most of BMKG's zones")
s.claim(s.f("latest_median_days") < s.f("outlook_later"), "the outlook's delay is no longer later than in any season measured")
s.claim(s.f("out_dec") + s.f("out_jan") > s.f("outlook_regencies") / 2, "December and January no longer cover most regencies in the outlook")
s.claim(s.f("mill_date") == s.f("price_ym") == "2026-09", "the mill, world and wholesale prices are no longer all for September 2026")
s.claim(round(s.f("world_share") * 100) == 57 and s.f("price_ym") == "2026-09", "world rice in rupiah is no longer about 57 percent of the wholesale price in September 2026")
s.claim(2.5 < s.f("stock_times") < 2.75, "Bulog's October 2026 stock is no longer 'more than two and a half times' its 2023 stock")
s.claim(str(s.f("bulog_2023_date")).startswith("2023-09-2"), "Bulog's 2023 figure is no longer from late September 2023")
s.claim(str(s.f("bulog_oct_date")).startswith("2026-10-0"), "Bulog's 2026 figure is no longer from early October 2026")
s.claim(has("no_imports_text", "2026", "no rice for consumption"), "the government no longer says no consumption rice will be imported in 2026")
s.claim(has("pumps_ksp_text", "almost no rice fields"), "the staff office's finding changed")
s.claim(round(java_fall, 1) == 4.5 and round(rest_rise, 1) == 2.2, "Java's 2024 fall or the rest of Indonesia's rise changed")
s.claim(s.f("ntp_may") < s.f("ntp_feb") and s.f("feb_2024_t") < 0.3 * s.f("apr_2024_t"), "farmers' prices no longer peaked when the least grain was harvested")
s.claim(has("net_text", "2005 national household survey"), "the net-buyer shares are no longer from the 2005 household survey")
s.claim(has("imerg_text", "fairly well month by month", "weakly day by day"), "the rain-from-space wording changed")
s.claim(has("riice_text", "six Asian countries"), "the radar maps are no longer from Asian countries")
s.claim(has("s1b_text", "23 December 2021") and has("s1d_text", "in tandem"), "the radar satellites' wording changed")
s.claim(s.f("e4_ci_hi") < 0 and abs(s.f("e4_ci_hi")) < 0.2 and s.f("e4_touches") is True, "the decades' interval no longer ends 'almost at zero'")
s.claim(s.f("e4_nodip_lo") < 0 < s.f("e4_nodip_hi"), "without the Dipole there is now a trend")
# the six lines approved on 8 November 2026
s.claim(s.f("weekly_record") is True and str(s.f("weekly_first")).startswith("1981"), "the weekly index's high is no longer the highest since 1981")
s.claim(s.f("roni_rank") == 2 and s.f("roni_above") == 1997, "July–September 2026 is no longer second only to 1997 on the official index")
s.claim(round(abs(s.f("cy24_fall")) * 100, 1) == 4.9 and s.f("cy24_fall") < 0, "the crop year 2023/24 no longer fell 4.9 percent")
s.claim(round(s.f("g2_shift_weeks")) == 1 and s.f("g2_shift_weeks") < s.f("g2_weeks_needed") == 2, "the check no longer found 'about a week', short of two")
s.claim(0.175 <= s.f("cy24_made_up") <= 0.225, "the crop year no longer made up 'about a fifth' of the January–April fall")
s.claim(s.f("mill_date") == "2026-09" and round(s.f("mill_premium_yoy"), 1) == 10.5, "premium rice at the mill this September is no longer 10.5 percent dearer")
s.claim(s.f("f24_season") == 2023 and s.f("roni_2026") > s.f("roni_2023") and s.f("roni_aso_2026") > s.f("roni_aso_2023"),
        "this El Niño is no longer stronger than the last one (2023) on the official index")

s.chapter("hook", "The question", screen=("The real Earth (NASA Blue Marble) turning from Indonesia to the Pacific, NOAA OISST's measured sea warmth for the week of 28 October 2026 on it, the Niño 3.4 box lit; the questions as kinetic type, one at a time; the premise over rain clouds drifting east. Three glimpses: three columns of light that change order when the index changes (1997, 2015, 2026); 2023's months as 3D columns, January to April sinking to 2024's; farmers' terms of trade through 2024 over Java at dusk. The promise: Java's rice regencies lighting as their rains usually begin, the three questions listed. 'Built <month> · data 1981 to October 2026' from git and the records."), lines=[
    "Is this El Niño the strongest ever?",
    "When will the rain finally come?",
    ("Will rice cost more?", 0.6),                      # the viewers' own questions, in moving type
    (s.title, 0.6),                                     # the title, word for word (video.json)
    # the premise, then one teaser for each question, each holding back the reason, then the promise (the owner, 2026-10-18)
    "They all come back to the rain. El Niño tends to bring it late. Rice is planted when the rains arrive, so late "
    "rains move the harvest, the price and what farmers earn.",
    s.line(f"The strongest ever? On one measure, it hit a new high in {ym('weekly_d')}. On the official one, not yet. Why "
           "they disagree says something about the whole ocean.", tease="strongest"),
    s.line(f"After the last late rains, the January to April harvest fell by {pct('f24_janapr', 0, about=True, absolute=True)}. "
           f"Yet the whole year fell by only {pct('f24_year', 1, absolute=True)}. So where did the rice go?", tease="where"),
    s.line("And when rice gets dearer, you might expect farmers to gain. Many farm families do not, for simple reasons.", tease="farmers"),
    ("By the end, you will have all three answers, and know where to check the rains where you live.", 0.8),
])

s.chapter("strength", "How strong is this El Niño?", screen=("The globe over the Pacific, the measured warmth fading in, rain clouds drifting away from Indonesia; the Niño 3.4 box; counts for the weekly index (+3.4 °C, the week centred on 28 October 2026, then 2015's +3.0 °C as its week crossfades in). The studio: four columns of light on NOAA's official index, July to September, then August to October. December 1997's sea against October 2026's: warm water everywhere. One column for July to September 2026, the traditional index as glass, the official as solid; the glass sinks as the official index takes the warming out; NOAA's +2.5 °C line and its about 60% (12 November 2026). The Bureau's positive Dipole, under way on 19 November 2026. The Indian Ocean: the Dipole's two boxes. In short over the turning Earth."), lines=[
    "How strong is this El Niño? First, what it is: a warming of the sea surface in the middle of the Pacific, along "
    "the equator. It comes every few years, and it moves rain away from Indonesia.",
    f"It is measured in one patch of that ocean, called Niño {lit('3.4', 'the name of the patch, not a measurement')}. "
    "NOAA, the American agency that tracks El Niño, reads it in two ways.",
    f"On the traditional weekly index, the patch read {n('weekly_v', 1)} degrees above normal in the week centred on "
    f"{date('weekly_d')}: the highest since that weekly record began, in {year('weekly_first')}. "
    f"The previous high was {n('weekly_prev', 1)}, in {ym('weekly_prev_d')}.",
    f"On NOAA's official index, July to September 2026 stood at {n('roni_2026', 2)} degrees. Since "
    f"{year('roni_first')}, only {year('roni_above')} stood higher at that point, at {n('roni_1997', 2)}. 2015 and 2023 "
    "were lower.",
    f"By August to October it stood at {n('roni_aso_2026', 2)}: still behind {year('roni_above')}'s {n('roni_aso_1997', 2)}.",
    s.line("Why do they disagree? The whole tropical ocean has grown warmer. The traditional index counts that warming as El Niño. "
           "The official one, a relative index since February 2026, takes it out.", 0.6, pays="strongest"),
    f"On the official index, then, not yet. But on {date('noaa_date')}, NOAA gave about a "
    f"{pct('noaa_chance', unit='percent')} chance that October to December would pass every El Niño since "
    f"{year('roni_first')}.",
    (f"The Indian Ocean matters too. When the sea off Sumatra and Java turns cool, called a positive Indian Ocean "
     f"Dipole, Indonesia tends to be drier. On {date('iod_date')}, Australia's weather bureau said one was underway.", 0.8),
    (f"In short: on NOAA's traditional weekly index, the highest reading since {year('weekly_first')}. On its official "
     f"index, second only to {year('roni_above')} for July to September, and NOAA gives about a "
     f"{pct('noaa_chance', unit='percent')} chance that October to December passes every El Niño since {year('roni_first')}.", 1.0),
])

s.chapter("reach", "From the Pacific to the paddy", screen=("The globe: rain clouds over Indonesia drift east with the warm water. Down to Java in relief at dusk: planting and harvest on a ribbon of months, sliding two months on; one regency's season (Indramayu, 2020/21) as ten-day rain blocks against BMKG's 50 mm line, three in a row lighting; Java's 96 rice regencies lighting as a date cursor runs; the 45 seasons as points on a board, the line rising about 25 days a degree. In short over the lit map."), lines=[
    "Back to the Pacific: how does its warmth reach a rice field on Java?",
    "Normally, air rises and rains over the warm sea around Indonesia. In an El Niño year, the warm water and the "
    "rising air drift east, and Indonesia dries.",
    f"For rice, the start of the rains is what matters: planting waits for it, and the harvest waits for the planting. "
    f"El Niño can delay the rains by as much as {word('naylor_months')} months.",
    f"BMKG, Indonesia's weather agency, dates the start with a rule: the first ten-day stretch, called a dasarian, with "
    f"at least {n('bmkg_mm')} millimetres of rain, followed by two more.",
    f"With that rule and rain measured by satellite, this study dated the start of the rains in Java's "
    f"{n('g1_regencies')} rice regencies, its districts, for {n('seasons')} seasons since {year('first_season')}.",
    (f"The warmer the Pacific in July to September, the later the rains, in nearly every one of the "
     f"{n('g1_regencies')} regencies. Across Java, each degree more on NOAA's traditional index meant rains "
     f"{about('slope')} days later.", 0.8),
    (f"In short: the warmer the Pacific in July to September, the later Java's rains, in nearly every one of its "
     f"{n('g1_regencies')} rice regencies: {about('slope')} days for each degree.", 1.0),
])

s.chapter("harvest", "Less rice, or later rice?", screen=("The studio: twelve months as 3D columns, 2023, then 2024 (January to April sinking, May to December rising) with rolling counts; a bracket over the calendar year, then October to December 2023 joining on the left and a bracket over the crop year, October 2023 to September 2024; 2020 against 2019; March and April named as April overtakes March; the study's check as about one week against the two weeks required; January to April's fall as glass filling to the fifth made up over the crop year; 1997/98 as a hundred blocks, ninety lit; September 2026 beside September 2025; the 2027 scenarios as three columns ('arithmetic, not a forecast'); the two tests: April against March in 2027, then January to April 2027 against 2025's with the gap marked and May to December bringing back at least half of it (2027 still to be measured), and the two due dates on a ribbon. In short over 2024's months."), lines=[
    "Does late rain mean less rice, or later rice?",
    f"Partly later, partly less. BPS, Indonesia's statistics agency, counts the harvest every month. In {year24}, after the "
    f"late rains of {year('f24_season')}, January to April fell by {pct('f24_janapr', 2, absolute=True)}: "
    f"{about('loss_janapr_2024_mt', 2)} million tonnes of grain. Over the calendar year the fall was only "
    f"{pct('f24_year', 2, absolute=True)}; over the crop year, October to September, it was "
    f"{pct('cy24_fall', 1, absolute=True)}.",
    f"In 2020, after the late rains of {year('f20_season')}, January to April fell by "
    f"{pct('f20_janapr', 1, absolute=True)}, and the year was flat.",
    s.line(f"So where did the rice go? Some of it came later. In most years, March brings the biggest harvest. In 2020 and "
     f"2024, April did, with more than one and a half times March's harvest. But the study's own check found the main "
     f"harvest only about a week later, short of the {word('g2_weeks_needed')} weeks it required, and over the crop year "
     f"only about a fifth of the January to April fall was made up.", 0.8, pays="where"),
    f"Late can also mean less. In 1997 and 1998, under the only El Niño that stood higher than this one on the official "
    f"index, the late rains meant less rice was planted, as farmers switched to other crops. In {ym('fao_date')}, the UN's food "
    f"agencies expected that to cause over {pct('fao_share', unit='percent')} of that year's fall in rice.",
    f"This season's first dry month came in short: {ym('sep26_month')}'s harvest was {n('sep26_mt', 2)} million tonnes, "
    f"{pct('sep26_fall', 0, unit='percent')} below {ym('sep25_month')}.",
    f"For the 2027 harvest, after this season's rains, there is no forecast: tested on past years, the study's own did worse than a simple "
    f"{word('g4_years')}-year average. As a scenario, if January to April fell as in {year24}, it would bring "
    f"{about('scen_like24', 3)} tonnes of unhusked rice, against {about('scen_from', 3)} in {year('scen_from_year')}.",
    (f"Two tests were set before this season. Will April {year('e1a_needs')} beat March? And if January to April "
     f"{year('e1b_needs')} brings less rice than in {year('e1b_ref_year')}, will May to December bring back at least "
     f"{s._mark('half' if s.f('e1b_pass_share') == 0.5 else '?')} of the gap? The answers are due around {ym('e1a_when')} and "
     f"{ym('e1b_when')}. Both depend on this season's rains.", 0.8),
    ("In short: after the last two late seasons the rice came partly later, partly less, and two tests set before this "
     "season will say what 2027 does.", 1.0),
])

s.chapter("rains", "When will the rain come?", screen=("Indonesia in relief: BMKG's 699 season zones as a hundred blocks in the Java Sea, the late ones lit amber, then the few that had begun lit cyan; down to Bogor. Java: a date ribbon from September 2026 to April 2027, each regency lighting cyan on its usual date and amber on the outlook's; the rain record's end marked; the typical regency's two dates with 'about 7 weeks'. In short over the map."),
    lines=[
    "So when will the rains reach your regency?",
    f"BMKG forecasts by season zone, an area with a clear rainy and dry season; a regency can hold several zones. On "
    f"{date('bmkg_late_date')}, it expected late rains in {n('bmkg_late')} of its {n('bmkg_zones')} zones.",
    f"On {date('bmkg_when_date')}, it expected most of the country to get its rains in November or December. By "
    f"{date('bmkg_begun_date')}, only {n('bmkg_begun')} zones had entered the rainy "
    f"season. On Java, only a small part of Bogor.",
    f"The study's own outlook for Java's {n('outlook_regencies')} rice regencies, issued on {date('outlook_issued')}, "
    f"puts the typical one's rains {about('outlook_later')} days late: about {word('outlook_weeks')} weeks, so rains usually "
    f"due around {dm('typ_normal')} would come around {dm('typ_expected')}.",
    (f"That is later than in any season since {year('first_season')}, past everything the outlook was built from. So "
     f"it is a test, not a forecast, and not BMKG's: it will be checked against the real rains by {date('g10_by')}.", 0.8),
    (f"In short: late across most of the country, and on Java about {word('outlook_weeks')} weeks late if the outlook "
     "holds. It is a test, not a forecast.", 1.0),
])

s.chapter("prices", "Will rice cost more?", screen=("Rice at the mill as solid blocks a year apart, premium and medium, with rolling counts and the 10-kilogram bag; then world rice in rupiah and wholesale rice as two lines from January 2021, India's ban and its lifting marked, two blocks at their ends; the split that did not hold, as a quiet note. In short over the lines."), lines=[
    "Meanwhile, will rice cost more?",
    f"At the mill, it already did: in {ym('mill_date')}, premium rice cost {pct('mill_premium_yoy', 1, unit='percent')} "
    f"more than a year earlier, and medium rice {pct('mill_medium_yoy', 1, unit='percent')} more. That means a "
    f"{n('bag_kg')}-kilogram bag of premium rice cost {about('bag_rise_rp', 3)} rupiah more than a year before.",
    f"Rice got dearer abroad too: world rice cost {pct('world_yoy')} more in dollars than a year earlier. Yet before shipping and duty, it cost "
    f"only {pct('world_share', 0, about=True)} of Indonesia's wholesale price.",
    ("How much of a rise comes from abroad? The study tried to split it, and the split did not hold. So it cannot "
     "be told.", 0.8),
    ("In short: rice already costs more at the mill, and how much of that comes from abroad cannot be told.", 1.0),
])

s.chapter("buffers", "Reserves, imports and pumps", screen=("The studio: Bulog's rice as blocks of 100,000 tonnes, late September 2023 against early October 2026, '2.6 times' rolling; imports by year as columns, ships passing, 2026's empty outline; Java in relief with Temanggung lit, the pumps counted, the notes on what is not public. In short over the rice in store."), lines=[
    "Can the government soften the blow? Nobody can say yet. But it went into this season with far more rice.",
    f"In late September 2023, Bulog, the state food company, held {n('bulog_2023', 1)} million tonnes. In early October "
    f"2026, it held about {n('bulog_oct', 1)} million: more than two and a half times as much. In "
    f"{ym('stock_to_may_date')} the agriculture minister said the rice in stock would last until May 2027.",
    f"Imports jumped last time: {n('imports_2023', 2)} million tonnes in 2023 and {n('imports_2024', 2)} million in "
    "2024. The government says no rice for eating will be imported in 2026.",
    f"The agriculture ministry reports {n('pumps')} water pumps handed out in 2024 to irrigate fields, and the President's staff office "
    "found some in highlands with almost no rice fields.",
    ("Where they all went has not been made public, so whether they helped may never be checked. Whether the reserves "
     "softened prices will be checked once this season is over.", 0.8),
    ("In short: far more rice in store than last time; whether it softens prices is checked once the season is over, "
     "and whether the pumps helped may never be.", 1.0),
])

s.chapter("who", "Who loses?", screen=("Indonesia in relief: rain-fed fields as 41 of a hundred blocks; Java's six provinces coral against the rest; farmers' terms of trade through 2024 over that year's monthly harvest; two hundreds of blocks for the farm families who buy more rice than they sell (65% and 90%, a 2005 household survey). In short over the map."), lines=[
    "Who loses when the rains come late?",
    f"Rain-fed fields, with no irrigation, can be planted only once the rain has soaked the soil, so they wait longest. "
    f"They are {pct('rainfed_share')} of Indonesia's rice fields.",
    f"In {year24}, the loss was on Java: its harvest fell "
    f"{calc(java_fall, 1, 'Java 2024 against 2023, summed from the six provinces j23_*/j24_*, as the page does')} "
    f"percent, while the rest of Indonesia's grew "
    f"{calc(rest_rise, 1, 'Indonesia minus Java, 2024 against 2023, from j23_*/j24_*, as the page does')} percent. But "
    "provinces that rely more on rain, whose fields wait longest, showed no clear sign of losing more from January to April.",
    s.line("Now, the simple reasons many farm families do not gain when rice gets dearer. First, a higher price helps only "
           "if there is rice to sell.", pays="farmers"),
    f"Farmers' prices, against their costs, peaked in February {year24}, when only {about('feb_2024_t')} tonnes were "
    "harvested, and fell once the late harvest came in.",
    f"Second, many farm families buy more rice than they sell. In a {inside_net()} national household survey, about "
    f"{pct('net_land', unit='percent')} of those with land did, and almost {pct('net_landless', unit='percent')} of "
    "those without.",
    ("For them, dearer rice is a cost, not a gain.", 0.8),
    ("In short: last time the loss fell on Java, and for the many farm families who buy more rice than they sell, "
     "dearer rice is a cost, not a gain.", 1.0),
])

s.chapter("space", "Watching from space", screen=("A radar satellite (an illustration) passing over Java, its beam and strip; the clouds as twelve monthly columns (7% usable December to March); BPS's rice area as glass columns and the radar's share solid (25%, 30%, 35%); one 100-metre cell holding small fields at different stages; the pass again, Sentinel-1B named as lost. In short over the Earth."), lines=[
    "Can satellites watch a late season unfold?",
    f"The rain, yes, month by month. The crop is harder: from December to March, only {pct('cloud_wet')} of ordinary "
    f"satellite pictures over {word('radar_regencies')} of Java's rice regencies were clear enough to use.",
    f"Radar sees through cloud, and elsewhere in Asia it has mapped rice with {n('riice_lo')} to "
    f"{pct('riice_hi', unit='percent')} accuracy. The study's own radar found only {pnum('radar_lo')} to "
    f"{pct('radar_hi')} of the rice area BPS counted.",
    f"Three reasons stand out. Its {n('radar_cell')}-metre cells, the squares of its map, each held many small fields planted on different days. One of the two "
    "Sentinel-1 radar satellites was lost in December 2021, so each place was seen half as often. And it had no "
    "examples from the ground.",
    ("Field-sized cells, ground examples and newer satellites would help. Even then, a satellite sees area and "
     "timing, not tonnes.", 0.8),
    ("In short: satellites watch the rain well, month by month; this radar did not yet watch the crop.", 1.0),
])

s.chapter("decades", "Over the decades", screen=("The studio: the 45 seasons as points, the trend line sloping slightly down; then the trend's 95% range on a ruler of days a decade, from about 7.5 earlier to almost zero, and the range without the Indian Ocean crossing zero."), lines=[
    "Last, a longer view: are Java's rains drifting later over the decades?",
    f"No. With the swings from El Niño and the Indian Ocean taken out, they have come slightly earlier, not later: "
    f"{about('e4_value', 1, scale=-1)} days a decade over {n('e4_n')} seasons. The "
    f"{lit('95', 'the level of the interval, a convention, not a measurement')} percent range, where the true trend "
    f"most likely lies, runs from almost zero to {about('e4_ci_lo', 2, scale=-1)} days.",
    ("Worked out slightly differently, that range reaches zero, and with the Indian Ocean left out, no trend shows at "
     "all. So nothing shows the rains drifting later.", 0.8),
])

s.chapter("you", "What it means for you", screen=("Java at dusk, each regency glowing at the outlook's date; the three short answers set big as they are said; premium rice at the mill a year apart beside you.2 (+10.5%); BMKG's outlook named under you.3."), lines=[
    "Put together, what does this mean for you?",
    f"If you buy rice: last time, the harvest early in the year came late and smaller, and this September premium rice "
    f"at the mill cost {pct('mill_premium_yoy', 1, unit='percent')} more than a year before.",
    "If you farm rain-fed land: planting waits for the rain, and BMKG's outlook for your zone is the official guide.",
    ("What this cannot tell you: how big the 2027 harvest will be, or how much of a price rise comes from abroad.", 1.0),
])

q = s.title.split(". ", 1)[1]
s.chapter("close", "See it yourself", screen=("The question and its answer set big over Java; this El Niño against the last on NOAA's official index as two columns of light; the hopeful fact, Bulog's rice of 2023 against 2026 as blocks, '2.6 times' rolling; one regency (Indramayu) as the website shows it: its usual start, the outlook's date, its rice land outside irrigation. End card: the mark with its laser, openstudy.id/elnino, 'Built <month> · data 1981 to October 2026', credits with BPS's sentence."),
    lines=[
    f"And the question from the start: {q[0].lower()}{q[1:]}",
    f"Last time, the rice came partly later, partly less. This El Niño is stronger, so this season may not follow the "
    f"last one. One hopeful fact: Bulog went into it holding more than two and a half times the rice it held last time. "
    f"The tests set for 2027 start to tell in {ym('e1a_when')}.",
    "On the website, find your regency on Java: when its rains usually start, when the study's outlook expects them, and how "
    "much of its rice land waits for the rain.",
    (f"{s.url_spoken}.", 3.0),
])

s.done()
