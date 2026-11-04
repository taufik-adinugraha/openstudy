"""How clean is your electric car, really? The narration, the same story as the page at /electric-car/: follow the cable back from
the socket, ask for proof at each step. Figures by id from figures.json (make_figures.py reads them from the case's records).
Every statement has a source or is our sum from sourced inputs (the owner, 2026-11-04). Case videos carry no pass marks or check
tallies (those stay in the article). Teasers hold back the reason, never a fact (the owner, 2026-10-18)."""
from story import Script

s = Script(__file__)
s.pace(lead=2.8, tail=1.2)
s.length(780, 892)                 # 15:00 with the opening at most (the owner, 2026-10-27)
n, pct, about, word, year, text = s.n, s.pct, s.about, s.word, s.year, s.text

# ── wording the lines rest on: if a record moves, the line must be rewritten, not just re-filled ──
s.claim(abs(s.f("grid_coal") - 2 / 3) < 0.02, "coal is no longer two in every three units")
s.claim(s.f("air_kw") < s.f("brio_kw") / 2, "the Wuling no longer has less than half the Brio's power")
s.claim(s.f("hungriest_kwh") < s.f("thriftiest_kwh"), "the hungriest electric car no longer uses less at the plug than the thriftiest petrol-only car")
s.claim(s.f("bug_fuel") > 2 * s.f("civic_fuel"), "the Bugatti no longer burns over twice the Civic's fuel at the plant")
s.claim(s.f("pm_lo") > 0 and s.f("pm_hi") > 0, "fine dust's range no longer crosses no change")
s.claim(abs(s.f("frozen_s") - 25) < 3, "a car the Brio's size is no longer about a quarter below on the 2024 grid")
s.claim(abs(s.f("fuel_s_coal") / s.f("fuel_brio") - 1) < 0.05, "the all-coal car the Brio's size is no longer about the same as the Brio")
s.claim(s.f("end_less") > s.f("s_grid_less") > 0 and s.f("end_more") > 0, "the range no longer brackets the central figure")
s.claim(abs(s.f("g_ev_hi") / s.f("g_petrol") - 0.5) < 0.05, "the ICCT's small electric car is no longer about half")
s.claim(s.f("rp_socket") > s.f("rp_pertalite"), "energy from the socket no longer costs more than Pertalite's")
s.claim(s.f("upto1300") > 0.85, "most homes are no longer below the cable's need")
s.claim(abs(s.f("cable_w") - 2200) < 1, "the cable's minimum changed")
s.claim(0.42 < s.f("nickel_share") < 0.5, "the two provinces no longer hold nearly half of the new coal")
s.claim(6 < s.f("coal_ratio") < 7, "coal is no longer more than six times clean power")
s.claim(3 < s.f("morowali_x") < 3.5, "Morowali's extra gas is no longer more than three times")

s.chapter("hook", "The question", screen=(
    "A search box: the first question types in as it's said, the others drop in as suggestions, each lit while it's said. "
    "Then a car on a real Indonesia from orbit, a cable running from it to the horizon. Glimpses for each teaser: two car "
    "silhouettes on a scale; a chimney; a socket and a petrol pump with their prices hidden; a house's fuse box."), lines=[
    "Is an electric car really clean?",
    "Doesn't it just run on coal?",
    "Will it really save me money?",
    ("Can my house even charge one?", 0.6),      # viewers' questions in the search box: the first person is theirs, not the video's
    f"People have reason to ask. In {year('sales_year')}, about one new car in every {word('one_in_2025')} sold in Indonesia was electric. In the first nine months of 2026, it was one in every {word('one_in_2026')}.",
    f"An electric car has no exhaust pipe. But two in every three units on Indonesia's public grid came from coal in {year('grid_year')}.",
    s.line("So follow the cable back, and ask for proof. On one US government list, the hungriest electric car is a Bugatti, and the thriftiest petrol-only car is a Honda Civic. One of them uses less energy for every kilometre.", tease="bugatti"),
    s.line("Then the power station changes the sum, and the result depends on two things.", tease="plant"),
    s.line("Unit for unit, energy from your socket costs more than energy in Pertalite. Yet the electric car's bill is far smaller.", tease="socket"),
    s.line("And most of PLN's household customers have a connection too small for the cable that comes with the car.", tease="house"),
    ("By the end, you will know what it runs on, how much cleaner it is, what it costs, and what your house and roof can do for it.", 0.8),
])

