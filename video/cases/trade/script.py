"""What does Indonesia trade with the world, and did hilirisasi pay off? The trade study's video, story first and led by
animation (the style of the GDP pilot, which the owner called "very good" on 26 November 2026). The direction is
remake/DIRECTION.md.

The owner approved the words on 1 December 2026 ("record now"; remake/APPROVED-2026-12-01.md): 72 lines, with CUT 1 to CUT 6
already applied, and four short forms recorded beside the lines they would replace. All are NEW. The words are fixed: the
check at the end of this file stops the build if any line, or any short form, differs from the approved record.

The ids are the approved ones. CUT 1 to CUT 6 took gain.2 and said.6 out before recording, so the gain chapter runs gain.1,
gain.3 ... gain.6 and the debate said.1 ... said.5, said.7. The kit numbers a chapter's lines 1, 2, 3 ...; here each line
carries its approved number and the kit is handed that number (_ids below, for this run only; the kit's files are not
changed). A short form has its own id: hook.7s, history.8s, bought.5s, today.1s.

The short forms and CUT 7 to CUT 9 (DIRECTION.md decision 10, made on the timed recording, in order, until the video is
under 14:50 with the opening):
  CUT 7: history.7 (rattan) leaves; hook.7s and history.8s take the places of hook.7 and history.8.
  CUT 8: bought.3 (biodiesel) leaves; bought.5s takes the place of bought.5.
  CUT 9 (in reserve): today.1s takes the place of today.1.
Every one of the 76 approved texts is recorded once, under its own id. narration.json lists the timeline's lines first, then
the recorded lines the timeline does not use ("spare": true), so vk voice records and keeps them all; the timing
(assets/story.json) holds the timeline only. Making a cut is one change, to CUTS below: nothing is recorded again.

Spoken forms (DIRECTION.md section 2, as the approval says): the voice says "B P S", "H S", "M H P", "page rank",
"twenty-fourth", "twenty-fifth" and "openstudy dot i d slash trade"; the screen and the subtitles show BPS, HS, MHP,
PageRank, 24th, 25th and openstudy.id/trade. narration.json and the voice get the spoken words; the kit's subtitle words get
the written forms (its shown and shown_words, wrapped for this run only); the APPROVED check compares the written forms.

Every figure is read from figures.json, which make_figures.py reads from the trade study's records. The wordings the
narration states without a number ("most", "mainly", "far faster", "more than tripled", "hardly moved", "about where they
had been" ...) are asserted against the same records below; so are the checks' outcomes the lines name.
"""
import builtins
import json
import math
import re

import story as _story
from story import Script, plain

s = Script(__file__)
s.pace(lead=2.8, tail=1.2)          # the GDP and transport remakes' breath (room for the chapter's picture to come up)
s.length(900, 922)                  # 15:08 and 15:30 with the 8 s opening. The owner allowed this video past the 15:00
                                    # cap on 1 Dec 2026: CUT 7, 8 and 9 only, plus the pauses the pictures add (CUT 10 not taken)
about, n, pct, lit, word, year, text, f = s.about, s.n, s.pct, s.lit, s.word, s.year, s.text, s.f

CUTS = {7, 8, 9}                    # CUT 7, 8, 9, made on the timed recording (all three: the owner, 1 Dec 2026)
DROP = {7: "history.7", 8: "bought.3"}
SWAP = {7: ("hook.7", "history.8"), 8: ("bought.5",), 9: ("today.1",)}
assert CUTS <= {7, 8, 9} and (not CUTS or CUTS == set(range(7, max(CUTS) + 1))), "the cuts are made in order: 7, then 8, then 9"
DROPPED = {DROP[c] for c in CUTS if c in DROP}
SWAPPED = {lid for c in CUTS for lid in SWAP[c]}

# ── the kit's line ids: the approved number of each line ──
_enumerate = builtins.enumerate


def _ids(seq, start=0):
    """The kit's build numbers a chapter's lines with enumerate(items, 1); a chapter whose lines all carry their approved
    number (.num) is numbered by them instead. Any other enumerate is the builtin's."""
    if start == 1 and isinstance(seq, list) and seq and all(hasattr(x, "num") for x in seq):
        return ((x.num, x) for x in seq)
    return _enumerate(seq, start)


_story.enumerate = _ids


# ── spoken and written forms ──
def ordinal_words(k):
    """24 -> 'twenty-fourth'."""
    ords = ("zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth "
            "fifteenth sixteenth seventeenth eighteenth nineteenth").split()
    tens = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy", 8: "eighty", 9: "ninety"}
    if k < 20:
        return ords[k]
    t, u = divmod(k, 10)
    return tens[t][:-1] + "ieth" if u == 0 else f"{tens[t]}-{ords[u]}"


def ordinal_digits(k):
    """24 -> '24th'."""
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


RANKS = [f("rank_w0_round"), f("rank_w1_round")]
WRITTEN = [("BPS's", "B P S's"), ("BPS", "B P S"), ("HS", "H S"), ("MHP", "M H P"), ("PageRank", "page rank")] + \
          [(ordinal_digits(k), ordinal_words(k)) for k in RANKS]


def written(t):
    """A spoken line in its written form (as the screen and the approval show it): whole words only, case kept."""
    for w, sp in WRITTEN:
        t = re.sub(r"(?<![\w'])" + re.escape(sp) + r"(?![\w'])", w, t)
    return t


_sw, _sh = _story.shown_words, _story.shown
_story.shown_words = lambda words, shows: _sw(words, list(shows) + [(sp, w) for w, sp in WRITTEN])
_story.shown = lambda text_, shows: _sh(written(text_), shows)


# ── helpers of this script: numbers worked out from a figure, marked as read, never typed ──
def mark(fid, txt):
    f(fid)
    return s._mark(txt)


def y(fid):
    return year(fid)


def num(fid, digits=0):
    """A share said as a bare number, its 'percent' said after the next one: 'from 39 to 63 percent'."""
    return mark(fid, f"{f(fid):.{digits}f}")


def P(fid, digits=0, ab=False, cap=False, unit="percent"):
    return pct(fid, digits, about=ab, cap=cap, unit=unit)


def ordw(fid):
    """A rank said as words: 'twenty-fourth'."""
    return mark(fid, ordinal_words(int(f(fid))))


def hundreds(fid):
    """'a hundred', 'two hundred': the count floored to its hundreds."""
    h = int(f(fid)) // 100
    return mark(fid, "a hundred" if h == 1 else f"{('two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')[h - 2]} hundred")


def thousand(fid):
    """'about 130 thousand': rounded to the thousand."""
    v = f(fid)
    k = round(v / 1000)
    return mark(fid, ("about " if abs(k * 1000 - v) > 1e-9 else "") + f"{k} thousand")


def mt(fid, ab=False):
    """Tonnes as millions to one decimal: 'about 0.4 million', '4.5 million' (without 'about', as approved)."""
    v = f(fid) / 1e6
    t = f"{v:.1f}"
    return mark(fid, ("about " if ab and abs(float(t) - v) > 1e-9 else "") + f"{t} million")


def bn(fid):
    """Dollars as billions to one decimal, said without 'about' (as approved): '9.7 billion'."""
    return mark(fid, f"{f(fid) / 1e9:.1f} billion")


