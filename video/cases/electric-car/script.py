"""How clean is your electric car, really? The narration, the same story as the page at /electric-car/: follow the cable back from
the socket, ask for proof at each step. Figures by id from figures.json (make_figures.py reads them from the case's records).
Every statement has a source or is our sum from sourced inputs (the owner, 2026-11-04). Case videos carry no pass marks or check
tallies (those stay in the article). Teasers hold back the reason, never a fact (the owner, 2026-10-18)."""
from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.0, gap=0.5)
s.length(780, 1030)                 # the owner approved the air chapter's ~35 s more (2026-11-06: "approve the rewritten air lines"); before that, about 16:30 was the owner's choice of 2026-11-05, past the 15:00 cap of 2026-10-27
n, pct, about, word, year, text = s.n, s.pct, s.about, s.word, s.year, s.text

# ── wording the lines rest on: if a record moves, the line must be rewritten, not just re-filled ──
s.claim(s.f("grid_coal") > 0.5, "coal is no longer most of the grid")
s.claim(s.f("air_kw") < s.f("brio_kw"), "the Wuling no longer has less power than the Brio")
s.claim(s.f("hungriest_kwh") < s.f("thriftiest_kwh"), "the hungriest electric car no longer uses less at the plug than the thriftiest petrol-only car")
s.claim(s.f("bug_fuel") > 2 * s.f("civic_fuel"), "the Bugatti no longer burns over twice the Civic's fuel at the plant")
s.claim(s.f("pm_lo") > 0 and s.f("pm_hi") > 0, "fine dust's range no longer crosses no change")
s.claim(abs(s.f("fuel_s_coal") / s.f("fuel_brio") - 1) < 0.05, "the all-coal car the Brio's size is no longer about the same as the Brio")
s.claim(s.f("end_less") > s.f("s_grid_less") > 0 and s.f("end_more") > 0, "the range no longer brackets the central figure")
s.claim(s.f("g_ev_hi") < s.f("g_petrol"), "the ICCT's small electric car is no longer cleaner than the petrol car")
s.claim(s.f("rp_socket") > s.f("rp_pertalite"), "energy from the socket no longer costs more than Pertalite's")
s.claim(s.f("upto1300") > 0.85, "most homes are no longer below the cable's need")
s.claim(abs(s.f("cable_w") - 2200) < 1, "the cable's minimum changed")
# what each number means in daily terms (the owner, 2026-11-05): each phrase below is exact arithmetic on these figures.
# Shares are said as percentages read from figures.json (the owner, 2026-11-06), so they need no wording claim of their own.
s.claim(abs(100 / s.f("wuling_kwh") - 7) < 0.3, "one unit no longer carries the Wuling about seven kilometres")
s.claim(2.2 < s.f("coal_kg") / 365 < 2.5, "the coal is no longer nearly two and a half kilos a day")
s.claim(2.6 < s.f("litres") / 365 < 3, "the petrol is no longer nearly three litres a day")
s.claim(4.5 < s.f("wuling_gap") < 5, "the Brio's gap is no longer nearly five")
s.claim(abs(s.f("job_e_city") / s.f("job_p_city") - 5) < 0.3, "electric no longer puts five times as much into moving the car in the city")
s.claim(2.6 < s.f("job_e_hwy") / s.f("job_p_hwy") < 3, "electric is no longer nearly three times on the highway")
s.claim(3.5 < s.f("day_times") < 4, "the Brio's daily loss no longer runs a Wuling for nearly four days")
s.claim(abs(s.f("socket_pct") - s.f("to_socket") / 100) < 0.03, "the share at the socket and the coal's share reaching it no longer cancel out")
s.claim(abs((s.f("air_price") - s.f("brio_price")) / s.f("saved_year") - 6) < 0.3, "the price gap is no longer about six years of the saving")
s.claim(abs(s.f("upgrade_m") / ((s.f("pertalite_100") - s.f("big_100")) * s.f("km_year") / 100 / 1e6) * 12 - 11) < 0.5, "the upgrade is no longer about eleven months of the saving at the higher rate")
s.claim(1 - s.f("fuel_s_grid") / s.f("fuel_brio") < (1 - s.f("socket_pct")) / 2, "the power station no longer takes back most of the electric car's lead")
s.claim(s.f("batt_ni_lo") > 0, "batteries no longer take any of the nickel")
s.claim(s.f("home_100") < s.f("pertalite_100") and s.f("air_price") > s.f("brio_price"), "this pair is no longer cheaper to run and dearer to buy")
s.claim(s.f("aira_lo_m") < s.f("brio_price"), "Wuling's Aira no longer lists below the Brio")
s.claim(s.f("frozen_w") > s.f("coal_w") and s.f("frozen_s") > s.f("coal_s"), "the lead no longer shrinks with a dirtier grid")
s.claim(s.f("frozen_w") > s.f("frozen_s") and s.f("coal_w") > s.f("coal_s"), "part of the Wuling's lead is no longer its smaller size")
s.claim(s.f("s_coal_of") > 85, "the Brio-size car on all coal is no longer close to a tie")
s.claim(s.f("ni_share") > 0.5, "Indonesia no longer mines most of the world's nickel")
s.claim(s.f("lfp_share") > 0.5, "no-nickel electric cars are no longer the more likely")
# the air chapter rests on the air study's results (docs/energy-transition/ev-air-results.md): if they move, rewrite it
s.claim(not s.f("ea1_pass"), "electric vehicles are now enough to show in Jakarta's air (EA-1 passed): the air chapter is wrong")
s.claim(s.f("allcars_gen") < s.f("c2_lo"), "every car electric is no longer below what the satellite can tell apart")
s.claim(s.f("cars_road") < 0.1, "cars no longer put out a small part of road traffic's nitrogen oxides")
# the plan's wording rule (ev-air-plan.md, Amendment 1, item 8): "could not make a change the satellite could see" only while it would take over 100% of the cars
s.claim(s.f("c3_gen") > 1, "electric cars alone could now make a change the satellite could see: the air chapter's conclusion is wrong")
s.claim(s.f("s_frozen_hi") > s.f("s_frozen_of") > s.f("w_frozen_of"), "the range if the grid doesn't improve no longer runs from the Wuling to the Brio-size car with its making scaled up")

