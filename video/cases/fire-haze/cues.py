"""The sound effects, each on a line's start ("hook.2") or end ("hook.2$"), a spoken word ("heat.3:brakes") or a chapter's start
("@cable"). Few and quiet. Every sound starts when its picture starts and is over when its picture stops, so the offsets are the
scenes' own (scenes.body*.js), and a long file is cut to its picture with ln. data-tick is a 5.5 s rattle and count a steady 3 s,
so neither ever plays whole. tick is one click, for one thing landing."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "assets" / "story.json").read_text())
L = {l["id"]: l for l in S["lines"]}
TICK = 0.35         # about as loud as the other small sounds (-28 dB)


def key(s):
    return "".join(c for c in s.lower() if c.isalnum() or c in ".%")


def t(line, w=None, plus=0.0):
    """When a line starts, or a word in it is said: the scenes' own clock, to size a sound to its picture."""
    l = L[line]
    if w is None:
        return l["start"] + plus
    return next(x[1] for x in l["words"] if key(x[0]).startswith(key(w))) + plus


def cues(cue, series):
    def ticks(at, n, step, plus=0.1, gain=TICK):         # a click as each small thing comes in
        series("tick", at, n, step, plus=plus, gain=gain)

    def rattle(at, plus, ln):                            # things landing too fast to count: the rattle, for exactly as long as they land
        cue("data-tick", at, plus, 0.16, ln=ln, fout=0.3)

    def rise(at, plus, ln, gain=0.12):
        cue("rise", at, plus, gain, ln=ln, fout=0.3)

    def embers(at, plus, ln, gain=0.12):                 # the season falling onto the map
        cue("crackle", at, plus, gain, ln=ln, fin=0.3, fout=0.5)

    for ch in ("season", "peat", "ahead", "who", "stop", "after", "close"):
        cue("whoosh", "@" + ch, -0.1, 0.26)
    # each section's conclusion comes in on one quiet note
    for ln in ("season.8", "peat.7", "ahead.9", "who.12", "stop.11", "after.7"):
        cue("chime", ln, -0.1, 0.09)

    # 1 the question
    for ln in ("hook.2", "hook.3"):
        cue("blip", ln, -0.12, 0.22)
    rattle("hook.6:12,874", -0.2, 1.6)                   # the schools
    cue("count", "hook.6:1.43", -0.3, 0.14, ln=0.6, fout=0.3)
    rattle("hook.6:World", 0.1, 1.2)                     # the coins
    cue("chime", "hook.6:That's", -0.1, 0.12)
    embers("hook.7", 0.2, t("hook.8") - t("hook.7") - 1.0)
    cue("blip", "hook.8:warnings", -0.2, 0.16)               # the first warning's pin
    cue("laser-draw", "hook.8:months", -0.2, 0.12, ln=0.9, fout=0.3)   # months between it and the worst week
    cue("blip", "hook.8:worst", -0.2, 0.16)                  # the worst week
    series("tick", "hook.8:which", 5, 0.42, plus=-0.17, gain=TICK)   # a question mark searching the season's weeks
    cue("thud", "hook.9:dams", -0.2, 0.16)                 # the canal block rises
    cue("blip", "hook.9:wells", -0.2, 0.14)                # the well
    cue("water", "hook.9:wells", 0.6, 0.06, ln=t("hook.10") - t("hook.9", "wells") - 0.9, fout=0.4)   # its spray, to the scene's end
    embers("hook.9:fires", -0.3, t("hook.10") - t("hook.9", "fires") - 0.2, 0.1)                     # fire under the far side
    cue("sonar", "hook.9:Did", 0.0, 0.12)
    rattle("hook.10:dry", -0.2, 1.2)
    rattle("hook.10:same", -0.1, 0.8)
    cue("sonar", "hook.10:measured", -0.2, 0.12)
    series("blip", "hook.11", 4, 0.35, plus=0.0, gain=0.18)
    # 2 how bad was 2026?
    cue("thud", "season.1:worst", -0.3, 0.2)
    cue("sat", "season.2", -0.2, 0.12, ln=t("season.2", "marks") - t("season.2") - 0.2, fin=0.7, fout=0.9)
    embers("season.2:marks", 0.0, t("season.3") - t("season.2", "marks") - 0.4, 0.1)
    rise("season.3:1", -0.2, 0.9)
    embers("season.3:so", -0.3, t("season.4", "304,013") - t("season.3", "so") + 0.15)
    cue("thud", "season.4:304,013", -0.15, 0.2)
    embers("season.4:2015", -0.4, t("season.4", "428,952") - t("season.4", "2015") + 0.25)
    cue("thud", "season.4:428,952", -0.15, 0.22)
    rise("season.4:So", 0.0, 1.4)                        # the fifteen seasons
    ticks("season.4:71", 7, 0.08, plus=-0.25)
    rattle("season.4:That's", 0.0, 1.0)                  # the days
    cue("blip", "season.5:West", 0.4, 0.16)
    cue("blip", "season.5:worst", 0.0, 0.18)
    cue("blip", "season.5:eleven", -0.2, 0.18)
    cue("sonar", "season.6:warming", -0.2, 0.12)            # the sea's warmth fades in on the globe
    cue("ripple", "season.6:pushes", -0.3, 0.07, ln=2.0, fout=0.6)   # the rain clouds drift east
    cue("blip", "season.7:3.3", -0.2, 0.16)                 # the week's value on Niño 3.4
    rise("season.7:past", 0.05, 1.4)                        # the weekly index's bar rises past its 2015 mark
    cue("tick", "season.7:that", -0.15, TICK)               # the mark
    cue("blip", "season.7:NOAA's", -0.25, 0.14)             # the official index's track
    rise("season.7:July", -0.2, 1.1)                        # its bar
    cue("tick", "season.7:behind", -0.3, TICK)              # 1997's mark
    rise("season.8", 0.1, 0.8, 0.1)
    # 3 why peat burns
    cue("blip", "peat.1:Much", -0.3, 0.18)
    cue("chime", "peat.1:peat", -0.15, 0.08)                # the layers light up
    cue("blip", "peat.2:dead", -0.3, 0.16)
    cue("water", "peat.2", -0.1, 0.05, ln=t("peat.3") - t("peat.2") - 0.9, fout=0.5)   # leaves dropping into water, the peat piling up
    rise("peat.3:covers", -0.2, 1.2)
    ticks("peat.3:Picture", 7, 0.14, plus=-0.1)
    cue("thud", "peat.3:one", -0.3, 0.18)
    nP = 100
    ticks("peat.4:drop", nP, (t("peat.4", "other", 0.6) - t("peat.4", "drop", -0.1)) / nP, plus=0.26, gain=0.2)
    cue("rumble", "peat.5:canals", -0.2, 0.08, ln=1.1, fout=0.3)   # the canal is dug
    cue("water", "peat.5:lower", -0.2, 0.12, ln=1.6, fout=0.4)
    embers("peat.5:burn", -0.2, t("peat.6") - t("peat.5", "burn") - 0.1, 0.12)   # smouldering, until the law's line
    cue("blip", "peat.6", -0.2, 0.16)
    cue("blip", "peat.6:law", -0.2, 0.12)                  # the staff
    cue("laser-draw", "peat.6:0.4", -0.3, 0.1, ln=0.5, fout=0.2)   # the line 0.4 m down
    cue("blip", "peat.6:knee", -0.3, 0.16)
    cue("water", "peat.7:Kept", 0.05, 0.06, ln=2.4, fout=0.6)      # the water back up
    # 4 can a bad season be seen coming?
    cue("blip", "ahead.1:The", -0.3, 0.18)
    cue("blip", "ahead.2:first", -0.2, 0.18)
    for w in ("On", "By", "and"):
        cue("blip", "ahead.3:" + w, -0.2, 0.18)
    cue("laser-draw", "ahead.4", -0.2, 0.14, ln=1.0, fout=0.3)
    cue("blip", "ahead.4:worst", -0.3, 0.16)
    ticks("ahead.5:They", 15, 0.08, plus=0.0, gain=0.26)
    cue("buzz", "ahead.6", -0.1, 0.12)
    cue("blip", "ahead.7", 0.0, 0.16)
    cue("blip", "ahead.7:drier", -0.2, 0.16)
    cue("blip", "ahead.7:matched", -0.2, 0.16)
    cue("blip", "ahead.8:week", -0.2, 0.16)
    # 5 who is burning?
    cue("blip", "who.1:who", -0.2, 0.18)
    cue("thud", "who.1:Satellites", -0.2, 0.2)
    cue("sonar", "who.2:kilometre", -0.3, 0.12)
    cue("laser-draw", "who.3:canals", -0.2, 0.14, ln=1.5, fout=0.3)
    series("laser-zap", "who.4:84", 8, 0.18, plus=-0.3, gain=0.1)   # the starts rising as columns of light
    cue("laser-draw", "who.4:71", -0.55, 0.12, ln=1.2, fout=0.3)   # the one-kilometre bands sweep on
    rattle("who.5", 0.2, 0.9)                            # a mark on every square
    ticks("who.5:about", 15, 0.09, plus=0.5, gain=0.24)  # each mark that hops across, as it lands
    cue("laser-draw", "who.6:With", -0.1, 0.1, ln=0.6, fout=0.2)   # the near squares outlined
    ticks("who.6:most", 14, 0.08, plus=0.4, gain=0.24)   # the rest hop too
    cue("thud", "who.6:1.4", -0.2, 0.16)
    rattle("who.7", -0.1, 0.9)                           # they hop back
    cue("rise", "who.7:square", -0.2, 0.1, ln=0.8, fout=0.3)       # one square of each kind pulled out
    cue("blip", "who.7:square", 0.75, 0.16)              # the marks on the near one
    cue("blip", "who.7:square", 1.55, 0.16)              # and on the far one
    cue("thud", "who.7:three", -0.15, 0.14)              # 2 to 3 times
    cue("blip", "who.7:2015", -0.3, 0.16)                # 2015 alone
    cue("blip", "who.8:two", -0.1, 0.16)
    cue("blip", "who.8:two", 0.3, 0.16)
    cue("laser-draw", "who.8:1.2", -0.4, 0.12, ln=0.6, fout=0.2)
    cue("laser-zap", "who.9:covers", -0.2, 0.16)
    cue("laser-zap", "who.9:held", -0.2, 0.16)
    cue("thud", "who.9:40", -0.1, 0.16)
    for w in ("oil", "small", "conservation"):
        cue("laser-zap", "who.10:" + w, -0.25, 0.12)
        cue("laser-zap", "who.10:" + w, 0.15, 0.12)
    cue("thud", "who.11:So", -0.1, 0.2)
    for w in ("where", "kind", "Not"):
        cue("blip", "who.12:" + w, -0.1, 0.16)
    # 6 didn't they fix this after 2015?
    cue("thud", "stop.1:Not", -0.3, 0.2)
    cue("blip", "stop.2", -0.2, 0.16)
    rise("stop.2:30,084", -0.5, 2.0)
    cue("count", "stop.2:30,084", -0.4, 0.14, ln=0.8, fout=0.3)
    cue("count", "stop.2:17,488", -0.4, 0.14, ln=0.6, fout=0.3)
    cue("count", "stop.2:12,412", -0.4, 0.14, ln=0.6, fout=0.3)
    cue("thud", "stop.3:dam", -0.3, 0.18)
    cue("water", "stop.3:holds", -0.2, 0.12, ln=1.6, fout=0.4)
    cue("blip", "stop.3:deep", -0.3, 0.16)
    cue("water", "stop.3:wet", -0.3, 0.06, ln=1.6, fout=0.5)        # the well sprays
    cue("count", "stop.3:1,055", -0.4, 0.14, ln=0.6, fout=0.3)
    cue("blip", "stop.4", 0.1, 0.16)
    rise("stop.4:dry", -0.3, 1.4)                           # both blocks dry to the same depth
    cue("laser-draw", "stop.4:deep", -0.3, 0.1, ln=0.5, fout=0.2)  # the line at that depth
    rattle("stop.5:2015", -0.4, 1.2)
    rattle("stop.5:52", -0.5, 1.04)
    cue("thud", "stop.5:percent", -0.1, 0.18)
    cue("laser-zap", "stop.5:But", -0.05, 0.12)          # 2015's bar of how often it was that dry
    cue("laser-zap", "stop.5:twice", -0.25, 0.14)        # 2026's
    rattle("stop.5:totals", -0.25, 1.1)                  # 2026's embers fill up to its total
    cue("thud", "stop.5:level", -0.3, 0.16)
    for w in ("Sumatra's", "Kalimantan's", "West"):
        cue("laser-zap", "stop.6:" + w, -0.15, 0.14)
    rise("stop.7:two", -0.3, 1.2)
    rise("stop.8:Places", -0.2, 0.9)
    rise("stop.8:similar", -0.2, 0.9)
    cue("sonar", "stop.8", 0.2, 0.12)
    cue("blip", "stop.9:Another", -0.2, 0.16)
    cue("blip", "stop.9:villages", -0.2, 0.16)
    rattle("stop.10", -0.1, 0.8)
    cue("blip", "stop.10:2024", -0.4, 0.16)
    cue("blip", "stop.10:new", -0.2, 0.16)
    rattle("stop.11", 0.0, 0.6)
    # 7 after the fire
    rise("after.1", -0.5, 0.8)
    cue("blip", "after.1:Slowly", -0.3, 0.16)
    embers("after.1:fire", -0.2, t("after.2") - t("after.1", "fire") - 0.3, 0.1)   # it burns again
    rise("after.2", 0.0, 0.7)
    rattle("after.2:143", -0.3, 1.4)
    cue("blip", "after.2:9", -0.2, 0.16)
    ticks("after.3:59", 100, (t("after.3", "squares", 0.2) - t("after.3", "59", -0.6)) / 100, plus=-0.3, gain=0.2)
    rise("after.4", 0.0, 0.9)
    cue("blip", "after.4:10", -0.3, 0.16)
    cue("laser-draw", "after.4:Recovery", -0.2, 0.12, ln=0.9, fout=0.3)
    rattle("after.5", -0.1, 0.8)
    rattle("after.5:more", -0.4, 0.56)
    cue("laser-zap", "after.6", 0.2, 0.12)
    cue("laser-zap", "after.6:published", -0.2, 0.12)
    # 8 so, can the haze be stopped?
    cue("thud", "close.1:Not", -0.2, 0.18)
    cue("blip", "close.2:strong", -0.3, 0.18)
    cue("thud", "close.3:Not", -0.2, 0.16)
    cue("chime", "close.4:dry", -0.28, 0.12)
    cue("blip", "close.5:Satellites", -0.2, 0.18)
    rattle("close.6", 0.1, 0.8)
    rattle("close.6:52", -0.8, 0.8)
    cue("chime", "close.6:52", -0.1, 0.12)
    for w in ("small", "cloud", "season", "Papua"):
        cue("blip", "close.7:" + w, -0.2, 0.16)
    cue("blip", "close.8", 0.2, 0.16)
    rise("close.8:seasons", -0.3, 1.2)
    cue("blip", "close.8:rewetting", -0.3, 0.16)
    cue("blip", "close.8:Replay", -0.2, 0.16)
    ticks("close.8:smoke", 7, 0.12, plus=-0.4)
    cue("end", "close.9", -0.4, 0.28)
