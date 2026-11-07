"""The style test's sound effects, each on a line's start, a spoken word ("season.4:304,013") or a chapter's start. Few and
quiet, each starting with its picture (scenes.body1.js)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "assets" / "story.json").read_text())
L = {l["id"]: l for l in S["lines"]}
TICK = 0.35


def key(s):
    return "".join(c for c in s.lower() if c.isalnum() or c in ".%")


def t(line, w=None, plus=0.0):
    l = L[line]
    if w is None:
        return l["start"] + plus
    return next(x[1] for x in l["words"] if key(x[0]).startswith(key(w))) + plus


def cues(cue, series):
    def rise(at, plus, ln, gain=0.12):
        cue("rise", at, plus, gain, ln=ln, fout=0.3)

    def embers(at, plus, ln, gain=0.12):                 # fire detections falling onto the map
        cue("crackle", at, plus, gain, ln=ln, fin=0.3, fout=0.5)

    cue("whoosh", "season.1", -2.5, 0.2)                 # the photograph comes in
    cue("thud", "season.1:worst", -0.3, 0.2)
    cue("whoosh", "season.2", -0.25, 0.2)                # through the photograph, out to space
    cue("sat", "season.2", -0.2, 0.12, ln=t("season.2", "marks") - t("season.2") - 0.2, fin=0.7, fout=0.9)
    cue("whoosh", "season.2:marks", -0.2, 0.16)          # down to the map
    embers("season.2:marks", 0.0, t("season.3") - t("season.2", "marks") - 0.4, 0.1)
    cue("blip", "season.2:Each", -0.2, 0.14)             # one mark named
    rise("season.3:1", -0.2, t("season.3", "16") - t("season.3", "1") + 0.5)    # the window lights along the ribbon
    embers("season.4", -0.2, t("season.4", "304,013") - t("season.4") + 0.1)
    cue("thud", "season.4:304,013", -0.15, 0.2)
    embers("season.4:2015", -0.3, t("season.4", "428,952") - t("season.4", "2015") + 0.1)
    cue("thud", "season.4:428,952", -0.15, 0.22)
    rise("season.4:So", -0.1, 0.55)                      # 2015's column
    rise("season.4:So", 0.5, 1.0)                        # 2026's
    cue("blip", "season.4:71", -0.2, 0.16)               # its share
    embers("season.4:four", -0.2, t("season.4", "weeks") - t("season.4", "four") + 0.6, 0.1)
    step = (t("season.4", "weeks") + 0.4 - t("season.4", "four")) / 11
    series("tick", "season.4:four", 11, step, plus=step - 0.25, gain=TICK)   # the weeks ticked off on the ribbon
    cue("blip", "season.5:West", -0.3, 0.16)             # West Kalimantan lit
    rise("season.5:West", 0.4, 0.9)                      # its 2015 column
    rise("season.5:passed", -0.2, 0.9)                   # its 2026 column
    cue("blip", "season.5:worst", 0.0, 0.18)             # the worst week on the ribbon
    embers("season.5:worst", 0.0, 2.0, 0.1)              # its fires flare on the map
    cue("blip", "season.5:eleven", -0.2, 0.16)           # 2015's week, and the gap
    # El Niño, the rulers, in short (as the fire video cues them)
    cue("whoosh", "season.6", -0.4, 0.18)                # up and away from the map, to the globe
    cue("sonar", "season.6:warming", -0.2, 0.12)         # the sea's warmth fades in on the globe
    cue("ripple", "season.6:pushes", -0.3, 0.07, ln=2.0, fout=0.6)   # the rain clouds drift east
    cue("blip", "season.7:more", -0.2, 0.16)             # the week's value on Niño 3.4
    rise("season.7:past", 0.05, 1.4)                     # the weekly index's column rises past its 2015 mark
    cue("tick", "season.7:that", -0.15, TICK)            # the mark
    cue("blip", "season.7:NOAA's", -0.25, 0.14)          # the official index's track
    rise("season.7:July", -0.2, 1.1)                     # its column
    cue("tick", "season.7:behind", -0.3, TICK)           # 1997's mark
    cue("chime", "season.8", -0.1, 0.09)                 # in short, on one quiet note
    rise("season.8", 0.2, 0.9, gain=0.08)                # the two seasons stand again