s.chapter("cable", "The other end of the cable", screen=(
    "The opening picture of the page: three bands, coal, gas and oil, and clean, as thick as their shares, flow into one cable "
    "and on into a car whose battery fills. Then a year of driving: a stack of oil drums beside a heap of coal. Credits: ESDM's "
    "handbook, ICCT."), lines=[
    f"Start at the socket. In {year('grid_year')}, {pct('grid_coal')} of the electricity on Indonesia's public grid came from coal, counting PLN, the state power company, and the power it buys from others.",
    f"Gas and a little oil made {pct('grid_other')}. Hydro, geothermal and other clean sources made {pct('grid_clean')}.",
    f"Take a small electric car, the Wuling Air ev. A research group, the International Council on Clean Transportation, estimates it uses about {n('wuling_kwh', 1)} kilowatt-hours for every hundred kilometres. That's the unit on your electricity bill.",
    f"Over the {n('km_year')} kilometres a year the council assumes, at {year('grid_year')}'s mix, power stations burn about {n('coal_kg')} kilos of coal to charge it. A small petrol car, the Honda Brio, burns {about('litres', 2)} litres of petrol.",
    ("Litres and kilos can't be set side by side. To compare the two cars, you need one unit: energy.", 0.8),
])

s.chapter("twins", "One model, built both ways", screen=(
    "A Brio and a Wuling side by side, outlines overlaid: one is visibly smaller. Then twins: car pairs appear one by one, each a "
    "dot for electric and a dot for petrol on one scale, a line between them, until 27 rows fill the frame, the median marked. "
    "Then the Bugatti and the Civic on a balance. Credits: ICCT, US EPA and Department of Energy."), lines=[
    f"On the council's figures, the Brio takes {n('mj_gap', 1)} times the Wuling's energy for every kilometre. But the Wuling is a smaller car, with less than half the power.",
    "A fairer test is one model built both ways. The US Environmental Protection Agency lists official energy figures for the cars sold in America, petrol and electric, in the same units.",
    f"From model year {year('twin_first_year')} on, {n('twins')} models appear both ways in the same year. Call them twins. The test is set against the electric car: its thirstiest version against the thriftiest petrol one.",
    (f"In all {n('twins')} twins, the petrol version used more energy: about {n('twin_median', 1)} times as much in the typical pair, and about {n('twin_min', 1)} at the lowest.", 0.8),
    s.line(f"And the two ends of that {year('list_year')} list? In kilowatt-hours for every hundred kilometres, the {text('hungriest')} takes about {n('hungriest_kwh')}. The {text('thriftiest')} takes {n('thriftiest_kwh')}. At the plug, the Bugatti uses less.", hold=1.0, pays="bugatti"),
])

s.chapter("heat", "Where the petrol's energy goes", screen=(
    "A cutaway petrol engine in 3D, heat pouring from it. A hundred glowing units flow in; 20 reach the wheels in the city, 29 on "
    "the highway. Brake discs glow as a car stops. Then the page's chart: of a hundred units, petrol 11 and electric 55 pushing the "
    "car along in the city, 26 and 74 on the highway. Then the city test's speed against Jakarta's clock. Then a car in the sun, AC "
    "on. Credits: EPA test records, Oak Ridge National Laboratory, US Department of Energy, TomTom, AAA."), lines=[
    f"Why such a gap? From the agency's test records, by a method from Oak Ridge National Laboratory, you can work out what reached the wheels. In the typical petrol car, it was {pct('wheels_city')} of the fuel's energy on the city test, and {pct('wheels_hwy')} on the highway test.",
    "The rest, the US government's guide says, is mostly lost in the engine, primarily as heat.",
    f"The brakes take more. On the city test, {pct('brakes_city')} of what reached a petrol car's wheels later came off at the brakes, as heat again. Electric cars recover some of that.",
    (f"So count only the energy that pushed the car along, against air and tyres. Out of every hundred units on the city test: {n('job_p_city')} for petrol, {n('job_e_city')} for electric. On the highway test: {n('job_p_hwy')} and {n('job_e_hwy')}.", 0.8),
    (f"At that city share, on a day's {n('km_day')} kilometres, a Brio would lose about {n('day_lost')} kilowatt-hours before the wheels. The Wuling's whole day takes about {n('day_wuling')}. So a Brio's daily loss would run a Wuling for about {n('day_times', 1)} days.", 0.8),
    f"Stop-and-go widens the gap: about {n('gap_city', 1)} times on the twins' city figures, against {n('gap_hwy', 1)} on the highway figures. That city test averages about {n('test_kmh')} kilometres an hour. Central Jakarta in {year('jakarta_year')} averaged about {n('jakarta_kmh')}, by TomTom's figures, and these records don't show the gap at that speed.",
    (f"And the air conditioning? AAA, the American motoring club, tested {word('aaa_cars')} electric cars in a lab, reporting in {year('aaa_year')}. At {n('hot_c')} degrees with the AC on, their efficiency fell {n('aaa_pct')} percent from its level at {n('cool_c')} degrees. The US government's guide says AC can cut a petrol car's economy by more than {pct('ac_petrol')} under very hot conditions, and on electric cars the percentage can be larger.", 0.8),
])