def sv(fid, d=1):
    """A figure's value for the On screen notes (plain text, no marks; a year without its thousands comma)."""
    v = f(fid)
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, int) and 1900 <= v <= 2100:
        return str(v)
    return f"{v:,.{d}f}" if isinstance(v, float) else f"{v:,}"


ALL = []                             # every recorded line, in the approved order, short forms beside their lines


def lines_of(cid):
    def mk(num_, text_, tease=None, pays=None):
        ln = s.line(text_, tease=tease, pays=pays)
        ln.cid, ln.num = cid, str(num_)
        ALL.append(ln)
        return ln
    return mk


def pick(long, short):
    """The line the timeline uses: the short form once its cut is made."""
    return short if f"{long.cid}.{long.num}" in SWAPPED else long


def keep(*items):
    """The timeline's lines: a cut line leaves it."""
    return [x for x in items if f"{x.cid}.{x.num}" not in DROPPED]


# ── the outcomes and wordings the narration states, checked against the records ──
s.claim(s.title == f("title"), "the video's title is no longer the study's question")
# the question
s.claim(f("nickel_x_floor") == math.floor(f("nickel_x_ratio")) and f("nickel_x_ratio") > f("nickel_x_floor"), "'more than five times' (hook.8, ore.4)")
s.claim(f("match_pct") > 50, "most of the scorable figures no longer match (hook.9)")
s.claim(max(f("scored_2025_usd")) - min(f("scored_2025_usd")) > 1e9 and f("chain_2025") - f("ch75_2025") > 1e9,
        "the figures for nickel exports no longer differ by billions (hook.9, said.4)")
s.claim(all(e in f("history_eras") for e in ("logs", "rattan", "ore")), "the tries at processing at home changed (hook.7)")
s.claim(f("gloss_hilirisasi").startswith("Processing a raw material at home before selling it abroad: ore into metal, crude palm oil into cooking oil"),
        "the word list's hilirisasi changed (hook.5)")
s.claim(f("page_what") == "read from the customs records of BPS, Statistics Indonesia" and f("page_bps") == "BPS, Statistics Indonesia",
        "'This study reads Indonesia's customs records' (hook.6), 'B P S, Statistics Indonesia' (today.1)")
# the turns in world trade
s.claim(f("wdi_first_largest") == "agri", "farm raw materials are no longer the largest group of the first year (history.2)")
s.claim(f("crude_rise_floor") == math.floor(f("crude_rise")) and f("crude_rise") > f("crude_rise_floor"), "'more than seven times' (history.3)")
s.claim(f("oil_fall_pct") >= 40, "oil no longer 'fell sharply' (history.4)")
s.claim("plywood" in f("logs_purpose"), "the log ban's purpose changed (history.5)")
s.claim(f("plywood_fold") == "eightfold", "plywood capacity no longer 'rose eightfold' (history.6)")
s.claim(f("loss_said").startswith("a net loss") and "did not make up for what the government and the log producers lost" in f("loss_said"),
        "the second study's net loss changed (history.6)")
s.claim(f("loss_studies") == 2 and f("log_earn_pct") > 0 and f("log_net_loss") == "a net loss",
        "one study's lower earnings, the other's net loss: changed (history.6)")
s.claim(f("wto_quote").endswith("instead seems to be pushing rattan prices down"), "the WTO Secretariat's words changed (history.7)")
s.claim(f("page_mix") == "From rubber, to oil, to factories, to a mix", "the page's history title changed (history.8)")
# sold and bought
s.claim([f(f"x_top{k}_ch") for k in (1, 2, 3)] == ["27", "15", "72"] and [f(f"m_top{k}_ch") for k in (1, 2, 3)] == ["27", "84", "85"],
        "the three largest groups sold or bought changed (today.2, today.3, today.6, close.2)")
s.claim(f("page_hs").startswith("Customs offices sort goods into numbered chapters of the HS code"), "the page's HS chapters changed (today.1)")
s.claim(f("fuel_x_rest_pct") > 50 and f("page_coal") == "the rest is mainly coal" and f("migas_gas_x") > 0,
        "fuels sold are no longer mainly coal, with gas (today.4)")
s.claim(f("fuel_m_oil_pct") > 50 and f("oil_m_refined_pct") > 50, "fuels bought are no longer mainly oil, most of it refined (today.4)")
s.claim(f("china_largest_both") and f("page_china") == "China is the largest partner both ways", "China is no longer the largest partner both ways")
# the trade network
s.claim(abs(f("rank_w1") - f("rank_w0")) <= 2, "Indonesia's rank no longer 'hardly moved' (graph.1, graph.6)")
s.claim(f("grp_w1_three")[0] == "China" and f("grp_w1_stable"), "China is no longer the largest economy of Indonesia's (stable) group (graph.1, graph.4)")
s.claim(f("econ_w0") > f("econ_floor100") and f("econ_w1") > f("econ_floor100"), "'more than two hundred economies' (graph.2)")
s.claim(len(set(f("rank_w0_years"))) > 1 and len(set(f("rank_w1_years"))) > 1, "'about': the yearly ranks of a window are all the same (graph.2)")
s.claim(f("partner1_w0") == "Japan" and f("partner1_w1") == "China", "Indonesia's largest partners of the two windows changed (graph.4, graph.6)")
s.claim(f("gloss_pagerank").startswith("A way of ranking the points of a network. Here an economy ranks high when economies that rank high themselves buy from it"),
        "the word list's PageRank changed (graph.2)")
s.claim(f("not_bloc") == "it is not a bloc, an agreement or a policy", "TR-N2's limit changed (graph.3)")
s.claim(f("cannot_follow") == "It cannot follow Indonesia's nickel itself.", "TR-N3's limit changed (graph.5)")
s.claim(f("shape_not_why") == "It does not say why the shape changed", "the network's limit changed (graph.6)")
# nickel: more nickel, or higher prices?
s.claim(f("page_wtw") == "Did hilirisasi pay off in nickel?" and f("page_paid") == "The records answer part of it, for nickel only.",
        "the page's nickel question or its answer changed (ore.1, close.3)")
s.claim(f("gloss_smelter") == "A plant that turns ore into metal using heat or acid.", "the word list's smelter changed (ore.2)")
s.claim(f("gloss_npi").startswith("A low-grade mix of iron and nickel") and "stainless steel" in f("gloss_npi")
        and "paste" in f("gloss_mhp") and "electric-car batteries" in f("gloss_mhp"), "the word list's nickel pig iron or MHP changed (ore.3)")
s.claim(f("x4a_status") == "Volume-led" and f("x4a_share") >= f("x4a_vol_mark") and f("page_mostly") == "Mostly more nickel.",
        "TR-4a is no longer 'Mostly more nickel' (ore.4, ore.6)")
s.claim(all(k in f("smelter_inputs") for k in ("coal", "coke", "sulphur")), "the smelters' imported inputs changed (ore.7)")
# nickel: against the ore
s.claim(f("r_years") == [2023, 2024, 2025] and all(f(f"r_{k}") >= 1 for k in f("r_years")),
        "processing no longer beat the ore in every year tested (net.1, net.7, close.3)")
