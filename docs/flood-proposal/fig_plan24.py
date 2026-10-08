"""Figure 5 of the flood proposal after the review: the 24-month work plan as a Claude Docs timeline widget,
with the call's mid-term review (1 April 2028) as the go-or-stop point. Dates live in rows (they place each
bar and print its words); row names are typed under text ids. Date labels never cross the dashed line."""
import json, os

OUT = os.path.dirname(os.path.abspath(__file__))
ROWS = [("setup", "2027-04-01", "2027-06-30", "right", "Set-up and agreements"),
        ("tests", "2027-07-01", "2027-12-31", "inside", "Past-year tests"),
        ("watch", "2027-05-01", "2027-10-31", "inside", "River and forest baselines"),
        ("agents", "2027-04-01", "2028-03-31", "inside", "Build AI agents"),
        ("shadow-vn", "2027-09-01", "2027-12-31", "left", "Viet Nam, shadow trial"),
        ("shadow-id", "2027-11-01", "2028-02-29", "left", "Indonesia, shadow trial"),
        ("gate", "2028-04-01", "2028-04-01", "right", "Mid-term review: go or stop"),
        ("scorecard", "2028-04-01", "2028-12-31", "inside", "Scorecard, second basin"),
        ("trial-vn", "2028-09-01", "2028-12-31", "left", "Viet Nam, trial season"),
        ("trial-id", "2028-11-01", "2029-02-28", "left", "Indonesia, trial season"),
        ("handover", "2029-01-01", "2029-03-31", "left", "Handover and final report")]
for *_, name in ROWS:
    assert len(name) * 7 <= 226, name
TITLE = "Every part is tested on past years; the mid-term review decides what goes on"
SUBTITLE = "Two years, by quarter: April 2027 to March 2029"
assert len(TITLE) * 8.5 <= 712
bottom = 120 + 34 * (len(ROWS) - 1) + 14
data = ",".join(f"{{key:'{k}', start:'{a}', end:'{z}', side:'{s}'}}" for k, a, z, s, _ in ROWS)
names = "".join(
    f"<text data-claude-text-id='{k}' x='24' y={{Y('{k}') + 4}}{' fontWeight=' + chr(39) + '600' + chr(39) if k == 'gate' else ''} fill={{ink}}>{n}</text>"
    for k, _, _, _, n in ROWS)
