"""Is public transport winning in Greater Jakarta? The transport study's first video, story first and led by animation (the
style of the GDP pilot, which the owner called "very good" on 26 November 2026). The direction is direction/DIRECTION.md.

The owner approved these 81 lines word for word on 30 November 2026 ("approve all"; direction/APPROVED-2026-11-30.md). All 81
are NEW. The words are fixed: the check at the end of this file stops the build if any line differs from the approved record
(close.8 is the spoken form of the address, as it was approved).

Every figure is read from figures.json, which make_figures.py reads from the study's records (cases/transport/web/src/data/
revamp/*.json and the verified facts in its context.json). The wordings the narration states ("few", "most", "only a little
more", "more than twice", "nearly all") are asserted against the same records below; so are the checks' outcomes it names.

Word rules for this case (the plan, the page's review, the owner):
- The failed models are named wherever their figures are used (time, cost, the jam hours); no line tells a viewer what their
  own trip would take or cost (the owner's rule: no "your trip" finder).
- Air: no causal verb. "Lower on Sundays", "cannot single out traffic", "the one test built to single out traffic failed".
- The short answers the page's review took away do not come back: "alike", "61% have no bus or train" without its 1.5 km
  walk, the jams' rupiah as cash, "at most 2.6%", "traffic drives NO2", the KRL on-time line, "about 63%".
- Measured, never judged: no line calls a service, an agency or a programme good or bad. "Video", never "film". Percent,
  never fractions. Spoken forms: "N O two" (shown NO2), "PM 2.5" as approved, "openstudy dot i d slash transport".

Numbers said as words without a figure helper, each backed by a claim below: "five tests", "Two of the five", "two light-rail
lines", "third test", "one and a half times", "more than twice", "six in the evening", "seven in the morning", "two
monitors", "once a day", "every year since".
"""
import re

import story as _story
from story import Script, plain

s = Script(__file__)
s.pace(lead=2.8, tail=1.2)          # the GDP and forest remakes' breath (room for the chapter's picture to come up)
s.length(772, 892)                  # 13:00 and 15:00 with the 8 s opening: past 15:00 the owner decides the cuts (decision 9)
about, n, pct, lit, word, year, text, f = s.about, s.n, s.pct, s.lit, s.word, s.year, s.text, s.f
line = s.line

# the screen shows NO2 where the voice says "N O two" (DIRECTION.md section 2); the kit merges only the address, so the
# subtitles' shown words get this one pair too (the spoken words, narration.json and the voice are untouched)
_SHOWS = [("N O two", "NO2")]
_sw, _sh = _story.shown_words, _story.shown
_story.shown_words = lambda words, shows: _sw(words, list(shows) + _SHOWS)
_story.shown = lambda text_, shows: _sh(text_, list(shows) + _SHOWS)


def mark(fid, txt):
    """A number worked out from a figure (rounded or reworded for the ear), marked as read, never typed."""
    f(fid)
    return s._mark(txt)


def mil(fid):
    """'4.4 million': millions to one decimal, said without 'about' (as approved)."""
    return mark(fid, f"{f(fid) / 1e6:.1f} million")


def num(fid, digits=0, about_=False):
    """A share said as a bare number, its 'percent' already said in the same sentence: '60', 'about 45'."""
    v = f(fid)
    t = f"{v:.{digits}f}"
    return mark(fid, ("about " if about_ and abs(float(t) - v) > 1e-9 else "") + t)


def P(fid, digits=0, ab=False, cap=False, unit="percent"):
    return pct(fid, digits, about=ab, cap=cap, unit=unit)


def has(fid, *words):
    return all(w in str(f(fid)) for w in words)


def sv(fid, d=1):
    """A figure's value for the On screen notes (plain text, no marks)."""
    v = f(fid)
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    return f"{v:,.{d}f}" if isinstance(v, float) else f"{v:,}"


# ── the outcomes the narration states, checked against the records ──
for cid, verdict in (("T-3", "pass"), ("T-5", "fail"), ("T-6", "fail"), ("T-9", "pass"), ("T-10", "fail"), ("T-11", "pass")):
    s.expect(cid, verdict)