s.chapter("hook", "The question", screen=(
    "A search box: the first question types in as it's said, the others drop in as suggestions, each lit while it's said. "
    "Then a car on a real Indonesia from orbit, a cable running from it to the horizon. Glimpses for each teaser: two car "
    "silhouettes on a scale; a chimney; a socket and a petrol pump with their prices hidden; a house's fuse box."), lines=[
    "Is an electric car really clean?",
    "Doesn't it just run on coal?",
    "Will it really save me money?",
    ("Can my house even charge one?", 0.5),      # viewers' questions in the search box: the first person is theirs, not the video's
    (f"People have reason to ask. In {year('sales_year')}, {pct('share_2025', about=True)} of new cars sold in Indonesia were electric. In the first nine months of 2026, {pct('share_2026', about=True)}.", 0.5),
    f"An electric car has no exhaust pipe. But {pct('grid_coal')} of the units on Indonesia's public grid came from coal in {year('grid_year')}.",
    s.line("So follow the cable back, and ask for proof. On one US list, the hungriest electric car is a Bugatti, and the thriftiest petrol-only car is a Honda Civic. One of them uses less energy for every kilometre.", tease="bugatti", hold=0.5),
    # (the power station's teaser went: three teasers, and the time went to saying what the numbers mean)
    s.line("Unit for unit, energy from your socket costs more than energy in Pertalite. Yet the electric car's bill is far smaller.", tease="socket", hold=0.5),
    s.line("And most of PLN's household customers have a connection too small for the cable that comes with the car.", tease="house", hold=0.5),
    ("By the end, each question gets a plain yes or no, and the reason.", 0.5),
])

s.chapter("cable", "The other end of the cable", screen=(
    "The opening picture of the page: three bands, coal, gas and oil, and clean, as thick as their shares (a national yearly "
    "average), flow into one cable and on into a car. The Wuling's 13.9 kWh land as fourteen units; one ticks on a home meter "
    "and fills the car's battery sign, and the car drives about 7 km on it. Then a year of driving: a heap of coal beside a heap "
    "of petrol. Credits: ESDM's handbook, ICCT."), lines=[
    f"Start at the socket. In {year('grid_year')}, {pct('grid_coal')} of the electricity on Indonesia's public grid came from coal.",
    (f"Only {pct('grid_clean')} came from hydro, geothermal and other clean sources.", 0.6),
    (f"Take a small electric car, the Wuling Air EV. A research group, the International Council on Clean Transportation, estimates it uses about {n('wuling_kwh', 1)} kilowatt-hours for every hundred kilometres. That's the unit on your electricity bill, and one of them carries it about seven kilometres.", 0.6),
    (f"Say you drive the council's {n('km_year')} kilometres a year: about {n('km_day')} a day. Power stations burn about {n('coal_kg')} kilos of coal to charge it. That's nearly two and a half kilos a day: a small bag of rice. A small petrol car, the Honda Brio, burns {about('litres', 2)} litres of petrol: nearly three litres a day.", 0.6),
    ("In short: does it just run on coal? Mostly, yes. So does it still beat petrol?", 1.0),
])