code = ("export default () => <claude.Visualize data-claude-component='work-plan-24' sources={{rows:{kind:'data', data:[" + data + "]}}}>"
        "{({rows, datum}) => { const t = d => Date.parse(d) / 864e5, lo = t('2027-04-01'), hi = t('2029-04-01'); "
        "const X = d => 260 + (t(d) - lo) / (hi - lo) * 440, Y = k => 120 + 34 * rows.findIndex(r => r.key === k); "
        "const mon = d => ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].at(Number(d.slice(5, 7)) - 1), yr = d => d.slice(0, 4); "
        "const span = r => r.start === r.end ? `${mon(r.start)} ${yr(r.start)}` : yr(r.start) === yr(r.end) ? `${mon(r.start)}–${mon(r.end)} ${yr(r.end)}` : `${mon(r.start)} ${yr(r.start)}–${mon(r.end)} ${yr(r.end)}`; "
        "const qs = Array.from({length: 9}, (_, i) => `${2027 + Math.floor((3 + 3 * i) / 12)}-${String((3 + 3 * i) % 12 + 1).padStart(2, '0')}-01`); "
        "const go = rows.find(r => r.key === 'gate'), edge = 'var(--cds-chart-axis)', grid = 'var(--cds-chart-grid)', accent = 'var(--cds-chart-categorical-1)', ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; "
        f"return <svg viewBox='0 0 760 {bottom + 32}' role='img' aria-label='{TITLE}' fontSize='13'>"
        f"<text data-claude-text-id='title' x='24' y='28' fontSize='15' fontWeight='600' fill={{ink}}>{TITLE}</text>"
        f"<text data-claude-text-id='subtitle' x='24' y='48' fontSize='11.5' fill={{quiet}}>{SUBTITLE}</text>"
        "<g data-claude-anchor='time-axis'>{qs.map((d, i) => <g key={d}>"
        f"<line x1={{X(d)}} x2={{X(d)}} y1='94' y2='{bottom}' stroke={{grid}}/>"
        "{(i === 0 || d.slice(5, 7) === '01') ? <text x={X(d)} y='68' textAnchor='middle' fontSize='11.5' fontWeight='600' fill={ink}>{yr(d)}</text> : null}"
        "<text x={X(d)} y='84' textAnchor='middle' fontSize='11.5' fill={quiet}>{mon(d)}</text></g>)}"
        "<line x1='260' x2='700' y1='94' y2='94' stroke={edge} strokeWidth='1.25'/></g>"
        f"<line x1={{X(go.start)}} x2={{X(go.start)}} y1='94' y2='{bottom}' stroke={{accent}} strokeWidth='1.25' strokeDasharray='4 4' {{...datum(go, 'start')}}/>"
        "{rows.map(r => { const y = Y(r.key), one = r.start === r.end, c = r === go ? accent : edge; "
        "return <g key={r.key} data-claude-anchor={`row-${r.key}`}>"
        "<line x1='260' x2={r.side === 'left' ? Math.max(260, X(r.start) - 18 - span(r).length * 6.2) : X(r.start)} y1={y} y2={y} stroke={grid}/>"
        "{one ? <path d={`M${X(r.start)} ${y - 8}l8 8l-8 8l-8 -8z`} fill={c} {...datum(r, 'start')}/> : "
        "<rect x={X(r.start)} y={y - 7} width={X(r.end) - X(r.start)} height='14' rx='7' fill={c} fillOpacity='0.18' stroke={c} strokeWidth='1.25' {...datum(r)}/>}"
        "<text x={r.side === 'left' ? X(r.start) - 10 : r.side === 'inside' ? (X(r.start) + X(r.end)) / 2 : X(r.end) + 14} y={y + 4} "
        "textAnchor={r.side === 'left' ? 'end' : r.side === 'inside' ? 'middle' : 'start'} fontSize='11.5' fontWeight={r === go ? 600 : 400} "
        "fill={r === go ? ink : quiet} {...datum(r)}>{span(r)}</text></g>; })}"
        + names + "</svg>; }}</claude.Visualize>;")
assert '"' not in code


def main():
    json.dump({"code": code}, open(os.path.join(OUT, "fig_plan24.json"), "w"), ensure_ascii=False)
    check()


def check():
    # check every date label against the dashed line at the mid-term review
    import datetime as dt
    lo, hi = dt.date(2027, 4, 1).toordinal(), dt.date(2029, 4, 1).toordinal()
    X = lambda s: 260 + (dt.date.fromisoformat(s).toordinal() - lo) / (hi - lo) * 440
    mon = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    def span(a, z):
        if a == z: return f"{mon[int(a[5:7]) - 1]} {a[:4]}"
        if a[:4] == z[:4]: return f"{mon[int(a[5:7]) - 1]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
        return f"{mon[int(a[5:7]) - 1]} {a[:4]}–{mon[int(z[5:7]) - 1]} {z[:4]}"
    gx = X("2028-04-01")
    for k, a, z, s, n in ROWS:
        w = len(span(a, z)) * 6.2
        x0 = X(a) - 10 - w if s == "left" else (X(a) + X(z)) / 2 - w / 2 if s == "inside" else X(z) + 14
        x1 = x0 + w
        crosses = k != "gate" and x0 < gx < x1
        if s == "inside": fits_bar = (x1 - x0) <= (X(z) - X(a)) - 8
        else: fits_bar = True
        print(f"{k:10s} label {x0:6.1f}–{x1:6.1f} {'CROSSES LINE' if crosses else ''} {'' if fits_bar else 'TOO WIDE FOR BAR'} {'OFF RIGHT' if x1 > 736 else ''}")
    print(len(code), "chars")


if __name__ == "__main__":
    main()
