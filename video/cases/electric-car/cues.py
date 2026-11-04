"""The sound effects, each on a line's start ("hook.2") or end ("hook.2$"), a spoken word ("heat.3:brakes") or a chapter's start
("@cable"). Few and quiet; every sound sits on something that moves on screen, never under a word that matters."""


def cues(cue, series):
    # the openers sweep in
    for ch in ("cable", "twins", "heat", "plant", "cleaner", "bill", "house", "roof", "battery", "parks", "street", "close"):
        cue("whoosh", "@" + ch, -0.1, 0.26)
    # 1 the question: the search box, the cars lighting, the blocks, the row of models
    for ln in ("hook.2", "hook.3", "hook.4"):
        cue("blip", ln, -0.12, 0.22)
    cue("blip", "hook.5:eight", -0.4, 0.22)
    cue("blip", "hook.5:six", -0.3, 0.22)
    cue("thud", "hook.6:two", 0.1, 0.26)
    cue("sonar", "hook.7:them", 0.3, 0.14)
    cue("rumble", "hook.8", 0.0, 0.14, ln=3.0, fin=0.4, fout=1.0)
    cue("fill", "hook.9", 0.5, 0.14)
    cue("buzz", "hook.10:connection", -0.1, 0.16)
    for w in ("runs", "cleaner", "costs", "house"):
        cue("blip", "hook.11:" + w, -0.3, 0.2)
    # 2 the cable: the bands draw, the cubes drop
    cue("laser-draw", "cable.1:came", -0.5, 0.18)
    cue("laser-draw", "cable.2", -0.1, 0.16)
    cue("count", "cable.3:estimates", 0.1, 0.16)
    series("data-tick", "cable.4:power", 7, 0.42, plus=0.0)
    series("data-tick", "cable.4:Honda", 7, 0.42, plus=0.4)
    # 3 the twins
    cue("thud", "twins.1:Brio", -0.2, 0.24)
    cue("rise", "twins.2", -0.1, 0.12)
    series("data-tick", "twins.3:models", 14, 0.17, plus=-0.4)
    cue("chime", "twins.4:typical", 0.0, 0.16)
    cue("laser-zap", "twins.5:Bugatti", -0.3, 0.2)
    cue("laser-zap", "twins.5:Civic", -0.2, 0.2)
    cue("chime", "twins.5:plug", 0.0, 0.16)
    # 4 the heat
    series("data-tick", "heat.1", 8, 0.22, plus=0.1)
    cue("fill", "heat.1:percent", -0.3, 0.12)
    cue("rumble", "heat.2", 0.2, 0.14, ln=3.2, fin=0.5, fout=1.2)
    cue("thud", "heat.3:percent", -0.3, 0.2)
    cue("laser-zap", "heat.4:petrol", -0.2, 0.18)
    cue("laser-zap", "heat.4:electric", -0.2, 0.18)
    cue("laser-zap", "heat.5:Brio", -0.1, 0.18)
    cue("laser-draw", "heat.6", 0.1, 0.16)
    cue("blip", "heat.7:efficiency", -0.1, 0.18)
    cue("blip", "heat.7:petrol", 0.0, 0.18)
    # 5 the power station
    cue("rise", "plant.2", 0.2, 0.12)
    cue("count", "plant.2:reach", -0.4, 0.16)
    cue("laser-zap", "plant.3:Brio's", 0.0, 0.18)
    cue("laser-zap", "plant.3:Wuling", 0.0, 0.18)
    cue("laser-zap", "plant.4:size", -0.7, 0.18)
    cue("laser-zap", "plant.5", 0.0, 0.18)
    cue("laser-zap", "plant.5:Bugatti", -0.1, 0.18)
    cue("chime", "plant.6:third", -0.1, 0.16)
    # 6 cleaner
    for w in ("gives", "car", "battery", "refining"):
        cue("blip", "cleaner.1:" + w, -0.2, 0.18)
    cue("rise", "cleaner.2:petrol", -0.3, 0.14)
    cue("rise", "cleaner.2:electric", -0.3, 0.12)
    cue("laser-zap", "cleaner.4:Wuling", 0.0, 0.16)
    cue("laser-zap", "cleaner.4:Brio's", 0.0, 0.16)
    cue("laser-zap", "cleaner.4:coal", 0.0, 0.16)
    cue("fill", "cleaner.5:below", -0.3, 0.14)
    cue("chime", "cleaner.6:grams", -0.2, 0.14)
    # 7 the bill
    series("data-tick", "bill.1:Wuling", 3, 0.2, plus=0.0)
    series("data-tick", "bill.1:Brio", 6, 0.18, plus=0.0)
    series("data-tick", "bill.1:Pertalite", 7, 0.16, plus=0.3)
    cue("laser-zap", "bill.2:energy", 0.0, 0.16)
    cue("laser-zap", "bill.2:Pertalite", -0.2, 0.16)
    cue("chime", "bill.2:saving", 0.0, 0.16)
    cue("laser-zap", "bill.3:size", -0.5, 0.16)
    # 8 the house
    cue("rise", "house.2", 0.1, 0.12)
    cue("thud", "house.2:percent", -0.4, 0.2)
    cue("count", "house.3:recommends", -0.3, 0.14)
    cue("blip", "house.3:customers", 0.8, 0.16)
    cue("laser-zap", "house.4:slow", -0.7, 0.16)
    cue("laser-zap", "house.4:Wuling", -0.7, 0.16)
    # 9 the roof
    series("blip", "roof.1:panels", 4, 0.2, plus=-0.3)
    cue("rise", "roof.2:Panels", -0.2, 0.12)
    cue("buzz", "roof.3:isn't", -0.2, 0.14)
    cue("fill", "roof.4:battery", -0.2, 0.12)
    # 10 the battery
    cue("fill", "battery.1:mined", -0.4, 0.14)
    cue("rise", "battery.2:LFP", -0.2, 0.12)
    cue("laser-zap", "battery.3:stainless", 0.0, 0.14)
    cue("laser-zap", "battery.3:electric", 0.0, 0.14)
    # 11 the parks
    cue("laser-beam", "parks.2:smelted", -0.8, 0.14, ln=2.4, fin=0.2, fout=0.8)
    cue("sat", "parks.3:satellite", -0.4, 0.14, ln=8.0, fin=1.0, fout=2.0)
    cue("sonar", "parks.4", 0.2, 0.12)
    cue("rise", "parks.5:three", -0.3, 0.12)
    # 12 the street
    cue("blip", "street.1:Sundays", -0.2, 0.18)
    cue("fill", "street.2:nitrogen", 0.0, 0.14)
    cue("fill", "street.2:Fine", 0.0, 0.14)
    # 13 the close
    cue("chime", "close.2:half", -0.2, 0.14)
    cue("blip", "close.3:run", -0.3, 0.18)
    cue("thud", "close.3:households", -0.3, 0.18)
    cue("chime", "close.4:renewable", 0.2, 0.14)
    cue("laser-draw", "close.5:raised", -0.1, 0.14)
    cue("end", "close.7", -0.2, 0.28)
