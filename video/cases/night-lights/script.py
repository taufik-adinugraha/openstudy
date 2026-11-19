"""Is your night getting brighter? The night-lights video, third build, on the electric-car video's rules (the owner,
2026-11-06: "let's rebuild the night light case"): each section asks its question, gives the plain answer first, then the
reason; "that means" after a number, in daily terms; a ratio is built in steps a picture can follow; every section ends on
a plain "In short"; pauses left in. The owner's eight questions of 2026-10-17 and the case's records are the same as the
second build (video/cases/nightlights), whose figure pack this video reads (make_figures.py).

Word rules (the case's own, from its page and spec):
- "where no light is seen", never "in the dark", for the people count: dark from space is not the same as no electricity;
- brighter is not the same as richer (C-R4 and G-A2 failed); light shows where the economy is (G-A1), not how fast it grows;
- the count of people where no light is seen depends on the population map (C-R3 failed), so the other maps are said;
- "about 6 percent a year", never "nearly doubled" (the end of the trend jumps with July 2026's clear skies);
- health: a link, not proof; no ranking of places, no judging anyone's standard of living.
Left out on purpose, as in the second build: Ramadan, the trip home, light at sea beyond the lamp-fishing boats.
"""
import math
import re

from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.0, gap=0.5)
s.length(780, 892)                 # the cap is 15:00 with the 8-second opening (the owner, 2026-10-27): 892 s here
n, pct, about, word, year, text, lit = s.n, s.pct, s.about, s.word, s.year, s.text, s.lit

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def month(fid):
    """'January 2018' from a figure held as '2018-01'."""
    return s._mark(f"{MONTHS[int(str(s.f(fid))[5:7]) - 1]} {str(s.f(fid))[:4]}")


def yr(fid):
    """The year inside a date held as words ('13 July 2024'), read from the figure, not typed."""
    m = re.search(r"\b(?:19|20)\d\d\b", str(s.f(fid)))
    assert m, f"{fid} holds no year"
    return lit(m.group(0), f"the year inside the figure {fid}")


def span(fid):
    """'2017 to 2019' from a figure held as '2017-2019'."""
    a, b = str(s.f(fid)).split("-")
    return lit(f"{a} to {b}", f"the years the figure {fid} holds")


def inside(fid, rx):
    """A number inside a figure that is words, read from the figure itself and only marked by lit."""
    m = re.search(rx, str(s.f(fid)))
    assert m, f"{fid} no longer matches {rx}"
    return lit(m.group(1), f"read from the figure {fid}, not typed")


def has(fid, *words):
    return all(w in str(s.f(fid)) for w in words)


# ── worked out from the pack's figures ──
growth = s.f("national_pct") / 100
double_years = round(math.log(2) / math.log(1 + growth))           # national_pct is a true percent a year since 6 November 2026 (6.39 = e^0.0619 - 1): ln 2 / ln 1.0639 = 11.2 years
java_pieces = round(s.f("java_land") * 100)                         # Java's land, of a hundred equal pieces (the real land base)
java_times = round(s.f("java_light_land") / s.f("java_land"))       # its light against its share of the land
up_pct = round(100 * s.f("growth_up"))                               # of the regencies seen clearly enough, the share that got brighter
see_pct = round(100 * (1 - s.f("mw_lost_last")))                    # who can still see the Milky Way from home, at least faintly

# ── the verdicts the narration states ──
s.expect("C-R2", "pass")          # the darkest provinces are where the survey finds homes without PLN
s.expect("C-R3", "fail")          # the count depends on the population map: the other maps are said
s.expect("C-R4", "fail")          # population growth does not explain the brightening
s.expect("C-R6", "pass")          # the sky map against astronomers' measurements at Timau and Bosscha
s.expect("C-R7", "pass")          # Bali goes dark on Nyepi while its neighbours do not
s.expect("G-A1", "pass")          # bigger economies shine brighter
s.expect("G-A2", "fail")          # growth in light does not track growth in the economy