s.claim(f("r_status").startswith("Above the ore's value, but not") and f("r_2025") < f("r_mark") <= min(f("r_2023"), f("r_2024")),
        "TR-4b's outcome or the years above and below the mark changed (net.4)")
s.claim(f("kem_npi") == f("r_mark") and f("kem_cost").endswith("before any cost is paid."),
        "the mark is no longer the industry ministry's example of selling prices before any cost (net.3)")
s.claim(f("r_ore_window") == f"{f('x4a_w0_from')}-{f('x4a_w0_to')}", "the ore's price is no longer from before the ban (net.2)")
s.claim(f("page_weak").startswith("The ore count is the weakest part") and f("oc_far_faster") >= 3, "the ore count no longer rose 'far faster' (net.5)")
s.claim(f("page_same").startswith("Whether the three years count the same smelters could not be confirmed"), "the same smelters (net.5)")
s.claim(f("oc_R_2025_at_mined_growth") > f("r_mark") > f("oc_R_2023_at_minister"), "the two other ore counts no longer fall above and below the mark (net.6)")
# nickel: batteries, jobs and profits
B = [f(f"batt_{k}") for k in range(f("batt_y0"), f("batt_y1") + 1)]
s.claim(f("batt_status") == "The battery side has grown" and all(b > a for a, b in zip(B, B[1:])), "the battery side no longer grew every year (gain.1)")
s.claim(f("jobs_status") == "The survey shows the parks' jobs" and 3 < f("jobs_ratio") < 4, "the jobs no longer 'more than tripled' (gain.4, gain.6, close.3)")
s.claim(f("n_provinces") == 3 and f("provinces_say") == "Central Sulawesi, Southeast Sulawesi and North Maluku", "the nickel provinces changed (gain.3)")
s.claim(f("page_plant") == "not every one of these jobs is in a nickel plant" and "dormitories" in f("page_dorm") and "dormitories" in f("spec_dorm"),
        "the jobs count's limits changed (gain.4)")
s.claim(f("q_status").startswith("Not run") and f("q_needed") >= 2 * f("q_had") and f("page_border").startswith("Trade records count the value of what crosses the border"),
        "the profits test was run, or no longer needed many more quarters (gain.5)")
# palm oil
s.claim(f("duty_crude") > max(f("duty_olein"), f("duty_refined")), "the duty is no longer higher on crude palm oil (palm.1)")
s.claim(f("gloss_cpo").startswith("Palm oil as it leaves the mill"), "the word list's crude palm oil changed (palm.1)")
s.claim(f("palm_status") == "Shifted toward refined oil, beyond Malaysia" and f("palm_mys_after") < f("palm_mys_before"),
        "palm oil no longer turned toward refined, or Malaysia's share no longer fell (palm.2, palm.3, palm.5)")
s.claim(f("page_malaysia") == "Malaysia, which also sells palm oil, made no such change that year", "Malaysia's 'no such change' (palm.3)")
s.claim(f("palm_idn_after") < f("palm_mys_after") and f("page_caused").startswith("It shows what happened after the change"), "palm.4's cautions")
s.claim(f("palm_idn_last3") > 50 and f("page_hopeful") == "Indonesia now sells most of its palm oil refined, not crude."
        and f("page_tonne") == "so more of the work on each tonne is done at home.", "the hopeful fact changed (close.5)")
# fuel and rice
s.claim(f("tr2b_status") == "Mostly a price story" and f("tr2b_n_price") > f("tr2b_n_years") / 2, "prices no longer moved the bill in most years (bought.1)")
s.claim(f("whole_v") > 0 and f("kt_to") > f("kt_from"), "the amount bought no longer grew over the whole period (bought.1, bought.2)")
s.claim(f("tr2a_status") == "Only in some blend-step years", "biodiesel: no longer 'only in some years' (bought.3)")
s.claim(f("gloss_biodiesel").startswith("A fuel made from palm oil and blended into diesel"), "the word list's biodiesel changed (bought.3)")
s.claim(f("rice_peak_year") == 2024 and f("rice_last_year") == 2025 and abs(f("rice_last") / f("rice_base") - 1) < 0.2,
        "rice no longer rose to 2024 and fell back in 2025 to about where it had been (bought.4)")
# the numbers in the debate
s.claim(f("n_claims") > 100 and f("n_claims") < 200, "'more than a hundred claims' (said.1)")
s.claim(f("claims_groups") == ["the government", "the three tickets of the 2024 election", "critics and analysts", "international bodies", "companies"],
        "the groups of speakers, or their order, changed (said.1)")
s.claim(f("n_beside") == f("n_scored") - f("n_match"), "the others shown beside the record (said.3)")
s.claim(len(f("matched_counts")) > 1, "nickel exports are no longer counted in more than one way (said.4)")
# the answer
s.claim(f("page_policy") == "This page does not say whether hilirisasi is good policy." and f("page_counted").endswith("are not counted"),
        "the page's limits changed (close.4)")
s.claim(f("page_lookup").startswith("See what Indonesia trades in any product group and with which country, follow the nickel chain month by month, and put a claim beside the record"),
        "what the site lets a viewer do changed (close.6)")

# ── the chapters ──
hk = lines_of("hook")
H7 = hk(7, "Indonesia has tried processing at home before, with logs and with rattan. What the sources say about those tries comes first.", tease="tries")
H7S = hk("7s", "Indonesia has tried processing at home before, with logs. What the sources say about that try comes first.", tease="tries")
s.chapter("hook", "The question", screen=(
    "The quay at dusk: a frosted search box over the water, the questions typing in (the ships' lights come on: warm white "
    "for what is sold, blue for what is bought). Ore slides into a furnace and ingots come out; crude oil becomes clear "
    f"bottles: 'hilirisasi: processing at home before export'. Two lit bars at the berths: 'sold, {sv('year')}: US$"
    f"{f('exports_musd') / 1e3:.0f} billion', 'bought: US${f('imports_musd') / 1e3:.0f} billion'; 'BPS, Statistics Indonesia · "
    f"customs records'; the Made line. Glimpses: a log ramp and a rattan shed, barriers dropping; a barrier over the ore "
    "loader, a bar of earnings past its old height, a heap of ore and a price tag; cargo tags on a wire, teal clips on "
    "most. The search box returns; a tag drops into it."), lines=[
    hk(1, "What does Indonesia sell to the world?"),
    hk(2, "What does it buy?"),
    hk(3, "Has world trade changed the game for Indonesia before?"),
    hk(4, "And did hilirisasi pay off?"),
    hk(5, "Hilirisasi means processing a raw material at home before selling it abroad: nickel ore into metal, crude palm oil into cooking oil."),
    hk(6, f"This study reads Indonesia's customs records. In {y('year')}, they show {about('exports_musd', sig=3, scale=1e6)} dollars of goods sold "
          f"abroad, and {about('imports_musd', sig=3, scale=1e6)} bought."),
    pick(H7, H7S),
    hk(8, f"Then nickel. After the ban on exporting the ore, nickel exports earned more than {word('nickel_x_floor')} times as much. Was that more "
          "nickel, or higher prices? And what is left after paying for imports?", tease="nickel"),
    hk(9, "And the numbers in the debate: figures for nickel exports differ by billions of dollars, yet most of those that can be checked match "
          "the records.", tease="debate"),
    hk(10, "By the end, you will know what Indonesia sells and buys, what the records can and cannot say about hilirisasi, and where to check a "
           "claim yourself.", tease="promise"),
])