s.chapter("plant", "Back at the power station", screen=(
    "The camera runs back along the cable to a coal plant. A hundred units of heat enter; 28 leave as electricity, 26 reach a "
    "socket, the rest rising as heat. Then five bars for the fuel burned over a hundred kilometres: Brio, the car the Brio's size on "
    "all coal and on the 2024 grid, the Wuling on both. Credits: PLN Statistics, ESDM's handbook, ICCT, US EPA."), lines=[
    f"So at the socket, an electric car takes about {pct('socket_pct')} of the energy of its petrol twin. But the socket isn't where the energy starts.",
    (f"An engine loses most of what it burns, and so does a coal plant. On PLN's and the energy ministry's figures, out of every hundred units of heat in the coal, about {n('to_socket')} reach your socket.", 0.6),
    f"Any fuel's energy can be counted in kilowatt-hours too. So count the fuel burned to go a hundred kilometres. The Brio's petrol holds about {n('fuel_brio')}. Charging the Wuling on the {year('grid_year')} grid burns about {n('fuel_w_grid')}.",
    f"But the Wuling is small. Worked out from the twins' {n('twin_median', 1)}, an electric car the Brio's size would burn about {n('fuel_s_grid')}: about {pct('s_grid_less')} less than the Brio. Depending on which official plant figures you use, that runs from {pct('end_less')} less to {pct('end_more')} more.",
    (f"If every unit came from coal, about {n('fuel_s_coal')}: about the same as the petrol car. And that Bugatti, on the {year('grid_year')} grid, would burn about {n('bug_fuel')}, over twice the Civic's {n('civic_fuel')}.", 0.8),
    s.line("What separates the two on energy is the third of the grid that isn't coal, and the size of the car.", hold=0.8, pays="plant"),
])

s.chapter("cleaner", "So is it actually cleaner?", screen=(
    "Two cars on a road through their whole lives, their climate-gas columns growing: making the car, making the battery, refining "
    "the petrol, burning the coal. Then the ladder from the page: how much less than petrol, row by row, as the grid and the car "
    "change. Credits: ICCT, and Kontan quoting ESDM for the limits."), lines=[
    "Fuel burned isn't the climate sum, though. That also counts what each fuel gives off, and everything behind it: making the car, making the battery, refining the petrol.",
    f"The council added that up for cars sold in Indonesia in {year('icct_year')}. A small petrol car comes to {n('g_petrol')} grams of climate-warming gas for every kilometre. A small electric car comes to {n('g_ev_lo')} to {n('g_ev_hi')}.",
    f"That's about half. But it assumes the grid gets cleaner over the {word('life_years')} years a car stays on the road.",
    f"Hold the grid as it was in {year('grid_year')}, and a sum on the council's figures for each fuel gives about {n('frozen_w')} percent less for the Wuling. For a car the Brio's size, about a quarter less. If every unit came from coal, about {n('coal_w')} percent, and {n('scaled_coal')} to {n('coal_s')} for the bigger car.",
    f"Those sums add the extracting, processing and transporting of the petrol, and use a global median for coal. At Indonesia's own emission limits for coal plants in 2023 and 2024, which aren't measurements, that all-coal car runs from {n('cap_less')} percent below the Brio to {n('cap_more')} above.",
    (f"And the battery? Making it comes to about {n('batt_g')} grams for every kilometre in a small car. Even with one replacement, on the council's improving grids, it comes out {n('replace_lo')} to {n('replace_hi')} percent below petrol.", 0.8),
])