s.chapter("twins", "One model, built both ways", screen=(
    "A Brio and a Wuling side by side, outlines overlaid: one is visibly smaller. Then twins: car pairs appear one by one, each a "
    "dot for electric and a dot for petrol on one scale, a line between them, until 27 rows fill the frame, the median marked. "
    "Then the Bugatti and the Civic on a balance. Credits: ICCT, US EPA and Department of Energy."), lines=[
    ("Litres and kilos can't be set side by side, any more than rupiah and dollars. You change them into one currency first. Here, that currency is energy, counted in kilowatt-hours.", 0.6),
    (f"On the council's figures, the Brio takes nearly five times the Wuling's energy for every kilometre. But that's not a fair race: the Wuling is a smaller car, with {pct('kw_share')} of the Brio's power.", 0.6),
    (f"A fairer test is one model built both ways. US government records list {n('twins')} of them, petrol and electric, in the same units: call them twins.", 0.6),
    "And the test is stacked against the electric car: for each model, its hungriest electric version against its thriftiest petrol one.",
    (f"In all {n('twins')} twins, the petrol version used more energy: about {n('twin_median', 1)} times as much in the typical pair. That means the energy that takes a petrol twin a hundred kilometres takes its electric twin about {n('twin_km')}.", 0.6),
    s.line(f"Remember the Bugatti and the Civic? Count what goes into the car, at the plug or the pump, and the Bugatti wins: about {n('hungriest_kwh')} kilowatt-hours for every hundred kilometres, against {n('thriftiest_kwh')}.", hold=0.6, pays="bugatti"),
    ("In short: at the plug, electric uses far less energy, even with the test stacked against it.", 1.0),
])

s.chapter("heat", "Where the petrol's energy goes", screen=(
    "A cutaway petrol engine in 3D, heat pouring from it. A hundred glowing units flow in; 20 reach the wheels in the city, 29 on "
    "the highway. Brake discs glow as a car stops. Then the page's chart: of a hundred units, petrol 11 and electric 55 pushing the "
    "car along in the city, 26 and 74 on the highway. Then a day's loss. A short conclusion. "
    "Credits: EPA test records, Oak Ridge National Laboratory, US Department of Energy."), lines=[
    (f"Why such a gap? From US government test records, you can work out what reached the wheels. In the typical petrol car, it was {pct('wheels_city')} of the fuel's energy on the city test.", 0.8),
    ("The rest, the US government's guide says, is mostly lost in the engine, primarily as heat. That's the heat you feel off the bonnet.", 0.5),
    (f"The brakes take more. On the city test, {pct('brakes_city', about=True)} of what reached the wheels later came off at the brakes, as heat again. Electric cars recover some of it, like a bicycle dynamo.", 0.6),
    (f"So count only the energy that pushed the car along, against air and tyres. In town, that's {pct('job_p_city')} of the energy for petrol, and {pct('job_e_city')} for electric. So an electric car puts five times as much of its energy into moving.", 0.6),
    (f"On a day's {n('km_day')} kilometres in town, a Brio would lose about {n('day_lost')} kilowatt-hours. That would run a Wuling for nearly four days.", 1.4),
    ("In short: petrol mostly makes heat. Electricity mostly moves the car.", 1.0),
])

