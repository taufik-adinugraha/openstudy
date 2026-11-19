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
s.length(780, 945)                 # the cap is 15:00 with the opening (the owner, 2026-10-27)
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
s.claim("weeks and even months" in str(s.f("smoulder_text")), "the smouldering wording changed")   # the corrected record (source audit, 19 Nov 2026) says "weeks and even months", from one paper; peat.5 is not re-recorded (proposed to the owner)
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
s.claim("new permits" in str(s.f("inpres519_text")) and "into a halt" in str(s.f("inpres519_text")) and "peatland" in str(s.f("inpres519_text")), "the permit halt's wording changed")   # corrected record: the 2011 postponement turned into a halt in 2019; stop.2 ("no new permits") still holds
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

s.chapter("hook", "The question", screen=(
    "The real Earth from space turning to Sumatra and Borneo, a veil of haze drifting west. The questions type into a search box, "
    "the later ones dropping in as suggestions. Then the schools and the bill; then one glimpse per teaser: the warnings' dates months "
    "ahead of the worst week, and a question mark over which week; a block of peat with a canal block and a well, fire beside them; two heaps of embers, one smaller."), lines=[
    "Why is the air smoky again?",
    "Didn't they fix this after 2015?",
    ("Can't anyone see it coming?", 0.5),
    ("The fires keep coming back. Can they be stopped?", 0.5),
    ("In Indonesia's worst drought years, NASA wrote, peat fires have produced blankets of smoke for weeks on end, upending daily life for millions of people. 2026 was one of those years.", 0.8),
    f"By early September, {n('schools_2026')} schools had sent about {n('pupils_2026_m', 2)} million pupils home to learn. The World Bank estimated that the 2015 fires cost at least {n('cost_2015_tn')} trillion rupiah. That's {n('cost_2015_gdp', 1)} percent of everything the country produced that year.",
    f"Haze is the smoke from these fires, so this study follows the fires: when, where and why they burn. It set {word('an1_n')} years of satellite fire records beside the warnings, the work done to keep peat wet, and the kinds of land that burned.",
    ("The first warnings of 2026 came months before the worst fires. But could anyone say which week the fires would start?", 0.6),
    (f"{about('works', 1, cap=True)} dams and wells were built to keep the peat wet. Did the fires stay away from them?", 1.2),
    ("And when the peat got as dry as in 2015, it did not burn the same way. The study measured the difference.", 0.5),
    ("By the end, each question gets a plain answer, and the reason.", 0.6),
])

s.chapter("season", "How bad was 2026?", screen=(
    "Western Indonesia in relief at dusk. A satellite pass leaves glowing marks; the season replays day by day, a counter climbing; the camera travels from "
    "Sumatra to Kalimantan; then 2015 on the same days. Seven of ten embers lit. One day's marks as a pile of dots, then the 77 days rising one by one, the "
    "weeks ticked off. Fifteen seasons as columns. West Kalimantan's two counts, the calendar of worst weeks. Then the Pacific turning into view, its warm "
    "water on the globe, the rain clouds pushed east; the two rulers, each named, the weekly one dated as NOAA's table stood when the study read it. In "
    "short card."), lines=[
    "First, how bad was 2026? The worst since 2015.",
    ("Satellites do not see flames. They see heat: twice a day, an instrument on a NASA weather satellite marks every spot hotter than the ground around it. Each mark is called a fire detection.", 1.0),
    (f"The study counts them over the same days every year, {md('win_from')} to {md('win_to')}, so the years compare fairly.", 0.6),
    (f"In 2026, there were {n('y2026')} fire detections over western Indonesia, from Sumatra to Kalimantan. In 2015, the worst season in this record, there were {n('y2015')}. So 2026 had about {calc(100 * s.f('y2026') / s.f('y2015'), 0, 'y2026 over y2015, as a percentage')} percent of 2015's count. That's about four thousand new marks of heat every day, for eleven weeks.", 0.9),
    (f"Of the provinces that burned most, West Kalimantan passed its own 2015 count. And the worst week came early: {week('wk26_from', 'wk26_to')}, {word(earlier)} days earlier in the year than 2015's.", 0.6),
    ("Behind the dry season was El Niño: a warming of the Pacific along the equator that pushes rain away from Indonesia.", 1.4),
    (f"How strong? It depends on the ruler. On the traditional weekly index, the Pacific stood more than {calc(int(s.f('nino_wk_v')), 0, 'nino_wk_v rounded down to a whole degree')} degrees above normal in early October, past that index's 2015 high. On NOAA's official index, which allows for the warming of the whole tropical ocean, July to September was strong, but behind 1997.", 1.4),
    ("In short: a strong El Niño dried the ground, and 2026 became the worst fire season since 2015.", 1.0),
])