s.chapter("bill", "What it costs to fill up", screen=(
    "A pump counter and a kWh meter race side by side over a hundred kilometres: Pertamax, Pertalite, home. Then two price tags per "
    "unit of energy, socket above Pertalite, and the energy bars beneath them, the pump's far longer. Then a price tag on the car "
    "itself. Credits: ICCT, Kompas TV, Okezone, PLN, Otosia, CNN Indonesia."), lines=[
    f"Now the bill. Home connections are sized in volt-amperes. On {n('va_small')} of them, a Wuling costs about {n('home_100')} rupiah to go a hundred kilometres. A Brio costs {n('pertalite_100')} on Pertalite, and about {n('pertamax_100')} on Pertamax.",
    s.line(f"Here's the odd part. Unit for unit, energy from your socket costs more: about {n('rp_socket')} rupiah, against {about('rp_pertalite', 2)} as Pertalite. The whole saving comes from using less of it: about {n('saved_year', 1)} million rupiah a year against Pertalite.", pays="socket"),
    f"Two things shrink that. The {n('va_rec')} connection PLN recommends comes with a higher rate. And the Wuling is small. A car the Brio's size would cost about {n('s_home')} to {n('s_big')} rupiah: {pct('s_home_pct')} to {pct('s_big_pct')} of Pertalite's cost.",
    (f"All of this is energy only. It leaves out the car itself: the Wuling Air ev is listed from about {n('air_price')} million rupiah.", 0.8),
])

s.chapter("house", "Can your house take it?", screen=(
    "A fuse box. Bars of PLN's household customers by connection size; the cable's need drawn across them, then PLN's recommended "
    "size far beyond the chart, with its thin sliver of homes. A bill for the upgrade builds up line by line. Then a charging clock: "
    "a full battery against a day's driving. Then Lebaran's record day as a rising counter. Credits: CNBC Indonesia, Kompas, PLN "
    "Statistics, detikFinance, detikOto, RRI."), lines=[
    "These sums assume you can plug in at home. Can you?",
    s.line(f"By figures reported in {text('va_as_of')}, {pct('upto1300')} of PLN's household customers are on {n('va1300')} volt-amperes or less. The cable that comes with an electric car needs at least {n('cable_w')}.", pays="house"),
    f"PLN recommends at least {n('va_rec')} for home charging, the size one installer gives for a {n('wall_kw')}-kilowatt wall charger. In {year('r3_year')}, about {pct('r3_share', 1)} of its household customers were on {n('r3_va')} or more. Moving up from {n('va1300')} normally costs about {n('upgrade_m', 1)} million rupiah.",
    f"How long does it take? A full {text('best_brand')} {text('best_model')} on the slow cable takes {n('atto_lo')} to {n('atto_hi')} hours, by one reviewer's reckoning. A day's {n('km_day')} kilometres in the Wuling takes about two and a half.",
    (f"A public charger costs more: about {n('public_100')} rupiah for a hundred kilometres in the Wuling, before any fee.", 0.8),
])

s.chapter("roof", "What about the panels on your roof?", screen=(
    "A roof in the sun, panels catching the light as they're named. A day runs midnight to midnight: panel hours, an example car's "
    "day, PLN's discount hours as three bands that don't line up. A meter refuses the power going out. Credits: World Bank, PT ICA, "
    "VIVA, Masko Electrical, CNBC Indonesia, Liputan6, ESDM Regulation 2/2024, Builder.id."), lines=[
    f"All of that is grid power. What if you made your own? On paper, a day's driving takes about {word('panels')} panels: roughly {n('roof_lo')} to {n('roof_hi')} million rupiah at one installer's price. Another estimate runs to {n('viva_lo')} to {n('viva_hi')} million.",
    f"The catch is the clock. Panels are productive from about nine to three, by one installer's reckoning. PLN's president director has said an electric car is like a mobile phone, charged at night, at home.",
    f"And since {year('rule_year')}, power your panels send to the grid isn't counted on your bill.",
    (f"So panels work when the car is home by day. Or add a battery: another {n('batt_lo')} to {n('batt_hi')} million rupiah to store one day's driving.", 0.8),
])

