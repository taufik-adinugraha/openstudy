"""How clean is your electric car, really? The narration, the same story as the page at /electric-car/: follow the cable back from
the socket, ask for proof at each step. Figures by id from figures.json (make_figures.py reads them from the case's records).
Every statement has a source or is our sum from sourced inputs (the owner, 2026-11-04). Case videos carry no pass marks or check
tallies (those stay in the article). Teasers hold back the reason, never a fact (the owner, 2026-10-18)."""
from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.0, gap=0.5)
s.length(780, 1000)                 # the cap is 15:00 with the opening (the owner, 2026-10-27); this video runs about 16:30, the owner's choice of 2026-11-05: pace, a plain conclusion at the end of each section, and the review panel's corrections
n, pct, about, word, year, text = s.n, s.pct, s.about, s.word, s.year, s.text

# ── wording the lines rest on: if a record moves, the line must be rewritten, not just re-filled ──
s.claim(abs(s.f("grid_coal") - 2 / 3) < 0.02, "coal is no longer two in every three units")
s.claim(s.f("air_kw") < s.f("brio_kw") / 2, "the Wuling no longer has less than half the Brio's power")
s.claim(s.f("hungriest_kwh") < s.f("thriftiest_kwh"), "the hungriest electric car no longer uses less at the plug than the thriftiest petrol-only car")
s.claim(s.f("bug_fuel") > 2 * s.f("civic_fuel"), "the Bugatti no longer burns over twice the Civic's fuel at the plant")
s.claim(s.f("pm_lo") > 0 and s.f("pm_hi") > 0, "fine dust's range no longer crosses no change")
s.claim(abs(s.f("home_100") / s.f("pertalite_100") - 0.25) < 0.05, "the small car at home is no longer about a quarter of Pertalite's cost")
s.claim(abs(s.f("s_big_pct") - 0.4) < 0.05, "a car the Brio's size at the higher rate is no longer about two-fifths of Pertalite's cost")
s.claim(abs(s.f("frozen_s") - 25) < 3, "a car the Brio's size is no longer about a quarter below on the 2024 grid")
s.claim(abs(s.f("fuel_s_coal") / s.f("fuel_brio") - 1) < 0.05, "the all-coal car the Brio's size is no longer about the same as the Brio")
s.claim(s.f("end_less") > s.f("s_grid_less") > 0 and s.f("end_more") > 0, "the range no longer brackets the central figure")
s.claim(abs(s.f("g_ev_hi") / s.f("g_petrol") - 0.5) < 0.05, "the ICCT's small electric car is no longer about half")
s.claim(s.f("rp_socket") > s.f("rp_pertalite"), "energy from the socket no longer costs more than Pertalite's")
s.claim(s.f("upto1300") > 0.85, "most homes are no longer below the cable's need")
s.claim(abs(s.f("cable_w") - 2200) < 1, "the cable's minimum changed")
# what each number means in daily terms (the owner, 2026-11-05): each phrase below is exact arithmetic on these figures
s.claim(abs(s.f("grid_clean") - 1 / 8) < 0.015, "clean sources are no longer about one charge in eight")
s.claim(abs(100 / s.f("wuling_kwh") - 7) < 0.3, "one unit no longer carries the Wuling about seven kilometres")
s.claim(2.2 < s.f("coal_kg") / 365 < 2.5, "the coal is no longer nearly two and a half kilos a day")
s.claim(2.6 < s.f("litres") / 365 < 3, "the petrol is no longer nearly three litres a day")
s.claim(4.5 < s.f("mj_gap") < 5, "the Brio's gap is no longer nearly five")
s.claim(abs(s.f("wheels_city") - 0.2) < 0.01, "the city share is no longer one litre in five")
s.claim(0.4 < s.f("brakes_city") < 0.5, "the brakes no longer take nearly half")
s.claim(abs(s.f("job_e_city") / s.f("job_p_city") - 5) < 0.3, "electric no longer puts five times as much into moving the car in the city")
s.claim(2.6 < s.f("job_e_hwy") / s.f("job_p_hwy") < 3, "electric is no longer nearly three times on the highway")
s.claim(3.5 < s.f("day_times") < 4, "the Brio's daily loss no longer runs a Wuling for nearly four days")
s.claim(abs(s.f("aaa_pct") / 100 - 1 / 6) < 0.01, "AAA's fall is no longer one kilometre in six")
s.claim(abs(s.f("socket_pct") * 4 - 1.1) < 0.1, "the socket share is no longer just over one unit in four")
s.claim(abs(s.f("to_socket") / 100 - 0.25) < 0.02, "coal to the socket is no longer one lump in four")
s.claim(0.3 < 1 - s.f("fuel_w_grid") / s.f("fuel_brio") < 0.37, "the Wuling no longer burns about a third less")
s.claim(abs(s.f("fuel_s_grid") / s.f("fuel_brio") - 7 / 8) < 0.02, "the Brio-size car no longer burns about seven against eight")
s.claim(abs(s.f("end_less") - 0.2) < 0.02, "the low end is no longer a fifth less")
s.claim(abs(s.f("g_petrol") * s.f("km_day") / 1000 - 9) < 0.3, "the petrol car's day is no longer about nine kilos")
s.claim(3.9 < s.f("g_ev_lo") * s.f("km_day") / 1000 and s.f("g_ev_hi") * s.f("km_day") / 1000 < 5, "the electric car's day is no longer four to five kilos")
s.claim(abs(s.f("batt_g") / s.f("g_petrol") - 1 / 40) < 0.005, "the battery is no longer about a fortieth of the petrol car")
s.claim(abs(s.f("s_big_pct") - 0.4) < 0.05 and abs(s.f("s_home_pct") - 0.4) < 0.05, "the Brio-size car at home is no longer about four thousand in ten")
s.claim(abs((s.f("air_price") - s.f("brio_price")) / s.f("saved_year") - 6) < 0.3, "the price gap is no longer about six years of the saving")
s.claim(abs(s.f("upgrade_m") / ((s.f("pertalite_100") - s.f("big_100")) * s.f("km_year") / 100 / 1e6) * 12 - 11) < 0.5, "the upgrade is no longer about eleven months of the saving at the higher rate")
s.claim(1 - s.f("fuel_s_grid") / s.f("fuel_brio") < (1 - s.f("socket_pct")) / 2, "the power station no longer takes back most of the electric car's lead")
s.claim(s.f("batt_ni_lo") > 0, "batteries no longer take any of the nickel")
s.claim(s.f("home_100") < s.f("pertalite_100") and s.f("air_price") > s.f("brio_price"), "this pair is no longer cheaper to run and dearer to buy")
s.claim(s.f("aira_lo_m") < s.f("brio_price"), "Wuling's Aira no longer lists below the Brio")
s.claim(s.f("frozen_w") > s.f("coal_w") and s.f("frozen_s") > s.f("coal_s"), "the lead no longer shrinks with a dirtier grid")
s.claim(s.f("frozen_w") > s.f("frozen_s") and s.f("coal_w") > s.f("coal_s"), "part of the Wuling's lead is no longer its smaller size")
daygas = s.f("g_petrol") * s.f("km_day") / 1000
s.claim(4.8 < daygas * (1 - s.f("frozen_w") / 100) < 5.5, "the Wuling on the 2024 grid is no longer about five kilos a day")
s.claim(6.5 < daygas * (1 - s.f("frozen_s") / 100) and daygas * (1 - s.f("scaled_frozen") / 100) < 7.3, "the Brio-size car on the 2024 grid is no longer about seven kilos a day")
s.claim(abs(daygas * (1 - s.f("coal_w") / 100) - 6.5) < 0.2, "the Wuling on all coal is no longer six and a half kilos a day")
s.claim(8 < daygas * (1 - s.f("coal_s") / 100) and daygas * (1 - s.f("scaled_coal") / 100) < 9, "the Brio-size car on all coal is no longer over eight kilos a day")
s.claim(abs(s.f("upto1300") - 0.9) < 0.02, "the small connections are no longer nine homes in ten")
s.claim(abs(s.f("r3_share") * 1000 - 6) < 0.5, "big connections are no longer about six homes in a thousand")
s.claim(abs(s.f("roof_lo") / s.f("air_price") - 0.1) < 0.01 and abs(s.f("viva_hi") / s.f("air_price") - 0.4) < 0.03, "the panels are no longer a tenth to two-fifths of the car's price")
s.claim(abs(s.f("ni_share") - 2 / 3) < 0.01, "Indonesia's nickel is no longer two tonnes in three")
s.claim(abs(s.f("lfp_share") - 0.6) < 0.02, "no-nickel cars are no longer about three in five")
s.claim(abs(s.f("no2_sun") / 100 - 0.25) < 0.02, "the Sunday fall is no longer about a quarter")
s.claim(0.85 <= s.f("renew_lo") / 100 and s.f("renew_hi") / 100 < 0.9, "the renewable cut is no longer nearly nine-tenths")