s.chapter("peat", "Why peat burns", screen=(
    "A cut-away of peat: dark layers under a swamp forest, the water line high. A canal cuts in, the water drops, a red glow creeps underground. The study's peat squares light up. "
    "Seven equal blocks of land, one of them dark peat. A hundred sparks fall one by one: about half land on the single peat block, the rest scatter across the other six, and a counter on each side shows it. A ruler at 0.4 m, at knee height. In short card."), lines=[
    ("Why does Indonesia's fire burn so hard, and for so long? Much of it burns on peat.", 0.9),
    ("Peat is soil made of dead plants that only partly rotted and built up in swamps.", 1.2),
    f"Peat covers only {pnum('peat_land_lo')} to {pct('peat_land_hi')} of the land in this study. Picture the land as seven equal pieces: one of them is about the size of all its peat.",
    (f"Now drop every fire detection since 2012 onto those seven pieces. {pnum('peat_det_lo').capitalize()} to {pct('peat_det_hi')} land on that one piece of peat. The other six pieces share the rest.", 0.6),
    ("Normally, peat is too wet for fire to spread underground. But canals dug to drain it for planting lower the water, and dry peat can burn underground, out of sight, for weeks or even months.", 1.6),
    (f"Since 2014, Indonesian law has counted planted peat as damaged once its water lies more than {n('wt_limit', 1)} metres below the surface: about knee deep.", 1.0),
    (f"In short: peat is {pnum('peat_land_lo')} to {pct('peat_land_hi')} of the land, but {pnum('peat_det_lo')} to {pct('peat_det_hi')} of the fire detections. Kept wet, it's normally too wet for fire to spread underground.", 1.0),
])

s.chapter("ahead", "Can a bad season be seen coming?", screen=(
    "A 2026 calendar; a cursor carries the date along it and each warning's pin drops as it reaches that day; the season's detections are drawn only behind "
    "the cursor, from 1 August. An arrow from the first pin to the worst week. The forecast archive as fifteen season cells, live and re-run; the two "
    "ranked columns built one season at a time, worst first; 2012 lit on the left, a patch of squares lighting day by day beside the right column, 2012's "
    "thread sent across; the miss failed the test, said on screen. Each step on its own: the forecast, how dry the ground got, how much burned. One "
    "province's season from the record: the day its fires took off, the calendar's date and the best signal's, the signal's gap folded over onto the "
    "calendar's, a week's ruler laid against the difference. In short card."), lines=[
    "So can a bad season be seen coming? The dry year, yes. The fires themselves, not well enough.",
    f"In 2026, warnings came early. The first came on {dm('cpc26_d')}, when an American forecast gave El Niño a {pct('cpc26_pct', unit='percent')} chance.",
    f"On {dm('bmkg26_d')}, BMKG, Indonesia's weather agency, expected a weak to moderate El Niño. By {dm('bmkg_cab_d')}, it said El Niño was already strong, and on {dm('asmc26_d', 2)} the region's haze centre raised its alert to the top level, {word('asmc26_top')}.",
    ("That means the first warning came more than five months before the worst week.", 0.6),
    f"The study tested forecasts that start on {lit('1 July', 'the start date the check names, not a measurement')}: live ones since {lit(str(s.f('reforecast_to') + 1), 'the year after re-forecasts end, D-F4')}, and before that, re-forecasts run later. They put the {word('an1_n')} seasons in nearly the right order. That means the forecast's order and the real one nearly match.",
    (f"But they ranked 2012 {s._mark(NTH[s.f('an1_2012_pred')])}, though by how much land had fire each day, it was the {s._mark(NTH[s.f('an1_2012_out')])}-worst season.", 1.2),   # (1.2: "That one miss failed the test" is read on screen)
    "Still, each step held up on its own: the forecasts told the drier seasons from the wetter ones, and how dry the ground got matched how much burned.",
    (f"Within a season, though, no signal both rose reliably ahead of a province's fires and dated their start at least a {'week' if s.f('an3_days') == 7 else 'fortnight'} better than the calendar.", 1.8),   # (1.8: the province's example ends on its verdict, read on screen)
    ("In short: a dry year can be seen coming. When a province's fires will take off, not yet.", 1.0),
])