# ── wording the lines rest on ──
s.claim(double_years == 11, "the light no longer doubles in about eleven years at its pace")
s.claim(up_pct == 88, "the regencies that got brighter are no longer about 88 percent")
s.claim(see_pct == 68, "those who can still see the Milky Way from home are no longer about 68 percent")
s.claim(round(s.f("java_times_land")) == java_times == 9, "Java's light against its share of the land is no longer about nine times")
s.claim(java_pieces == 7, "Java no longer fills about seven pieces of a hundred")
s.claim(s.f("r2_pop") < 0.01 and s.f("r2_gdp") < 0.1, "people or money now explain the brightening")
s.claim(s.f("lv_2025") > 0.5, "the size of the economy no longer explains most of the differences in brightness")
s.claim(has("stars_text", "500 nanometres", "white LEDs", "misses blue"), "the record no longer says the satellite misses the blue light of white LEDs")
s.claim(0.15 < s.f("dark_share") < 0.185, "no longer 'one in six' live where no light is seen")
s.claim("2024" in str(s.f("elec_asof")), "the official count is no longer the end of 2024's")
s.claim(has("kits_state", "no longer work"), "the solar kits are no longer thought mostly out of use")
s.claim(0.36 < s.f("java_dark_share") < 0.42, "Java no longer holds 'two in five' of the people where no light is seen")
s.claim(s.f("java_elec_min") > 99, "not every Java province now has nearly every home with power")
s.claim(0.75 < s.f("hl_dark") < 0.84, "no longer 'about eight in ten' in the highlands live where no light is seen")
s.claim(18 < s.f("hl_pln") < 23, "no longer 'one home in five' is on PLN in the highlands")
s.claim(all(22 < s.f(k) < 30 for k in ("low1_pct", "low2_pct", "low3_pct")), "the three regencies are no longer at 'about one home in four'")
s.claim(0.115 < s.f("dark_ghs") < 0.14 and 0.18 < s.f("dark_hrsl") < 0.22, "the other maps no longer give 'one in eight to one in five'")
s.claim(0.045 < s.f("flare_share") < 0.055, "gas flares are no longer about one unit of light in twenty")
s.claim(s.f("fastest_name") == "Halmahera Tengah", "Central Halmahera is no longer the fastest-brightening regency")
s.claim(s.f("boats_dark_moon") > 1000 and has("boats_text", "satellites counted"), "satellites no longer count over a thousand lit boats")
s.claim(0.29 < s.f("mw_lost_last") < 0.335 and 0.18 < s.f("mw_lost_first") < 0.22, "no longer one in five rising to nearly one in three")
s.claim(s.f("mw_lost_first") < s.f("atlas_no_mw") / 100, "the study's first-year count no longer starts a little below the atlas")
s.claim(0.23 < s.f("atlas_no_mw") / 100 < 0.27 and s.f("atlas_polluted") > 50, "the atlas no longer has 'a quarter' without the Milky Way, or no longer most under polluted skies")
s.claim(abs(s.f("timau_mag") - 22.0) < 0.15, "Timau is no longer 'nearly as dark as nature makes it' on the map")
s.claim(round(s.f("bosscha_times")) == 6, "Bosscha's sky is no longer about six times the natural sky on the study's map")
s.claim(s.f("bosscha_meter_lo") > s.f("bosscha_times"), "the observatory's own readings are no longer brighter than the study's map")
s.claim(s.f("r2_gdp_wo_ht") < 0.01, "without Central Halmahera, economic growth now explains more than almost none")
s.claim(s.f("halteng_gdp_times") > 10 and s.f("halteng_times") > 10, "Central Halmahera's economy and light no longer both soared (each over ten times its first year)")
s.claim(has("turtles_text", "avoid nesting on lit beaches", "hatchlings die when lights draw them away from the sea"), "the turtle wording changed")
s.claim(has("pollination_text", "Bernese Prealps", "street lamps") and abs((100 - s.f("pollination_pct")) / 100 - 3 / 8) < 0.02, "the pollination experiment changed, or 'three of every eight' no longer holds")
s.claim(has("health_text", "link, not proof", "holds less blue light"), "the health wording changed")
s.claim(has("lore", "Orion's belt", "began the farming year"), "the star lore no longer says Orion's belt began the farming year")
s.claim(has("national_rule", "no national rule"), "Indonesia now has a national rule")
s.claim(has("wj_text", "shielded", "searchlights are banned"), "West Java's rule no longer shields lamps and bans searchlights")
s.claim(has("searchlight_text", "one entertainment venue", "almost all of the data from the Bosscha Observatory's telescope"), "the searchlight wording changed")   # corrected record wording (19 Nov 2026); rules.3 still holds
s.claim(has("timau_text", "first test images") and has("timau_park_text", "Indonesia's first dark-sky", "still a plan"), "the Timau wording changed")
s.claim(has("slovenia_text", "none of their light upwards"), "Slovenia's rule no longer bans upward light")
s.claim(has("croatia_text", "3000 K") and has("france_rule", "3000 K", "by 1 a.m."), "France and Croatia no longer both cap colour temperature, or France's hour changed")
s.claim(has("chile_text", "whole country"), "Chile's standard no longer covers the whole country")
s.claim(s.f("darksky_sea") == 0, "a certified dark-sky place is now in Southeast Asia")
s.claim(s.f("nyepi_max") < 0.1 and s.f("nyepi_ctrl_min") > 0.5 and 1 - s.f("nyepi_max") > 0.9, "Bali no longer falls below a tenth on Nyepi, or a neighbour no longer stays lit")
s.claim(has("nyepi_text", "the power is not cut", "only street lights go off"), "the record no longer says the power stays on during Nyepi")   # corrected record (source audit, 19 Nov 2026): "Yet the power is not cut"
s.claim(0.4 < s.f("dark_within_100") < 0.5, "a truly dark sky within 100 km is no longer about 45 percent")
s.claim(s.f("insects_share") == "about a third", "the insect estimate is no longer about a third")
s.claim(s.f("jkt_dark_in") == "Pandeglang" and s.f("yog_dark_in") == "Situbondo", "the nearest dark skies moved")
BALI = {"Badung", "Bangli", "Buleleng", "Gianyar", "Jembrana", "Karangasem", "Klungkung", "Kota Denpasar", "Tabanan"}
MADURA = {"Bangkalan", "Pamekasan", "Sampang", "Sumenep"}
s.claim((BALI | MADURA) <= set(s.f("no_dark_names")), "Bali or Madura now has a truly dark sky")
s.claim(s.f("clearest_month") in ("June", "July", "August", "September"), "the clearest nights are no longer in the dry season")