s.chapter("hook", "The question", screen=(
    "A search box: the first question types in as it's said, the others drop in as suggestions, each lit while it's said. "
    "Then a car on a real Indonesia from orbit, a cable running from it to the horizon. Glimpses for each teaser: two car "
    "silhouettes on a scale; a chimney; a socket and a petrol pump with their prices hidden; a house's fuse box."), lines=[
    "Is an electric car really clean?",
    "Doesn't it just run on coal?",
    "Will it really save me money?",
    ("Can my house even charge one?", 0.5),      # viewers' questions in the search box: the first person is theirs, not the video's
    (f"People have reason to ask. In {year('sales_year')}, about one new car in every {word('one_in_2025')} sold in Indonesia was electric. In the first nine months of 2026, one in every {word('one_in_2026')}.", 0.5),
    f"An electric car has no exhaust pipe. But two in every three units on Indonesia's public grid came from coal in {year('grid_year')}.",
    s.line("So follow the cable back, and ask for proof. On one US list, the hungriest electric car is a Bugatti, and the thriftiest petrol-only car is a Honda Civic. One of them uses less energy for every kilometre.", tease="bugatti", hold=0.5),
    # (the power station's teaser went: three teasers, and the time went to saying what the numbers mean)
    s.line("Unit for unit, energy from your socket costs more than energy in Pertalite. Yet the electric car's bill is far smaller.", tease="socket", hold=0.5),
    s.line("And most of PLN's household customers have a connection too small for the cable that comes with the car.", tease="house", hold=0.5),
    ("By the end, each question gets a plain yes or no, and the reason.", 0.5),
])