hi = lines_of("history")
HI7 = hi(7, f"Raw rattan was banned too, to have furniture made at home. In {y('wto_year')}, the World Trade Organization's secretariat wrote "
            "that the ban seemed instead to be pushing rattan prices down.")
HI8 = hi(8, "In short: world trade has turned on Indonesia more than once: from rubber, to oil, to factories, to a mix. And processing at home "
            "was tried with logs and rattan before nickel.")
HI8S = hi("8s", "In short: world trade has turned on Indonesia more than once: from rubber, to oil, to factories, to a mix. And processing at "
                "home was tried with logs before nickel.")
s.chapter("history", "The turns in world trade", screen=(
    f"The leaving ship's hundred containers through the decades, a year counter on the quay's clock tower: {sv('wdi_first_year')}, "
    f"{f('x1962_agri'):.0f} of them rubber bales ('farm raw materials: {f('x1962_agri'):.0f}% of exports'; 'manufactures: "
    f"{sv('x1962_manuf')}%'; World Bank, World Development Indicators); a price tag on an oil drum swells 'US${f('crude_p0'):.2f} "
    f"a barrel, {sv('crude_y0')} → US${f('crude_p1'):.2f}, {sv('crude_y1')}'; {f('fuel_peak'):.0f} drums by {sv('fuel_peak_year')}; "
    f"'US${sv('oil_fall_p0')} → US${sv('oil_fall_p1')} a barrel, {sv('oil_fall_year')}', factory crates ({f('manuf_peak'):.0f} by "
    f"{sv('manuf_peak_year')}). The log ramp: a barrier, 'log exports banned, early {sv('logs_decade')}', a plywood mill whose "
    f"press becomes {sv('plywood_times')}; two trays of coins, the gap 'a net loss, by those studies' ({sv('loss_src')}). The "
    f"rattan shed: 'raw rattan exports banned: {sv('rattan_ban_year')}, and again in {sv('rattan_again_year')}'; 'WTO "
    f"Secretariat, {sv('wto_year')}' and its words as moving type. In short: the deck in four bands."), lines=keep(
    hi(1, "Has world trade changed the game for Indonesia before? Yes, more than once."),
    hi(2, f"In {y('wdi_first_year')}, the largest group Indonesia sold was farm raw materials, such as rubber, in the World Bank's series."),
    hi(3, f"Then came oil. From {y('crude_y0')} to {y('crude_y1')}, the price of Indonesia's crude rose more than {word('crude_rise_floor')} times. "
          f"By {y('fuel_peak_year')}, fuel was {P('fuel_peak')} of exports."),
    hi(4, f"In {y('oil_fall_year')}, the price of oil fell sharply, and Indonesia turned to factories. By {y('manuf_peak_year')}, manufactured goods "
          f"were {P('manuf_peak')} of exports."),
    hi(5, f"Processing at home is not new either. In the early {text('logs_decade')}, Indonesia banned the export of logs, to build a plywood "
          "industry."),
    hi(6, f"Plywood capacity rose {text('plywood_fold')}. But {word('loss_studies')} studies, cited in a {y('loss_article_year')} journal article, counted a "
          f"cost. One found wood export earnings {P('log_earn_pct')} lower than without the ban. The other found a net loss: the industry's "
          "income did not make up for what the government and log producers lost.", pays="tries"),
    HI7,
    pick(HI8, HI8S),
))

td = lines_of("today")
TD1 = td(1, "What does Indonesia sell and buy now? B P S, Statistics Indonesia, publishes the customs records, sorted into numbered groups of goods "
            "called H S chapters.")
TD1S = td("1s", "What does Indonesia sell and buy now? B P S, Statistics Indonesia, publishes the customs records.")
s.chapter("today", "Sold and bought, and with whom", screen=(
    f"Both ships, the clock tower at {sv('year')}; each container gets a two-digit plate at the customs gate: 'HS chapter: a "
    f"numbered group of goods ({f('x_top1_ch')} is fuels, {f('x_top3_ch')} is iron and steel)'. The leaving deck: "
    f"{'/'.join(str(x) for x in f('x_containers'))} containers open on coal and oil, palm oil drums, steel coils "
    f"('fuels {f('x_top1_pct'):.1f}%', 'palm oil and other fats and oils {f('x_top2_pct'):.1f}%', 'iron and steel {f('x_top3_pct'):.1f}%'; "
    f"'{f('x_three_pct'):.0f}% of exports'). The arriving deck: {'/'.join(str(x) for x in f('m_containers'))} lit blue ('fuels "
    f"{f('m_top1_pct'):.1f}%', 'machinery {f('m_top2_pct'):.1f}%', 'electrical goods and electronics {f('m_top3_pct'):.1f}%'; "
    f"'{f('m_three_pct'):.0f}% of imports'). The fuel blocks open: a coal heap and a gas tank; a refined-fuel tank with pumps "
    f"beside a smaller crude tank. The real Earth: lanes to {', '.join(f('lanes'))}; to China "
    f"{f('china_x_first'):.0f}% ({sv('china_x_first_year')}) → {f('china_x_pct'):.0f}% ({sv('year')}), from China "
    f"{f('china_m_pct'):.0f}%."), lines=[
    pick(TD1, TD1S),
    td(2, f"In {y('year')}, the {word('top_n')} largest groups sold were fuels, palm oil with other fats and oils, and iron and steel: together "
          f"{P('x_three_pct')} of exports."),
    td(3, f"The {word('top_n')} largest bought were fuels, machinery, and electrical goods and electronics: together {P('m_three_pct')} of imports."),
    td(4, "Fuels are on both lists, but they are different fuels. Indonesia sells mainly coal, a raw fuel, and gas. It buys mainly oil, and most of "
          "that oil arrives already refined, as petrol, diesel and other fuels."),
    td(5, f"And with whom? China took {P('china_x_first')} of what Indonesia sold in {y('china_x_first_year')}, and {P('china_x_pct')} in "
          f"{y('year')}. It also supplied {P('china_m_pct')} of what Indonesia bought."),
    td(6, "In short: fuels, palm oil and steel are the largest groups sold; fuels, machines and electronics the largest bought; and China is the "
          "largest partner both ways."),
])