s.claim(s.title == f("title"), "the video's title is no longer the study's question")
s.claim(f("n_tests") == 5, "the study no longer sets five tests of winning")
s.claim(f("w1_wording") == "more riders than before the pandemic", "W-1's wording changed (riders.1: yes)")
s.claim(f("w2_wording") == "behind the path to 60%" and f("target_pct") == 60, "W-2's wording or the target changed (share.1: no)")
s.claim(f("w3_wording") == f("w3b_wording") == "few people", "W-3's wording changed (reach.1: few people)")
s.claim(f("w4_wording") == "not competitive on time", "W-4's wording changed (time.1: no)")
s.claim(f("w5_wording") == "competitive on cost for some trips", "W-5's wording changed (cost.1: for some trips)")

# ── wording the lines rest on ──
# the question
s.claim(f("w4_pct") < 20, "few buses and trains no longer keep up (hook.8)")
s.claim(f("w4_fastest") >= 20 and "for some trips" in f("w4_fastest_wording"), "with the fastest way the answer no longer becomes 'for some trips' (time.6)")
s.claim(f("w5_twice") < 20 and f("w5_twice_wording").startswith("not"), "with time at twice the price the cost answer is no longer 'no' (cost.5)")
s.claim(f("no2_sun") < 1 and f("pm_lo") < 1 < f("pm_hi"), "on Sundays NO2 is no longer lower, or fine dust no longer shows no clear change (hook.9)")
# one morning
s.claim(f("survey") == f"October {f('survey_year')}", "the commuter survey's date changed")
s.claim(f("leave_b6") + f("leave_6_7") == round(f("before7_pct") / 100 * f("mode_total")) or
        abs((f("leave_b6") + f("leave_6_7")) / f("mode_total") * 100 - f("before7_pct")) < 0.01, "the share before seven no longer adds up")
s.claim(f("moto_2019_largest") == "motorbike" and f("moto_2019_pct") > 50 and "2019" in s.figs["moto_2019_pct"]["source"],
        "the motorbike is no longer what most commuters rode in 2019, BPS's last count that set it apart (commute.7)")
s.claim(f("mode_private") + f("mode_public") + f("mode_active") + f("mode_other") == f("mode_total"), "Table 27 no longer adds up")
TWO = lit("Two", "the plan's two tests set against a motorbike: W-4 (time) and W-5 (cost)")
# riders
s.claim(f("n_systems") == 6 and sum(1 for k in s.figs if re.fullmatch(r"b_lrt_\w+_2025", k)) == 2, "the six systems, or the two light-rail lines, changed")
s.claim(f("tj_share_of_rise") > 50 and f("krl_more_pct") < 5, "TransJakarta no longer carries most of the rise, or the KRL is no longer 'only a little more'")
s.claim(abs(f("b2025") / f("b2019") - f("w1_ratio")) < 1e-4, "the boardings no longer give W-1's ratio")
# the share
s.claim(f("target_year") == 2029 and f("share_latest_year") == 2025, "the target's year or the latest year changed")
s.claim(abs(f("share_2019") + (f("target_pct") - f("share_2019")) * (f("share_latest_year") - 2019) / (f("target_year") - 2019) - f("share_path")) < 0.01,
        "the path is no longer equal yearly steps from 2019 to 60% at the end of 2029")
s.claim(f("agency_target_2025") < f("target_pct") and f("agency_real_2025") >= f("agency_target_2025") and f("agency_real_2025") == f("share_latest"),
        "the agency's own 2025 target is no longer lower and met")