s.chapter("cable", "The other end of the cable", screen=(
    "The opening picture of the page: three bands, coal, gas and oil, and clean, as thick as their shares, flow into one cable "
    "and on into a car whose battery fills. Then a year of driving: a stack of oil drums beside a heap of coal. Credits: ESDM's "
    "handbook, ICCT."), lines=[
    f"Start at the socket. In {year('grid_year')}, {pct('grid_coal')} of the electricity on Indonesia's public grid came from coal. That means if you charge your phone three times, about two of those charges come from coal.",
    (f"Only {pct('grid_clean')} came from hydro, geothermal and other clean sources: about one charge in eight.", 0.6),
    (f"Take a small electric car, the Wuling Air EV. A research group, the International Council on Clean Transportation, estimates it uses about {n('wuling_kwh', 1)} kilowatt-hours for every hundred kilometres. That's the unit on your electricity bill, and one of them carries it about seven kilometres.", 0.6),
    (f"Say you drive the council's {n('km_year')} kilometres a year: about {n('km_day')} a day. Power stations burn about {n('coal_kg')} kilos of coal to charge it. That's nearly two and a half kilos a day: a small bag of rice. A small petrol car, the Honda Brio, burns {about('litres', 2)} litres of petrol: nearly three litres a day.", 0.6),
    ("In short: does it just run on coal? Mostly, yes. So does it still beat petrol?", 1.0),
])

