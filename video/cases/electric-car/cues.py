"""The sound effects, each on a line's start ("hook.2") or end ("hook.2$"), a spoken word ("heat.3:brakes") or a chapter's start
("@cable"). Few and quiet. Every sound starts when its picture starts and is over when its picture stops, so the offsets are the
scenes' own (scenes.js), and a long file is cut to its picture with ln. data-tick is a 5.5 s rattle and count a steady 3 s, so
neither ever plays whole; fill peaks only at 1.5 s, so it sits on nothing here (the owner, 2026-11-05: "the sound stays ... it
sounds keep running even though the animation stop"). tick is one click, for one thing landing."""
import json
import math
from pathlib import Path

FIG = {x["id"]: x["value"] for x in json.loads((Path(__file__).resolve().parent / "figures.json").read_text())["figures"]}
TICK = 0.35         # about as loud as the other small sounds (-28 dB)


def cues(cue, series):
    def ticks(at, n, step, plus=0.1, gain=TICK):         # a click as each small thing comes in
        series("tick", at, n, step, plus=plus, gain=gain)

    def rattle(at, plus, ln):                            # cubes landing too fast to count: the rattle, for exactly as long as they land
        cue("data-tick", at, plus, 0.16, ln=ln, fout=0.3)

    def blocks(at, plus, value):                         # a stack in the bill scene: value / 10,000 blocks, a tick as each lands
        n = value / 10000
        d = min(1.3, 0.2 * n + 0.3)
        for i in range(math.ceil(n)):
            cue("tick", at, plus + min(i + 0.6, n) / n * d, TICK)

    # the openers sweep in
    for ch in ("cable", "twins", "heat", "plant", "cleaner", "street", "battery", "bill", "house", "roof", "close"):
        cue("whoosh", "@" + ch, -0.1, 0.26)
    # each section's conclusion comes in on one quiet note
    for ln in ("cable.5", "twins.7", "heat.7", "plant.6", "cleaner.6", "street.7", "bill.5", "house.5", "roof.5", "battery.4"):
        cue("chime", ln, -0.1, 0.09)
    # 1 the question: the search box, the cars lighting, the blocks, the row of models
    for ln in ("hook.2", "hook.3", "hook.4"):
        cue("blip", ln, -0.12, 0.22)
    cue("blip", "hook.5:13", -0.7, 0.22)
    cue("blip", "hook.5:17", -0.6, 0.22)
    cue("thud", "hook.6:66", -0.3, 0.26)
    cue("sonar", "hook.7:them", -0.18, 0.14)             # the question mark pops
    cue("rise", "hook.8", 0.2, 0.12, ln=1.3, fout=0.3)
    cue("rise", "hook.8:Yet", 0.2, 0.12, ln=1.3, fout=0.3)
    cue("buzz", "hook.9:connection", -0.1, 0.16)
    for i in range(4):
        cue("blip", "hook.10", i * 0.55, 0.2)            # the four models, one by one
    # 2 the cable: the bands draw, the phones come in, the number, the cubes land
    cue("laser-draw", "cable.1:66", -0.3, 0.18)
    cue("laser-draw", "cable.2", -0.1, 0.16)
    cue("count", "cable.3:estimates", -0.1, 0.16, ln=0.6, fout=0.3)
    rattle("cable.4:power", -0.3, 3.2)
    rattle("cable.4:Honda", 0.0, 3.2)
    # 3 the twins: a tick for each pair as it comes in
    cue("thud", "twins.2:Brio", -0.3, 0.24)
    cue("rise", "twins.3", 0.1, 0.12)
    n = int(FIG["twins"])
    ticks("twins.4", n, min(0.2, 4.6 / n), plus=0.2)
    cue("chime", "twins.5:typical", -0.3, 0.16)
    cue("laser-zap", "twins.5:That", 0.2, 0.16)
    cue("laser-zap", "twins.5:That", 0.8, 0.16)
    cue("chime", "twins.6:plug", -0.2, 0.16)
    cue("laser-zap", "twins.6:about", -0.2, 0.2)
    cue("laser-zap", "twins.6:kilometres", -0.2, 0.2)
    # 4 the heat
    rattle("heat.1", 0.1, 2.0)
    cue("rise", "heat.1:percent", -0.5, 0.12, ln=0.9, fout=0.25)
    cue("rumble", "heat.2", -0.1, 0.14, ln=1.5, fin=0.3, fout=0.6)
    cue("thud", "heat.3:44", -0.3, 0.2)
    cue("rise", "heat.3:recover", -0.8, 0.1, ln=1.3, fout=0.3)    # the electric car slows, its battery filling (1.9 s)
    cue("laser-zap", "heat.5:petrol", -0.2, 0.18)
    cue("laser-zap", "heat.5:electric", -0.2, 0.18)
    cue("laser-zap", "heat.6:Brio", -0.1, 0.18)
    cue("blip", "heat.4:electric", -0.4, 0.18)
    cue("blip", "heat.4:petrol", -0.3, 0.18)
    # 5 the power station
    cue("rise", "plant.2", -0.1, 0.12)
    cue("count", "plant.2:reach", -0.5, 0.16, ln=0.6, fout=0.3)
    cue("laser-draw", "plant.2:reach", 0.3, 0.14, ln=1.2, fout=0.3)   # the bar of the coal's heat fills to the socket's share
    cue("laser-zap", "plant.3:Brio's", -0.1, 0.18)
    cue("laser-zap", "plant.3:Wuling", -0.1, 0.18)
    cue("laser-zap", "plant.4:size", -0.7, 0.18)
    cue("laser-zap", "plant.5", 0.0, 0.18)
    cue("blip", "plant.5:Bugatti", -0.3, 0.16)
    # 6 cleaner
    cue("blip", "cleaner.1:gives", -0.5, 0.18)
    cue("blip", "cleaner.1:car", -0.68, 0.18)            # the scene cues on "making"; these are that word's times
    cue("blip", "cleaner.1:battery", -0.68, 0.18)
    cue("blip", "cleaner.1:refining", -0.2, 0.18)
    cue("rise", "cleaner.2:petrol", -0.3, 0.14)
    cue("rise", "cleaner.2:electric", -0.3, 0.12)
    cue("chime", "cleaner.3:Yes", -0.35, 0.14)
    cue("laser-zap", "cleaner.4:Wuling", -0.2, 0.16)
    cue("laser-zap", "cleaner.4:Brio's", -0.2, 0.16)
    cue("laser-zap", "cleaner.4:coal", -0.2, 0.16)
    cue("thud", "cleaner.5:No", -0.2, 0.18)
    cue("chime", "cleaner.5:grams", -0.5, 0.14)
    # 7 the bill: a tick as each block of money lands
    cue("chime", "bill.1:To", -0.2, 0.14)
    blocks("bill.1:Wuling", -0.2, FIG["home_100"])
    blocks("bill.1:Brio", -0.2, FIG["pertalite_100"])
    blocks("bill.1:Pertalite", 0.3, FIG["pertamax_100"])
    cue("laser-zap", "bill.2:energy", -0.1, 0.16)
    cue("laser-zap", "bill.2:Pertalite", -0.2, 0.16)
    cue("chime", "bill.2:saving", -0.3, 0.16)
    cue("blip", "bill.2:every", -0.3, 0.16)              # the plate
    cue("laser-zap", "bill.3:size", -0.5, 0.16)
    # 8 the house
    cue("rise", "house.2", 0.1, 0.12)
    cue("thud", "house.2:percent", -0.6, 0.2)
    cue("blip", "house.2:Think", 0.1, 0.16)              # the pipes
    cue("count", "house.3:recommends", -0.4, 0.14, ln=0.6, fout=0.3)
    cue("blip", "house.3:homes", 0.4, 0.16)              # the lit dots come in
    cue("laser-zap", "house.4:slow", -0.7, 0.16)
    cue("laser-zap", "house.4:Wuling", -0.7, 0.16)
    cue("rise", "house.4:plug", -0.25, 0.1, ln=1.5, fout=0.3)      # the battery sign fills, "plug" to "done" (1.7 s)
    # 9 the roof
    cue("chime", "roof.1:paper", -0.3, 0.14)
    series("blip", "roof.1:four", 4, 0.2, plus=-0.3)
    cue("rise", "roof.2:Panels", -0.2, 0.12, ln=1.1, fout=0.3)
    cue("buzz", "roof.3:isn't", -0.2, 0.14)
    cue("rise", "roof.4:battery", -0.3, 0.12, ln=0.9, fout=0.3)
    # 10 the battery
    cue("rise", "battery.1:mined", -0.5, 0.14, ln=1.4, fout=0.4)
    cue("rise", "battery.2:Their", -0.3, 0.12)
    cue("laser-zap", "battery.3:stainless", -0.2, 0.14)
    cue("laser-zap", "battery.3:electric", -0.2, 0.14)
    # 12 the street
    cue("blip", "street.1:Sundays", -0.3, 0.18)
    cue("sat", "street.2", -0.2, 0.12, ln=3.6, fin=0.7, fout=1.1)      # the satellite's pass
    cue("rise", "street.2:about", -0.2, 0.12, ln=1.1, fout=0.3)
    cue("rise", "street.2:Fine", 0.0, 0.12, ln=1.1, fout=0.3)
    rattle("street.3", -0.2, 1.6)                          # the cars land
    cue("rise", "street.3:16", -0.5, 0.12, ln=1.0, fout=0.3)   # at most 16 light up
    cue("laser-zap", "street.4:cars", -0.3, 0.16)
    cue("laser-zap", "street.4:Trucks", -0.3, 0.16)
    cue("rise", "street.5:fall", -0.3, 0.12, ln=0.8, fout=0.3)
    cue("laser-draw", "street.5:satellite", -0.1, 0.12, ln=1.4, fout=0.3)
    cue("blip", "street.6:brakes", -0.3, 0.16)
    cue("rise", "street.6:OECD", -0.2, 0.12, ln=0.8, fout=0.3)
    # 13 the close: each answer as it lands
    cue("chime", "close.1:Cleaner", -0.2, 0.14)
    cue("blip", "close.3:Mostly", -0.2, 0.18)
    cue("chime", "close.4:To", -0.2, 0.14)
    cue("thud", "close.5:In", -0.2, 0.16)
    cue("chime", "close.6:renewable", -0.5, 0.14)
    cue("end", "close.8", -0.2, 0.28)