s.claim(f("n_kinds") == 12, "the share no longer counts twelve kinds of transport")
s.claim(f("far_rank") == 3, "'too far' is no longer one of the reasons commuters give (the third most given)")
# a stop within a walk
s.claim(f("walk_m") == 500 and f("headway_min") == 10, "the test's walk or its frequency changed")
s.claim(abs(f("tj_cover_study") - f("tj_cover_agency")) <= 5 and f("T-3") == "pass", "the study's count no longer agrees with the agency's 92.4%")
# speed and cost
s.claim(f("w4_k") == 1.5 and f("max_walk_km") == 1.5 and f("ojek_max_km") == 3.0, "the 1.5 times, the 1.5 km walk or the 3 km ojek ride changed")
s.claim(2 < f("w4_p50") < 3, "where it finds a trip, the bus or train no longer typically takes more than twice the motorbike's time")
s.claim(f("t5_model_lt30") < f("t5_bps_lt30"), "the time model no longer has too few short trips")
s.claim(f("w5_free_parking") < 20 < f("w5_pct") < 50, "with free parking the answer is no longer 'no', or 'for some trips' changed")
s.claim(f("t6_model_lt10k") < f("t6_bps_lt10k"), "the cost model no longer has too few cheap commutes")
# the jams
YT = lit(re.search(r"^(\d{4}) data", f("tt_edition")).group(1), "the year inside TomTom's edition (tt_edition)")
s.claim(f("tt_pm_hour") == "18" and f("tt_pm") > 100, "six in the evening is no longer more than twice as long (jams.2)")
s.claim(f("jam_rp_time") / f("jam_rp") > 0.85 and f("jam_rp_fuel") < f("jam_rp_time"), "the jams' cost is no longer nearly all time")
s.claim(abs(f("jam_hours") * 60 / f("working_days") - f("jam_min_day")) < 0.01, "the minutes a day no longer follow from the hours")
# the air
s.claim(f("no2_y0") == 2019 and f("no2_y1") == 2026 and f("no2_sundays") > 100, "the Sunday comparison's years changed")
s.claim(f("t10_ctl_ok") is False, "the Lebaran test no longer failed on its control box (the gas fell over the plants too)")
# the close
SER = [f(f"share_y{y}") for y in range(2020, 2026)]
s.claim(all(b > a for a, b in zip(SER, SER[1:])) and f("share_y2024") > f("share_y2019") > f("share_y2023"),
        "the share no longer rose every year since 2020, or 2024 is no longer the year it passed 2019")

s.chapter("hook", "The question", screen=(
    "Greater Jakarta in 3D relief before dawn; a frosted search box over it, the title question typing in, three more "
    "dropping in as suggestions (a motorbike's and a bus's lights pull out; a fare gate's coin and a fuel pump; red tail "
    f"lights and a clock). The thirteen tiles named; lines of light between them, the widest {sv('largest_from')} to "
    f"{sv('largest_to')}; '{mil('commuters')} commuters a day · BPS, {sv('survey_year')}'. The camera dives to the road: a "
    "hundred houses, the towers, the gantry of five dark lamps named one by one, 'set before measuring'. Three glimpses: a "
    "station, beads at the gates, a staircase of light; the hundred set off, a handful of bus and train lights arrive; a "
    "Sunday road, a veil and motes over the skyline. The search box returns with the five lamps under it; a pin on one tile."), lines=[
    "Is public transport winning in Greater Jakarta?",
    "Is the bus or train as fast as a motorbike?",
    "Is it cheaper?",
    line("How much of a year do the jams take?", hold=0.6),
    # the premise, the five tests, then three teasers that hold back the key part, then the promise
    (f"Greater Jakarta is Jakarta and the cities and districts around it. Every day, {mil('commuters')} people there cross "
     "into another city or district for work or school."),
    (f"This study set {word('n_tests')} tests of winning before measuring any: riders, the share of trips, a stop within a "
     "walk, speed and cost."),
    line("Trains and buses carry more riders than before the pandemic. The government's target asks for more, and there the "
         "answer changes.", tease="share"),
    line("The study's model timed the same commutes by motorbike and by bus or train, with an ojek to the station where that "
         "paid. Few buses and trains kept up.", tease="race"),
    line("And on Sundays, when traffic thins, one pollutant over Jakarta is lower. Another shows no clear change.", tease="air"),
    line(f"By the end, you will have an answer on each of the {word('n_tests')}, and a place to look up your own city's commute.",
         hold=0.8, tease="promise"),
])

s.chapter("commute", "One morning", screen=(
    f"Dawn over the relief map, a clock at 5:00; a plaque 'BPS · Statistics Indonesia · commuter survey, {sv('survey')}'. "
    "One light crosses from Depok into South Jakarta, the boundary glowing; a light inside one tile stays dim, 'not "
    "counted'; Bogor city and Bogor regency light, 'regency: a district at the same level as a city'. The clock runs to "
    f"7:00, the lights stream in, a ring fills to {sv('before7_pct', 0)}%; 'into Jakarta from the cities and regencies "
    f"around it: {sv('into_jakarta', 0)}'; BO · DE · TA · BEK. On the road the hundred houses' doors open: 79 amber "
    "motorbikes and cars, 20 teal buses, a train, taxis and ojek with an app pin, 1 grey bicycle. The hundred from above "
    f"in ten rows for the 'In short'. One motorbike to the front: '2019: motorbike {sv('moto_2019_pct', 0)}%, car "
    f"{sv('car_2019_pct', 0)}%'. Credit: BPS."), lines=[
    f"First, the morning itself. In {year('survey_year')}, BPS, Statistics Indonesia, asked commuters when they leave home and how they travel.",
    ("A commuter, in that survey, is someone who crosses into another city or regency every day for work or school. A "
     "regency is a district at the same level as a city."),
    f"By seven in the morning, {P('before7_pct', ab=True)} have already left home.",
    f"And how do they travel? {P('private_pct')} ride their own motorbike or drive their own car.",
    f"{P('public_pct', ab=True, cap=True)} use public transport, a count in which BPS includes taxis and ojek, the motorbike taxi.",
    line(f"In short: {mil('commuters')} people cross into another city or regency every day. {P('private_pct')} of them go "
         "on their own motorbike or in their own car.", hold=0.8),
    (f"{TWO} of the {word('n_tests')} tests set the bus and train against a motorbike, the vehicle most commuters rode when "
     "BPS last counted it apart, in 2019. But the first test is riders."),
])

