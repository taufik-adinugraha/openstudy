"""The sound effects, each tied to a spoken word or a line, and each over when its picture is: the offsets and lengths are the
scenes' own (scenes.body*.js). Few and quiet; nothing under the words that carry an answer. data-tick is a 5.5 s rattle and count
a steady 3 s, so neither plays whole: each is cut with ln to how long its picture moves. tick is one click, for one thing landing.

Anchors are resolved here (t below), by the same lowercase-prefix match as the engine's V.word, with nth for the words that an
earlier word also starts with ("20" after "2014", "Richer" after "richer?"), and passed on as seconds."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "assets" / "story.json").read_text())
L = {l["id"]: l for l in S["lines"]}


def key(s):
    return re.sub(r"[^a-z0-9.%]", "", s.lower())


def t(line, w=None, plus=0.0, nth=1):
    """When a line starts, or the nth word of it that starts with w is said, plus an offset: the scenes' own clock."""
    l = L[line]
    if w is None:
        return l["start"] + plus
    hits = [x for x in l["words"] if key(x[0]).startswith(key(w))]
    assert len(hits) >= nth, f"no word '{w}' (#{nth}) in {line}: {l['text']}"
    return hits[nth - 1][1] + plus


def cues(cue, series):
    def at(line, w=None, nth=1):
        return t(line, w, 0.0, nth)

    def blip(line, w=None, plus=-0.2, gain=0.16, nth=1):
        cue("blip", at(line, w, nth), plus, gain)

    def rattle(line, w, plus, ln, gain=0.14, nth=1):   # things landing too fast to count, for exactly as long as they land
        cue("data-tick", at(line, w, nth), plus, gain, ln=ln, fout=0.25)

    def rise(line, w, plus, ln, gain=0.1, nth=1):
        cue("rise", at(line, w, nth), plus, gain, ln=ln, fout=0.3)

    def fill(line, w, plus, ln, gain=0.09):
        cue("fill", at(line, w), plus, gain, ln=ln, fin=0.2, fout=0.5)

    def ticks(line, w, plus, n, step, gain=0.26):
        series("tick", at(line, w), n, step, plus=plus, gain=gain)

    # no chapter cards since the restyle (7 November 2026): each chapter's own picture comes up in its lead, on a quiet whoosh
    for ch in ("seen", "brighter", "dark", "nopeople", "stars", "harm", "rules", "nyepi", "find", "close"):
        cue("whoosh", "@" + ch, 1.0 if ch == "seen" else 0.3, 0.12)
    # each section's conclusion comes in on one quiet note
    for ln in ("seen.5", "brighter.10", "dark.10", "nopeople.5", "stars.11", "harm.6", "rules.8", "nyepi.7", "find.7"):   # (the close has no "In short" line)
        cue("chime", ln, -0.1, 0.09)

    # 1 the question: the suggestions drop in; the homes go dark; the light grows; the sky fades; the four questions return
    for ln in ("hook.2", "hook.3", "hook.4"):
        cue("blip", ln, -0.12, 0.2)
    rattle("hook.6", "sees", -0.2, 0.85)
    cue("sonar", at("hook.6", "Not"), -0.1, 0.1)
    rise("hook.7", "brighter", -0.2, 2.2, 0.08)
    blip("hook.7", "money", -0.2, 0.18)
    fill("hook.8", "fading", -0.3, 3.0, 0.08)
    blip("hook.9", "Bali's", 0.0, 0.14)
    series("blip", at("hook.10"), 4, 0.3, plus=0.0, gain=0.14)

    # 2 seen from space
    cue("sat", at("seen.1"), -1.0, 0.12, ln=3.0, fin=0.6, fout=1.0)
    blip("seen.1", "half", -0.3, 0.16)
    rise("seen.2", "maps", -0.6, 2.8, 0.08)
    blip("seen.2", "Black", -0.2, 0.14)
    blip("seen.3", "glows", -0.2, 0.14)
    rattle("seen.3", "It", 0.0, 0.6, 0.12)                # the hundred pieces
    ticks("seen.3", "7", -0.2, 8, 0.08)                  # Java's seven pieces
    rattle("seen.4", "about", 0.1, t("seen.4", "That", -0.5) - t("seen.4", "about", 0.1), 0.12)   # the sparks falling
    cue("thud", at("seen.4", "That"), -0.2, 0.16)          # the division

    # 3 brighter every year
    blip("brighter.1", "Yes,", -0.3, 0.16)
    rattle("brighter.2", "month", -0.2, t("brighter.2", "Since", -0.4) - t("brighter.2", "month", -0.2), 0.12)   # the months, one by one
    rise("brighter.2", "Since", -0.2, 2.6, 0.08)            # 2018's picture becoming 2025's
    blip("brighter.2", "6", -0.4, 0.16)
    ticks("brighter.3", None, 0.0, 12, 0.16, 0.24)        # a bar for each year
    cue("thud", at("brighter.3", "eleven"), -0.4, 0.14)
    fill("brighter.4", "regencies", -0.3, 3.6, 0.08)      # the regencies painted
    blip("brighter.4", "areas", -0.2, 0.14)
    rattle("brighter.4", "88", 0.0, 1.2, 0.12)
    # one board at a time: the dots arrive in a column, spread by population growth, then by economic growth; the results land;
    # Central Halmahera is picked out; the dots regroup by the size of the economy, and go back to the cloud at "But"
    rattle("brighter.5", "more", -0.2, 1.8, 0.1)           # the dots arriving at their heights
    rise("brighter.6", "regency", -0.2, 1.8, 0.08)         # the spread by population growth, regency by regency
    blip("brighter.6", "none", -0.2, 0.16)                 # 0.5% of the differences
    rise("brighter.7", "Economic", -0.1, 1.5, 0.08)        # the spread by economic growth
    blip("brighter.7", "none", -0.2, 0.16)                 # 6%
    blip("brighter.7", "Central", -0.2, 0.14)              # Central Halmahera picked out
    rise("brighter.8", "Bigger", -0.1, 1.5, 0.08)          # the dots regroup along the line of size against brightness
    rattle("brighter.8", "size", -0.2, 0.75, 0.1)          # 73 squares
    rise("brighter.8", "But", -0.2, 1.3, 0.08)             # and back to the cloud
    rise("brighter.9", None, 0.0, 2.0, 0.07)              # the satellite's squares sweeping
    ticks("brighter.9", "say.", -0.1, 4, 0.3, gain=0.18)    # the possible causes round the bright square

    # 4 dark from space
    blip("dark.1", "Not", -0.2, 0.16)
    blip("dark.1", "99.83", -0.4, 0.14)
    series("buzz", t("dark.2", "most", -0.3), 4, 0.75, gain=0.08)   # the kits' bulbs flickering out, one by one
    fill("dark.3", "picture", -0.3, 2.6, 0.08)
    rattle("dark.3", "17", -0.1, 0.85)
    cue("laser-beam", at("dark.5"), 0.1, 0.1, ln=1.2, fout=0.4)     # the columns of people
    rattle("dark.5", "39", -0.2, 1.0)
    rise("dark.5", "faint", -0.3, 1.6, 0.07)              # the satellite's squares over the faint village
    blip("dark.6", "Papua", -0.3, 0.14)
    rattle("dark.6", "79", -0.2, 0.95)
    rattle("dark.6", "69", -0.2, 0.7)                      # the homes with any electricity
    rattle("dark.6", "21", -0.2, 0.63)                     # the ones on PLN brighten
    blip("dark.6", "PLN,", -0.2, 0.12)
    for w in ("Dogiyai,", "Pegunungan", "Intan"):
        blip("dark.7", w, -0.2, 0.14)
    rise("dark.7", "Counting", -0.1, 1.5, 0.08)
    rattle("dark.8", None, 0.2, 1.8, 0.1)
    cue("laser-zap", at("dark.9"), 0.3, 0.12)
    cue("laser-zap", at("dark.9", "13"), -0.3, 0.12)
    cue("laser-zap", at("dark.9", "20"), -0.3, 0.12)

    # 5 light not from homes
    cue("rumble", at("nopeople.1", "No."), 0.1, 0.12, ln=1.6, fin=0.4, fout=0.6)   # the flare catches
    blip("nopeople.2", "flares,", -0.3, 0.14)
    ticks("nopeople.2", "5", 0.0, 5, 0.12, 0.3)            # five flames among the hundred
    rise("nopeople.3", "faster", -0.3, 2.0, 0.08)          # 2018 becoming 2025 over Weda Bay
    blip("nopeople.3", "Weda", -0.2, 0.14)
    dN = (t("nopeople.4", "dark-moon", -0.3) - t("nopeople.4", None, 0.1)) / 5
    series("blip", at("nopeople.4"), 5, dN, plus=0.1, gain=0.1)   # the boat, somewhere else each night
    rattle("nopeople.4", "counted", -0.6, 2.2, 0.1)        # a thousand lights on the sea
    cue("count", at("nopeople.4", "thousand"), -0.3, 0.12, ln=1.2, fout=0.3)

    # 6 the lost Milky Way
    blip("stars.1", "For", -0.2, 0.16)
    rattle("stars.1", "32", -0.1, 1.0)
    rise("stars.2", "shines", -0.2, 1.2, 0.08)
    fill("stars.2", "scatters", 0.4, 3.4, 0.07)
    blip("stars.3", "Now", -0.2, 0.14)
    rise("stars.4", "8", -0.3, 1.2, 0.1)
    rise("stars.5", "four", -0.4, 1.4, 0.1)
    rise("stars.6", "atlas", -0.3, 1.0, 0.08)
    rattle("stars.6", "83", -0.2, 0.83)
    rise("stars.7", "2025.", -0.4, 2.2, 0.07)
    rattle("stars.7", "20", -0.3, 0.4, nth=3)
    rattle("stars.7", "32", -0.3, 0.64)
    rise("stars.8", "Timau,", 0.1, 0.9, 0.08)               # the flat bars, one scale: Timau, Bosscha on the map, its own meters
    rise("stars.8", "Bosscha", 0.1, 0.9, 0.09)
    rise("stars.8", "more", -0.2, 0.9, 0.09)
    blip("stars.9", "9.6", -0.4, 0.16)
    rattle("stars.10", "child", 0.2, 2.1, 0.12)

    # 7 what the light does
    blip("harm.1", "To", -0.2, 0.16)
    series("blip", t("harm.2", "Six", -0.2), 6, 0.1, gain=0.12)     # six turtles light up
    rise("harm.2", "lights", -0.3, 1.0, 0.07)               # the hatchlings turn to the lamp
    rattle("harm.3", "die", -0.2, 1.0)
    rattle("harm.4", "fewer", -0.4, 0.74)
    rise("harm.5", "slightly", -0.6, 1.2, 0.08)

    # 8 rules for the night
    ticks("rules.2", "shielded,", -0.5, 4, 0.15, 0.24)      # the lamps shielded, one by one
    cue("laser-beam", at("rules.3", "searchlights"), -0.4, 0.12, ln=1.0, fout=0.4)
    rise("rules.4", "telescope", -0.3, 1.4, 0.08)           # the dome opens
    cue("laser-draw", at("rules.4", "dark-sky"), -0.3, 0.1, ln=1.4, fout=0.3)   # the park's ring drawn round
    for w in ("Slovenia", "France"):
        blip("rules.5", w, -0.2, 0.14)
    blip("rules.5", "Chile", 0.4, 0.14)                    # its pin lands at the word less 1.0 plus 1.4
    for w in ("point", "warm-coloured,", "switch"):
        blip("rules.6", w, -0.3, 0.16)
    cue("count", at("rules.7", "278"), -0.3, 0.12, ln=1.2, fout=0.3)
    rattle("rules.7", "278", -0.2, 1.6, 0.1)
    cue("sonar", at("rules.7", "None"), -0.3, 0.1)         # with Southeast Asia's outline and its zero

    # 9 one night a year
    blip("nyepi.1", "It", -0.2, 0.16)
    cue("ripple", at("nyepi.1", "vanishes."), -0.3, 0.08, ln=2.0, fout=0.5)  # Bali's lights going out, as it "almost vanishes"
    rattle("nyepi.3", "falls", -0.2, 1.1)
    blip("nyepi.3", "90", -0.3, 0.14)
    series("blip", t("nyepi.4", "five", -0.5), 5, 0.22, gain=0.12)   # the five years' blocks
    for w in ("Lombok", "East", "Bali's"):
        blip("nyepi.5", w, -0.2, 0.13)
    cue("ripple", at("nyepi.6", "lights"), -0.2, 0.07, ln=1.2, fout=0.4)        # the light falls to 5 to 9% (the bar's 1.2 s)
    cue("ripple", at("nyepi.6", "electricity"), -0.1, 0.07, ln=0.9, fout=0.3)   # the electricity, only by about 35% (its 0.9 s)

    # 10 where to see the stars
    blip("find.1", "Often", -0.2, 0.16)
    rattle("find.2", "68", -0.2, 0.82)
    rattle("find.2", "50", -0.2, 0.6)
    cue("laser-beam", at("find.2", "within"), -0.4, 0.1, ln=0.9, fout=0.35)    # the line of seven kilometres shoots out (0.9 s)
    cue("laser-draw", at("find.2", "within"), 0.1, 0.1, ln=1.2, fout=0.3)      # the ring drawn round the town (1.2 s)
    blip("find.3", "truly", -0.2, 0.14)
    rattle("find.3", "45", -0.2, 0.54)
    cue("laser-draw", at("find.4", "140"), -0.6, 0.1, ln=1.4, fout=0.3)
    cue("laser-draw", at("find.4", "450"), -0.6, 0.1, ln=1.8, fout=0.3)
    rise("find.5", "Madura,", -0.4, 1.2, 0.07)
    rattle("find.6", None, 0.0, 0.4, 0.1)                   # the months
    ticks("find.6", "darkest", 0.0, 4, 0.12)                # the moon's phases

    # 11 so, is your night getting brighter?
    blip("close.1", "yes:", -0.3, 0.16)
    series("blip", at("close.1", "light") + 0.9, 3, 1.1, plus=0.0, gain=0.12)   # the three middle answers come up as text (scenes.body6.js tMid)
    blip("close.2", "It", -0.2, 0.16)
    cue("chime", at("close.3"), 0.0, 0.12)                 # with the hopeful fact's first highlight
    cue("ripple", at("close.3", "falls"), -0.2, 0.07, ln=1.2, fout=0.4)        # Bali's light falls to 5 to 9% (the bar's 1.2 s)
    for w in ("lights", "lamps", "blue", "nights"):
        blip("close.4", w, -0.2, 0.13)
    for w in ("how", "bright", "nearest"):
        blip("close.5", w, -0.2, 0.13)
    cue("end", at("close.6"), -0.4, 0.28)
