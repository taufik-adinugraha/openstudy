"""The transport video's effects (stage B1, 30 November 2026: chapters 1 to 3; B2 adds the rest). Each sits on the moment its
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