s.chapter("twins", "One model, built both ways", screen=(
    "A Brio and a Wuling side by side, outlines overlaid: one is visibly smaller. Then twins: car pairs appear one by one, each a "
    "dot for electric and a dot for petrol on one scale, a line between them, until 27 rows fill the frame, the median marked. "
    "Then the Bugatti and the Civic on a balance. Credits: ICCT, US EPA and Department of Energy."), lines=[
    ("Litres and kilos can't be set side by side, any more than rupiah and dollars. You change them into one currency first. Here, that currency is energy, counted in kilowatt-hours.", 0.6),
    ("On the council's figures, the Brio takes nearly five times the Wuling's energy for every kilometre. But that's not a fair race: the Wuling is a smaller car, with less than half the power.", 0.6),
    (f"A fairer test is one model built both ways. US government records list {n('twins')} of them, petrol and electric, in the same units: call them twins.", 0.6),
    "And the test is stacked against the electric car: for each model, its hungriest electric version against its thriftiest petrol one.",
    (f"In all {n('twins')} twins, the petrol version used more energy: about {n('twin_median', 1)} times as much in the typical pair. That means the energy that takes a petrol twin a hundred kilometres takes its electric twin about {n('twin_km')}.", 0.6),
    s.line(f"Remember the Bugatti and the Civic? Count what goes into the car, at the plug or the pump, and the Bugatti wins: about {n('hungriest_kwh')} kilowatt-hours for every hundred kilometres, against {n('thriftiest_kwh')}.", hold=0.6, pays="bugatti"),
    ("In short: at the plug, electric uses far less energy, even with the test stacked against it.", 1.0),
])

s.chapter("heat", "Where the petrol's energy goes", screen=(
    "A cutaway petrol engine in 3D, heat pouring from it. A hundred glowing units flow in; 20 reach the wheels in the city, 29 on "
    "the highway. Brake discs glow as a car stops. Then the page's chart: of a hundred units, petrol 11 and electric 55 pushing the "
    "car along in the city, 26 and 74 on the highway. Then a day's loss, then the air conditioning. A short conclusion. "
    "Credits: EPA test records, Oak Ridge National Laboratory, US Department of Energy, AAA."), lines=[
    (f"Why such a gap? From US government test records, you can work out what reached the wheels. In the typical petrol car, it was {pct('wheels_city')} of the fuel's energy on the city test. That means: pay for five litres in town, and only one of them reaches the wheels.", 0.8),
    ("The rest, the US government's guide says, is mostly lost in the engine, primarily as heat. That's the heat you feel off the bonnet.", 0.5),
    ("The brakes take more. On the city test, nearly half of what reached the wheels later came off at the brakes, as heat again. Electric cars recover some of it, like a bicycle dynamo.", 0.6),
    (f"And the air conditioning? It costs both cars, and these figures can't say which loses more. In lab tests by AAA, the American motoring club, electric cars lost about one kilometre in six at {n('hot_c')} degrees with the AC on. The US government says petrol cars can lose more than one in four in very hot conditions, and the share can be larger on electric cars.", 0.6),
    (f"So count only the energy that pushed the car along, against air and tyres. Out of every hundred units in town: {n('job_p_city')} for petrol, {n('job_e_city')} for electric. So in town, an electric car puts five times as much of its energy into moving.", 0.6),
    (f"On a day's {n('km_day')} kilometres in town, a Brio would lose about {n('day_lost')} kilowatt-hours. That would run a Wuling for nearly four days.", 1.4),
    ("In short: petrol mostly makes heat. Electricity mostly moves the car.", 1.0),
])