s.chapter("riders", "Riders", screen=(
    "The station beside the road: six bays, each with a gate. A bead of light passes a gate onto a bus (1), then onto a "
    "train (2): 'one trip, two boardings'. The six pull in, each on its name (KRL, TransJakarta, MRT, LRT Jakarta, LRT "
    f"Jabodebek, the airport train), with 'opened {sv('mrt_opened')}', '{sv('lrtj_opened')}', '{sv('lrtb_opened')}'. Glass "
    f"columns for 2019 and lit 3D bars for 2025 slide into two: {sv('b2019', 0)} and {sv('b2025', 0)} boardings, '+"
    f"{sv('w1_more_pct', 0)}%'. The rise comes apart: TransJakarta {sv('tj_share_of_rise', 0)}%, the KRL '+"
    f"{sv('krl_more_pct', 1)}%'. The first lamp lights teal. The camera lifts to a staircase of light, its far platform "
    "'60%'."), lines=[
    "Are more people riding trains and buses than before the pandemic? Yes.",
    "The count is of boardings. A boarding is one person getting on one train or bus, so a trip with a change counts twice.",
    (f"{word('n_systems', cap=True)} systems are counted. The KRL, the electric commuter train. TransJakarta, the city's bus "
     "company. The MRT, Jakarta's metro. Two light-rail lines, called LRT. And the airport train."),
    f"In 2025, the {word('n_systems')} counted {P('w1_more_pct')} more boardings than in 2019, the last year before the pandemic.",
    "Most of the rise came on TransJakarta. The KRL carried only a little more than in 2019.",
    line(f"In short: yes. The {word('n_systems')} systems counted {P('w1_more_pct')} more boardings in 2025 than in 2019, most "
         "of the rise on TransJakarta.", hold=0.8),
    "More riders is one test. The government's target asks more.",
])

s.chapter("share", "The share of trips", screen=(
    "A staircase of ten yearly steps along the road, 2019 to 2029, up to a platform where 60 of a hundred parking bays fill "
    f"with teal buses and trains. Lit 3D bars for each year of Jakarta's share ({sv('share_y2019')}% in 2019, "
    f"{sv('share_y2020')}% in 2020, ... {sv('share_latest', 2)}% in 2025); a light walks up the steps to {sv('share_path')}% "
    f"at 2025, a glass column down to the bar, the gap glowing. A thin line under the bar's top: 'the agency's 2025 target: "
    f"{sv('agency_target_2025', 2)}%', turning teal, 'met'. The bar opens into Jakarta's hundred trips: 24 lit, twelve small "
    "models pass; 12 pulse teal. The second lamp lights amber. A dotted walk from a door stops short of a far stop."), lines=[
    line("Is public transport's share of trips on track for the target? No.", pays="share"),
    (f"The target comes from the government's transport master plan for Greater Jakarta. By the end of {year('target_year')}, "
     f"public transport should carry {P('target_pct')} of the region's trips."),
    (f"Jakarta's transport agency counts that share each year, for trips inside Jakarta. In {year('share_latest_year')}, it "
     f"was {P('share_latest', 1)}."),
    (f"To reach {P('target_pct')} in equal steps each year from 2019, the share would stand at {P('share_path', ab=True)} by "
     f"{year('share_latest_year')}."),
    (f"That {P('target_pct')} is the region's target. The agency's own target for {year('share_latest_year')} was lower, and "
     "by its count, it met it."),
    f"And what does the share count? {word('n_kinds', cap=True)} kinds of transport, among them online ojek, ride-hailing cars and taxis.",
    f"Trains and TransJakarta alone carry {P('sched_share', ab=True, unit='fraction')} of the trips inside Jakarta, by the same count.",
    line(f"In short: no. Jakarta's share is {P('share_latest', 1)}, where equal steps to {num('target_pct')} would be at "
         f"{num('share_path', about_=True)}, though it met the agency's own target for the year.", hold=0.8),
    "One reason commuters give for not switching is that the stop is too far. That is the third test.",
])

