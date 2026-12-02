"""The trade video's effects (stage B1, 2 December 2026: chapters 1 to 4; stage B2: chapters 5 to 7; stage B2b: chapters 8 to 11). Each sits on the moment its picture moves
(scenes.body*.js) and lasts as long as that picture moves: long files are cut with ln. Quiet under the voice; the score carries
the rest. In the network chapter nothing cheers or mourns (DIRECTION.md: no sting in the sound): only the rise, the years running,
the light flowing and the dive. Words are found exactly as timings.json has them, punctuation included (w() throws on a word the
voice did not say), the way the scenes' wx() finds them. Run `vk score` before `vk sound` (no score exists yet)."""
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
    cue("water", 0.2, 0, 0.05, ln=4.5, fin=1.2, fout=1.6)                          # the still water at dusk comes up
    cue("thud", at("hook.1", 2.3), 0, 0.12)                                      # the crane sets the container down
    cue("tick", w("hook.2", "buy?", plus=0.05), 0, 0.16)                         # the crane takes one off
    cue("whoosh", at("hook.3", -0.1), 0, 0.05, ln=1.6, fin=0.4, fout=0.8)        # the older ships pass
    cue("rumble", w("hook.4", "hilirisasi", plus=0.15), 0, 0.08, ln=1.2, fout=0.6)   # the furnace glows once
    cue("rumble", w("hook.5", "nickel", plus=-0.2), 0, 0.06, ln=2.0, fout=0.8)  # ore into the furnace
    cue("tick", w("hook.5", "palm", plus=0.1), 0, 0.12)                          # the drum tips into the still
    cue("whoosh", at("hook.6", -0.5), 0, 0.06, ln=1.4, fin=0.3, fout=0.6)        # the camera rises over both ships
    cue("data-tick", w("hook.6", "customs", plus=0.3), 0, 0.05, ln=2.2, fout=0.6)    # the gates count
    cue("fill", w("hook.6", "billion", 1, plus=-0.3), 0, 0.08, ln=1.2, fout=0.4)    # the sold bar rises
    cue("fill", w("hook.6", "billion", 2, plus=-0.3), 0, 0.08, ln=1.2, fout=0.4)    # the bought bar rises
    cue("thud", w("hook.7s", "logs.", plus=0.4), 0, 0.14)                          # the barrier drops across the log ramp
    cue("thud", w("hook.8", "ban", plus=0.35), 0, 0.14)                            # the barrier drops across the ore loader
    cue("fill", w("hook.8", "earned", plus=0.2), 0, 0.08, ln=1.8, fout=0.5)      # the bar of earnings climbs
    cue("water", w("hook.8", "after", plus=-0.6), 0, 0.05, ln=1.8, fin=0.3, fout=0.8)   # the coal barge ties up
    cue("tick", w("hook.9", "match", plus=0.0), 0, 0.1)                           # the clips close
    cue("chime", at("hook.10", 0.1), 0, 0.1, ln=1.0, fout=0.5)                    # the promise's box
    cue("blip", w("hook.10", "check", plus=0.5), 0, 0.14)                         # a tag drops into it
    # ── 2 the turns in world trade ──
    cue("fill", w("history.2", "farm", plus=-0.2), 0, 0.07, ln=1.4, fout=0.5)     # the rubber block lights
    cue("data-tick", w("history.3", "times.", plus=-0.6), 0, 0.05, ln=3.2, fout=0.8)   # the drums roll on
    cue("rise", w("history.4", "factories.", plus=-0.6), 0, 0.08, ln=1.4, fout=0.5)    # the sheds rise
    cue("data-tick", w("history.4", "By", plus=0.3), 0, 0.05, ln=2.0, fout=0.6)   # the crates fill the deck
    cue("thud", w("history.5", "banned", plus=0.4), 0, 0.14)                      # the barrier drops across the ramp
    cue("rise", w("history.5", "plywood", plus=-0.4), 0, 0.07, ln=1.2, fout=0.5)  # the mill rises
    series("tick", w("history.6", "eightfold.", plus=-0.4), 7, 0.2, gain=0.08)         # its presses, one by one
    cue("count", w("history.6", "income", plus=-0.2), 0, 0.05, ln=1.4, fout=0.4)  # the mill's coins stack
    cue("whoosh", w("history.6", "government", plus=-0.2), 0, 0.04, ln=1.4, fout=0.6)   # the others' stacks taken away
    # ── 3 sold and bought, and with whom ──
    cue("fill", w("today.2", "fuels,", plus=-0.2), 0, 0.06, ln=2.8, fout=0.6)      # the leaving deck's three blocks light
    cue("fill", w("today.3", "fuels,", plus=-0.2), 0, 0.06, ln=2.6, fout=0.6)      # the arriving deck's
    cue("rise", at("today.4", 0.05), 0, 0.06, ln=2.0, fout=0.6)                   # the fuel blocks lift and meet
    cue("whoosh", end("today.4", 0.15), 0, 0.06, ln=1.2, fin=0.3, fout=0.5)       # up to the Earth
    cue("data-tick", w("today.5", "2002,", plus=-0.2), 0, 0.04, ln=3.2, fout=0.8)  # the years run
    cue("whoosh", at("today.6", -1.0), 0, 0.05, ln=1.1, fin=0.3, fout=0.5)        # the dive back to the quay
    # ── 4 the trade network (no sting) ──
    cue("whoosh", C["graph"]["start"] + 0.05, 0, 0.05, ln=1.5, fin=0.4, fout=0.6)  # up to the Earth
    cue("rise", w("graph.1", "network:", plus=-0.1), 0, 0.06, ln=2.4, fout=0.8)    # the lights rise off the globe
    cue("data-tick", w("graph.2", "Of", plus=-0.1), 0, 0.035, ln=7.2, fout=1.0)    # the years run forward
    cue("ripple", w("graph.3", "trading", plus=-0.2), 0, 0.04, ln=2.0, fout=0.8)   # the groups take their colours
    cue("laser-draw", w("graph.5", "carries", plus=-0.2), 0, 0.035, ln=2.4, fout=0.8)   # the pulses of nickel leave
    cue("whoosh", end("graph.6", 1.0), 0, 0.05, ln=1.4, fin=0.5, fout=0.6)         # the dive into Indonesia's light
    # ── 5 nickel: more nickel, or higher prices? (every lamp, white or teal, the same quiet tick: nothing cheers a "yes") ──
    cue("rumble", at("ore.1", 0.2), 0, 0.04, ln=1.6, fout=0.8)                     # the furnace under its label
    cue("tick", at("ore.1", 3.6), 0, 0.08)                                         # the sealed card under the lamps
    cue("whoosh", at("ore.2", -0.5), 0, 0.05, ln=1.4, fin=0.4, fout=0.6)           # up to the relief map
    cue("laser-draw", at("ore.2", 1.5), 0, 0.03, ln=1.6, fout=0.6)                 # the three provinces outlined
    cue("whoosh", w("ore.2", "may", plus=-0.9), 0, 0.05, ln=1.2, fin=0.3, fout=0.5)    # the dive back to the quay
    cue("thud", w("ore.2", "ban.", plus=0.3), 0, 0.16)                             # the barrier drops across the loader (its clang)
    cue("rumble", w("ore.2", "goes", plus=-0.1), 0, 0.05, ln=2.2, fout=0.8)        # the loader swings to the smelter
    cue("rumble", at("ore.3", -0.8), 0, 0.04, ln=2.6, fout=1.0)                    # the two lines run
    cue("fill", w("ore.4", "earned", plus=0.1), 0, 0.08, ln=1.6, fout=0.5)         # the bar of 2023-2025 rises
    cue("tick", w("ore.4", "Mostly", plus=0.0), 0, 0.08)                           # the heap lights
    cue("fill", at("ore.5", 0.45), 0, 0.07, ln=1.4, fout=0.5)                      # nickel mined, the second pair
    cue("tick", w("ore.5", "78", plus=-0.2), 0, 0.1)                               # the bar splits
    cue("tick", at("ore.6", 0.9), 0, 0.07)                                         # the first lamp lights white
    cue("water", at("ore.7", -1.3), 0, 0.05, ln=2.2, fin=0.4, fout=0.8)            # the barge ties up at the jetty
    cue("whoosh", w("ore.7", "coal,", plus=-0.2), 0, 0.03, ln=2.2, fin=0.3, fout=0.6)   # the inputs carried off the barge
    cue("thud", w("ore.7", "coal,", plus=2.0), 0, 0.07)                            # set down on the quay
    cue("whoosh", w("ore.7", "So", plus=0.0), 0, 0.04, ln=1.4, fin=0.4, fout=0.6)  # the turn to the balance
    # ── 6 nickel: against the ore ──
    cue("tick", at("net.1", 0.15), 0, 0.05)                                        # the second lamp flickers
    cue("tick", at("net.1", 0.8), 0, 0.04)
    cue("data-tick", w("net.2", "exports", plus=-0.3), 0, 0.05, ln=1.6, fout=0.5)  # the products stack on the pan
    cue("rumble", at("net.2", 1.2), 0, 0.04, ln=3.0, fout=1.0)                     # the crane runs to the pan
    cue("thud", w("net.2", "subtract", plus=0.3), 0, 0.08)                         # it takes the inputs off
    cue("rumble", w("net.2", "subtract", plus=1.75), 0, 0.04, ln=2.6, fout=1.0)    # and drives away with them
    cue("thud", w("net.2", "same", plus=0.0), 0, 0.09)                             # the ore set down on the left pan
    cue("fill", w("net.3", "beforehand:", plus=-0.4), 0, 0.06, ln=2.0, fout=0.6)   # the marker slides to 3.3
    cue("fill", w("net.4", "3.9", plus=-0.15), 0, 0.07, ln=1.2, fout=0.4)          # the bar of 2023
    cue("fill", w("net.4", "3.7", plus=-0.15), 0, 0.07, ln=1.2, fout=0.4)          # 2024
    cue("fill", w("net.4", "2.3", plus=-0.15), 0, 0.07, ln=1.2, fout=0.4)          # 2025
    cue("fill", w("net.5", "rose", plus=0.0), 0, 0.05, ln=1.0, fout=0.4)           # ore processed, its pair
    cue("fill", w("net.5", "mined", plus=0.0), 0, 0.05, ln=1.0, fout=0.4)          # nickel mined, its pair
    cue("ripple", w("net.5", "could", plus=-0.3), 0, 0.04, ln=1.4, fout=0.6)       # the frosted ring closes
    cue("fill", w("net.6", "3.6", plus=-0.9), 0, 0.05, ln=1.4, fout=0.5)           # the bracket up to 3.6
    cue("fill", w("net.6", "3.1", plus=-0.9), 0, 0.05, ln=1.4, fout=0.5)           # the bracket down to 3.1
    cue("tick", at("net.7", 0.8), 0, 0.07)                                         # the second lamp lights in its ring
    # ── 7 nickel: batteries, jobs and profits ──
    cue("rumble", at("gain.1", -2.0), 0, 0.04, ln=2.4, fout=1.0)                   # the second line runs again
    cue("data-tick", w("gain.1", "Battery", plus=0.2), 0, 0.04, ln=4.6, fout=0.8)  # the years run, the battery containers light
    cue("tick", end("gain.1", -0.6), 0, 0.07)                                      # the third lamp lights
    cue("whoosh", end("gain.1", 0.25), 0, 0.05, ln=1.4, fin=0.4, fout=0.6)         # up to the relief map
    cue("fill", w("gain.3", "provinces:", plus=-0.4), 0, 0.04, ln=1.0, fout=0.5)   # the three provinces lit
    cue("whoosh", at("gain.4", -0.9), 0, 0.05, ln=1.2, fin=0.3, fout=0.5)          # the dive to the rack
    cue("data-tick", w("gain.4", "426", plus=-0.35), 0, 0.05, ln=2.8, fout=0.6)    # the hats drop onto the rows
    cue("tick", end("gain.4", -0.8), 0, 0.07)                                      # the fourth lamp lights
    cue("rise", at("gain.5", -0.6), 0, 0.04, ln=0.9, fout=0.4)                     # the strongbox comes up, shut
    cue("data-tick", w("gain.5", "quarters", plus=-0.4), 0, 0.04, ln=1.6, fout=0.5)    # ten of the forty slots light
    cue("rumble", w("gain.5", "Trade", plus=-0.4), 0, 0.03, ln=2.0, fout=0.8)      # a truck through the customs gate
    # ── 8 palm oil ──
    cue("count", w("palm.1", "higher", plus=0.0), 0, 0.05, ln=1.6, fout=0.4)       # the stacks of coins
    cue("rumble", at("palm.2", 0.0), 0, 0.04, ln=2.0, fout=0.8)                    # the refinery column lights
    cue("tick", w("palm.2", "Yes,", plus=0.0), 0, 0.07)                           # its answer
    cue("whoosh", at("palm.3", -0.5), 0, 0.05, ln=1.4, fin=0.4, fout=0.6)         # up to the Earth
    cue("data-tick", w("palm.3", "and", plus=-0.4), 0, 0.04, ln=3.0, fout=0.6)    # the tanks turn clear
    cue("whoosh", at("palm.4", -0.5), 0, 0.05, ln=1.2, fin=0.3, fout=0.5)         # back to the quay
    # ── 9 fuel and rice (no lamp, no sting) ──
    cue("water", at("bought.1", -0.6), 0, 0.05, ln=2.2, fin=0.4, fout=0.8)         # the tanker ties up
    cue("data-tick", at("bought.1", 0.4), 0, 0.035, ln=5.6, fout=0.8)             # the bill rises and falls
    cue("tick", at("bought.2", 1.0), 0, 0.06)                                     # the tiles come up
    cue("data-tick", at("bought.2", 1.0), 0, 0.03, ln=4.6, fout=0.6)
    cue("water", w("bought.2", "But", plus=0.2), 0, 0.05, ln=2.0, fin=0.3, fout=0.8)   # the two tankers
    cue("fill", w("bought.4", "2024,", plus=-0.2), 0, 0.06, ln=1.2, fout=0.4)     # the bars and the sacks
    cue("water", at("bought.5s", -0.2), 0, 0.04, ln=1.6, fin=0.3, fout=0.6)        # the tankers again
    # ── 10 the numbers in the debate (one sound for every tag) ──
    cue("data-tick", at("said.2", 0.4), 0, 0.035, ln=2.6, fout=0.6)               # the tags to one wire
    for k in range(3):
        cue("tick", at("said.3", 0.85 + 0.95 * k), 0, 0.05)                        # the first three, one at a time at the gauge
    cue("data-tick", at("said.3", 3.2), 0, 0.035, ln=4.4, fout=0.6)                # the rest, in an even rhythm
    cue("tick", w("said.5", "chain,", plus=1.1), 0, 0.05)                          # the three clips turn
    cue("tick", at("said.4", 0.6), 0, 0.06)                                       # the two tags held up
    cue("rumble", w("said.4", "counted", plus=-0.3), 0, 0.03, ln=1.4, fout=0.6)    # the gates
    cue("fill", w("said.5", "9.7", plus=-0.6), 0, 0.06, ln=1.1, fout=0.4)         # the bars
    cue("fill", w("said.5", "34.6", plus=-0.6), 0, 0.06, ln=1.1, fout=0.4)
    # ── 11 the answer (nothing cheers) ──
    cue("fill", w("close.2", "fuels,", plus=-0.2), 0, 0.05, ln=2.4, fout=0.6)      # the decks light
    for nm in ("Costs", "taxes", "pollution", "health"):
        cue("tick", w("close.4", nm, plus=0.0), 0, 0.04)                          # an outline
    cue("data-tick", w("close.5", "84", plus=-0.4), 0, 0.04, ln=2.0, fout=0.6)    # the tanks turn clear
    cue("whoosh", at("close.6", -0.5), 0, 0.05, ln=1.4, fin=0.4, fout=0.6)         # up to the Earth
    cue("chime", at("close.7", -0.2), 0, 0.08, ln=1.4, fout=0.8)                   # the end card