s.chapter("plant", "Back at the power station", screen=(
    "The camera runs back along the cable to a coal plant. A hundred units of heat enter; 28 leave as electricity, 26 reach a "
    "socket, the rest rising as heat. Then five bars for the fuel burned over a hundred kilometres: Brio, the car the Brio's size on "
    "all coal and on the 2024 grid, the Wuling on both. Credits: PLN Statistics, ESDM's handbook, ICCT, US EPA."), lines=[
    f"Back at the socket, an electric car takes about {pct('socket_pct')} of the energy of its petrol twin: just over one unit for every four. But the socket isn't where the energy starts.",
    (f"An engine loses most of what it burns, and so does a coal plant. On official figures, out of every hundred units of heat in the coal, about {n('to_socket')} reach your socket. Burn four lumps of coal, and one lump's worth reaches your plug.", 0.6),
    f"So count what's burned at the very start, in that same currency: petrol in the tank, fuel at the power station, all in kilowatt-hours. To go a hundred kilometres, the Brio's petrol holds about {n('fuel_brio')}. Charging the Wuling on the {year('grid_year')} grid burns about {n('fuel_w_grid')}: about a third less.",
    f"But the Wuling is small. So estimate an electric car the Brio's size, from the gap between the twins: it would burn about {n('fuel_s_grid')}. Where the Brio burns eight litres' worth, this car burns about seven. Official figures for power plants differ, though, so that could be anywhere from a fifth less than the Brio to slightly more.",
    (f"If every unit came from coal, about {n('fuel_s_coal')}: about level with the Brio. Why level? At the socket it takes about one unit for every four, but only about one lump in four gets there. The two cancel out. And that Bugatti? On the {year('grid_year')} grid, it burns over twice the Civic's fuel.", 0.6),
    ("In short: does it still beat petrol? On the 2024 grid, yes, but the power station takes back most of that lead. What's left comes from the third of the grid that isn't coal, and from the car being small.", 1.0),
])

s.chapter("cleaner", "So is it actually cleaner?", screen=(
    "Two cars on a road through their whole lives, their climate-gas columns growing: making the car, making the battery, refining "
    "the petrol, burning the coal. Then the ladder from the page: how much less than petrol, row by row, as the grid and the car "
    "change. Credits: ICCT, and Kontan quoting ESDM for the limits."), lines=[
    ("Fuel burned isn't the climate sum, though. That also counts what each fuel gives off, and everything behind it: making the car, making the battery, refining the petrol.", 0.6),
    (f"The council added that up for cars sold in Indonesia in {year('icct_year')}. A small petrol car comes to {n('g_petrol')} grams of climate-warming gas for every kilometre. A small electric car, {n('g_ev_lo')} to {n('g_ev_hi')}. On a day's {n('km_day')} kilometres, that's about nine kilos of gas against four to five.", 0.6),
    (f"So is it cleaner? Yes: about half the gas. But that assumes the grid gets cleaner over the {word('life_years')} years a car stays on the road.", 0.6),
    (f"Hold the grid as it was in {year('grid_year')}, and against the petrol car's nine kilos a day, that's about five for the Wuling and about seven for a car the Brio's size. If every unit came from coal, six and a half, and over eight for the bigger car: close to a tie.", 1.0),
    (f"And does the battery cancel the saving? No: it's already counted. Making it comes to about {n('batt_g')} grams for every kilometre in a small car: about a fortieth of the petrol car's {n('g_petrol')}.", 0.6),
    ("In short: on the council's figures, cleaner than petrol. The dirtier the grid, the smaller the lead. And part of the Wuling's lead is just its smaller size.", 1.0),
])

s.chapter("street", "The air on your street", screen=(
    "A Jakarta street map, traffic thinning from midweek to Sunday. Two big numbers: nitrogen dioxide about 26% lower, fine dust "
    "about 4% lower with its range crossing zero. Credits: Sentinel-5P for the gas, the US Embassy's monitors for the dust, compared in the transport study on openstudy.id."), lines=[
    (f"And will an electric car clean the air on your own street? We can't say yes or no yet: we found no measurement of electric cars there. An electric car has no exhaust, so the nearest evidence is a day with fewer exhausts: Jakarta's Sundays.", 0.6),
    (f"A satellite measures nitrogen dioxide, a gas from burning fuel. Against midweek days with the same weather, it's about {n('no2_sun')} percent lower over Jakarta on Sundays. So a day with fewer engines has about a quarter less of that gas. Fine dust is about {n('pm_sun')} percent lower: too little to tell from no change. And that's all traffic, trucks and motorbikes too, not electric cars.", 0.6),
    ("In short: fewer engines, less of that gas. What electric cars alone do, we can't say yet.", 1.0),
])

