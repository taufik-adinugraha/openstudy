"""The sound effects, each on a line's start ("hook.2") or end ("hook.2$"), a spoken word ("pictures.1:sound") or a chapter's
start ("@words").
cue(name, at, plus=seconds before/after, gain relative to the mix's sfx level, ln=cut length, fin/fout=fades).
The kit's library: alarm blip buzz chime count data-tick end fill heartbeat laser-beam laser-draw laser-zap ripple rise
rumble sat sonar thud water whoosh (or your own in <video>/sfx/). Every sound sits on something that moves on screen."""


def cues(cue, series):
    # 1 the question: the bubbles pop, the answer lands, the lens sweeps
    series("blip", "hook.1$", 3, 0.35, plus=-0.3)                 # "hook.1$": the line's end, where the bubbles pop
    cue("thud", "hook.2:words", -0.05, 0.35)
    cue("sonar", "hook.3", 0.0, 0.18)
    # 2-5 each chapter opener sweeps in
    for ch in ("words", "pictures", "checks", "close"):
        cue("whoosh", "@" + ch, -0.1, 0.28)
    cue("count", "words.2:holds", 0.1, 0.2)
    # 3 a laser for each bar, on its word
    cue("laser-zap", "pictures.1:sound", -0.3, 0.3)
    cue("laser-zap", "pictures.1:colour", -0.3, 0.3)
    cue("laser-zap", "pictures.1:worlds", -0.3, 0.3)
    cue("rise", "pictures.2", -0.5, 0.2)
    # 4 the checks tick in; the payoff chimes
    cue("chime", "checks.2:simplest", 0.0, 0.22)
    cue("end", "close.1", 0.6, 0.3)