s.chapter("plant", "Back at the power station", screen=(
    "The camera runs back along the cable to a coal plant, heat pouring off it: 26 of every 100 units reach a socket. Petrol "
    "poured into a Brio and coal fed to a plant turn into the same glowing units, which fly into bars as they are counted: the "
    "Brio 70, the Wuling on the 2024 grid 46, an electric car the Brio's size 61 (its engine swapped for a battery), its end slid "
    "to each official figure, and 71 on all coal, level with the Brio. Why level: 100 shrinks to 28 at the socket, the coal's 100 "
    "to 26 on the way, and the two short bars match. Then the Bugatti's fuel counted past the Civic's. Credits: PLN Statistics, "
    "ESDM's handbook, ICCT, US EPA."), lines=[
    f"Back at the socket, an electric car takes about {pct('socket_pct')} of the energy of its petrol twin. But the socket isn't where the energy starts.",
    (f"An engine loses most of what it burns, and so does a coal plant. On official figures, about {pct('to_socket')} of the heat in the coal reaches your socket.", 0.6),
    f"So count what's burned at the very start, in that same currency: petrol in the tank, fuel at the power station, all in kilowatt-hours. To go a hundred kilometres, the Brio's petrol holds about {n('fuel_brio')}. Charging the Wuling on the {year('grid_year')} grid burns about {n('fuel_w_grid')}: {pct('w_grid_of', about=True)} of the Brio's.",
    f"But the Wuling is small. So estimate an electric car the Brio's size, from the gap between the twins: it would burn about {n('fuel_s_grid')}, {pct('s_grid_of', about=True)} of the Brio's. Official figures for power plants differ, though, so that could be anywhere from {pct('s_end_of', about=True)} of the Brio's to slightly more.",
    (f"If every unit came from coal, about {n('fuel_s_coal')}: about level with the Brio. Why level? At the socket it takes about {pct('socket_pct')} of the petrol twin's energy, but only about {pct('to_socket')} of the coal's energy gets there. The two cancel out. And that Bugatti? On the {year('grid_year')} grid, it burns over twice the Civic's fuel.", 0.6),
    (f"In short: does it still beat petrol? On the 2024 grid, yes, but the power station takes back most of that lead. What's left comes from the {pct('grid_not_coal')} of the grid that isn't coal, and from the car being small.", 1.0),
])

s.chapter("cleaner", "So is it actually cleaner?", screen=(
    "Two cars on a road through their whole lives, their climate-gas columns growing: making the car, making the battery, refining "
    "the petrol, burning the coal. Then the ladder from the page: how much less than petrol, row by row, as the grid and the car "
    "change. Credits: ICCT, and ESDM's decision 14.K/2023 for the limits, with Kontan's report of it."), lines=[
    ("Fuel burned isn't the climate sum, though. That also counts what each fuel gives off, and everything behind it: making the car, making the battery, refining the petrol.", 0.6),
    (f"The council added that up for cars sold in Indonesia in {year('icct_year')}. A small petrol car comes to {n('g_petrol')} grams of climate-warming gas for every kilometre. A small electric car, {n('g_ev_lo')} to {n('g_ev_hi')}: about {n('ev_lo_of')} to {pct('ev_hi_of')} of the petrol car's.", 0.6),
    (f"So is it cleaner? Yes. But that assumes the grid gets cleaner over the {word('life_years')} years a car stays on the road.", 0.6),
    (f"Hold the grid as it was in {year('grid_year')}, and the Wuling comes to {pct('w_frozen_of', about=True)} of the petrol car's gas, and a car the Brio's size {pct('s_frozen_of', about=True)}. If every unit came from coal, {pct('w_coal_of', about=True)}, and {pct('s_coal_of')} for the bigger car: close to a tie.", 1.0),
    (f"And does the battery cancel the saving? No: it's already counted. Making it comes to about {n('batt_g')} grams for every kilometre in a small car: {pct('batt_of', about=True)} of the petrol car's {n('g_petrol')}.", 0.6),
    ("In short: on the council's figures, cleaner than petrol. The dirtier the grid, the smaller the lead. And part of the Wuling's lead is just its smaller size.", 1.0),
])