s.chapter("battery", "What's in the battery?", screen=(
    "A pie of the world's nickel fills two thirds. A battery opens: iron and phosphate, nickel crossed out. A waffle of the cars sold "
    "in 2025, a square for each thousand, those known to have no nickel lit, the rest 'not checked'. Then a waffle of where the "
    "nickel went, as a range of two estimates. Credits: USGS, Gaikindo via KatadataOTO, CnEVPost, detikOto, DENZA, CREA, CORE Indonesia via Bisnis."), lines=[
    f"Next, the car itself. In {year('ni_year')}, Indonesia mined {pct('ni_share')} of the world's nickel. Is it in your car?",
    f"At least {pct('lfp_share')} of the electric cars sold here in {year('ev_year')} have none, including the best-seller, the {text('best_brand')} {text('best_model')}. Their batteries are LFP, short for lithium iron phosphate, made with iron instead of nickel.",
    (f"So where did the nickel go? Two estimates put stainless steel at {n('stain_lo')} to {n('stain_hi')} percent of it, and electric-car batteries at {n('batt_ni_lo')} to {n('batt_ni_hi')}.", 0.8),
])

s.chapter("parks", "The coal at the nickel parks", screen=(
    "Relief map of Indonesia; coal columns rise, North Maluku and Central Sulawesi highest; a thin clean column beside them. A "
    "satellite (Sentinel-5P) passes over real-colour Sulawesi. The nitrogen dioxide map plays from 2019 to 2026, the parks "
    "brightening. Credits: ESDM, ICCT, US EPA, KNMI/TEMIS ('Contains modified Copernicus Sentinel data 2018–2026, processed by KNMI')."), lines=[
    f"The nickel boom has its own mark. From {year('y0')} to {year('yc')}, Indonesia added {about('coal_added_gw', 2)} gigawatts of coal power, more than six times the clean power it added.",
    f"Nearly half of that new coal is in North Maluku and Central Sulawesi, where nickel is smelted, and {pct('captive')} of it was built by companies for their own use. It isn't in the council's count: its battery figure is for LFP batteries made in China.",
    "These nickel industrial parks show up from space. A satellite measures nitrogen dioxide, a gas from burning fuel. It lasts only hours, so it stays close to where it's made. The US Environmental Protection Agency says breathing a lot of it irritates the airways.",
    ("Watch the nickel parks of Sulawesi and Halmahera.", 4.5),
    (f"Against the countryside around it, Morowali had more than three times as much extra gas in {year('no2_b')} as in {year('no2_a')}. Over Weda Bay it rose from almost none. A satellite can't split that between power plants and smelters.", 0.8),
])

s.chapter("street", "The air on your street", screen=(
    "A Jakarta street map, traffic thinning from midweek to Sunday. Two big numbers: nitrogen dioxide about 26% lower, fine dust "
    "about 4% lower with its range crossing zero. Credits: Sentinel-5P for the gas, the US Embassy's monitors for the dust, compared in the transport study on openstudy.id."), lines=[
    f"And the air on your own street? No measurement of what electric cars do there could be found. The nearest evidence is Jakarta's Sundays, when traffic thins out.",
    (f"Against midweek days with the same weather, nitrogen dioxide over the city is about {n('no2_sun')} percent lower. Fine dust is about {n('pm_sun')} percent lower: too little to tell from no change.", 0.8),
])

s.chapter("close", "So, how clean is it?", screen=(
    "The answer in three short lines. Then Vietnam's and Indonesia's sun and wind grow side by side, Vietnam's rising. Then the "
    "address types out and holds; the end card with the as-of line. Credits: ICCT, Ember via Our World in Data."), lines=[
    f"So, how clean is your electric car? At the socket, it takes about {pct('socket_pct')} of the energy of its petrol twin. At the power station, most of that lead goes.",
    (f"Over its whole life, on the council's figures, it causes about half the climate-warming gas if the grid improves. If the grid stays as it was in {year('grid_year')}, from about a quarter to {n('frozen_w')} percent less.", 0.8),
    f"What would make it cleaner? In these sums, the grid and the car's size. For cars sold in {year('renew_year')}, fully on renewable power, the council puts the cut against petrol at {n('renew_lo')} to {n('renew_hi')} percent.",
    (f"And grids can move. In {year('nb_latest')}, sun and wind made {n('idn_sw', 1)} percent of Indonesia's electricity. Vietnam, still {n('vnm_coal')} percent coal, raised its share from {n('vnm_first', 1)} percent in {year('nb_first')} to {n('vnm_last', 1)} percent.", 1.0),
    "On the website, you can do your own sums for your driving, find your province, and play the satellite map.",
    (s.url_spoken + ".", 3.0),
])

s.done()