s.chapter("reach", "A stop within a walk", screen=(
    "The relief map: stops as points of light, dense in Jakarta, sparse outside it. One stop: buses every ten minutes or "
    f"less; paths of light along the streets to {sv('walk_m')} m. A hundred houses on Jakarta's tiles, 24 lit "
    f"({sv('reach_jkt', 2)}%); over Bodetabek a hundred, 1 lit ({sv('reach_bdt')}%). Mikrotrans stops as open rings "
    f"({sv('mikro_stops')} of {sv('tj_stops')}); a dashed outline over Jakarta's bar, 'a minimum'. Local buses and angkot in grey "
    f"outline. Every TransJakarta stop lights: 92 of a hundred houses; plaques {sv('tj_cover_agency')}% and the study's "
    f"{sv('tj_cover_study')}%. The third lamp lights amber."), lines=[
    "Can people walk to a bus or train that comes often? Few people can.",
    (f"The test counts residents within a {n('walk_m')} metre walk of a frequent stop. That is a station or bus stop where one "
     f"line or route comes at least every {word('headway_min')} minutes in the morning peak."),
    f"In Jakarta, that is {P('reach_jkt', 1)} of residents. In Bodetabek, the cities and regencies around it, {P('reach_bdt', 1)}.",
    ("Jakarta's figure is a minimum. The timetable of Mikrotrans, TransJakarta's neighbourhood minibuses, gives no real "
     "frequency, so none of their stops could be counted."),
    ("Outside Jakarta, the count has only the trains and TransJakarta. The surrounding cities' own buses are not in it, nor "
     "are angkot, the shared minibuses."),
    (f"A stop of any kind is another matter. Jakarta's transport agency says {P('tj_cover_agency', 1)} of residents live "
     f"within {n('walk_m')} metres of a TransJakarta stop, and the study's own count agrees."),
    line(f"In short: few people. A frequent stop is within a {n('walk_m')} metre walk for {P('reach_jkt', 1)} of residents in "
         f"Jakarta and {P('reach_bdt', 1)} in Bodetabek.", hold=0.8),
    "Living near a frequent stop is one thing. Getting to work as fast as on a motorbike is another.",
])

s.chapter("time", "As fast as a motorbike?", screen=(
    "The road from above, a plaque 'the study's model'. One trip on two lanes: a motorbike door to door; a bead walking, "
    f"waiting, riding a bus, changing to a train, walking: 'door to door'. All hundred set off twice; at '1.5×' "
    f"{sv('w4_pct', 0)} buses and trains are in. Thirty-nine houses stay inside dashed rings that touch no stop, "
    f"'{sv('max_walk_km')} km on foot or {sv('ojek_max_km')} km by ojek'; an angkot in grey outline, 'not in the model', and four lit "
    "local buses, 'in the model'. The dial runs on: 26 by 2×, 54 by 3×, 7 after; an ojek and a coin at a stop, then the same race "
    f"with an ojek whenever it is faster, {sv('w4_fastest', 0)} lit at the line. Two rows of lit bars, model and survey, 'under 30 minutes': {sv('t5_model_lt30')}% against "
    f"{sv('t5_bps_lt30')}%; a frosted ring, 'rough'. The fourth lamp lights amber inside the ring."), lines=[
    "Is the bus or train as fast as a motorbike? No, by the study's model.",
    ("The model times each commuter trip twice, by motorbike and by bus or train. It times them door to door: the whole trip, "
     "with the way to the stop, the wait and the changes."),
    f"On {P('w4_pct', ab=True)} of the trips, the bus or train takes at most one and a half times as long as the motorbike.",
    (f"For {P('w4_noroute')}, the model finds no bus or train within reach: a walk of {n('max_walk_km', 1)} kilometres, or an "
     f"ojek ride of {n('ojek_max_km')}."),
    line("That is a limit of the model, not of the network. It has no angkot, and outside Jakarta only "
         f"{word('n_bus_services')} local bus services, the ones OpenStreetMap maps.", pays="race"),
    ("Where the model does find a trip, the bus or train typically takes more than twice the motorbike's time. It takes an ojek "
     f"to the stop only where the time saved is worth the fare. If it took one whenever that was faster, {P('w4_fastest')} of trips "
     "would pass, and the answer would become: for some trips."),
    ("And the model failed its own test: set against what commuters told BPS, it has too few short trips. So its answers are "
     "rough, and they are no one's own trip."),
    line(f"In short: no, by a model that failed its test. {P('w4_pct', ab=True, cap=True)} of trips come within one and a half "
         f"times the motorbike's time. For {P('w4_noroute')}, the model finds no bus or train within reach.", hold=0.8),
])

