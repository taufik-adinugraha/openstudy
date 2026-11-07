"""The fires keep coming back. Can they be stopped? The fire-and-haze video, third build, on the electric-car video's rules
(the owner, 2026-11-05): a plain answer first, then the reason; "that means" after numbers, in daily terms; every section ends on a
plain "In short"; pauses left in. Same record as the page, and the word rules below stand (docs/fire-haze/decisions-pending.md, approved 29 October 2026):
- "fire detections", never "fires", for a count: a satellite sees heat, not flames;
- satellites show where land burned, not who lit the fire; land counts are totals for the whole study; nobody is blamed;
- El Nino's index is named wherever a value is said; a "high" only on the traditional weekly index; on NOAA's official index 2026 is behind 1997;
- the dams, wells and villages: the study could not show they were the reason for the drop; more fire near them in 2019 "for reasons this comparison cannot separate";
- the restoration records as totals only; recovery is other researchers' work, because the study's own maps failed their gate;
- the hopeful fact is the page's own, and it never softens a result. No health claims: the haze-and-health case has its own video.
"""
from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.0, gap=0.5)
s.length(110, 160)                 # the cap is 15:00 with the opening (the owner, 2026-10-27)
n, pct, about, word, year, text, lit = s.n, s.pct, s.about, s.word, s.year, s.text, s.lit

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
NTH = {2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth"}


def md(fid):
    """'1 August' from a season window's '08-01'."""
    m, d = (int(x) for x in str(s.f(fid)).split("-"))
    return s._mark(f"{d} {MONTHS[m - 1]}")


def ymd(fid, part=0):
    """'14 October 2026' from '2026-10-14' (or the nth date of 'a / b / c')."""
    y, m, d = (int(x) for x in str(s.f(fid)).split(" / ")[part].split("-"))
    return s._mark(f"{d} {MONTHS[m - 1]} {y}")


def dm(fid, part=0):
    """'12 March' from '2026-03-12' (or the nth date of 'a / b / c'), where the sentence already says the year."""
    y, m, d = (int(x) for x in str(s.f(fid)).split(" / ")[part].split("-"))
    return s._mark(f"{d} {MONTHS[m - 1]}")


def my(fid):
    """'October 2026' from '2026-10-15'."""
    y, m, _ = (int(x) for x in str(s.f(fid)).split("-"))
    return s._mark(f"{MONTHS[m - 1]} {y}")


def week(f0, f1):
    """'28 August to 3 September 2026', or '8 to 14 September 2015' within one month."""
    a = [int(x) for x in str(s.f(f0)).split("-")]
    b = [int(x) for x in str(s.f(f1)).split("-")]
    if a[1] == b[1]:
        return s._mark(f"{a[2]} to {b[2]} {MONTHS[b[1] - 1]} {b[0]}")
    return s._mark(f"{a[2]} {MONTHS[a[1] - 1]} to {b[2]} {MONTHS[b[1] - 1]} {b[0]}")


def pnum(fid):
    """A share held as a fraction, said as the bare number before 'to … percent' ('12 to 16 percent')."""
    return s._mark(f"{s.f(fid) * 100:.0f}")


def calc(value, digits, why):
    """A number worked out from figures of the pack (each checked by verify.py), the way the page works it out."""
    return lit(f"{value:.{digits}f}", why)


def doy(fid):
    from datetime import date
    y, m, d = (int(x) for x in str(s.f(fid)).split("-"))
    return (date(y, m, d) - date(y, 1, 1)).days


# ── worked out from the pack's figures, as the page does ──
YEARS = range(2012, 2027)
by_year = {y: s.f(f"y{y}") for y in YEARS}
ranked = sorted(YEARS, key=lambda y: -by_year[y])
earlier = doy("wk15_from") - doy("wk26_from")                       # days earlier in the year, as the page counts them
n_bad = sum(1 for y in YEARS if s.f(f"an2_bad_{y}"))
recorded = s.f("good") + s.f("light_dmg") + s.f("heavy_dmg")
good_share, heavy_share = s.f("good") / recorded, s.f("heavy_dmg") / recorded
per100 = round(s.f("pr2") * 100)
sum100, kal100 = round(s.f("pr2_sum") * 100), round(s.f("pr2_kal") * 100)

# ── the verdicts the narration states, or the screen states beside it ──
s.expect("AN-1", "fail")             # nearly the right order, but 2012 out of place: the check failed on that rule (on screen at ahead.6: "That one miss failed the test")
s.expect("AN-2", "fail")             # the warning level set in advance was never reached
s.expect("AN-3", "fail")             # no signal dated a province's fires a week better than the calendar
s.expect("AN-4a", "pass")            # forecasts told the drier seasons from the wetter ones
s.expect("AN-4b", "pass")            # how dry the ground got matched how much burned
s.expect("PP-4a", "pass")            # 88% of 2019's burned land within a kilometre of a detection
s.expect("PP-3", "fail")             # canals and roads: most burned peat near them, but most peat lies near them anyway; on screen at who.4: "This test failed its mark"
s.expect("PP-4b", "fail")            # two methods about 1.2 km apart, not within a kilometre
s.expect("PR-2", "pass")             # 2026 against 2015 past the same dryness mark: clearly fewer for each dry day
s.expect("PR-1", "inconclusive")     # too few seasons before 2016 to tell
s.expect("PR-3", "fail")             # near the dams and wells: not less in 2019
s.expect("PR-5", "fail")             # peat-care villages: not clearly fewer
s.expect("RE-G2", "fail")            # the re-burn record did not match the published one, so the study's own recovery checks were set aside (on screen at after.4)

# ── wording the lines rest on ──
s.claim(ranked[0] == 2015 and ranked[1] == 2026, "2026 is no longer the second-biggest season, after 2015")
s.claim(s.f("wkal_2026") > s.f("wkal_2015"), "West Kalimantan no longer passed its 2015 count")
s.claim(earlier == 11, "2026's worst week is no longer eleven days earlier than 2015's")
s.claim(s.f("nino_wk_v") > s.f("nino_prev_v") and str(s.f("nino_prev_d")).startswith("2015"), "the weekly index's earlier high is no longer 2015's, or 2026 no longer passed it")
s.claim(s.f("roni_2026") < s.f("roni_1997"), "2026 is no longer behind 1997 on NOAA's official index")
s.claim("strong" in str(s.f("strong_text")), "NOAA no longer calls 2026's El Niño strong")
s.claim("blankets of smoke for weeks" in str(s.f("impact_text")) and "millions of people" in str(s.f("impact_text")), "NASA's smoke wording changed")
s.claim("weeks or even months" in str(s.f("smoulder_text")), "the smouldering wording changed")
s.claim("more than 0.4 metres below" in str(s.f("wt_text")) and "2014" in str(s.f("wt_text")), "the water-table rule's wording changed")
s.claim(s.f("an1_n") == 15 and round(s.f("an1_rho"), 2) == 0.90, "the forecasts' score or the number of seasons changed")
s.claim(s.f("an1_2012_pred") == 6 and s.f("an1_2012_out") == 3, "2012 is no longer ranked sixth, or no longer the third-worst")
s.claim(s.f("an1_2015_out") == 1, "2015 is no longer the worst season by squares with fire")
s.claim(n_bad == 5 and not any(s.f(f"an2_warn_{y}") for y in YEARS), "the warning rule now warned in some season, or there are no longer five bad seasons")
s.claim(all(s.f(f"an2_bad_{y}") for y in (2012, 2014, 2015, 2019, 2026)), "the five bad seasons are no longer 2012, 2014, 2015, 2019 and 2026")
s.claim(s.f("an3_days") == 7, "the within-season mark is no longer a week")
s.claim(s.f("cpc26_pct") == 62 and s.f("bmkg26_strong") == 20 and s.f("asmc26_top") == 3, "a warning's figure changed")
s.claim(s.f("pp3_s_lo") > 0.5 and s.f("pp3_s_hi") > 0.5, "most burned peat no longer came from fires started near a canal or road")
s.claim(s.f("pp3_a") > 0.5 and max(s.f("pp3_e_lo"), s.f("pp3_e_hi")) < s.f("pp3_mark"), "most peat no longer lies near a canal or road, or the canal test no longer falls short of its mark (on screen at who.4)")
s.claim(s.f("prod_fire") > s.f("prod_land"), "production forest no longer holds more than its share")
s.claim(s.f("palm_big_fire") < s.f("palm_big_land") and s.f("palm_small_fire") < s.f("palm_small_land") and s.f("cons_fire") < s.f("cons_land"),
        "oil palm or conservation forest no longer holds less than its share")
s.claim(abs(s.f("pr2") - 0.5) <= 0.05 and s.f("pr2_hi") < 1, "2026's peat at the same dryness is no longer about half, clearly fewer")
s.claim(s.f("pr2_sum_hi") < s.f("pr2_kal_lo"), "the drop on Sumatra no longer clearly exceeds Kalimantan's")
s.claim(s.f("pr2_wk_lo") <= 1 <= s.f("pr2_wk_hi"), "West Kalimantan's peat now shows a clear change")
s.claim(s.f("pr3_lo") > 1, "places near the dams and wells no longer clearly had more fire in 2019")
s.claim(s.f("pr1_before") == 4, "the record no longer has four seasons before 2016")
s.claim("22% fewer" in str(s.f("salmayenti_text")) and "no clear effect showed in 2023" in str(s.f("salmayenti_text")), "the other study's wording changed")
s.claim(0.62 < good_share < 0.7 and 0.11 < heavy_share < 0.14, "the works' condition is no longer two in three good, one in eight badly damaged")
s.claim(s.f("brgm_end") == 2024 and str(s.f("bpgmn_d")).startswith("2026-10"), "the agency's dates changed")
s.claim(abs(s.f("pr2_cd26") / s.f("pr2_cd15") - 2) < 0.2 and s.f("pr2_cd26") < 2 * s.f("pr2_cd15"), "peat was no longer that dry nearly twice as often in 2026")
s.claim(abs(s.f("pr2_det26") / s.f("pr2_det15") - 1) < 0.05, "the two totals at the same dryness are no longer about level")
# on screen beside the hopeful fact (stop.5, stop.10): "One year against one year. Counted over whole years: 2014, before the works, 51% of 2015; 2019, 56%"
s.claim(min(int(k.split("_")[1]) for k in s.figs if k.startswith("built_")) > 2014, "works are now recorded before 2015, so 2014 is no longer before the works")
s.claim(all(abs(s.f(k) - s.f("pr2")) < 0.08 for k in ("pr1_share14", "pr1_share19")), "2014 and 2019 no longer sit near 2026's share of 2015's fire for each dry day")
# on screen at ahead.8: the calendar and the best signal, each against a province's real take-off; "about a day and a half better: not a week"
s.claim(1.25 <= s.f("an3_gain") < 1.75 and s.f("an3_gain") < s.f("an3_days"), "the best signal no longer dates a province's take-off about a day and a half better than the calendar, short of the week asked")
# on screen at season.7: "As NOAA's weekly table stood on 18 October 2026"
s.claim(s.f("nino_wk_v") > int(s.f("nino_wk_v")) and int(s.f("nino_wk_v")) >= 3, "season.7 says 'more than 3 degrees': the week's value is no longer above it")
s.claim(str(s.f("nino_read_d")) > str(s.f("nino_wk_d")), "the study's copy of NOAA's weekly table is dated before the week it reports")
s.claim("at least" in str(s.f("cost_text")), "the World Bank's 'at least' changed")
s.claim("too wet" in str(s.f("wet_text")), "NASA's 'too wet' wording changed")
s.claim(s.f("reforecast_to") == 2016, "the forecasts' live start changed")
s.claim("bans opening new land on peat" in str(s.f("pp57_text")) and "digging drains" in str(s.f("pp57_text")), "PP 57/2016's wording changed")
s.claim("halt to new permits" in str(s.f("inpres519_text")) and "peatland" in str(s.f("inpres519_text")), "the permit halt's wording changed")
s.claim("10–15% of the original woody biomass" in str(s.f("woody_text")) and "centuries after repeated fire" in str(s.f("woody_text")), "the regrowth study's wording changed")
s.claim(0.27 < s.f("reburn_share") < 0.29, "the re-burned share is no longer about 28 percent")
s.claim("fewer of them" in str(s.f("hidden_text")), "NASA's note on hidden fires changed")
s.claim(s.f("west_lon") == 95 and s.f("east_lon") == 119, "the study area's edges changed")


s.claim(abs(s.f("y2026") / s.f("y2015") - 0.7) < 0.02, "2026 is no longer about seven for every ten of 2015's")
s.claim(abs(s.f("y2026") / 77 - 4000) < 100, "no longer about four thousand detections a day over the 77 days")
s.claim(0.115 <= s.f("peat_land_lo") and s.f("peat_land_hi") < 0.165, "peat's share of the land is no longer about a seventh")
s.claim(abs(s.f("pp4a") - 0.9) < 0.03, "no longer about nine in ten")
s.claim(abs(s.f("prod_fire") / s.f("prod_land") - 4 / 3) < 0.05, "production forest no longer holds about a third more than its share")
s.claim(abs(s.f("land_cells") / s.f("repeat_cells") - 11) < 0.5 and abs(s.f("repeat_share") - 0.6) < 0.02, "no longer one square in eleven holding six of every ten")
s.claim(s.f("reburn_share") > 0.25, "no longer more than one hectare in four")
s.claim(abs(s.f("cost_2015_gdp") - 1.9) < 0.01, "the cost's share changed")
from datetime import date as _d
s.claim(_d(*map(int, str(s.f("wk26_from")).split("-"))).toordinal() - _d(*map(int, str(s.f("cpc26_d")).split(" / ")[0].split("-"))).toordinal() > 150, "the first warning is no longer more than five months before the worst week")

s.chapter("season", "How bad was 2026?", screen=(
    "Style test. NASA's photograph of the smoke over Borneo, the title as kinetic type. The satellite's pass at night, the marks falling "
    "where it scans, then one world: the relief, the season's detections falling day by day under a date ribbon, the counts on the map, "
    "2026 and 2015 as two columns standing in the Java Sea, the days of the season run again; West Kalimantan lit, its two counts as "
    "columns; the worst weeks on the ribbon. Then El Niño on the globe, the two rulers as columns of light, and the season again as its two columns. No subtitles burned in, no headline strip."), lines=[
    "First, how bad was 2026? The worst since 2015.",
    ("Satellites do not see flames. They see heat: twice a day, an instrument on a NASA weather satellite marks every spot hotter than the ground around it. Each mark is called a fire detection.", 1.0),
    (f"The study counts them over the same days every year, {md('win_from')} to {md('win_to')}, so the years compare fairly.", 0.6),
    (f"In 2026, there were {n('y2026')} fire detections over western Indonesia, from Sumatra to Kalimantan. In 2015, the worst season in this record, there were {n('y2015')}. So 2026 had about {calc(100 * s.f('y2026') / s.f('y2015'), 0, 'y2026 over y2015, as a percentage')} percent of 2015's count. That's about four thousand new marks of heat every day, for eleven weeks.", 0.9),
    (f"Of the provinces that burned most, West Kalimantan passed its own 2015 count. And the worst week came early: {week('wk26_from', 'wk26_to')}, {word(earlier)} days earlier in the year than 2015's.", 0.6),
    ("Behind the dry season was El Niño: a warming of the Pacific along the equator that pushes rain away from Indonesia.", 1.4),
    (f"How strong? It depends on the ruler. On the traditional weekly index, the Pacific stood more than {calc(int(s.f('nino_wk_v')), 0, 'nino_wk_v rounded down to a whole degree')} degrees above normal in early October, past that index's 2015 high. On NOAA's official index, which allows for the warming of the whole tropical ocean, July to September was strong, but behind 1997.", 1.4),
    ("In short: a strong El Niño dried the ground, and 2026 became the worst fire season since 2015.", 1.0),
])

s.done()