gr = lines_of("graph")
s.chapter("graph", "The trade network", screen=(
    f"From the Earth's sea lanes to the network: the {sv('net_shown')} largest trading economies as points of light in dark "
    f"space, {sv('net_links')} threads ({sv('net_links_window')}), in the page's fixed 3D layout; 'CEPII, BACI · "
    f"{f('net_years')[0]}–{f('net_years')[1]}'. A year counter runs {f('net_years')[0]} to {f('net_years')[1]}; points swell and "
    f"shrink with their PageRank; Indonesia's plate rides beside its point ({' '.join(str(v) for v in f('rank_by_year').values())}); a "
    f"glass ring 'about {ordinal_digits(f('rank_w0_round'))} · {sv('rank_w0_from')}–{sv('rank_w0_to')}', the lit point 'about "
    f"{ordinal_digits(f('rank_w1_round'))} · {sv('rank_w1_from')}–{sv('rank_w1_to')}'; rays for buyers of at least US$10 million "
    f"({f('partners10m_w0'):.0f} → {f('partners10m_w1'):.0f}). The trading groups take their colours ({sv('grp_w0_from')}–"
    f"{sv('grp_w0_to')}: Japan {f('partner1_w0_pct'):.1f}% of Indonesia's trade; {sv('grp_w1_from')}–{sv('grp_w1_to')}: China "
    f"{f('partner1_w1_pct'):.1f}%), 'not a bloc, an agreement or a policy · found by the Louvain method'; Russia, Egypt, Brazil, "
    f"Chile, Argentina, Iraq and South Africa change colour. A hundred pulses of nickel leave Indonesia: "
    f"{f('n3_pulses')[0]['pulses']} to China; China's lithium-ion cells leave as hollow rings."), lines=[
    gr(1, f"World trade is also a network: every economy is a point, and every flow of goods a link. Where does Indonesia sit in it? About where "
          f"it sat in the {text('rank_decade')}, in a group of economies whose largest is China."),
    gr(2, f"A score called page rank ranks an economy higher when large, well-connected economies buy from it. Of more than "
          f"{hundreds('econ_floor100')} economies, Indonesia ranked about {ordw('rank_w0_round')} in {y('rank_w0_from')} to {y('rank_w0_to')}, and "
          f"about {ordw('rank_w1_round')} in {y('rank_w1_from')} to {y('rank_w1_to')}."),
    gr(3, "Another method finds trading groups: economies that trade more with each other than their size alone would suggest. They are not "
          "blocs or agreements."),
    gr(4, f"In {y('grp_w0_from')} to {y('grp_w0_to')}, Indonesia's largest partner was {text('partner1_w0')}. In {y('grp_w1_from')} to "
          f"{y('grp_w1_to')}, it was {text('partner1_w1')}, the largest economy in Indonesia's trading group."),
    gr(5, f"One link carries nickel: {P('n3_china')} of Indonesia's nickel exports went to China in {y('n3_y0')} to {y('n3_y1')}. Where that "
          "nickel goes next, trade records cannot follow."),
    gr(6, f"In short: Indonesia's rank in the trade network hardly moved, while China became its largest partner and the buyer of "
          f"{P('n3_china')} of its nickel exports. That is the shape of trade, not why it changed."),
])

ore = lines_of("ore")
s.chapter("ore", "Nickel: more nickel, or higher prices?", screen=(
    "The ore heap under its loader, a barrier raised over it; the plaque 'Did hilirisasi pay off in nickel?'; the signal mast "
    "of five dark lamps, named. The relief map: Central Sulawesi, Southeast Sulawesi and North Maluku, 'the nickel "
    f"provinces'. The barrier drops: '{sv('ore_ban_month')}: nickel ore exports stop'; 'smelter: a plant that turns ore into "
    "metal'. Inside the smelter: a furnace, grey ingots, 'nickel pig iron (NPI)'; a pressure tank of acid, green paste, 'MHP'; "
    f"'ferronickel', 'matte'. A glass column '{sv('x4a_w0_from')}–{sv('x4a_w0_to')}: US${f('x4a_v0') / 1e9:.1f} billion a year' "
    f"and a lit bar '{sv('x4a_w1_from')}–{sv('x4a_w1_to')}: US${f('x4a_v1') / 1e9:.1f} billion a year', '{f('nickel_x_ratio'):.1f} "
    f"times'; nickel mined '{f('x4a_q0') / 1e3:.0f} thousand tonnes a year → {f('x4a_q1') / 1e6:.1f} million', "
    f"'{f('x4a_q_ratio'):.1f} times' (US Geological Survey). The bar splits: '{100 * f('x4a_share'):.0f}%: more nickel shipped'. "
    "The first lamp lights white. A blue barge unloads coal, coke, sulphur and ore from abroad: 'imported inputs'."), lines=[
    ore(1, "Did hilirisasi pay off in nickel? The records answer part of it."),
    ore(2, f"First, the rule. Since {text('ore_ban_month')}, nickel ore may not be exported: the ore ban. The ore goes to smelters in Indonesia, "
           "plants that turn ore into metal with heat or acid."),
    ore(3, "They make nickel pig iron, a low-grade mix of iron and nickel used for stainless steel, and M H P, a nickel paste used for "
           "electric-car batteries."),
    ore(4, f"Exports of nickel ore and nickel products earned more than {word('nickel_x_floor')} times as much a year in {y('x4a_w1_from')} to "
           f"{y('x4a_w1_to')} as in {y('x4a_w0_from')} to {y('x4a_w0_to')}. More nickel, or higher prices? Mostly more nickel.", pays="nickel"),
    ore(5, f"Counted in nickel, {P('x4a_share', unit='fraction')} of that rise came from shipping more nickel. The rest came from more value for "
           "each tonne: world prices and more processing together."),
    ore(6, f"In short: mostly more nickel. {P('x4a_share', unit='fraction')} of the rise in nickel export earnings came from shipping more nickel."),
    ore(7, "But smelters import coal, coke, sulphur and other inputs. So what is left after paying for them?"),
])

nt = lines_of("net")
s.chapter("net", "Nickel: against the ore", screen=(
    f"A tall beam balance on the quay. The clock tower at {f('r_years')[0]}: ingots, coils and paste on the right pan, the "
    "barge's inputs lifted off ('less imported inputs'); the same ore on the left pan, 'sold raw, at the "
    f"{sv('r_ore_window')} export price', 'in constant dollars'. A glass marker at '{sv('r_mark')} times', 'the mark, set "
    f"beforehand'; plaque 'the industry ministry's example, {sv('kem_month')}'. Three lit bars: "
    + ", ".join(f"'{k}: {f(f'r_{k}'):.1f} times'" for k in f("r_years"))
    + f"; a glass line '1: the ore's own value'. ESDM's count: 'ore processed: {f('ore_mt_2024'):.0f} → {f('ore_mt_2025'):.0f} "
    f"million tonnes, +{100 * f('oc_O_rise'):.0f}%', 'nickel mined: +{100 * f('oc_mined_rise'):.1f}%'; the frosted ring 'ore "
    f"count uncertain'. Brackets: 2025 up to {f('oc_R_2025_at_mined_growth'):.1f}, 2023 down to "
    f"{f('oc_R_2023_at_minister'):.1f} ('with the energy minister's {f('oc_minister_2023_mt'):.0f} million tonnes'). The second "
    "lamp lights teal inside a frosted ring."), lines=[
    nt(1, "After paying for imported inputs, did processing beat selling the ore? Yes, in every year tested. By how much is less certain."),
    nt(2, f"For each year from {y('x4a_w1_from')} to {y('x4a_w1_to')}, take the exports of nickel products and subtract the imports the smelters "
          "need. Set the rest against what the same ore would have fetched raw, at the price of Indonesia's ore exports before the ban."),
    nt(3, f"The mark was set beforehand: {n('r_mark', 1)} times. It comes from the industry ministry's example of how much more nickel pig iron "
          "sells for than ore, before any cost is paid."),
    nt(4, f"The result: {n('r_2023', 1)} times the ore's value in {y('x4a_w1_from')}, {n('r_2024', 1)} times in "
          f"{mark('r_years', str(f('r_years')[1]))}, and {n('r_2025', 1)} times in {y('x4a_w1_to')}."),
    nt(5, f"But the {y('x4a_w1_to')} figure rests on the energy ministry's count of ore processed at home. That count rose far faster in "
          f"{y('x4a_w1_to')} than the nickel mined did, and the study could not confirm that the {mark('r_years', _story.WORDS[len(f('r_years'))])} "
          "years count the same smelters."),
    nt(6, f"So the result is uncertain both ways. If the ore grew as the nickel mined did, {y('x4a_w1_to')} would be "
          f"{n('oc_R_2025_at_mined_growth', 1)} times, above the mark. With the energy minister's own figure for {y('x4a_w1_from')}, that year "
          f"would be {n('oc_R_2023_at_minister', 1)} times, below it."),
    nt(7, f"In short: after imported inputs, processing was worth more than the ore in every year from {y('x4a_w1_from')} to {y('x4a_w1_to')}. "
          f"Whether it reached {n('r_mark', 1)} times every year depends on an ore count that is not on one clear basis."),
])
s.claim(f("r_years") == list(range(f("x4a_w1_from"), f("x4a_w1_to") + 1)), "TR-4b's years are no longer TR-4a's window after the ban")