s.chapter("hook", "The question", screen=(
    "A search box over Indonesia at night from orbit, the real Black Marble lights like embers: the first question types in "
    "as it's said, the others drop in as suggestions. Then the premise over the turning globe, and one glimpse per teaser: "
    "a village whose lights are too faint to show; a counter of light climbing beside a coin that does not move; the "
    "Milky Way over Rinjani dimming; Bali lit between its neighbours, the picture held back."), lines=[
    "Does everyone in Indonesia have electricity?",
    "Is Indonesia getting brighter because people are getting richer?",
    "Where can I still see the Milky Way?",          # viewers' questions in the search box: the first person is theirs
    ("What does Bali look like from space on Nyepi?", 0.5),
    ("All four come down to one thing: the light Indonesia sends up at night, photographed from space every night.", 0.5),
    s.line(f"About {pct('dark_share')} of Indonesians live where the satellite sees no light at all. Does that mean no electricity? Not always.", tease="dark", hold=0.5),
    s.line(f"Indonesia's nights have grown brighter since {year('first_month')}. Is money the reason? The study tested it.", tease="money", hold=0.5),
    s.line("The Milky Way is fading from the skies most Indonesians live under. Finding a truly dark sky can mean a long trip, and how long depends on where you live.", tease="trip", hold=0.5),
    s.line("And on Nyepi, Bali's day of silence, the satellite sees Bali do something its neighbours don't.", tease="nyepi", hold=0.5),
    ("By the end, each question gets a plain answer, and the reason.", 0.6),
])