s.chapter("who", "Who is burning?", screen=(
    "Night over Central Kalimantan in relief. A burned patch of 2019, detection points with one-kilometre rings swallowing nine tenths of it. Canals and "
    "roads on a board of peat in 3D, their bands filling most of it, fire starts rising as columns of light; on screen, the test failed its mark. Two pins "
    "for one fire's start, 1.2 km apart. Then pairs of bars for each kind of land, grey for land, ember for fire detections. A permit stamp: where, not "
    "whose. In short card."), lines=[
    "Which leads to the next question: who is burning? Satellites cannot say. They show where land burned, not who lit the fire.",
    (f"They are good at where: {pct('pp4a')} of the land that burned in 2019 lay within a kilometre of a fire detection.", 0.6),
    ("The study also asked whether fires on peat start near the canals and roads that open it up.", 0.8),
    (f"Most burned peat, {pnum('pp3_s_lo')} to {pct('pp3_s_hi')}, burned in fires that started within a kilometre of one. But {pct('pp3_a')} of all peat lies that close anyway.", 1.4),   # (1.4: "This test failed its mark" is read on screen after "anyway")
    (f"And two independent ways of placing a fire's start usually put it about {n('pp4b_km', 1)} kilometres apart. So where a fire began is known only roughly.", 0.6),
    f"On what kind of land? Of the kinds on the forestry and oil-palm maps, fire fell hardest on state production forest, land the state sets aside for timber. It covers {pct('prod_land')} of the land in the study. If fire fell evenly, it would hold {pct('prod_land')} of the fire detections. It held {pct('prod_fire')}.",
    "Land that looks like oil palm, large plantations and small farms alike, had less fire than its share of the land. So did conservation and protection forest, kept for nature and for water.",
    ("These maps show where palm grows, not who holds a permit. So they show where fire fell, not on whose land.", 0.6),
    ("In short: satellites can say where fire falls, and on what kind of land. Not who lit it.", 1.0),
])

s.chapter("stop", "Didn't they fix this after 2015?", screen=(
    "The relief with the peat lit: clearing, draining, burning and new permits each shown and struck through under 'rules tightened'; provinces' works as columns, "
    "totals only. The peat cut-away again: a canal block raises the water, a deep well brings it up. Then the same dryness for 2015 and 2026: two heaps of "
    "embers, 100 and 52, with the one-year-against-one-year caption; how often it was that dry, as bars; southern Sumatra 31, Kalimantan 64, West "
    "Kalimantan's range crossing 100. Then dams and wells against similar peat: more fire, a question mark; the other comparisons, the villages season by "
    "season. The works' condition as a block of tiles. In short card, with the same caption."), lines=[
    "Didn't they fix this after 2015? Not fixed. Since peat holds so much of the fire, Indonesia set out to keep it wet.",
    f"Rules on peat were tightened: no new clearing, no drains that dry it, no burning, and no new permits. From 2015 to 2024, {n('works')} works were built to rewet it, among them {n('wells')} deep wells and {n('blocks')} canal blocks.",
    (f"A canal block is a small dam that holds water in a drainage canal; a deep well brings water up to wet the peat and fight fires. And {n('villages')} villages joined a peat-care programme, to plan their land and watch for fire.", 1.2),
    ("Did it make a difference? The fair test compares peat on equally dry days. Dryness is worked out from the weather: how deep the drying has reached into the ground. The test counts only days past one set level, the same in both years: the dryness mark.", 1.0),
    (f"In 2026, peat as dry as in 2015 had about {calc(per100, 0, 'pr2 × 100, rounded, as the page says it')} percent as many fire detections as in 2015, for each square with peat, on each day it was that dry. But between {md('win_from')} and {md('win_to')}, peat was that dry nearly twice as often in 2026, so in those squares the two totals came out about level.", 1.2),
    (f"The drop was larger on Sumatra's peat, to about {calc(sum100, 0, 'pr2_sum × 100, rounded')} percent of 2015's level, than on Kalimantan's, about {calc(kal100, 0, 'pr2_kal × 100, rounded')} percent. West Kalimantan's peat showed no clear drop.", 0.6),
    "But did the rewetting do it? Places near the dams and wells did not burn less in 2019 than similar drained peat without them. They had more fire, for reasons this comparison cannot separate.",
    (f"Another study of the same works found {pct('salmayenti_pct', unit='percent')} fewer hotspots near them in 2019, and no clear effect in 2023. And in the drought seasons, villages in the peat-care programme did not clearly have fewer fire detections than similar villages.", 0.6),
    (f"Of the works whose condition was recorded, about {calc(100 * good_share, 0, 'good over recorded, as a percentage')} percent were in good repair, and about {calc(100 * heavy_share, 0, 'heavy_dmg over recorded, as a percentage')} percent badly damaged. The agency that built them ended its term in {year('brgm_end')}, and a new peat and mangrove agency got its head in {my('bpgmn_d')}.", 0.6),
    (f"In short: at the same dryness, peat had about {calc(per100, 0, 'pr2 × 100, rounded')} percent as many fire detections. What did it is still an open question.", 1.0),
])