gn = lines_of("gain")
B0 = f(f"batt_{f('batt_y0')}")
s.chapter("gain", "Nickel: batteries, jobs and profits", screen=(
    "The smelter's second line: drums of green paste, nickel sulphate, nickel metal, a tray of battery cells. On the leaving "
    f"deck a hundred containers of nickel products: {f('batt_y0')} to {f('batt_y1')}, "
    f"{', '.join(str(x) for x in f('batt_lit'))} of them light ('battery materials and cells: {100 * B0:.0f}% → "
    f"{100 * f('batt_2025'):.0f}% of nickel products exported'; 'MHP exported, {f('year')}: {f('mhp_china_pct'):.1f}% to China (BPS)'); "
    f"the third lamp lights teal. The relief map, the three provinces lit and named: 'BPS · labour force survey, {sv('survey_rounds')}'. "
    f"A rack of hard hats, one for every thousand workers: {f('jobs_hats')[0]} ('{sv('jobs_y0')}: {sv('jobs_0', 0)}') to "
    f"{f('jobs_hats')[1]} ('{sv('jobs_y1')}: {sv('jobs_1', 0)}'); grey outlines 'not every job is in a nickel plant', an "
    f"empty peg row 'workers in company dormitories may be missed'; the fourth lamp lights teal. A shut strongbox; {sv('q_needed')} "
    f"slots, {sv('q_had')} lit: 'the test needed {sv('q_needed')} quarters of matching records · it had {sv('q_had')}'; the fifth lamp "
    "stays dark, 'profits paid abroad: not tested'."), lines=[
    gn(1, f"Has the battery side grown? Yes. Battery materials and cells reached {P('batt_2025', ab=True, unit='fraction')} of the nickel products "
          f"exported in {y('batt_y1')}, and the share rose every year from {y('batt_y0')}."),
    gn(3, f"Do the jobs show up in the official survey? Yes. B P S's labour survey counts people working in manufacturing in the "
          f"{word('n_provinces')} nickel provinces: {text('provinces_say')}."),
    gn(4, f"It counted {thousand('jobs_0')} in {y('jobs_y0')}, and {thousand('jobs_1')} in {y('jobs_y1')}. Not every one of these jobs is in a "
          "nickel plant, and workers who live in company dormitories may be missed."),
    gn(5, "Did the profits stay in Indonesia? This study cannot say: its test needed many more quarters of matching records than exist. Trade "
          "records count what crosses the border, not who keeps the money."),
    gn(6, f"In short: the battery side grew to {P('batt_2025', ab=True, unit='fraction')}, and factory jobs in the {word('n_provinces')} provinces "
          "more than tripled in the survey. Whether the profits stayed could not be tested."),
])

pm = lines_of("palm")
s.chapter("palm", "Palm oil", screen=(
    "The tank farm: a toll gate with two lanes, a drum of dark crude oil paying a tall stack of coins, a drum of clear refined "
    f"oil a short one: 'export duty from {sv('duty_year')}: up to {sv('duty_crude')}% on crude palm oil · {f('duty_olein'):.0f}% or "
    f"less on refined ({sv('duty_src')})'; 'crude palm oil: as it leaves the mill'. A refinery column lights; 'yes' in teal. "
    f"The real Earth: Indonesia and Malaysia, a hundred tanks over each: Indonesia {f('palm_tanks')['IDN'][0]} clear "
    f"({sv('palm_w0_from')}–{sv('palm_w0_to')}) → {f('palm_tanks')['IDN'][1]} ({sv('palm_w1_from')}–{sv('palm_w1_to')}); Malaysia "
    f"{f('palm_tanks')['MYS'][0]} → {f('palm_tanks')['MYS'][1]}; 'by weight · CEPII, BACI'. The two hundreds side by side, a "
    "thin line across their tops; the toll gate apart from them: 'after the change; not shown to be caused by it'."), lines=[
    pm(1, f"Nickel was kept at home by a ban. Palm oil was steered by a tax: from {y('duty_year')}, the export duty was higher on crude palm oil, "
          "the oil as it leaves the mill, than on refined oil."),
    pm(2, "Did exports turn toward refined oil? Yes, and Malaysia's did not."),
    pm(3, f"Refined oil was {P('palm_idn_before')} of Indonesia's palm oil exports by weight in {y('palm_w0_from')} to {y('palm_w0_to')}, and "
          f"{P('palm_idn_after')} in {y('palm_w1_from')} to {y('palm_w1_to')}. In Malaysia, which made no such change that year, the share fell."),
    pm(4, "Indonesia's share was still below Malaysia's. And this shows what happened after the change, not that the duty caused it."),
    pm(5, f"In short: after the {y('duty_year')} duty change, refined oil rose from {num('palm_idn_before')} to {P('palm_idn_after')} of "
          "Indonesia's palm oil exports, and Malaysia's share fell."),
])

bt = lines_of("bought")
BT3 = bt(3, f"Biodiesel, a fuel made from palm oil, is blended into diesel. Did it replace imported diesel? Only in some years: {n('tr2a_n')} of the "
            f"{n('tr2a_years')} in which the blend rose.")
BT4 = bt(4, f"And food. Rice imports rose from {mt('rice_base', ab=True)} tonnes a year to {mt('rice_peak')} in {y('rice_peak_year')}, then fell "
            f"back in {y('rice_last_year')} to about where they had been.")
BT5 = bt(5, f"In short: prices move the oil bill from year to year, but over the period Indonesia bought more oil. Biodiesel replaced imported "
            f"diesel only in some years. Rice imports rose in {y('rice_peak_year')}, then fell back.")
BT5S = bt("5s", f"In short: prices move the oil bill from year to year, but over the period Indonesia bought more oil. Rice imports rose in "
                f"{y('rice_peak_year')}, then fell back.")