s.chapter("bill", "What it costs to fill up", screen=(
    "Stacks of money to go a hundred kilometres: the Wuling at home, the Brio on Pertalite and on Pertamax. Then the price of one "
    "unit of energy: the socket above Pertalite, the subsidised grade, and below Pertamax. Then the two list prices count up; the "
    "Wuling's extra cost is an empty box that six years of the saving fill, block by block; what the sums leave out, word by "
    "word. Credits: ICCT, Kompas TV, Okezone, PLN, Otosia, Honda Indonesia."), lines=[
    (f"Now the bill. Does it save money? To run it, yes. At home, a Wuling costs about {n('home_100')} rupiah to go a hundred kilometres. A Brio costs {n('pertalite_100')} on Pertalite. That means the money that takes the Brio a hundred kilometres takes the Wuling about {n('same_money_km')}.", 0.6),
    s.line(f"Here's the odd part. Unit for unit, energy from your socket costs more: about {n('rp_socket')} rupiah, against {about('rp_pertalite', 2)} as Pertalite. The whole saving comes from using less of it: about {n('saved_year', 1)} million rupiah a year. That's about {n('saved_day')} rupiah every day: a simple lunch.", pays="socket", hold=0.6),
    (f"Two things shrink that. PLN recommends a bigger connection for home charging, and that comes with a higher rate. And the Wuling is small. For a car the Brio's size, the bill at the socket comes to {pct('s_big_of', about=True)} of the bill at the pump.", 0.6),
    (f"All of this is energy only. The Wuling Air EV is listed from about {n('air_price')} million rupiah, the cheapest Honda Brio from about {n('brio_price')}. That's about {n('price_gap')} million more up front: about six years of that saving, before tax, insurance, servicing or a new battery.", 0.6),
    ("In short: cheaper to run, dearer to buy, for this pair. Wuling's Aira, a different model, lists below the Brio.", 1.0),
])

s.chapter("house", "Can your house take it?", screen=(
    "A fuse box. Bars of PLN's household customers by connection size; the cable's need drawn across them. PLN's recommended "
    "size, and a thousand dots of homes, the few on 6,600 VA or more lit one by one. The move acted out: the pipe into the house "
    "widens from 1,300 to 7,700 VA, its price counts up, and eleven months of the saving fill a bar as long as that price. Then a "
    "charging clock: a full battery against a day's driving. A short conclusion. Credits: CNBC Indonesia, Kompas, PLN Statistics, "
    "detikFinance, detikOto."), lines=[
    ("These sums assume you can plug in at home. Can you? In most homes, not yet.", 0.6),
    s.line(f"{pct('upto1300', cap=True)} of PLN's household customers are on {n('va1300')} volt-amperes or less. The cable that comes with an electric car needs at least {n('cable_w')}. Think of a connection as the water pipe into your house: for those homes, it's too narrow.", pays="house", hold=0.6),
    (f"PLN recommends at least {n('va_rec')} for home charging. Only about {pct('r3_share', digits=1)} of homes have {n('r3_va')} or more. Moving up from {n('va1300')} to {n('va_rec')} normally costs about {n('upgrade_m', 1)} million rupiah: about eleven months of the saving.", 0.6),
    (f"How long does it take? A full {text('best_brand')} {text('best_model')} on the slow cable takes {n('atto_lo')} to {n('atto_hi')} hours, by one reviewer's reckoning, so it may not finish overnight. A day's {n('km_day')} kilometres in the Wuling takes about two and a half hours: plug in after dinner, and it's done before you sleep.", 0.6),
    (f"In short: {pct('upto1300')} of homes need a bigger connection first, and that's a bill of its own.", 1.0),
])

s.chapter("roof", "What about the panels on your roof?", screen=(
    "A roof in the sun, panels catching the light as they're named. A day runs midnight to midnight: panel hours, an example car's "
    "day, PLN's discount hours as three bands that don't line up. A meter refuses the power going out. Credits: World Bank, PT ICA, "
    "VIVA, Masko Electrical, CNBC Indonesia, Liputan6, ESDM Regulation 2/2024, Builder.id."), lines=[
    (f"Can your own panels do it? On paper, yes. A day's driving takes about {word('panels')} panels: roughly {n('roof_lo')} to {n('roof_hi')} million rupiah at one installer's price. Another estimate runs to {n('viva_lo')} to {n('viva_hi')} million. That's about {n('roof_lo_of')} to {pct('viva_hi_of')} of the Wuling's price.", 0.6),
    ("The catch is the clock. Panels are productive from about nine to three, by one installer's reckoning. So if your car is out by day, the sun and the car miss each other.", 0.6),
    (f"And since {year('rule_year')}, power your panels send to the grid isn't counted on your bill. So spare power at noon can't pay for charging at night.", 0.6),
    (f"To charge at night, add a battery, a power bank for the house: another {n('batt_lo')} to {n('batt_hi')} million rupiah to store one day's driving.", 0.6),
    ("In short: on paper, panels work if the car is home in daylight. If not, it takes a battery, or you charge from the grid at night as usual.", 1.0),
])