s.chapter("seen", "Seen from space", screen=(
    "The camera comes down from the night globe to Indonesia. A real satellite crosses with its swath, and the lights come "
    "up under it; one boat light blinks in the Java Sea. Then Indonesia's land as a hundred equal pieces: seven fill as "
    "Java, and a hundred sparks of light fall, about sixty on those seven. In short card."), lines=[
    "First, how does the satellite see it? Every night, at about half past one, satellites pass over Indonesia and measure its lights.",
    "NASA cleans the measurements of moonlight and cloud, and turns them into maps called Black Marble.",
    f"Java glows almost from end to end. It is {pct('java_land', about=True)} of Indonesia's land.",
    (f"Yet {pct('java_light_land', about=True)} of the country's light comes from Java. That means it sends up about {word(java_times)} times the light its share of the land would suggest.", 0.6),
    ("In short: the satellite sees Indonesia's lights every night, and most of them are on Java.", 1.0),
])

s.chapter("brighter", "Getting brighter", screen=(
    "Indonesia in 3D relief at night, month by month from January 2018: regencies warm from amber to white as they "
    "brighten, a date ticks in the corner; a doubling ruler marks eleven years. Six regency tiles, five of them brightening. "
    "Then one board at full width, a dot for each regency or city seen clearly enough: first only how fast its light grew; the "
    "dots spread sideways by how fast their people grew, then by how fast their economy grew, and no slope appears either way "
    "(Central Halmahera named, its economy and its light as times their first year's); then the dots, joined by every other "
    "regency, regroup by the size of the economy against brightness, along a clear line, and go back. Beside the board, the "
    "share of the differences each explains, as a hundred squares. In short card."), lines=[
    "So is Indonesia getting brighter? Yes, in most places.",
    f"The study behind this video reads the Black Marble maps month by month, from {month('first_month')}. Since then, Indonesia's light at night has grown by {about('national_pct', sig=1)} percent a year on average.",
    (f"That means at this pace, the light doubles about every {word(double_years)} years.", 0.4),
    f"Indonesia has {n('regencies')} regencies and cities, the areas each province is divided into. In {n('growth_n')} of them, the satellite saw clearly enough to measure, and about {lit(str(up_pct), 'growth_up, rounded')} percent of those got brighter.",
    s.line("Is that because there are more people, or because the economy grew? For almost every regency, neither explains which ones brightened faster.", pays="money"),
    "The study compared the two, regency by regency. Population growth explains almost none of the differences in how fast the light grew.",
    "Economic growth explains almost none either. The exception is nickel: in Central Halmahera, the economy and the light both soared.",
    "Bigger economies do shine brighter: a regency's brightness roughly shows the size of its economy. But economies that grow faster do not brighten faster.",
    ("Why the light grew, the satellite can't say. It measures how much light goes up, not why.", 0.6),
    ("In short: brighter, yes, in most places. Which regencies brightened faster, neither more people nor faster economic growth explains, except where nickel came.", 1.0),
])

s.chapter("dark", "Dark from space", screen=(
    "The official figure, 99.83%, as a big number; a solar lamp kit beside it fades out. Then six houses, one of them dark, "
    "and the counter at about 48 million. On the map, cool dots where people live but no light is seen; Java's dim to grey "
    "as its power is said. Then the highlands of Papua in relief at night: the dark valleys, three regencies pinned with "
    "their figures. In short card."), lines=[
    f"Does everyone in Indonesia have electricity? Not quite. Officially, almost every home does: {n('elec_ratio', 2)} percent, at the end of {inside('elec_asof', r'end of (\d{4})')}.",
    f"That count includes {about('kit_households', sig=2)} homes, {pct('kit_pct', digits=2, unit='percent')}, given solar lamp kits from {span('kits_years')}, and the energy ministry says most of those kits no longer work.",
    f"From space, the picture is different. About {pct('dark_share')} of Indonesians, {about('dark_people')} people, live where no light is seen at night.",
    s.line("Does that mean no electricity? Not always. Dark from space is not the same as no electricity.", pays="dark"),
    f"About {pct('java_dark_share')} of these people live on Java, where nearly every home has power. Their lights are too faint, too few, or already off when the satellites pass at half past one.",
    f"Where the darkness is deepest, it does mean little or no power from the grid. In {text('hl_name')}, the highland province, about {pct('hl_dark')} of people live where no light is seen. About {pct('hl_elec', unit='percent')} of homes have electricity of some kind, but only about {pct('hl_pln', unit='percent')} from PLN, the state power company.",
    f"Across Indonesia, the regencies with the fewest homes with electricity are {text('low1')}, {text('low2')} and {text('low3')}. Counting every source, not just PLN, only {n('low1_pct')} to {pct('low3_pct', unit='percent')} of their homes have it.",
    "Province by province, the darker a place is from space, the fewer of its homes tend to be on PLN, by the national household survey.",
    (f"That {pct('dark_share')} rests on a map of where people live. Two other such maps give between {pct('dark_ghs')} and {pct('dark_hrsl')}.", 0.6),
    (f"In short: almost every home is counted as having power, yet about {pct('dark_share')} of people live where no light is seen. On Java, that's faint light. In the highlands, it's little power from the grid.", 1.0),
])