s.chapter("bought", "Fuel and rice", screen=(
    f"The arriving berth: an oil tanker ties up; the bill as a column of coins rising and falling from {sv('whole_from')}; 'oil "
    f"and gas: bought more than sold in every year since {sv('oilgas_deficit_since')} (BPS)'. {sv('tr2b_n_years')} year tiles, "
    f"{sv('tr2b_y0')} to {sv('tr2b_y1')}: on {sv('tr2b_n_price')} the price tag lights, on "
    f"{f('tr2b_n_years') - f('tr2b_n_price')} the tanker. Two tankers: '{f('kt_from') / 1e3:.0f} million tonnes' "
    f"({sv('whole_from')}) and '{f('kt_to') / 1e3:.0f} million tonnes' ({sv('whole_to')}); 'more bought added US$"
    f"{f('whole_v') / 1e3:.1f} billion to the bill; prices took US${-f('whole_p') / 1e3:.1f} billion off'. The blending pump: "
    f"'biodiesel: fuel made from palm oil', 'B{sv('blend_b')}: {sv('blend_b')}% biodiesel'; five tiles "
    f"({', '.join(str(x) for x in f('tr2a_steps'))}), {' and '.join(str(x) for x in f('tr2a_counting'))} lit; 'counts when diesel "
    f"imports fell by at least {sv('tr2a_share_pct')}% of the rise in biodiesel use'. Rice: lit bars from "
    f"{f('rice_base_years')[0]}, about {f('rice_base') / 1e6:.1f} million tonnes a year, {f('rice_2023') / 1e6:.1f} in 2023, "
    f"{f('rice_peak') / 1e6:.1f} in {sv('rice_peak_year')}, {f('rice_last') / 1e6:.2f} in {sv('rice_last_year')}."), lines=keep(
    bt(1, "What moves Indonesia's fuel bill? From year to year, prices. Over the whole period, buying more."),
    bt(2, f"In {n('tr2b_n_price')} of the {n('tr2b_n_years')} years from {y('tr2b_y0')} to {y('tr2b_y1')}, a change in prices moved the oil import "
          f"bill more than a change in the amount bought. But the amount grew: {about('kt_from', scale=1e3)} tonnes of crude oil and oil products "
          f"in {y('whole_from')}, and {about('kt_to', scale=1e3)} in {y('whole_to')}."),
    BT3,
    BT4,
    pick(BT5, BT5S),
))

sd = lines_of("said")
s.chapter("said", "The numbers in the debate", screen=(
    f"The gauging shed: cargo tags in five equal groups under five plaques of the same size ({'; '.join(f('claims_groups'))}), "
    f"each tag the same and showing only a date: '{sv('n_claims')} claims, each checked against a saved copy of its source'. The "
    f"tags hang on one wire in order of date; a gauge with a {sv('claims_rule_pct')}% margin: 'matches the records: within "
    f"{sv('claims_rule_pct')}% of a BPS count for the same year'. {sv('n_scored')} tags come forward; {sv('n_match')} click in "
    f"and take a teal clip with the count's name, {sv('n_beside')} hang beside with a white clip, 'record beside, no verdict'. "
    f"Two gates of different width at {sv('year')}: 'nickel and nickel articles: US${f('ch75_2025') / 1e9:.1f} billion', 'the "
    f"whole nickel chain: US${f('chain_2025') / 1e9:.1f} billion', a third faintly behind, 'with all iron and steel: US$"
    f"{f('chain72_2025') / 1e9:.1f} billion'. In short: '{sv('n_match')} of {sv('n_scored')} · every claim, with who said it and "
    "when: openstudy.id/trade'."), lines=[
    sd(1, f"The study collected more than {hundreds('n_claims')} claims about hilirisasi: from the government, the {word('n_tickets')} tickets of the "
          f"{y('election_year')} election, critics and analysts, international bodies and companies."),
    sd(2, f"All were set beside the same records, by one rule. A figure matches when it is within {P('claims_rule_pct')} of a B P S count for the "
          "same year."),
    sd(3, f"Of the figures for nickel exports, {n('n_scored')} could be scored, and {n('n_match')} of them match. The others are shown with the "
          "record beside them, and no verdict."),
    sd(4, "Yet figures that match still differ by billions, because nickel exports are counted in more than one way.", pays="debate"),
    sd(5, f"Take {y('year')}. Count nickel and nickel articles alone, and B P S's records give {bn('ch75_2025')} dollars. Count the whole nickel "
          f"chain, with ferronickel and stainless steel, and they give {bn('chain_2025')}."),
    sd(7, f"In short: {n('n_match')} of the {n('n_scored')} scorable figures match a B P S count. Figures that match can still differ, because they "
          "count different sets of products."),
])

cl = lines_of("close")
s.chapter("close", "The answer", screen=(
    f"The quay at dusk and the search box with the title question. Both decks from above, the {f('x_three_pct'):.0f} and the "
    f"{f('m_three_pct'):.0f} lit, the lane to China behind. The signal mast and the plaque 'Did hilirisasi pay off?': 'the "
    "records answer part of it, for nickel only'; "
    "the lamps as they were left (white; teal in a frosted ring; teal; teal); the fifth dark, 'profits: not tested'; four "
    "grey outlines, 'costs paid inside Indonesia', 'taxes forgone', 'pollution', 'health': 'not counted here'; 'this study does "
    f"not say whether hilirisasi is good policy'. The light warms: Indonesia's hundred tanks, {f('palm_tanks')['IDN'][0]} clear "
    f"({sv('palm_w0_from')}–{sv('palm_w0_to')}) filling to {f('palm_tanks')['IDN'][2]} ({sv('palm_last_from')}–"
    f"{sv('palm_last_to')}), 'CEPII, BACI'. The Earth: a product group, a partner's lane, a strip of months, a tag beside a "
    f"bar. End card: openstudy.id/trade, the Made line (data {sv('data_from')} to {sv('data_to')}), the credits and "
    f"\"{sv('bps_notice')}\". Held 6 s."), lines=[
    cl(1, "So: what does Indonesia trade with the world, and did hilirisasi pay off?"),
    cl(2, "The largest groups it sells are fuels, palm oil and steel. The largest it buys are fuels, machines and electronics. China is the "
          "largest partner both ways."),
    cl(3, f"Did hilirisasi pay off? The records answer part of it, for nickel only. After imported inputs, processing was worth more than the ore "
          f"in every year tested; by how much is uncertain. Factory jobs in the {word('n_provinces')} nickel provinces more than tripled in the "
          "survey."),
    cl(4, "What the records cannot say: whether the profits stayed. Costs paid inside Indonesia, taxes forgone, pollution and health are not "
          "counted. So this study does not say whether hilirisasi is good policy."),
    # the hopeful fact, from the study's own records (the page's "One hopeful fact from these records")
    cl(5, f"One fact gives hope. Indonesia now sells most of its palm oil refined, not crude: {P('palm_idn_before')} refined in "
          f"{y('palm_w0_from')} to {y('palm_w0_to')}, and {P('palm_idn_last3')} in {y('palm_last_from')} to {y('palm_last_to')}. More of the work "
          "on each tonne is done at home."),
    cl(6, "On the site, look up any product group or partner, follow the nickel chain month by month, and put a claim beside the record.",
       pays="promise"),
    cl(7, f"{s.url_spoken}."),
])

