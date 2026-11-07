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

    # (no chapter has an opener card since the restyle of 7 November 2026: each opens on its own picture, which comes up with a
    #  quiet whoosh in its own block)
    # each section's conclusion comes in on one quiet note
    for ln in ("peat.7", "ahead.9", "who.9", "stop.10", "after.6"):       # (season.8's chime is in its own block)
        cue("chime", ln, -0.1, 0.09)

    # 1 the question (restyled 7 November 2026: one moving world)
    for ln in ("hook.2", "hook.3"):
        cue("blip", ln, -0.12, 0.22)
    cue("whoosh", "hook.6", -0.5, 0.14)                    # through the photograph, down to the map
    cue("blip", "hook.6:12,874", -0.3, 0.16)               # the provinces light
    cue("count", "hook.6:12,874", -0.3, 0.12, ln=1.4, fout=0.3)   # the schools counted up
    cue("count", "hook.6:1.43", -0.3, 0.14, ln=0.6, fout=0.3)
    embers("hook.6:2015", -0.3, 2.6, 0.1)                  # 2015's season falls onto the map
    rattle("hook.6:221", 0.6, 1.6)                         # the hundred blocks drop in
    cue("chime", "hook.6:1.9", -0.2, 0.12)                 # 1.9 of them lit
    embers("hook.7", 0.2, t("hook.7", "It") - t("hook.7") - 0.4)   # 2026's season, day by day
    rise("hook.7:fifteen", 0.0, 2.0)                       # the fifteen seasons stand up
    cue("blip", "hook.8:warnings", -0.2, 0.16)             # the first warning's pin
    cue("laser-draw", "hook.8:months", -0.2, 0.12, ln=0.9, fout=0.3)   # months between it and the worst week
    cue("blip", "hook.8:worst", -0.2, 0.16)                # the worst week
    embers("hook.8:worst", 0.0, 1.8, 0.1)                  # its fires fall onto the map
    series("tick", "hook.8:which", 5, 0.42, plus=-0.17, gain=TICK)   # a question mark searching the season's weeks
    cue("whoosh", "hook.9", -0.8, 0.14)                    # down into the ground
    cue("thud", "hook.9:dams", -0.2, 0.16)                 # the canal block rises
    cue("blip", "hook.9:wells", -0.2, 0.14)                # the well
    cue("water", "hook.9:wells", 0.6, 0.06, ln=t("hook.10") - t("hook.9", "wells") - 0.9, fout=0.4)   # its spray, until the block sinks
    embers("hook.9:fires", -0.3, t("hook.10") - t("hook.9", "fires") - 0.2, 0.1)                     # fire under the far side
    cue("sonar", "hook.9:Did", 0.0, 0.12)
    rise("hook.10", 0.05, 1.0, 0.1)                        # two blocks of the same ground rise
    embers("hook.10:burn", -0.3, t("hook.11") - t("hook.10", "burn") - 0.3, 0.1)                     # both burn, 2026's less
    cue("sonar", "hook.10:measured", -0.2, 0.12)
    series("blip", "hook.11", 4, 0.35, plus=0.0, gain=0.18)       # the questions come back
    series("tick", "hook.11:each", 4, 0.45, plus=-0.2, gain=TICK)  # each lit in turn
    # 2 how bad was 2026? (restyled: one world)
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
    # 3 why peat burns
    cue("whoosh", "@peat", 0.3, 0.12)                       # the block of peat comes up in the chapter's lead (no card)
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
    cue("whoosh", "@ahead", 0.3, 0.12)                      # the map comes up in the chapter's lead (no card)
    cue("blip", "ahead.1:The", -0.3, 0.18)
    cue("blip", "ahead.2:first", -0.2, 0.18)
    for w in ("On", "By", "and"):
        cue("blip", "ahead.3:" + w, -0.2, 0.18)
    cue("laser-draw", "ahead.4", -0.2, 0.14, ln=1.0, fout=0.3)
    cue("blip", "ahead.4:worst", -0.3, 0.16)
    cue("blip", "ahead.5:live", -0.2, 0.12)              # the archive: live seasons light
    cue("blip", "ahead.5:before", -0.2, 0.1)             # the re-run ones
    ticks("ahead.5:They", 14, 0.3, plus=-0.1, gain=0.26)   # the seasons placed one at a time, worst first
    cue("blip", "ahead.6:2012", -0.2, 0.16)              # 2012 lit on the left
    dtp = (t("ahead.6", "third", -0.2) - 0.5 - t("ahead.6", "though", -0.2)) / 8
    ticks("ahead.6:though", 8, dtp, plus=0.05, gain=0.22)   # the patch of squares, day by day
    cue("laser-draw", "ahead.6:third", -0.2, 0.12, ln=0.7, fout=0.2)   # 2012's thread sent across
    cue("buzz", "ahead.6:season", 0.0, 0.1)              # the miss failed the test
    cue("blip", "ahead.7", 0.0, 0.16)
    cue("blip", "ahead.7:drier", -0.2, 0.16)
    cue("blip", "ahead.7:matched", -0.2, 0.16)
    cue("laser-draw", "ahead.8:fires", -0.2, 0.1, ln=0.5, fout=0.2)    # the day the province's fires took off
    cue("blip", "ahead.8:dated", -0.2, 0.14)             # the calendar's date
    cue("blip", "ahead.8:start", -0.2, 0.14)             # the best signal's date
    rise("ahead.8:least", -0.2, 0.5, 0.1)                # its gap folded over
    cue("tick", "ahead.8:week", -0.2, TICK)              # a week's ruler
    cue("thud", "ahead.8:calendar", -0.2, 0.14)          # over all province-seasons: not a week
    # 5 who is burning?
    cue("whoosh", "@who", 0.3, 0.12)                        # the night map comes up in the chapter's lead (no card)
    cue("blip", "who.1:who", -0.2, 0.18)
    cue("thud", "who.1:Satellites", -0.2, 0.2)
    cue("sonar", "who.2:kilometre", -0.3, 0.12)
    cue("laser-draw", "who.3:canals", -0.2, 0.14, ln=1.5, fout=0.3)
    series("laser-zap", "who.4:84", 8, 0.18, plus=-0.3, gain=0.1)   # the starts rising as columns of light
    cue("laser-draw", "who.4:71", -0.55, 0.12, ln=1.2, fout=0.3)   # the one-kilometre bands sweep on
    cue("blip", "who.5:two", -0.1, 0.16)
    cue("blip", "who.5:two", 0.3, 0.16)
    cue("laser-draw", "who.5:1.2", -0.4, 0.12, ln=0.6, fout=0.2)
    cue("laser-zap", "who.6:covers", -0.2, 0.16)
    cue("laser-zap", "who.6:held", -0.2, 0.16)
    cue("thud", "who.6:40", -0.1, 0.16)
    for w in ("oil", "small", "conservation"):
        cue("laser-zap", "who.7:" + w, -0.25, 0.12)
        cue("laser-zap", "who.7:" + w, 0.15, 0.12)
    cue("thud", "who.8:So", -0.1, 0.2)
    # (who.9: the three ticks and the cross it had are gone; its words come in over the map, quietly)
    # 6 didn't they fix this after 2015?
    cue("whoosh", "@stop", 0.3, 0.12)                       # the map comes up in the chapter's lead (no card)
    cue("thud", "stop.1:Not", -0.3, 0.2)
    cue("blip", "stop.2", -0.2, 0.16)
    cue("water", "stop.2:drains", 0.0, 0.06, ln=1.1, fout=0.4)      # the canal's water dropping
    embers("stop.2:burning", -0.2, 1.8, 0.08)                        # the fire on the peat
    for w in ("clearing", "drains", "burning", "permits"):
        cue("thud", "stop.2:" + w, 0.2, 0.1)                         # each struck through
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
    rise("stop.7:Places", -0.2, 0.9)
    rise("stop.7:similar", -0.2, 0.9)
    cue("sonar", "stop.7", 0.2, 0.12)
    cue("blip", "stop.8:Another", -0.2, 0.16)
    cue("blip", "stop.8:villages", -0.2, 0.16)
    cue("tick", "stop.8:did", -0.2, TICK)                # the villages' drought seasons, one line each
    cue("tick", "stop.8:have", 0.04, TICK)
    cue("tick", "stop.8:similar", -0.2, TICK)
    rattle("stop.9", -0.1, 0.8)
    cue("blip", "stop.9:2024", -0.4, 0.16)
    cue("blip", "stop.9:new", -0.2, 0.16)
    rise("stop.10", 0.0, 1.0, 0.1)                         # the two blocks of the opening rise again
    embers("stop.10", 0.8, 3.0, 0.08)                      # both burn, 2026's at about half
    # 7 after the fire
    cue("whoosh", "@after", 0.3, 0.12)                      # the burned block comes up in the chapter's lead (no card)
    rise("after.1", -0.5, 0.8)
    cue("blip", "after.1:Slowly", -0.3, 0.16)
    embers("after.1:fire", -0.2, t("after.2") - t("after.1", "fire") - 0.3, 0.1)   # it burns again
    rise("after.2", 0.0, 0.7)
    rattle("after.2:143", -0.3, 1.4)
    cue("blip", "after.2:9", -0.2, 0.16)
    ticks("after.3:59", 100, (t("after.3", "squares", 0.2) - t("after.3", "59", -0.6)) / 100, plus=-0.3, gain=0.2)
    rise("after.4", 0.0, 0.9)
    cue("laser-draw", "after.4", 0.2, 0.1, ln=0.9, fout=0.3)          # the ruler of years
    embers("after.4:fire", -0.3, 1.2, 0.1)                            # one fire
    yr = (t("after.4", "only", -0.2) - t("after.4", "one", -0.3)) / 8
    ticks("after.4:one", 9, yr, plus=-0.3, gain=0.22)                 # regrowth, year by year
    cue("blip", "after.4:10", -0.3, 0.16)
    rise("after.4:60", -0.3, 1.0, 0.1)                                # the ruler run out to sixty years
    rattle("after.5", -0.1, 0.8)
    embers("after.5:the", -0.06, 2.4, 0.1)                            # the land that burned, burning once in a wave
    rattle("after.5:more", -0.4, 1.5)                                 # 28 flare again, one by one
    # 8 so, can the fires be stopped?
    cue("whoosh", "@close", 0.3, 0.12)                      # the Earth comes up in the chapter's lead (no card)
    cue("thud", "close.1:Not", -0.2, 0.18)
    cue("blip", "close.2:strong", -0.3, 0.18)
    cue("thud", "close.3:Not", -0.2, 0.16)
    cue("chime", "close.4:dry", -0.28, 0.12)
    cue("blip", "close.5:Satellites", -0.2, 0.18)
    # the hopeful fact (close.6): the map of the land, its squares with peat; the two pairs of bars; 2015's bar copied twice;
    # the fifteen seasons; the question left open
    cue("blip", "close.6:land", -0.3, 0.14)
    cue("chime", "close.6:holds", -0.2, 0.07)
    cue("laser-zap", "close.6:passed", -0.15, 0.12)
    cue("laser-zap", "close.6:nearly", -0.2, 0.14)
    cue("tick", "close.6:twice", -0.1, TICK)
    cue("tick", "close.6:twice", 0.25, TICK)
    cue("laser-zap", "close.6:and", -0.05, 0.12)
    cue("laser-zap", "close.6:same", -0.2, 0.14)
    ticks("close.6:year", 15, 0.03, plus=-0.36)
    cue("laser-draw", "close.6:against", -0.2, 0.1, ln=0.7, fout=0.2)
    cue("sonar", "close.6:what", 0.1, 0.12)
    for w in ("small", "cloud", "season", "Papua"):
        cue("blip", "close.7:" + w, -0.2, 0.16)
    cue("blip", "close.8", 0.2, 0.16)
    rise("close.8:seasons", -0.3, 1.2)
    cue("blip", "close.8:rewetting", -0.3, 0.16)
    cue("blip", "close.8:Replay", -0.2, 0.16)
    rise("close.8:Replay", 0.1, 2.2, 0.08)                         # the risk map wipes in
    rattle("close.8:past", -0.2, 1.1)                              # the next day's fires fall onto it
    cue("sonar", "close.8:trace", -0.2, 0.1)                       # Singapore
    cue("ripple", "close.8:trace", -0.1, 0.06, ln=2.3, fout=0.6)   # its air traced back, parcel by parcel
    ticks("close.8:seven", 6, 0.12, plus=-0.2)                     # the other six cities
    cue("end", "close.9", -0.4, 0.28)