s.chapter("nopeople", "Light not from homes", screen=(
    "Low over the oil and gas fields at night: flares as points of orange fire, twenty lights of which one is a flame. Then "
    "Halmahera: the Weda Bay nickel park, dark in the first year and blazing in the last. Then the Java Sea on a dark-moon "
    "night, scattered with boat lights. In short card."), lines=[
    "And is all that light from homes? No.",
    f"Gas flares, burning off unwanted gas at oil and gas fields, make {pct('flare_share', about=True)} of the light seen over Indonesia: light from flames, not lamps.",
    f"Industry adds its own light in places: since {year('first_month')}, no regency has brightened faster than Central Halmahera, home of the Weda Bay nickel industrial park.",
    ("At sea, boats that fish with lamps move from night to night, yet on dark-moon nights satellites have counted more than a thousand of them in the Java Sea alone.", 0.6),
    (f"In short: light is not always homes. {pct('flare_share', about=True, cap=True)} of it is gas flames.", 1.0),
])

s.chapter("stars", "The lost Milky Way", screen=(
    "The photo 'Malam dan Rinjani' fills the frame: the Milky Way over Mount Rinjani, Lombok, exactly as taken (credit: Ryan "
    "Gustiawan Putra, CC BY-SA 4.0). Skyglow is added in the measured steps; each level's name appears as it is reached. "
    "Then three people in every nine-dot row, one dimming each step: one in five, then nearly one in three. Two pins: Timau "
    "and Bosscha, each with its sky. A child's star count falling from 250 to 100. In short card."), lines=[
    f"Where did the Milky Way go? For about {pct('mw_lost_last')} of Indonesians, it's gone from the sky at home.",
    "Light that shines upward does not simply vanish. The air scatters it back down, and the whole sky starts to glow. This is called skyglow.",
    f"This is the sky over Mount Rinjani, on Lombok, photographed in {year('rinjani_photo_year')}. Now add the glow of distant towns, step by step.",
    f"Once the added glow reaches {pct('level_polluted')} of the natural sky's own, the sky counts as polluted.",
    (f"At about {word('level_mw')} times the natural sky, the Milky Way is gone.", 0.6),
    f"A world atlas made from {year('atlas_year')} satellite pictures found {pct('atlas_polluted', unit='percent')} of Indonesians under polluted skies.",
    (f"The study rebuilt that map the same way for {year('map_first')} and {year('map_last')}. The share who cannot see the Milky Way from home grew from {pct('mw_lost_first')} to {pct('mw_lost_last')}.", 0.6),
    f"Astronomers' measurements on the ground agree on which sky is darker. Over Mount Timau, in East Nusa Tenggara, the sky is nearly as dark as nature makes it. Over the Bosscha Observatory, near Bandung, it is many times brighter: about {word('bosscha_times')} times on the study's map, and more on the observatory's own meters.",
    f"How fast is the night sky brightening? Star counts sent in by people, mostly in Europe and North America, show their skies brightening by about {n('stars_pct', 1)} percent a year.",
    (f"That means that by the age of {n('stars_age')}, a child there would see only about {pct('stars_left', unit='percent')} of the stars they could see when they were born.", 0.6),
    (f"In short: about {pct('mw_lost_last')} of Indonesians can no longer see the Milky Way from home, and the share is growing.", 1.0),
])