s.chapter("battery", "What's in the battery?", screen=(
    "A pie of the world's nickel fills two thirds. A battery opens: iron and phosphate, nickel crossed out. A waffle of the cars sold "
    "in 2025, a square for each thousand, those known to have no nickel lit, the rest 'not checked'. Then a waffle of where the "
    "nickel went, as a range of two estimates. Credits: USGS, Gaikindo via KatadataOTO, CnEVPost, detikOto, DENZA, CREA, CORE Indonesia via Bisnis."), lines=[
    (f"Next, the car itself. Some electric-car batteries use nickel. In {year('ni_year')}, Indonesia mined {pct('ni_share')} of the world's nickel: two tonnes in every three. Is it in your car?", 0.6),
    (f"More likely not. At least {pct('lfp_share')} of the electric cars sold here in {year('ev_year')} have none: about three in five, including the best-seller, the {text('best_brand')} {text('best_model')}. Their batteries use iron instead of nickel.", 0.6),
    (f"So where did the nickel go? Two estimates put stainless steel at {n('stain_lo')} to {n('stain_hi')} percent of it, and electric-car batteries at {n('batt_ni_lo')} to {n('batt_ni_hi')}. That means far more of it ends up in things like kitchen sinks than in car batteries.", 0.6),
    (f"In short: Indonesia mines most of the world's nickel, but most electric cars sold here in {year('ev_year')} have none.", 1.0),
])

s.chapter("bill", "What it costs to fill up", screen=(
    "A pump counter and a kWh meter race side by side over a hundred kilometres: Pertamax, Pertalite, home. Then two price tags per "
    "unit of energy, socket above Pertalite, and the energy bars beneath them, the pump's far longer. Then a price tag on the car "
    "itself. Credits: ICCT, Kompas TV, Okezone, PLN, Otosia, CNN Indonesia."), lines=[
    (f"Now the bill. Does it save money? To run it, yes. At home, a Wuling costs about {n('home_100')} rupiah to go a hundred kilometres. A Brio costs {n('pertalite_100')} on Pertalite. That means the money that takes the Brio a hundred kilometres takes the Wuling about {n('same_money_km')}.", 0.6),
    s.line(f"Here's the odd part. Unit for unit, energy from your socket costs more: about {n('rp_socket')} rupiah, against {about('rp_pertalite', 2)} as Pertalite. The whole saving comes from using less of it: about {n('saved_year', 1)} million rupiah a year. That's about {n('saved_day')} rupiah every day: a simple lunch.", pays="socket", hold=0.6),
    ("Two things shrink that. PLN recommends a bigger connection for home charging, and that comes with a higher rate. And the Wuling is small. For a car the Brio's size, every ten thousand rupiah at the pump becomes about four thousand at the socket.", 0.6),
    (f"All of this is energy only. The Wuling Air EV is listed from about {n('air_price')} million rupiah, the cheapest Honda Brio from about {n('brio_price')}. That's about {n('price_gap')} million more up front: about six years of that saving, before tax, insurance, servicing or a new battery.", 0.6),
    ("In short: cheaper to run, dearer to buy, for this pair. Wuling's Aira, a different model, lists below the Brio.", 1.0),
])