# ── what no line may say (the plan, the page's review, the owner) ──
REC = [(f"{ln.cid}.{ln.num}", plain(str(ln))) for ln in ALL]
NAMES = re.compile(r"\b(Jokowi|Widodo|Prabowo|Gibran|Anies|Baswedan|Ganjar|Mahfud|Muhaimin|Luhut|Bahlil|Airlangga|Faisal|Basri|Antara|Republika|Kompas|"
                   r"Tempo|detik|CNBC|Bisnis|Kontan|Katadata|IMIP|IWIP|Harita|Tsingshan|Vale)\b", re.I)
for lid, t in REC:
    s.claim("film" not in t.lower(), f"{lid}: say 'video', not 'film'")
    s.claim(not re.search(r"\b(we|our|us)\b", t), f"{lid}: first person")
    s.claim(not NAMES.search(t), f"{lid}: a name the video does not say (decision 2): {NAMES.search(t).group(0) if NAMES.search(t) else ''}")
    s.claim(not re.search(r"\b(BPS|HS|MHP|PageRank)\b|\b\d+(st|nd|rd|th)\b", t), f"{lid}: a written form where the voice needs the spoken one")
    s.claim(not re.search(r"\b(illegal|smuggl\w*|world's largest)\b", t, re.I), f"{lid}: a word the plan forbids in the study's voice")
    s.claim(not re.search(r"\bmostly\b", t, re.I) or "ostly more nickel" in t, f"{lid}: 'mostly' outside the plan's 'Mostly more nickel'")
    s.claim(not re.search(r"hilirisasi (paid|pays) off\b|paid off: yes|not in 2025|pass(ed|ing) Malaysia", t, re.I),
            f"{lid}: a short answer the page's review took away came back")
YOU = [lid for lid, t in REC if re.search(r"\byou(r|rself)?\b", t, re.I)]
s.claim(YOU == ["hook.10"], f"'you' outside the promise: {YOU}")

# ── rests for the pictures (holds only, no word changes): 0.5 s after every line that has no hold of its own, so with the
#    0.5 s gap there is about 1 s of rest before each change of picture (the owner's rule); 0.8 after each In-short line and
#    after hook.10 (the promise), 0.6 after hook.4 (the last question), 3.0 after close.7 (the address); hook.1 to hook.3 run
#    on as they are typed into the search box. A short form rests as the line it replaces (its In-short or not). ──
OWN = {"hook.1": 0.0, "hook.2": 0.0, "hook.3": 0.0, "hook.4": 0.6, "hook.10": 0.8, "close.7": 3.0}
for ln in ALL:
    lid = f"{ln.cid}.{ln.num}"
    ln.hold = OWN.get(lid, 0.8 if str(ln).startswith("In short") else 0.5)
s.claim(sum(1 for ln in ALL if ln.hold == 0.5) == 59 and sum(1 for ln in ALL if ln.hold == 0.8) == 12,
        "the rests no longer cover the lines they were set for (59 at 0.5 s; 9 In-short lines, 2 short In-short forms and hook.10 at 0.8 s)")

# ── the words are the owner's (1 December 2026): every recorded line must be its approved line, word for word ──
APPROVED = s.dir / "remake" / "APPROVED-2026-12-01.md"
approved, shorts, titles = {}, {}, []
for row in APPROVED.read_text().splitlines():
    cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.startswith("| ") else []
    if len(cells) == 2 and cells[0] == "" and re.fullmatch(r"\*\*\d+\. .+\*\*", cells[1]):
        titles.append(cells[1].strip("*").split(". ", 1)[1])
    elif len(cells) == 2 and re.fullmatch(r"[a-z]+\.\d+", cells[0]):
        approved[cells[0]] = cells[1]
    elif len(cells) == 3 and re.fullmatch(r"[a-z]+\.\d+ \(short\)", cells[0]):
        shorts[cells[0].split()[0] + "s"] = cells[1]
s.claim(len(approved) == 72 and len(shorts) == 4 and len(titles) == 11, "the approved record no longer has 72 lines, 4 short forms and 11 chapters")
RECORDED = dict(REC)
ORDER = [x for k in approved for x in ([k] + ([k + "s"] if k + "s" in shorts else []))]
s.claim(len(RECORDED) == len(REC) and sorted(RECORDED) == sorted(ORDER), "the recorded lines are no longer the approved 72 and the 4 short forms")
WANT = {**approved, **shorts}
s.claim({k: written(t) for k, t in RECORDED.items()} == WANT, "a line differs from the approved words: " + "; ".join(
    f"{k}: {written(RECORDED.get(k, ''))!r} against {WANT.get(k)!r}" for k in WANT if written(RECORDED.get(k, "")) != WANT[k]))
TIMELINE = [f"{ln.cid}.{ln.num}" for _c, _t, items, _sc in s.chapters for ln in items]
s.claim([t for _c, t, _i, _s in s.chapters] == titles, "the chapters' titles are no longer the approved eleven")
s.claim(TIMELINE == [k + "s" if k in SWAPPED else k for k in approved if k not in DROPPED],
        f"the timeline is no longer the approved lines with the cuts made ({sorted(CUTS) or 'none'})")

s.done()

# ── the recorded lines the timeline does not use: in narration.json for the voice, not in the timing ──
SPARE = sorted((ln for ln in ALL if f"{ln.cid}.{ln.num}" not in TIMELINE), key=lambda ln: ORDER.index(f"{ln.cid}.{ln.num}"))
nj = s.dir / "narration.json"
N = json.loads(nj.read_text())
s.claim([l["id"] for l in N["lines"]] == TIMELINE, "the kit's line ids are not the approved ids")
N["lines"] += [{"id": f"{ln.cid}.{ln.num}", "text": plain(str(ln)), "spare": True} for ln in SPARE]
nj.write_text(json.dumps(N, indent=1, ensure_ascii=False) + "\n")
probs = [(f"{ln.cid}.{ln.num}", e, w) for ln in SPARE for e, w in [_story.lint(s, str(ln))]]
for lid, errs, warns in probs:
    for e in errs:
        print(f"      {lid} (spare): ERROR: {e}")
    for w in warns:
        print(f"      {lid} (spare): warning: {w}")
s.claim(not any(e for _l, e, _w in probs), "a spare line has a lint error")
md = s.dir / "narration.md"
md.write_text(md.read_text() + "\n".join(
    ["", "## Recorded, not in the timeline", "",
     f"Cuts made: {', '.join(f'CUT {c}' for c in sorted(CUTS)) or 'none (CUT 7, 8 and 9 are decided on the timed recording)'}. "
     "Each line below is recorded under its own id and kept, so a cut is a swap with nothing recorded again.", "",
     "| Line | Rest after | Narration |", "| --- | ---: | --- |"]
    + [f"| {ln.cid}.{ln.num} | {ln.hold:.1f} s | {_story.shown(plain(str(ln)), [(s.url_spoken, s.url)])} |" for ln in SPARE]) + "\n")
chars_all = sum(len(t) for _l, t in REC)
print(f"  [trade] spares: {len(SPARE)} lines ({', '.join(f'{ln.cid}.{ln.num}' for ln in SPARE)}), {sum(len(plain(str(ln))) for ln in SPARE):,} chars; "
      f"recorded in all: {len(REC)} lines, {chars_all:,} chars")