s.chapter("harm", "What the light does", screen=(
    "Night scenes, each with its number: a beach where hatchling tracks bend away from the sea toward a lit road; a street "
    "lamp with a swirl of insects; eight visits to a dark meadow against three to a lit one; a reef under a town's glow, a "
    "moon dial shifting by days. Then a Javanese rice field before dawn, Orion's belt rising over it. In short card."), lines=[
    "Does the light do harm? To wildlife, it can. For people, there is a link, not proof.",
    f"{word('turtle_species', cap=True)} of the world's {word('turtle_world')} species of sea turtle live in Indonesian waters. Turtles avoid nesting on lit beaches, and hatchlings die when lights draw them away from the sea.",
    f"Insects swarm to lamps, and about {lit('33', 'insects_share, about a third, as a percentage')} percent of them die before morning, by one rough estimate.",
    f"In one experiment in Switzerland, meadows under street lamps got {n('pollination_pct')} percent fewer visits from night-flying pollinators.",
    "For people, bright light outdoors at night is linked with a slightly higher risk of breast cancer. It is a link, not proof.",
    ("In short: light at night costs turtles, insects and pollinators. For people, it's a link, not proof.", 1.0),
])

s.chapter("rules", "Rules for the night", screen=(
    "The globe with the world's lighting laws as glowing pins, each with its year; Indonesia's pin stays empty. Then the "
    "Bosscha dome at night, a searchlight beam sweeping across the telescope's view. Then Mount Timau's new dome under a dark "
    "sky. Then DarkSky's certified places as points of light on the globe: none in Southeast Asia. In short card."), lines=[
    "Is anything protecting the night sky? In Indonesia, there is no national rule on light pollution.",
    f"Regional rules do exist: since {yr('wj_enacted')}, outdoor lamps around the Bosscha Observatory, near Bandung, must be shielded, and searchlights are banned.",
    f"Yet on one night in {yr('searchlight_night')}, searchlights from one entertainment venue ruined almost all of that night's data from the telescope.",
    f"Under a far darker sky, on Mount Timau in East Nusa Tenggara, a new telescope with a {n('timau_mirror', 1)}-metre mirror took its first test images in {yr('timau_first_light')}. Around it, Indonesia's first dark-sky park is planned.",
    f"Other countries write rules into law. Since {year('slovenia_year')}, Slovenia has banned lamps that send light upwards. France makes shops switch off their window lights by {inside('france_rule', r'by (\d) a\.m\.')} in the morning, and Chile limits outdoor lighting across the whole country.",
    "Those rules ask three things of a lamp: point it down, keep it warm-coloured, with less blue in it, and switch it off when no one needs it.",
    (f"Around the world, {n('darksky_places')} places are certified for protecting their night sky. None of them is in Southeast Asia.", 0.6),
    ("In short: other countries ask lamps to point down, stay warm and switch off. In Indonesia, the rules protect one observatory, and a dark-sky park is still a plan.", 1.0),
])

s.chapter("nyepi", "One night a year", screen=(
    "Bali from space on an ordinary night, Lombok and East Java lit on either side. The Nyepi night of 2016 replaces it: Bali "
    "almost vanishes while its neighbours stay lit. A hundred lights, of which fewer than ten stay on; the five years marked. "
    "Then two bars fall: Bali's light seen from space as the lights go out, and Bali's peak electricity use on an average "
    "Nyepi, by PLN's figure, as the electricity does not; under them PLN's forecast for Nyepi 2024 against the year's highest "
    "peak by then. In short card."), lines=[
    "What does Bali look like from space on Nyepi? It almost vanishes.",
    "On Nyepi, the Hindu day of silence in Bali, the island keeps its lights off.",
    f"From space, Bali's light falls to between {pct('nyepi_min')} and {pct('nyepi_max')} of a normal night. That means more than {lit('90', 'one minus nyepi_max, floored to the tens')} percent of its light goes out.",
    f"It happens in every year clear enough to see it: {word('nyepi_years')} times, from {year('nyepi_first')} to {year('nyepi_last')}.",
    "Lombok and East Java, across the straits, stay lit, so the darkness is Bali's own, not the weather's.",
    s.line("Yet the power stays on. The lights go out; the electricity does not.", pays="nyepi", hold=1.4),
    ("In short: for one holy night a year, a whole island goes dark, with its power still on.", 1.0),
])