s.chapter("house", "Can your house take it?", screen=(
    "A fuse box. Bars of PLN's household customers by connection size; the cable's need drawn across them, then PLN's recommended "
    "size far beyond the chart, with its thin sliver of homes. A bill for the upgrade builds up line by line. Then a charging clock: "
    "a full battery against a day's driving. A short conclusion. Credits: CNBC Indonesia, Kompas, PLN Statistics, detikFinance, detikOto."), lines=[
    ("These sums assume you can plug in at home. Can you? In most homes, not yet.", 0.6),
    s.line(f"{pct('upto1300', cap=True)} of PLN's household customers are on {n('va1300')} volt-amperes or less. The cable that comes with an electric car needs at least {n('cable_w')}. Think of a connection as the water pipe into your house: in nine homes out of ten, it's too narrow.", pays="house", hold=0.6),
    (f"PLN recommends at least {n('va_rec')} for home charging. Only about six homes in every thousand have {n('r3_va')} or more. Moving up from {n('va1300')} to {n('va_rec')} normally costs about {n('upgrade_m', 1)} million rupiah: about eleven months of the saving.", 0.6),
    (f"How long does it take? A full {text('best_brand')} {text('best_model')} on the slow cable takes {n('atto_lo')} to {n('atto_hi')} hours, by one reviewer's reckoning, so it may not finish overnight. A day's {n('km_day')} kilometres in the Wuling takes about two and a half hours: plug in after dinner, and it's done before you sleep.", 0.6),
    ("In short: nine homes in ten need a bigger connection first, and that's a bill of its own.", 1.0),
])

s.chapter("roof", "What about the panels on your roof?", screen=(
    "A roof in the sun, panels catching the light as they're named. A day runs midnight to midnight: panel hours, an example car's "
    "day, PLN's discount hours as three bands that don't line up. A meter refuses the power going out. Credits: World Bank, PT ICA, "
    "VIVA, Masko Electrical, CNBC Indonesia, Liputan6, ESDM Regulation 2/2024, Builder.id."), lines=[
    (f"Can your own panels do it? On paper, yes. A day's driving takes about {word('panels')} panels: roughly {n('roof_lo')} to {n('roof_hi')} million rupiah at one installer's price. Another estimate runs to {n('viva_lo')} to {n('viva_hi')} million. That's from a tenth of the Wuling's price to two-fifths.", 0.6),
    ("The catch is the clock. Panels are productive from about nine to three, by one installer's reckoning. So if your car is out by day, the sun and the car miss each other.", 0.6),
    (f"And since {year('rule_year')}, power your panels send to the grid isn't counted on your bill. So spare power at noon can't pay for charging at night.", 0.6),
    (f"To charge at night, add a battery, a power bank for the house: another {n('batt_lo')} to {n('batt_hi')} million rupiah to store one day's driving.", 0.6),
    ("In short: on paper, panels work if the car is home in daylight. If not, it takes a battery, or you charge from the grid at night as usual.", 1.0),
])

s.chapter("close", "So, how clean is it?", screen=(
    "The four questions answered one by one over the Earth. Then the renewable-power figure over turbines and panels. Then the "
    "address types out and holds; the end card with the as-of line. Credits: ICCT."), lines=[
    f"So, is an electric car really clean? Cleaner than petrol, yes. Clean, no.",
    "Over its whole life, on the council's figures, the petrol car's nine kilos of climate-warming gas a day become four to five if the grid improves, and five to seven if it doesn't.",
    "Doesn't it just run on coal? Mostly, yes: two units in every three.",
    "Will it really save you money? To run, yes: every ten thousand rupiah at the pump becomes about three to four thousand at the socket. To buy, this Wuling takes about six years of that saving to catch up with the cheapest Brio.",
    ("Can your house charge one? In nine homes out of ten, not yet.", 2.4),
    (f"What would make it cleaner? A cleaner grid, and a smaller car. If cars sold in {year('renew_year')} ran fully on renewable power, the council puts the cut at {n('renew_lo')} to {n('renew_hi')} percent: nearly nine-tenths of the gas gone.", 0.6),
    ("On the website, you can do your own sums.", 1.0),
    (s.url_spoken + ".", 2.4),
])

s.done()