s.chapter("cost", "Cheaper?", screen=(
    "At the towers a fare gate, a fuel pump and a parking gate. Two trays fill with coins: a day's fares; a day's fuel and "
    f"parking. The hundred trips as a block: 27 lit teal, the 39 dark and hatched, 'counted as not cheaper'. The 39 slide "
    f"away; of 61, 27 lit, a lit bar '{sv('w5_routable_pct', 0)}%'. The parking gate: 'Rp {sv('parking_rp')} a day in the "
    f"model', then free parking: lit trips go dark to 11 ({sv('w5_free_parking')}%); an hour at twice the price, "
    f"to {sv('w5_twice', 0)}. Lit bars, model and survey: 'under "
    f"Rp 10,000 a day: {sv('t6_model_lt10k', 0)}% against {sv('t6_bps_lt10k', 0)}%'; the frosted ring. The fifth lamp lights "
    "half teal inside the ring. Motorbikes, cars and buses merge onto one road, brake lights on."), lines=[
    "Is the bus or train cheaper? For some trips.",
    "The same model sets a day's fares by bus or train, and any ojek to the stop, against a day's fuel and parking for a motorbike.",
    (f"Over all the trips, the bus or train costs no more on {P('w5_pct', ab=True)}. But every trip with no bus or train in "
     "the model counts as not cheaper."),
    f"Where the model does find a bus or train, it costs no more on {P('w5_routable_pct', ab=True)} of trips.",
    ("The answer turns on parking, and on the ojek. In the model, the motorbike pays to park at work. With free parking, the bus "
     "or train costs no more on far fewer trips, and the answer becomes no. It also becomes no if commuters put twice the price "
     "on their time, and so ride an ojek more often."),
    "This model failed its test too: set against what commuters told BPS, it has too few cheap commutes.",
    line(f"In short: for some trips, by a model that failed its test. The bus or train costs no more on {P('w5_pct', ab=True)} "
         f"of all trips, and on {P('w5_routable_pct', ab=True)} where the model finds one.", hold=0.8),
    "Motorbikes, cars and buses all share the same roads. So how bad are the jams?",
])

s.chapter("jams", "The jams", screen=(
    f"Two copies of the road: on the full one the same car arrives when the clock has run {sv('tt_center', 0)}% further; "
    f"'TomTom Traffic Index 2025 · city-centre zone'. Dusk: a week of hourly columns, weekdays at 6 pm towering amber; "
    f"'{sv('tt_pm_kmh')} km/h'. One motorbike: 250 tiles of working days lift slices into a column of hours, "
    f"'about 100 hours a year', 'by car: {sv('jam_hours_car', 0)}'. A clock wedge of {sv('jam_min_day', 0)} minutes. Two stacks: "
    f"glass 'time, valued at the minimum wage: Rp {f('jam_rp_time') / 1e6:.1f} million a year', solid 'fuel burned in queues: Rp "
    f"{f('jam_rp_fuel') / 1e6:.1f} million'. A frosted ring, 'rough'. Exhaust rising into the dusk."), lines=[
    (f"In the centre of Jakarta, a trip takes {P('tt_center', ab=True)} longer than it would on empty roads. That is the "
     f"{YT} average from TomTom, the navigation company."),
    "At six in the evening on a weekday, it takes more than twice as long.",
    (f"What does that take from a commuter? By the study's model, {about('jam_hours', 1)} hours a year for one who rides a "
     "motorbike to another city or regency."),
    f"That is {about('jam_min_day', 2)} minutes every working day.",
    ("Put a price on it, and nearly all of the cost is time, not money paid out. The fuel burned in queues is the small "
     "part."),
    "These hours come from the same model whose door-to-door times failed their test. So they are rough too.",
    line(f"In short: in the centre, a trip takes {P('tt_center', ab=True)} longer than on empty roads. By a rough model, the "
         f"jams take {about('jam_hours', 1)} hours a year from a commuter on a motorbike.", hold=0.8),
    "Traffic costs time and money. It also puts exhaust into the air.",
])