s.chapter("street", "The air on your street", screen=(
    "A week of days with Sunday lit. The satellite over Jakarta; Sunday against midweek. Then one bar of road traffic's nitrogen "
    "oxides split by vehicle; the fall in the gas over the city if every car were electric, no more than about 4 (17 at the very "
    "most), against the 27 to 72 the satellite could tell apart. Credits: Sentinel-5P, the transport and air studies on "
    "openstudy.id, DLH DKI Jakarta with Vital Strategies."), lines=[
    ("And will an electric car clean the air on your own street? It has no exhaust, so start with a day with fewer exhausts: Jakarta's Sundays.", 0.6),
    (f"A satellite measures nitrogen dioxide, a gas from burning fuel. Against midweek days with the same weather, it's about {n('no2_sun')} percent lower over Jakarta on Sundays. Fine dust is about {n('pm_sun')} percent lower: too little to tell from no change. And that's all traffic, trucks and motorbikes too, not electric cars.", 0.6),
    (f"But in Jakarta's own count of where this gas comes from, made for {year('inv_year')}, cars put out only {pct('cars_road', about=True)} of road traffic's share. Trucks put out {pct('trucks_road')}.", 0.6),
    (f"So even if every car in Jakarta were electric, the gas over the city would fall by {pct('allcars_inv', about=True)}, {n('allcars_gen')} at the very most: less than the satellite can tell apart from the usual swings from one year to the next.", 0.6),
    ("In short: fewer exhausts, less of that gas. But cars put out so little of road traffic's share that electric cars alone could not make a change the satellite could see.", 1.0),
])

s.chapter("battery", "What's in the battery?", screen=(
    "A pie of the world's nickel fills two thirds (2025, the USGS's estimate). A battery opens: iron and phosphate, nickel crossed out. A waffle of the cars sold "
    "in 2025, a square for each thousand, those known to have no nickel lit, the rest 'not checked'. Then a waffle of where the "
    "nickel went, as a range of two estimates. Credits: USGS, Gaikindo via KatadataOTO, BYD Indonesia's model pages and BYD's Blade battery page, detikOto, DENZA, CREA, CORE Indonesia via Bisnis."), lines=[
    (f"Next, the car itself. Some electric-car batteries use nickel. In {year('ni_year')}, Indonesia mined {pct('ni_share')} of the world's nickel. Is it in your car?", 0.6),
    (f"More likely not. At least {pct('lfp_share')} of the electric cars sold here in {year('ev_year')} have none, including the best-seller, the {text('best_brand')} {text('best_model')}. Their batteries use iron instead of nickel.", 0.6),
    (f"So where did the nickel go? Two estimates put stainless steel at {n('stain_lo')} to {n('stain_hi')} percent of it, and electric-car batteries at {n('batt_ni_lo')} to {n('batt_ni_hi')}. That means far more of it ends up in things like kitchen sinks than in car batteries.", 0.6),
    (f"In short: Indonesia mines most of the world's nickel, but most electric cars sold here in {year('ev_year')} have none.", 1.0),
])

s.chapter("close", "So, how clean is it?", screen=(
    "The four questions answered one by one over the Earth. Then the renewable-power figure over turbines and panels. Then the "
    "address types out and holds; the end card with the as-of line. Credits: ICCT."), lines=[
    f"So, is an electric car really clean? Cleaner than petrol, yes. Clean, no.",
    f"Over its whole life, on the council's figures, an electric car comes to about {n('ev_lo_of')} to {pct('ev_hi_of')} of a petrol car's climate-warming gas if the grid improves, and about {n('w_frozen_of')} to {pct('s_frozen_hi')} if it doesn't.",
    f"Doesn't it just run on coal? Mostly, yes: {pct('grid_coal')}.",
    f"Will it really save you money? To run, yes: for a car the Brio's size, the bill at the socket comes to about {n('s_home_of')} to {pct('s_big_of')} of the bill at the pump. To buy, this Wuling takes about six years of that saving to catch up with the cheapest Brio.",
    (f"Can your house charge one? In {pct('upto1300')} of homes, not yet.", 2.4),
    (f"What would make it cleaner? A cleaner grid, and a smaller car. If cars sold in {year('renew_year')} ran fully on renewable power, the council puts the cut at {n('renew_lo')} to {n('renew_hi')} percent.", 0.6),
    ("On the website, you can do your own sums.", 1.0),
    (s.url_spoken + ".", 2.4),
])

s.done()