s.chapter("find", "Where to see the stars", screen=(
    "Indonesia's sky map in deep blues; the patches where the Milky Way still shows glow softly. A small town at night in 3D "
    "under its own glow; the camera draws back as a line of seven kilometres runs out and draws a ring round it, and the "
    "Milky Way shows over the dark beyond. From each big city a glowing arc reaches its nearest truly dark sky: Jakarta west to Pandeglang, "
    "Yogyakarta far east to Situbondo, the distances counting up. Bali and Madura flash: none left. A strip with the dry "
    "season and the new moon marked. In short card."), lines=[
    "That leaves one question: where can you still see the Milky Way? Often nearby.",
    (f"About {lit(str(see_pct), 'one minus mw_lost_last, rounded')} percent of Indonesians can still see it from home, at least faintly. To see it clearly, {lit('50', 'the median: half of the people')} percent of Indonesians have such a sky within {about('mw_median_km', sig=1)} kilometres of their town.", 1.0),
    f"A truly dark sky, almost untouched by artificial light, is further. Only {pct('dark_within_100', about=True)} of Indonesians have one within {lit('100', 'the distance the share is counted within, not a measurement')} kilometres.",
    s.line(f"From central Jakarta, the nearest is {about('jkt_dark_km')} kilometres away, in {text('jkt_dark_in')}, at the western tip of Java. From Yogyakarta, it is {about('yog_dark_km')} kilometres, in {text('yog_dark_in')}, at the island's eastern end.", pays="trip"),
    "On Bali and on Madura, the study's map finds no truly dark sky at all.",
    ("The clearest nights come in the dry season, and the darkest near a new moon.", 0.6),
    ("In short: a sky with the Milky Way is often near. A truly dark one can be a long trip.", 1.0),
])

s.chapter("close", "So, is your night getting brighter?", screen=(
    "Indonesia at night from orbit; the questions come back on a board, each with its plain answer as it is spoken (the "
    "three middle ones spoken again since 19 November 2026, the owner's approval), then the Nyepi question. Then the hopeful fact: Bali on an ordinary night and on "
    "Nyepi, its light falling as a bar. Then what the record can miss. Then a regency card from the finder, and the address. End card with the "
    "built date, the data window and the credits."), lines=[
    f"So, is your night getting brighter? In most places, yes: the light grows by {about('national_pct', sig=1)} percent a year, while the stars fade.",
    (f"Does everyone have electricity? Not quite. In Papua's highlands, only {pct('hl_pln', unit='percent')} of homes are lit mainly by PLN's electricity.", 0.6),
    ("Is Indonesia brighter because people are richer? Not as far as the light can show. Bigger economies are brighter, but, nickel aside, faster-growing ones did not brighten faster.", 0.6),
    (f"Where can you still see the Milky Way? From home, for about {lit(str(see_pct), 'one minus mw_lost_last, rounded')} percent of Indonesians, at least faintly.", 0.8),
    ("What does Bali look like on Nyepi? It almost vanishes.", 2.4),
    (f"One hopeful fact: the dark can come back in a single night. On Nyepi, Bali's light falls below {lit('10', 'nyepi_max, ceiled to the tens')} percent of a normal night, and its power stays on.", 0.6),
    (f"What the record can miss: lights already off when the satellites pass at half past one, lamps too faint to show, the blue light of white LEDs, and nights under cloud. The monthly record runs to {month('latest_month')}.", 0.6),
    ("On the website, find your own regency: how many of its people live where no light is seen, how bright its sky is, and the nearest place to see the Milky Way.", 1.0),
    (s.url_spoken + ".", 2.4),
])

s.done()