s.chapter("air", "The air", screen=(
    "Above the skyline a veil of gas and a drift of fine motes. Orbit: the real Earth, Java below; Sentinel-5P passes, its "
    "swath over western Java, the veil over Jakarta inside it: 'NO2: nitrogen dioxide, from burning fuel'. A weekday and a "
    f"Sunday: two lit bars, 'Sunday: {sv('no2_sun_pct', 0)}% lower' ({sv('no2_sundays')} Sundays). West along the coast to "
    f"Suralaya and Cilegon: their own veil, '{sv('no2_ctl_pct', 0)}% lower'. Lebaran: headlights stream out, both veils thin, "
    "the test card lights amber, 'failed'. A roof monitor, 'US Embassy · two monitors', 'PM2.5: fine dust': a bar inside a "
    f"wide glass bracket ({sv('pm_lo', 3)} to {sv('pm_hi', 3)}). Motes drift in from outside the city; 'ITB, 2026: "
    f"{sv('itb_pct')}%'. Credit: Contains modified Copernicus Sentinel data."), lines=[
    line("Does the air change when traffic thins? For one gas, yes. For fine dust, not clearly.", pays="air"),
    ("The gas is nitrogen dioxide, N O two, from burning fuel. The European satellite Sentinel-5P measures it over Jakarta "
     "once a day."),
    (f"On Sundays, from {year('no2_y0')} to {year('no2_y1')}, it was {P('no2_sun_pct')} lower over Jakarta than on a midweek "
     "day with the same weather."),
    (f"But it was also {P('no2_ctl_pct')} lower over the power plants and industry west of Jakarta, where the gas does not "
     "come from Jakarta's traffic. So a Sunday cannot single out traffic."),
    ("One test was built to do that: Lebaran, the holiday at the end of Ramadan, when millions leave and the roads empty. It "
     "failed: the gas fell over the plants too."),
    (f"Fine dust, the particles called PM {lit('2.5', 'the name of the particles (PM2.5), not a measurement')}, is measured on "
     "the ground, at the US Embassy's two monitors. On Sundays, it showed no clear change."),
    "Fine dust has more sources than traffic, and many of them are outside the city.",
    line(f"In short: on Sundays, nitrogen dioxide is {P('no2_sun_pct')} lower over Jakarta and fine dust shows no clear change. "
         "The one test built to single out traffic failed.", hold=0.8),
])

s.chapter("close", "The answer", screen=(
    "The map at dawn and the search box with the title question. The road and its gantry: the five lamps light one by one "
    "with the voice: teal, amber, amber, amber, half teal; the frosted rings on speed and cost pulse. The hundred together; "
    "a dotted trip fades before it arrives, 'no single trip'. The good news: TransJakarta buses pull in, a glass column "
    f"'2019: {f('b_transjakarta_2019') / 1e6:.0f} million boardings', a lit bar '2025: {f('b_transjakarta_2025') / 1e6:.0f} "
    f"million', '+{sv('tj_more_pct', 0)}% · {f('tj_more_n') / 1e6:.0f} million more'. The yearly share bars rise through the "
    "2019 line at 2024. The relief map: a pin hops between three cities, 'when they leave · how far · by what'. End card: "
    "openstudy.id/transport, 'Made <month year> · data January 2006 to October 2026', the credits with \"Layanan ini "
    "menggunakan API Badan Pusat Statistik (BPS)\". Held 6 s."), lines=[
    "So, is public transport winning in Greater Jakarta?",
    line("On riders, yes. On its share of trips, on stops within a walk and on speed, no. On cost, for some trips.", pays="promise"),
    "The answers on speed and on cost come from models that failed their tests, so they are rough.",
    ("What this cannot tell you: which is faster or cheaper for any one person's trip. The models leave out angkot, and "
     f"outside Jakarta they have only {word('n_bus_services')} local bus services."),
    # the hopeful fact, from the study's own records (the page's "What is moving the right way")
    (f"Still, there is good news. TransJakarta counted {P('tj_more_pct', ab=True)} more boardings in 2025 than in 2019: "
     f"{about('tj_more_n', 2)} more."),
    "And Jakarta's share of trips by public transport has risen every year since 2020. In 2024, it passed its level of 2019.",
    "On the site, look up your own city's commute: when people leave, how far they go, and by what.",
    line(f"{s.url_spoken}.", hold=3.0),
])

