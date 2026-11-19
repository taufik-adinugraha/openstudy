"""The El Niño video's sound effects (restyled November 2026), each on a line's start ("hook.2") or end ("hook.2$"), a spoken word
("strength.3:previous") or a chapter's start ("@strength"). Few and quiet. Every sound starts when its picture starts and is over when its
picture stops, so the offsets are the scenes' own (scenes.js.head, scenes.body1-3.js); a long file is cut to its picture with ln. The
case's own effects (assets/rain.m4a, wind.m4a: ElevenLabs sound effects, never music) carry the rain and the wind; each section's
conclusion comes in on one quiet chime."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "assets" / "story.json").read_text())
L = {l["id"]: l for l in S["lines"]}
C = {c["id"]: c for c in S["chapters"]}
TICK = 0.3


def key(s):
    return "".join(c for c in s.lower() if c.isalnum() or c in ".%")


def t(line, w=None, plus=0.0, nth=1):
    """When a line starts, or a word in it is said: the scenes' own clock, to size a sound to its picture."""
    l = L[line]
    if w is None:
        return l["start"] + plus
    hits = [x for x in l["words"] if key(x[0]).startswith(key(w))]
    return hits[nth - 1][1] + plus


def cues(cue, series):
    def rise(at, plus, ln, gain=0.1):
        cue("rise", at, plus, gain, ln=ln, fout=0.3)

    def count(at, plus, ln, gain=0.1):                    # a number rolling up, for as long as it rolls
        cue("count", at, plus, gain, ln=ln, fout=0.25)

    def rattle(at, plus, ln, gain=0.12):                  # blocks landing too fast to count
        cue("data-tick", at, plus, gain, ln=ln, fout=0.3)

    # every chapter opens on its own picture, with a quiet whoosh (no chapter cards)
    for ch in ("strength", "reach", "harvest", "rains", "prices", "buffers", "who", "space", "decades", "you", "close"):
        cue("whoosh", "@" + ch, 0.3, 0.1)
    # each section's conclusion, on one quiet note
    for ln in ("strength.9", "reach.7", "harvest.9", "rains.6", "prices.5", "buffers.6", "who.8", "space.6"):
        cue("chime", ln, -0.1, 0.08)
    cue("chime", "decades.3:So", -0.15, 0.08)

    # 1 the question
    cue("wind", "hook.1", -2.2, 0.06, ln=t("hook.5") - t("hook.1") + 1.6, fin=1.2, fout=1.5)   # the Earth turning to the Pacific
    for ln in ("hook.2", "hook.3"):
        cue("blip", ln, -0.12, 0.18)
    cue("sonar", "hook.4:Niño", -0.2, 0.1)                 # the Niño 3.4 box lights
    cue("rain", "hook.5:rain", -0.2, 0.08, ln=t("hook.5", "late") - t("hook.5", "rain") + 3.2, fin=0.6, fout=1.2)   # the rain clouds, drifting away
    cue("laser-beam", "hook.6", 0.2, 0.08, ln=1.4, fout=0.4)          # three rulers shoot up
    rise("hook.6:official", 0.2, 1.0)                      # they change to the official index
    rise("hook.7", 0.0, 1.0)                               # 2023's months stand
    rise("hook.7:fell", -0.15, 0.9)                        # January to April sink
    count("hook.7:fell", 0.0, 1.0)
    rise("hook.7:Yet", -0.05, 1.0)
    count("hook.7:Yet", 0.1, 1.0)
    cue("whoosh", "hook.8", -0.4, 0.1)                     # down to Java
    cue("laser-draw", "hook.8", 0.2, 0.08, ln=2.2, fout=0.4)          # the farmers' line drawn
    cue("blip", "hook.8", 1.5, 0.12)                       # its peak
    rattle("hook.9", 0.0, 4.4, 0.06)                       # Java's regencies light
    series("blip", "hook.9:three", 3, 0.3, plus=-0.3, gain=0.14)      # the three questions

    # 2 how strong is this El Niño?
    cue("sonar", "strength.1:warming", -0.2, 0.1)          # the sea's warmth fades in
    cue("ripple", "strength.1:moves", -0.2, 0.06, ln=2.8, fout=0.8)   # the rain drifts east
    cue("blip", "strength.2:patch", -0.2, 0.14)            # the box lights
    count("strength.3:read", -0.1, 1.0)
    cue("whoosh", "strength.3:previous", -0.1, 0.08)       # 2015's week crossfades in
    cue("whoosh", "strength.4", -0.4, 0.1)                 # the studio
    cue("laser-beam", "strength.4", 0.2, 0.08, ln=1.6, fout=0.4)      # four columns of light
    cue("blip", "strength.4:only", 0.1, 0.12)              # 1997 flares
    rise("strength.5", 0.0, 1.2)                           # August to October
    cue("whoosh", "strength.6", -0.4, 0.1)                 # back to the globe
    cue("whoosh", "strength.6:warmer", -0.2, 0.08)         # 1997 to 2026
    cue("rumble", "strength.6:takes", 0.1, 0.06, ln=1.0, fout=0.4)    # the warming taken out: the sea against the whole tropics
    cue("whoosh", "strength.7:yet", 0.0, 0.1)             # the studio, once the sea has rested
    rise("strength.7:yet", 0.4, 1.0)                       # the column and its glass
    count("strength.7:60", -0.3, 1.1)                      # NOAA's chance, beside the line at +2.5
    cue("whoosh", "strength.8", -0.4, 0.1)                 # to the Indian Ocean
    cue("blip", "strength.8:Sumatra", -0.2, 0.12)
    cue("blip", "strength.8:positive", -0.2, 0.12)

    # 3 from the Pacific to the paddy
    cue("rain", "reach.2:rains", -0.4, 0.07, ln=t("reach.2", "drift") - t("reach.2", "rains") + 3.0, fin=0.6, fout=1.4)
    cue("whoosh", "reach.3", -0.6, 0.12)                   # down to Java
    cue("blip", "reach.3:planting", -0.2, 0.12)
    cue("blip", "reach.3:harvest", -0.2, 0.12)
    cue("whoosh", "reach.3:delay", 0.2, 0.07)              # both slide two months on
    cue("rain", "reach.4:first", -0.2, 0.05, ln=t("reach.5") - t("reach.4", "first") - 0.4, fin=0.4, fout=0.8)   # the dasarians fill
    series("tick", "reach.4:first", 16, 0.06, plus=-0.2, gain=0.2)    # sixteen ten-day stretches
    cue("laser-draw", "reach.4:millimetres", -0.6, 0.08, ln=0.6, fout=0.2)   # the 50 mm line
    cue("chime", "reach.4:followed", 0.9, 0.07)            # the rains begin
    rattle("reach.5:Java's", -0.2, t("reach.6") - t("reach.5", "Java's") - 1.0, 0.05)   # the regencies light through the season
    cue("whoosh", "reach.6", -0.4, 0.1)                    # the studio
    rattle("reach.6", 0.2, 1.8, 0.06)                      # forty-five seasons arrive
    cue("laser-draw", "reach.6:later", -0.2, 0.08, ln=1.4, fout=0.3)  # the line
    count("reach.6:nearly", -0.2, 1.0)

    # 4 less rice, or later rice?
    rise("@harvest", 0.7, 1.4)                             # twelve months stand
    rise("harvest.2:January", -0.1, 0.9)                   # January to April shrink
    count("harvest.2:January", 0.1, 1.1)
    rise("harvest.2:calendar", -0.2, 1.0)                  # May to December join: the calendar year
    count("harvest.2:calendar", 0.1, 1.0)
    rise("harvest.2:crop", -0.2, 0.9, gain=0.08)           # October to December 2023 join: the crop year
    count("harvest.2:October", 0.3, 1.0)
    rise("harvest.3", 0.0, 0.8)
    count("harvest.3:fell", -0.1, 0.9)
    rise("harvest.4:April", -0.2, 0.9)                     # April overtakes March
    cue("blip", "harvest.4:April", 0.4, 0.12)
    rise("harvest.4:check", 0.0, 0.8, gain=0.08)           # the check's week against the two required
    cue("fill", "harvest.4:fifth", -0.2, 0.07, ln=1.2, fout=0.4)      # the fifth made up
    cue("whoosh", "harvest.5", -0.4, 0.1)
    rattle("harvest.5", 0.1, 1.4)                          # a hundred blocks
    cue("fill", "harvest.5:Over", 0.0, 0.07, ln=1.4, fout=0.3)
    cue("whoosh", "harvest.6", -0.4, 0.1)
    rise("harvest.6:September", -0.2, 0.9)
    count("harvest.6:below", -0.3, 0.9)
    cue("whoosh", "harvest.7", -0.4, 0.1)
    rise("harvest.7", 0.5, 0.9)                            # January to April 2026 stands
    rise("harvest.7:scenario", 0.3, 1.6)                   # the two scenario columns
    rise("harvest.8:Will", 0.0, 0.8, gain=0.07)           # March and April 2027, still to be measured
    rise("harvest.8:if", 0.0, 0.9, gain=0.07)             # 2025's January to April against 2027's
    cue("fill", "harvest.8:half", -0.2, 0.06, ln=0.8, fout=0.3)       # at least half of the gap back
    cue("blip", "harvest.8:June", -0.3, 0.1)              # the two due dates
    cue("blip", "harvest.8:February", -0.3, 0.1)
    cue("whoosh", "harvest.9", -0.4, 0.08)
    rise("harvest.9", -0.1, 1.0, gain=0.08)

    # 5 when will the rain come?
    rattle("rains.2:zone,", 0.2, 1.2, 0.08)                # BMKG's zones as a hundred blocks
    rattle("rains.2:late", -0.1, 1.3, 0.1)                 # the late ones lit
    rattle("rains.3:By", 0.3, 0.6, 0.08)                   # the few that had begun
    cue("whoosh", "rains.3:Java,", -0.6, 0.08)             # to Bogor
    cue("rain", "rains.4:outlook", 0.2, 0.05, ln=t("rains.4", "come") - t("rains.4", "outlook"), fin=0.6, fout=0.8)   # the season runs along the ribbon
    count("rains.4:52", -0.3, 1.0)                         # the delay rolls on its arrow
    cue("blip", "rains.4:usually", -0.2, 0.12)

    # 6 will rice cost more?
    rise("prices.2", 0.3, 1.0)                             # a year earlier, at the mill
    rise("prices.2:premium", 0.1, 0.9)
    count("prices.2:premium", 0.0, 0.9)
    rise("prices.2:medium", 0.1, 0.9)
    count("prices.2:medium", 0.0, 0.8)
    count("prices.2:That", 0.1, 1.1)
    cue("laser-draw", "prices.3", 0.0, 0.07, ln=2.4, fout=0.4)        # the two lines drawn
    count("prices.3:cost", -0.1, 0.9)
    rise("prices.3:Yet", -0.2, 1.1)
    count("prices.3:Yet", 0.4, 0.9)

    # 7 can the government soften the blow?
    rattle("buffers.1:But", -0.15, 0.9)                    # 2023's rice
    rattle("buffers.2:October", -0.1, 1.6)                 # 2026's
    count("buffers.2:two", -0.3, 1.0)
    cue("whoosh", "buffers.3", -0.4, 0.1)
    rise("buffers.3", 0.1, 1.0)
    cue("whoosh", "buffers.4", -0.4, 0.1)                  # to Java
    count("buffers.4:reports", -0.2, 1.4)
    cue("blip", "buffers.4:staff", -0.2, 0.12)             # Temanggung lit
    cue("whoosh", "buffers.6", -0.4, 0.08)

    # 8 who loses?
    rattle("who.2", 0.3, 1.0, 0.08)                        # the fields as a hundred blocks
    rattle("who.2:They", 0.0, 0.8, 0.1)                    # the rain-fed ones lit
    cue("blip", "who.3:Java:", -0.2, 0.12)
    cue("blip", "who.3:rest", -0.3, 0.12)
    cue("whoosh", "who.5", -0.4, 0.1)
    cue("laser-draw", "who.5", 0.3, 0.07, ln=1.8, fout=0.4)           # the farmers' line
    cue("blip", "who.5:peaked", -0.3, 0.12)
    cue("whoosh", "who.6", -0.4, 0.1)
    rattle("who.6", 0.0, 1.2, 0.08)
    cue("fill", "who.6:about", -0.15, 0.06, ln=0.8, fout=0.25)       # each grid fills as its number is said
    cue("fill", "who.6:almost", -0.15, 0.06, ln=0.8, fout=0.25)
    cue("whoosh", "who.8", -0.4, 0.08)

    # 9 watching from space
    cue("sat", "@space", 0.4, 0.1, ln=t("space.2", "crop") - C["space"]["start"] - 0.4, fin=0.6, fout=0.9)   # the pass over Java
    cue("whoosh", "space.2:crop", -0.4, 0.1)               # the studio
    rise("space.2:crop", -0.1, 1.2)                        # twelve months of clear pictures
    count("space.2:only", -0.1, 0.8)
    rise("space.3", 0.1, 1.0)
    rise("space.3:found", -0.2, 1.2)
    rattle("space.4", 0.4, 0.8, 0.08)                      # small fields in one cell
    cue("whoosh", "space.4:One", -0.3, 0.1)                # the pass again
    cue("sat", "space.4:One", 0.0, 0.08, ln=t("space.6") - t("space.4", "One") - 0.4, fin=0.6, fout=0.9)
    cue("whoosh", "space.6", -0.4, 0.08)

    # 10 over the decades
    rattle("@decades", 0.9, 2.4, 0.05)                     # forty-five seasons arrive
    cue("thud", "decades.2:No.", -0.1, 0.14)
    cue("laser-draw", "decades.2:With", -0.2, 0.08, ln=1.4, fout=0.3)   # the trend
    rise("decades.2:range,", -0.1, 1.0)                    # its range on the ruler
    rise("decades.3:left", -0.3, 1.0, gain=0.08)           # the range without the Dipole

    # 11-12 for you; the close
    cue("rain", "@you", 0.3, 0.04, ln=C["you"]["end"] - C["you"]["start"] - 0.4, fin=1.2, fout=1.5)   # Java at dusk, waiting for the rain
    rise("you.2:premium", -0.2, 0.9, gain=0.08)            # rice at the mill, a year apart
    count("you.2:premium", 0.6, 0.9)
    cue("whoosh", "close.2:This", -0.3, 0.08)              # to the studio: this El Niño against the last
    cue("laser-beam", "close.2:This", 0.0, 0.07, ln=1.3, fout=0.4)
    rattle("close.2:hopeful", -0.2, 1.4, 0.08)             # Bulog's rice, block by block
    count("close.2:two", -0.1, 1.0)
    cue("whoosh", "close.3", -0.4, 0.08)                   # to one regency
    cue("blip", "close.3:find", -0.2, 0.12)
