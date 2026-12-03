"""The transport video's effects (stage B1, 30 November 2026: chapters 1 to 3; stage B2: chapters 4 to 10). Each sits on the moment its
picture moves (scenes.body*.js) and lasts as long as that picture moves: long files are cut with ln. Quiet under the voice; the
score carries the rest. Words are found exactly as timings.json has them, punctuation included (w() throws on a word the voice
did not say), the way the scenes' wx() finds them. Run `vk score` before `vk sound` (no score exists yet)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "assets" / "story.json").read_text())
L = {l["id"]: l for l in S["lines"]}
C = {c["id"]: c for c in S["chapters"]}


def w(line, word, nth=1, plus=0.0):
    """When the nth word of a line equal to `word` (exactly, punctuation included) is said, as the scenes' wx() finds it."""
    hits = [x[1] for x in L[line]["words"] if x[0] == word]
    if len(hits) < nth:
        raise ValueError(f"no word {word!r} ({nth}) in {line}")
    return hits[nth - 1] + plus


def at(line, plus=0.0):
    return L[line]["start"] + plus


def end(line, plus=0.0):
    return L[line]["end"] + plus


def cues(cue, series):
    # ── 1 the question ──
    cue("whoosh", 0.15, 0, 0.05, ln=1.4, fin=0.4, fout=0.8)                      # the map before dawn comes up
    cue("rise", w("hook.5", "4.4", plus=0.1), 0, 0.12, ln=1.6, fout=0.6)        # the lines of light run
    cue("whoosh", at("hook.6", 0.1), 0, 0.14, ln=1.4, fin=0.2, fout=0.5)       # the dive to the street
    for word in ("riders,", "share", "walk,", "speed", "cost."):
        cue("tick", w("hook.6", word, plus=-0.1), 0, 0.22)                     # each lamp named
    cue("thud", w("hook.6", "cost.", plus=0.5), 0, 0.2)                          # the sealed card
    cue("laser-zap", w("hook.7", "riders", plus=-0.3), 0, 0.1, ln=0.9, fout=0.4)   # the bar past its outline
    cue("rise", w("hook.7", "asks", plus=0.2), 0, 0.1, ln=1.6, fout=0.5)        # the staircase
    cue("data-tick", w("hook.8", "motorbike", plus=-0.3), 0, 0.08, ln=2.6, fout=0.6)   # the motorbikes leave
    cue("chime", at("hook.10", 0.1), 0, 0.12, ln=1.0, fout=0.5)                 # the promise's box
    # ── 2 one morning ──
    cue("tick", w("commute.1", "BPS,", plus=-0.1), 0, 0.18)
    cue("sat", w("commute.2", "crosses", plus=-0.2), 0, 0.08, ln=1.6, fout=0.6)
    cue("data-tick", w("commute.3", "seven", plus=0.1), 0, 0.08, ln=3.6, fout=0.8)   # the lights stream in
    cue("whoosh", at("commute.4", -0.1), 0, 0.12, ln=1.2, fout=0.5)            # down to the road
    cue("data-tick", w("commute.4", "79", plus=0.0), 0, 0.08, ln=4.5, fout=1.0)      # the 79 roll out
    cue("data-tick", w("commute.5", "public", plus=0.0), 0, 0.06, ln=3.0, fout=0.8)  # the 20 roll out
    cue("blip", w("commute.7", "first", plus=0.6), 0, 0.2)                       # the first lamp flickers
    # ── 3 riders ──
    cue("tick", w("riders.2", "getting", plus=0.55), 0, 0.22)                    # gate 1
    cue("tick", w("riders.2", "change", plus=0.6), 0, 0.22)                      # gate 2
    for word in ("KRL,", "TransJakarta,", "MRT,", "light-rail", "airport"):
        cue("whoosh", w("riders.3", word, plus=-0.6), 0, 0.06, ln=1.0, fout=0.5)   # each pulls in
    cue("fill", w("riders.4", "2025,", plus=0.2), 0, 0.08, ln=2.0, fout=0.6)    # the bars grow
    cue("laser-zap", w("riders.4", "last", plus=-0.2), 0, 0.1, ln=0.9, fout=0.4)   # the part above the glass
    cue("data-tick", w("riders.5", "TransJakarta.", plus=-0.3), 0, 0.06, ln=1.6, fout=0.4)   # the bus gate's counter spins
    cue("chime", w("riders.6", "yes.", plus=-0.1), 0, 0.14, ln=1.2, fout=0.6)   # the first lamp lights
    cue("rise", w("riders.7", "target", plus=0.1), 0, 0.1, ln=1.4, fout=0.5)    # the stairs
    # ── 4 the share of trips ──
    c = C["share"]["start"]
    cue("blip", c + 1.7, 0, 0.12)                                                # the second lamp's pointer
    cue("thud", w("share.2", "master", plus=-0.1), 0, 0.12, ln=0.5, fout=0.3)   # the master plan's plaque
    cue("data-tick", w("share.2", "carry", plus=-0.2), 0, 0.07, ln=1.4, fout=0.4)    # the bays fill
    cue("thud", w("share.3", "agency", plus=-0.2), 0, 0.1, ln=0.5, fout=0.3)
    series("tick", w("share.3", "each", plus=-0.1), 7, (w("share.3", "2025,") - w("share.3", "each")) / 6, gain=0.1)   # the yearly bars
    series("tick", w("share.4", "equal", plus=-0.2), 6, (w("share.4", "stand") - w("share.4", "equal")) / 6, gain=0.12)  # the light up the steps
    cue("whoosh", w("share.4", "stand", plus=0.2), 0, 0.06, ln=0.9, fout=0.4)   # the glass column drops
    cue("rise", w("share.4", "by", plus=-0.1), 0, 0.07, ln=0.9, fout=0.4)       # the gap glows
    cue("tick", w("share.5", "own", plus=0.2), 0, 0.14)                          # the agency's line
    cue("chime", w("share.5", "met", plus=-0.1), 0, 0.08, ln=0.9, fout=0.5)     # met
    cue("data-tick", at("share.6", 0.2), 0, 0.06, ln=0.9, fout=0.3)             # Jakarta's hundred
    cue("data-tick", w("share.6", "Twelve", plus=0.0), 0, 0.05, ln=1.8, fout=0.4)   # the twelve kinds drive in
    cue("rise", w("share.7", "TransJakarta", plus=0.0), 0, 0.06, ln=1.2, fout=0.4)  # the 12 pulse
    cue("chime", w("share.8", "no.", plus=-0.1), 0, 0.12, ln=1.2, fout=0.6)     # the second lamp lights
    cue("data-tick", at("share.9", 0.2), 0, 0.05, ln=1.8, fout=0.4)             # the dotted walk
    cue("blip", w("share.9", "third", plus=0.1), 0, 0.12)                       # the third lamp's pointer
    # ── 5 a stop within a walk ──
    c = C["reach"]["start"]
    cue("whoosh", c + 0.6, 0, 0.1, ln=1.2, fout=0.5)                             # the road sinks into the map
    cue("data-tick", at("reach.1", -0.6), 0, 0.06, ln=2.6, fout=0.6)            # the stations fall
    cue("whoosh", at("reach.2", -0.6), 0, 0.1, ln=1.2, fout=0.5)                # down to one stop
    cue("whoosh", at("reach.2", 0.6), 0, 0.05, ln=1.0, fout=0.4)                # the bus comes
    cue("tick", w("reach.2", "frequent", plus=0.1), 0, 0.12)                    # the clock
    cue("whoosh", w("reach.2", "where", plus=0.6), 0, 0.05, ln=1.2, fout=0.5)   # the next bus
    cue("rise", w("reach.2", "ten", plus=-0.6), 0, 0.07, ln=1.6, fout=0.5)      # the paths of light
    cue("whoosh", at("reach.3", -0.25), 0, 0.09, ln=1.2, fout=0.5)              # back up to the map
    cue("data-tick", w("reach.3", "Jakarta,", plus=0.5), 0, 0.06, ln=1.0, fout=0.3)   # the 24 light
    cue("rise", w("reach.3", "Jakarta,", plus=1.3), 0, 0.06, ln=0.8, fout=0.3)  # Jakarta's bar
    cue("tick", w("reach.3", "percent.", plus=-0.6), 0, 0.14)                   # the one lights
    cue("blip", w("reach.4", "minimum.", plus=0.0), 0, 0.1)                     # a minimum
    cue("rise", w("reach.5", "surrounding", plus=0.0), 0, 0.05, ln=0.8, fout=0.3)   # greyed
    cue("data-tick", w("reach.6", "says", plus=0.3), 0, 0.06, ln=1.8, fout=0.4)  # the 92 light
    cue("chime", w("reach.7", "people.", plus=-0.4), 0, 0.12, ln=1.2, fout=0.6)  # the third lamp lights
    cue("whoosh", at("reach.8", -0.3), 0, 0.1, ln=1.2, fout=0.5)                # down to one door
    # ── 6 as fast as a motorbike? ──
    c = C["time"]["start"]
    cue("thud", at("time.1", -0.2), 0, 0.1, ln=0.5, fout=0.3)                    # the model's plaque
    cue("blip", w("time.1", "No,", plus=-0.3), 0, 0.12)                          # the fourth lamp's pointer
    cue("whoosh", w("time.2", "motorbike", plus=0.1), 0, 0.06, ln=1.6, fout=0.6)   # the motorbike's run
    series("tick", w("time.2", "door", plus=0.0), 7, 0.26, gain=0.07)            # footprints
    cue("whoosh", w("time.2", "wait", plus=-0.4), 0, 0.05, ln=1.0, fout=0.4)     # the bus comes
    cue("whoosh", w("time.2", "changes.", plus=0.45), 0, 0.05, ln=1.0, fout=0.4)   # the train
    cue("data-tick", at("time.3", 0.25), 0, 0.07, ln=1.8, fout=0.4)             # the hundred set off
    cue("chime", w("time.3", "one", plus=0.9), 0, 0.08, ln=0.9, fout=0.5)       # 1.5x: three in
    cue("rise", w("time.4", "finds", plus=-0.3), 0, 0.06, ln=1.4, fout=0.5)     # the rings
    cue("whoosh", w("time.5", "angkot,", plus=-0.4), 0, 0.05, ln=1.0, fout=0.4)    # the angkot pulls up
    cue("whoosh", w("time.5", "four", plus=-0.4), 0, 0.05, ln=1.8, fout=0.6)   # the four local buses come
    cue("data-tick", at("time.6", 0.2), 0, 0.06, ln=4.4, fout=0.6)              # the dial runs on
    cue("whoosh", w("time.6", "It", plus=-0.1), 0, 0.05, ln=1.0, fout=0.4)     # the ojek pulls up
    cue("tick", w("time.6", "fare.", plus=0.4), 0, 0.12)                        # the fare's coin
    cue("data-tick", w("time.6", "percent", plus=-0.6), 0, 0.06, ln=1.1, fout=0.3)   # twenty-one ringed
    cue("fill", w("time.7", "set", plus=-0.2), 0, 0.06, ln=1.8, fout=0.5)       # the bands rise
    cue("rise", w("time.7", "rough,", plus=-0.3), 0, 0.06, ln=0.9, fout=0.4)    # the frosted ring
    cue("chime", w("time.8", "no,", plus=-0.1), 0, 0.12, ln=1.2, fout=0.6)      # the fourth lamp lights
    cue("rise", w("time.8", "failed", plus=-0.1), 0, 0.06, ln=0.8, fout=0.3)    # its frosted ring
    # ── 7 cheaper? ──
    c = C["cost"]["start"]
    cue("blip", c + 1.6, 0, 0.12)                                                # the fifth lamp's pointer
    # (stage C: one coin at each payment, as the picture now has it: no stacks)
    cue("tick", w("cost.2", "fares", plus=-0.2), 0, 0.12); cue("tick", w("cost.2", "fares", plus=0.6), 0, 0.12)   # a coin at the fare gate, there and back
    cue("tick", w("cost.2", "ojek", plus=1.0), 0, 0.12)                          # the ojek's coin
    cue("tick", w("cost.2", "fuel", plus=-0.3), 0, 0.12)                         # a coin at the pump
    cue("blip", w("cost.2", "parking", plus=-0.2), 0, 0.08)                      # the barrier lifts
    cue("tick", w("cost.2", "parking", plus=0.0), 0, 0.12)                       # a coin at the barrier
    cue("data-tick", w("cost.3", "all", plus=-0.2), 0, 0.06, ln=0.9, fout=0.3)  # the block
    cue("whoosh", w("cost.4", "Where", plus=0.0), 0, 0.05, ln=1.1, fout=0.4)    # the 61 slide away
    cue("rise", w("cost.4", "costs", plus=0.0), 0, 0.06, ln=0.9, fout=0.4)      # the 77% bar
    cue("blip", w("cost.5", "pays", plus=-0.3), 0, 0.08); cue("tick", w("cost.5", "pays", plus=0.1), 0, 0.12)   # the barrier lifts; a coin
    cue("data-tick", w("cost.5", "fewer", plus=-0.2), 0, 0.05, ln=1.0, fout=0.3)   # lit trips go dark
    cue("whoosh", w("cost.5", "twice", plus=0.1), 0, 0.05, ln=1.6, fout=0.6)    # the ojeks ride past
    cue("data-tick", w("cost.5", "ride", plus=-0.4), 0, 0.05, ln=1.2, fout=0.3)   # lit trips go dark again
    cue("fill", w("cost.6", "set", plus=-0.6), 0, 0.06, ln=1.6, fout=0.5)       # the cost bands rise
    cue("rise", w("cost.6", "commutes.", plus=-0.6), 0, 0.06, ln=0.9, fout=0.4)   # the frosted ring
    cue("chime", w("cost.7", "some", plus=-0.2), 0, 0.12, ln=1.2, fout=0.6)     # the fifth lamp lights
    cue("rise", w("cost.7", "failed", plus=-0.1), 0, 0.06, ln=0.8, fout=0.3)    # its frosted ring
    cue("rumble", at("cost.8", -0.1), 0, 0.05, ln=5.0, fin=1.0, fout=1.6)       # the traffic merges and brakes
    # ── 8 the jams ──
    c = C["jams"]["start"]
    cue("whoosh", at("jams.1", 0.3), 0, 0.04, ln=2.0, fout=0.8)                 # the cars run
    cue("data-tick", at("jams.2", -0.4), 0, 0.05, ln=1.8, fout=0.4)             # the week rises
    cue("data-tick", at("jams.3", 0.2), 0, 0.05, ln=1.2, fout=0.3)              # the year's tiles
    cue("fill", w("jams.3", "year", plus=-0.4), 0, 0.06, ln=3.4, fout=0.8)      # the hours stack up
    cue("rise", at("jams.4", 0.3), 0, 0.06, ln=1.6, fout=0.5)                   # the clock fills
    cue("rise", w("jams.5", "time,", plus=-0.3), 0, 0.05, ln=0.9, fout=0.4)     # the glass stack
    cue("thud", w("jams.5", "fuel", plus=-0.3), 0, 0.08, ln=0.5, fout=0.3)      # the small solid one
    cue("rise", w("jams.6", "failed", plus=-0.4), 0, 0.06, ln=0.9, fout=0.4)    # the frosted ring
    cue("whoosh", w("jams.8", "exhaust", plus=-0.6), 0, 0.05, ln=2.4, fout=1.0)   # the exhaust rises
    # ── 9 the air ──
    c = C["air"]["start"]
    cue("whoosh", at("air.2", -0.55), 0, 0.1, ln=1.6, fout=0.6)                 # up into orbit
    cue("sat", w("air.2", "Sentinel-5P", plus=-0.3), 0, 0.07, ln=2.6, fout=0.8)   # the pass
    cue("whoosh", at("air.3", -0.1), 0, 0.09, ln=1.2, fout=0.5)                 # back down
    cue("fill", w("air.3", "midweek", plus=-0.4), 0, 0.05, ln=1.8, fout=0.5)    # the two bars
    cue("whoosh", at("air.4", -0.3), 0, 0.09, ln=1.2, fout=0.5)                 # to the map
    cue("rise", w("air.4", "plants", plus=-0.3), 0, 0.06, ln=0.8, fout=0.3)     # the plants' column
    cue("whoosh", w("air.5", "leave", plus=-0.4), 0, 0.05, ln=2.0, fout=0.8)    # streams leave
    cue("thud", w("air.5", "failed:", plus=-0.2), 0, 0.1, ln=0.5, fout=0.3)     # the test card
    cue("whoosh", at("air.6", -0.05), 0, 0.08, ln=1.2, fout=0.5)                # down to the roof
    cue("rise", w("air.6", "Sundays,", plus=-0.2), 0, 0.05, ln=0.9, fout=0.4)   # the monitor's bar
    cue("whoosh", w("air.7", "sources", plus=-0.3), 0, 0.04, ln=2.2, fout=0.9)  # dust drifts in
    # ── 10 the answer ──
    c = C["close"]["start"]
    cue("chime", c + 0.7, 0, 0.08, ln=1.0, fout=0.5)                             # the search box
    cue("whoosh", at("close.2", -0.2), 0, 0.09, ln=1.2, fout=0.5)               # to the road
    for word in ("riders,", "share", "stops", "speed,", "cost,"):
        cue("blip", w("close.2", word, plus=-0.1), 0, 0.12)                      # each lamp lights
    cue("rise", w("close.3", "models", plus=-0.2), 0, 0.05, ln=1.6, fout=0.6)   # the frosted rings pulse
    cue("data-tick", w("close.4", "which", plus=-0.2), 0, 0.05, ln=1.6, fout=0.4)   # the dotted line
    for k in range(3):
        cue("whoosh", w("close.5", "TransJakarta", plus=-0.5 + k * 1.3), 0, 0.04, ln=1.0, fout=0.4)   # the buses pull in
    cue("data-tick", w("close.5", "TransJakarta", plus=0.5), 0, 0.06, ln=2.4, fout=0.4)   # the gate counter spins
    cue("rise", w("close.5", "TransJakarta", plus=1.2), 0, 0.07, ln=0.9, fout=0.4)        # 2025's bar (stage C: a solid bar, not a laser)
    series("tick", w("close.6", "risen", plus=-0.2), 5, (w("close.6", "2024,") - w("close.6", "risen") + 0.4) / 4, gain=0.1)   # the light steps up
    cue("chime", w("close.6", "passed", plus=-0.2), 0, 0.08, ln=1.0, fout=0.5)  # through the 2019 line
    cue("whoosh", at("close.7", 0.05), 0, 0.08, ln=1.2, fout=0.5)               # to the map
    for k in range(3):
        cue("thud", w("close.7", "look", plus=-0.3 + k * 1.55), 0, 0.08, ln=0.4, fout=0.2)   # the pin drops