# ── what no line may say (the plan, the page's review, the owner) ──
ALL = [(cid, plain(str(t))) for cid, _t, items, _sc in s.chapters for t in items]
SAID = " ".join(t for _c, t in ALL)
CAUSAL = re.compile(r"\b(caus\w*|drives?|driven|because of traffic|due to traffic|blame\w*)\b", re.I)
for cid, t in ALL:
    s.claim("film" not in t.lower(), f"{cid}: say 'video', not 'film'")
    s.claim(not re.search(r"\b(we|our|us)\b", t), f"{cid}: first person")
    if cid == "air":
        s.claim(not CAUSAL.search(t), f"air: a causal word: {CAUSAL.search(t).group(0) if CAUSAL.search(t) else ''}")
for gone in ("alike", "2.6", "63 percent", "on time", "3.5 million", "rupiah"):
    s.claim(gone not in SAID, f"a short answer the page's review took away came back: '{gone}'")
s.claim(all("1.5 kilometre walk" in t for _c, t in ALL if "61 percent" in t), "'61 percent' said without its 1.5 kilometre walk")
YOU = [t for _c, t in ALL if re.search(r"\byou(r)?\b", t, re.I)]
s.claim(len(YOU) == 3 and not any("your trip" in t.lower() or "your own trip" in t.lower() for t in YOU),
        "a line tells a viewer about their own trip, or 'you' is used beyond the promise, the limits and the look-up")

# ── rests for the pictures (holds only, no word changes): 0.5 s after every line that has no hold of its own, so with the
#    0.5 s gap there is about 1 s of rest before each change of picture (the owner's rule); the In-short lines keep their 0.8
#    (1.3 s of rest), hook.4 its 0.6, hook.10 its 0.8, close.8 its 3.0; the first three questions of the opening run on as they
#    are typed into the search box ──
NO_REST = {"hook.1", "hook.2", "hook.3"}
_rested = []
for _cid, _t, _items, _sc in s.chapters:
    for _k, _ln in enumerate(_items):
        _id = f"{_cid}.{_k + 1}"
        if _id in NO_REST or getattr(_ln, "hold", 0) > 0:
            continue
        _items[_k] = line(str(_ln), hold=0.5, tease=getattr(_ln, "tease", None), pays=getattr(_ln, "pays", None))
        _rested.append(_id)
s.claim(len(_rested) == 67, f"the rests no longer cover the 67 lines they were set for ({len(_rested)})")

# ── the words are the owner's (30 November 2026): every line must be its approved line, word for word ──
APPROVED = s.dir / "direction" / "APPROVED-2026-11-30.md"
approved, chapter_titles = {}, []
for row in APPROVED.read_text().splitlines():
    cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.startswith("| ") else []
    if len(cells) == 2 and cells[0] == "" and re.fullmatch(r"\*\*\d+\. .+\*\*", cells[1]):
        chapter_titles.append(cells[1].strip("*").split(". ", 1)[1])
    elif len(cells) == 2 and re.fullmatch(r"[a-z]+\.\d+", cells[0]):
        approved[cells[0]] = cells[1]
_ids = list(approved)
for row in (s.dir / "direction" / "APPROVED-2026-12-04.md").read_text().splitlines():   # the 13 lines changed after the fourth run
    cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.startswith("| ") else []
    if len(cells) == 2 and re.fullmatch(r"[a-z]+\.\d+", cells[0]):
        s.claim(cells[0] in approved, f"{cells[0]} is not a line of the 81")
        approved[cells[0]] = cells[1]
s.claim(list(approved) == _ids, "the changed lines are no longer lines of the 81")
said = {f"{cid}.{k}": plain(str(ln)) for cid, _t, items, _sc in s.chapters for k, ln in enumerate(items, 1)}
s.claim(len(approved) == 81 and [t for _c, t, _i, _s in s.chapters] == chapter_titles and list(said) == list(approved),
        "the chapters or the line ids are no longer the approved ten and eighty-one")
s.claim(said == approved, "a line differs from the approved words: " + "; ".join(
    f"{k}: {said.get(k)!r} against {approved.get(k)!r}" for k in sorted(set(said) | set(approved)) if said.get(k) != approved.get(k)))

s.done()