s.chapter("after", "After the fire", screen=(
    "The study's land as a grid of squares; the 143 most-burned of 2015 and 2019 light up, then 2026's sparks fall, with a counter. One fire where the "
    "forest stood; regrowth year by year on a counter, a marker running along a sixty-year ruler; 10 to 15 percent of the old wood, the ruler run out to "
    "sixty years and more; a small line: the study's own recovery checks were set aside. A field of tiles of burned land: each burns once and cools, then "
    "about 28 percent flare again, one by one. In short card."), lines=[
    ("And does burned land recover? Slowly, by other researchers' measures, and the fire keeps returning to the same places.", 1.2),
    f"Picture the land as a grid of squares, each about {lit('28', 'the size of the study squares: a quarter of a degree, about 28 km')} kilometres across. Now mark the {n('repeat_cells')} squares that burned most in 2015 and 2019: about {calc(100 * s.f('repeat_cells') / s.f('land_cells'), 0, 'repeat_cells over land_cells, as a percentage')} percent of them.",
    (f"In 2026, {pct('repeat_share')} of the fire detections landed back in those same squares.", 0.6),
    f"Nine years after a single fire, one study found, regrowing peat swamp forest held only {n('woody_lo')} to {pct('woody_hi', unit='percent')} of its original wood. It put recovery at {n('woody_years')} years or more, and centuries after repeated fire.",
    (f"And burned land does burn again: of the land that burned in Indonesia from 2019 to 2024, about {pct('reburn_share')} burned more than once.", 0.6),   # (it now comes before the section's "In short": the picture rests, as before the others)
    ("In short: fire keeps coming back to the same places, and, by other researchers' measures, recovery takes decades.", 1.0),
])

s.chapter("close", "So, can the fires be stopped?", screen=(
    "The Earth from space again; the four questions come back on a board, each with its plain answer. Then the hopeful fact: the study's map, its squares "
    "that hold peat lit; how often they were past the dryness mark, 2015's bar copied twice onto 2026's row; the fire detections there about level; one "
    "year against one year among the fifteen seasons; what made the difference: still open. Then what the record can miss. Then a province card; the "
    "next-day fire-risk map wiping in over the islands, the next day's fires falling on it; air traced back from Singapore, and the seven cities. The "
    "address. End card with the as-of line and credits."), lines=[
    ("So, can the fires be stopped? Not so far.", 0.9),
    f"Why is the air smoky again? A strong El Niño dried the peat, and peat holds {pnum('peat_det_lo')} to {pct('peat_det_hi')} of the fire detections.",
    "Didn't they fix this after 2015? Not fixed: 2026 had the most fire detections since then.",
    "Can't anyone see it coming? The dry year, yes. Which week a province's fires will take off, not yet.",
    ("Who is burning? Satellites cannot say. They show where, not who.", 2.4),
    ("One hopeful fact: in 2026 the land that holds peat passed the dryness mark nearly twice as often as in 2015, and had about the same number of fire detections. One year against one year, so what made the difference is still open.", 0.6),
    (f"What the record can miss: small fires, and fires under thick cloud, smoke or underground. The 2026 season is counted to {ymd('as_of')}, and Papua is not in this study.", 0.6),
    (f"On the website, find your own province: its fire seasons since 2012, and the rewetting recorded there. Replay a next-day fire-risk map of past seasons, and trace where the smoke over {word('cities')} cities came from.", 1.0),
    (s.url_spoken + ".", 2.4),
])

s.done()
