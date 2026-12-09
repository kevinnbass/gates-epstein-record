# Part of the hand-over folder every_meeting_by_date: what it does and how to run it is in REDRAW.md.
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import AP, FLOOR_LINE, esc, fmt_int, read_tsv, render, write_json, write_tsv
from fig_schema import DAYS_FILE, check_days_file, check_fig_b_r12, is_r15, split_day_counts
import build_b
W = H = 3000
PAD = 110
CARD_MIN_PX = 50
PAPER, INK, MUTED, RULE = (build_b.PAPER, build_b.INK, build_b.MUTED, build_b.RULE)
COL = build_b.COL
GREY = '#d8d2c6'
GREY_EDGE = '#a39c8f'
STATUS_ORDER = ('reported_held', 'set', 'proposed', 'called_off')
KICKER = 'Bill Gates and Jeffrey Epstein · the days in the released pages'
KIND_LEGEND = [('thing', 'coloured: the pages put a meeting, meal, call, trip or stay on that day'), ('message', 'grey: a message of that day plans, proposes or reports one; the page names no day')]
STATUS_LEGEND = [('reported_held', 'reported held'), ('set', 'set for the day'), ('proposed', 'proposed')]
STRIP_LABEL = 'One tile per day, in its month'
FOOT_CARD = FLOOR_LINE + ' Sources: U.S. Justice Department, Epstein releases.'
PREFIX = build_b.PROOF_PREFIX
ANSWERS = False
FOOT_CARD_ruling20 = build_b.FLOOR_LINE_ruling20 + ' Sources: U.S. Justice Department, Epstein releases.'
GREY_ruling20 = 'grey: a message of that day plans or proposes one; the page names no day for it'
GREY_HELD_ruling20 = 'grey: a message of that day plans, proposes or reports one; the page names no day for it'
HELD_EDGE_W = 7
TAG = 'lead_card'
ENTRY_NAME = build_b.ENTRY_NAME
ANSWERS16 = False
ENTRY = False
STRIP_H15 = 1060
STRIP_GAP_16 = 30
TILE_GAP_16 = 12
MONTH_GAP_16 = 10

class Card:

    def __init__(self):
        self.elements = []

    def el(self, tag, eid, text, kind, mark_id='-', col='script', val='', cls='', attrs=''):
        self.elements.append({'image': 1, 'eid': eid, 'kind': kind, 'text': text, 'mark_id': mark_id, 'source_column': col, 'source_value': str(val) if val != '' else text})
        c = f" class='{cls}'" if cls else ''
        return f"<{tag}{c} {attrs} data-eid='{esc(eid)}'>{esc(text)}</{tag}>"

    def fill(self, tmpl, srcs, pfx):
        out, rest, j = ([], tmpl, 0)
        while '{' in rest:
            a, b = rest.split('{', 1)
            key, rest = b.split('}', 1)
            eid, mid, v = srcs[key]
            out.append(self.el('span', f'{pfx}.p{j}', a, 'fixed'))
            out.append(self.el('span', eid, fmt_int(v), 'number', mid, 'value', v, cls='num'))
            j += 1
        out.append(self.el('span', f'{pfx}.p{j}', rest, 'fixed'))
        return ''.join(out)

def day_table(marks):
    out = {}
    for d in sorted({m['date'] for m in marks}):
        ms = [m for m in marks if m['date'] == d]
        kind = 'thing' if any((m['day_is'] == 'day_of_thing' for m in ms)) else 'message'
        own = [m for m in ms if m['day_is'] == 'day_of_thing'] if kind == 'thing' else ms
        st = next((s for s in STATUS_ORDER if any((m['status'] == s for m in own))))
        out[d] = (kind, st)
    return out

def strip_svg(card, days, width, height):
    y0, y1 = (int(min(days)[:4]), int(max(days)[:4]))
    months = (y1 - y0 + 1) * 12
    mw = width / months
    tw = max(8.0, mw - (MONTH_GAP_16 if ANSWERS16 else 12))
    by_month = {}
    for d, (kind, st) in days.items():
        by_month.setdefault(d[:7], []).append((d, kind, st))
    top, axis = (10, height - 96)
    maxstack = max((len(v) for v in by_month.values()))
    pitch = (axis - top - 10) / maxstack if ANSWERS16 else min(104.0, (axis - top - 10) / maxstack)
    th = pitch - (TILE_GAP_16 if ANSWERS16 else 8)
    parts = []
    for y in range(y0, y1 + 1):
        x = (y - y0) * 12 * mw
        parts.append(f"<line x1='{x:.1f}' y1='{top}' x2='{x:.1f}' y2='{axis + 14}' stroke='{RULE}' stroke-width='3'/>")
        parts.append(card.el('text', f'axis.{y}', str(y), 'axis', '-', 'year range of the day-dated marks', attrs=f"x='{x + 6 * mw:.1f}' y='{axis + 74}' text-anchor='middle' font-size='{CARD_MIN_PX + 6}' fill='{MUTED}' font-weight='700'"))
    parts.append(f"<line x1='0' y1='{axis}' x2='{width}' y2='{axis}' stroke='{INK}' stroke-width='4'/>")
    order = {s: i for i, s in enumerate(STATUS_ORDER)}
    for mk, items in sorted(by_month.items()):
        items.sort(key=lambda t: (t[1] != 'thing', order[t[2]], t[0]))
        mi = (int(mk[:4]) - y0) * 12 + int(mk[5:7]) - 1
        cx = (mi + 0.5) * mw
        for j, (d, kind, st) in enumerate(items):
            yb = axis - 6 - j * pitch
            fill = COL[st] if kind == 'thing' else GREY
            red = ANSWERS and kind == 'message' and (st == 'reported_held')
            edge = f" stroke='{COL['reported_held']}' stroke-width='{HELD_EDGE_W}' data-edge='held'" if red else f" stroke='{GREY_EDGE}' stroke-width='3'" if kind == 'message' else ''
            ins = (HELD_EDGE_W / 2 if red else 1.5) if kind == 'message' else 0.0
            parts.append(f"<rect x='{cx - tw / 2 + ins:.1f}' y='{yb - th + ins:.1f}' width='{tw - 2 * ins:.1f}' height='{th - 2 * ins:.1f}' rx='4' fill='{fill}'{edge} data-day='{d}' data-kind='{kind}' data-status='{st}'/>")
    return (f"<svg class='strip' width='{width}' height='{height}' viewBox='0 0 {width} {height}'>{''.join(parts)}</svg>", {'month_w': mw, 'tile_w': tw, 'pitch': pitch, 'tile_h': th, 'y0': y0, 'y1': y1})

def kind_legend():
    if ANSWERS:
        t = GREY_HELD_ruling20 if build_b.HELD_IN_SECOND else GREY_ruling20
    else:
        t = 'grey: a message of that day plans, proposes or reports one; the page names no day' if build_b.HELD_IN_SECOND else 'grey: a message of that day plans or proposes one; the page names no day'
    return [KIND_LEGEND[0], ('message', t)]

def css(stand_in):
    m = CARD_MIN_PX
    return f"\n    @page {{ margin: 0 }} html, body {{ margin: 0; padding: 0; background: {PAPER} }}\n    body {{ font-family: 'Inter', sans-serif; color: {INK}; -webkit-font-smoothing: antialiased }}\n    #wrap {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {PAPER} }}\n    .bands {{ position: absolute; right: {PAD}px; top: 40px; display: flex; flex-direction: column; align-items: flex-end;\n              gap: 14px; z-index: 52 }}\n    .band.cand {{ background: #f2c230; border: 5px solid #1c1c1c; padding: 12px 24px }}\n    .band.cand span {{ font: 800 {m + 4}px/1.1 'Inter'; color: #1c1c1c }}\n    .band.standin {{ background: #1c1c1c; padding: 12px 24px }}\n    .band.standin span {{ font: 800 {m}px/1.1 'Inter'; color: #f2c230 }}\n    .inner {{ position: absolute; left: {PAD}px; top: {(300 if stand_in else 230)}px; width: {W - 2 * PAD}px }}\n    .kick {{ font: 700 {m + 2}px/1.2 'Inter'; letter-spacing: 3px; color: {MUTED}; text-transform: uppercase }}\n    h1 {{ font: 800 112px/1.12 'Inter'; margin: 22px 0 0; letter-spacing: -1px }}\n    h1 .num {{ color: {COL['reported_held']} }}\n    .held {{ font: 700 70px/1.2 'Inter'; margin-top: 30px; color: #2b2925 }} .held .num {{ color: {COL['reported_held']} }}\n    .msgline {{ font: 600 62px/1.22 'Inter'; margin-top: 26px; color: #2b2925 }}\n    .msgline .num {{ color: #4a463f; font-weight: 800 }}\n    .legend {{ display: flex; flex-wrap: wrap; gap: 18px 56px; margin-top: 30px; font: 600 {m + 2}px/1.2 'Inter';\n               color: #2b2925; align-items: center }}\n    .legend .li {{ display: flex; align-items: center; gap: 18px }}\n    .stripwrap {{ margin-top: 40px; border-top: 4px solid {INK}; padding-top: 18px }}\n    .striplab {{ font: 700 {m}px/1.2 'Inter'; color: #3b3832; margin-bottom: 10px }}\n    .foot {{ position: absolute; left: {PAD}px; bottom: 70px; width: {W - 2 * PAD}px; border-top: 3px solid {RULE};\n             padding-top: 22px; font: 500 {m}px/1.3 'Inter'; color: #3b3832 }}\n    "

def legend_tile(fill, edge=''):
    if fill == 'four':
        sw = [s for s, _ in STATUS_LEGEND]
        return "<svg width='76' height='64' viewBox='0 0 76 64'>" + ''.join((f"<rect x='{3 + 18 * j}' y='2' width='14' height='60' rx='3' fill='{COL[s]}'/>" for j, s in enumerate(sw))) + '</svg>'
    e = f" stroke='{edge}' stroke-width='3'" if edge else ''
    return f"<svg width='46' height='64' viewBox='0 0 46 64'><rect x='3' y='2' width='40' height='60' rx='5' fill='{fill}'{e}/></svg>"

def main(argv):
    global ANSWERS, FOOT_CARD
    global ANSWERS16, ENTRY
    a = {'--figure': None, '--out': None, '--elements': None, '--no-render': False, '--real-set-wordings': False, '--final-wordings': False, '--entry': False}
    i = 1
    while i < len(argv):
        k = argv[i]
        if k in ('--no-render', '--real-set-wordings', '--final-wordings', '--entry'):
            a[k] = True
            i += 1
        elif k in a and i + 1 < len(argv):
            a[k] = argv[i + 1]
            i += 2
        else:
            print(f'build_card: unknown or incomplete argument {k!r}; read the docstring')
            return 2
    if not (a['--figure'] and a['--out'] and a['--elements']):
        print('build_card: --figure, --out and --elements are required')
        return 2
    if a['--entry']:
        a['--real-set-wordings'] = a['--final-wordings'] = True
        ENTRY = True
    if a['--final-wordings'] and (not a['--real-set-wordings']):
        print('build_card: REFUSED: --final-wordings stands on --real-set-wordings; nothing written')
        return 2
    ANSWERS16 = a['--final-wordings']
    if a['--real-set-wordings']:
        ANSWERS, FOOT_CARD = (True, FOOT_CARD_ruling20)
    fp = Path(a['--figure'])
    head, rows = read_tsv(fp)
    if not is_r15(head):
        print('build_card: REFUSED: the table carries no day_is (the stage-15 contract); nothing written')
        return 2
    bad = check_fig_b_r12(head, rows)
    marks = [r for r in rows if r['mark_kind'] == 'event' and r['gates_party'] == 'yes']
    dh, drows = read_tsv(fp.parent / DAYS_FILE)
    bad += check_days_file(dh, drows, marks)
    if bad:
        print(f'build_card: REFUSED: {len(bad)} table problems, first {bad[0]}; nothing written')
        return 2
    if ENTRY:
        nbad = sum((1 for r in rows if r.get('row_status') != 'checked'))
        if nbad:
            print(f"build_card: REFUSED: --entry asked, but {nbad} input rows are not 'checked'; nothing written")
            return 3
    stand_in = (fp.parent / build_b.STAND_IN_MARKER).is_file()
    if ENTRY and stand_in:
        print('build_card: REFUSED: --entry on a layout stand-in; nothing written')
        return 2
    dv = {r['key']: (int(r['value']), f"{DAYS_FILE}:{r['key']}") for r in drows}
    dmarks = [m for m in marks if m['date_precision'] == 'day']
    days = day_table(dmarks)
    sd = split_day_counts(dmarks)
    build_b.DAYS12 = {k: (v[0], v[1]) for k, v in dv.items()}
    build_b.HELD_IN_SECOND = any((m['status'] == 'reported_held' and m['date'] in sd['different_days_of_message_only'] for m in dmarks))
    why = build_b.r15_words_refusal(sd, dmarks, 'different_days_reported_held_of_thing' in dv)
    if why:
        print(f'build_card: REFUSED: {why}; nothing written')
        return 2
    c = Card()
    src = lambda e, k: (e, dv[k][1], dv[k][0])
    hl = c.fill(build_b.HEADLINE_R15, {'dt': src('days.dt', 'different_days_of_thing'), 'dte': src('days.dte', 'different_days_of_thing_epstein_party')}, 'days')
    kh, khe = build_b.held_keys_r15()
    held = c.fill(build_b.HELD_LINE_R13, {'h': src('held.h', kh), 'he': src('held.he', khe)}, 'held')
    ml = c.fill(build_b.second_line_r15(), {'dm': src('msg.dm', 'different_days_of_message_only'), 'dme': src('msg.dme', 'different_days_of_message_only_epstein_party')}, 'msg')
    kl = ''.join((f"<span class='li'>{(legend_tile('four') if k == 'thing' else legend_tile(GREY, GREY_EDGE))}" + c.el('span', f'legend.kind.{k}', t, 'legend') + '</span>' for k, t in kind_legend()))
    sl = ''.join((f"<span class='li'>{legend_tile(COL[s])}" + c.el('span', f'legend.status.{s}', t, 'legend') + '</span>' for s, t in STATUS_LEGEND))
    n_head = len(c.elements)

    def page(strip_h):
        del c.elements[n_head:]
        strip, geo = strip_svg(c, days, W - 2 * PAD, strip_h)
        return (compose(c, stand_in, hl, held, ml, kl, sl, strip), geo)
    out = Path(a['--out'])
    out.mkdir(parents=True, exist_ok=True)
    stem = f'{ENTRY_NAME}{TAG}__1of1' if ENTRY else f"{PREFIX}{((build_b.REAL_PREFIX_16 if ANSWERS16 else build_b.REAL_PREFIX) if ANSWERS else '')}{(build_b.STAND_IN_PREFIX if stand_in else '')}{TAG}__1of1"
    hp = out / f'{stem}.html'
    strip_h = STRIP_H15
    doc, geo = page(strip_h)
    if ANSWERS16 and (not a['--no-render']):
        hp.write_text(doc, encoding='utf-8')
        m = render(hp, None, W, H, shots=False)['measures']
        strip_h = int(STRIP_H15 + m['foot']['top'] - m['inner']['bottom'] - STRIP_GAP_16)
        doc, geo = page(strip_h)
    geo['strip_h'] = strip_h
    hp.write_text(doc, encoding='utf-8')
    write_tsv(Path(a['--elements']), ['image', 'eid', 'kind', 'text', 'mark_id', 'source_column', 'source_value'], c.elements)
    n_thing = sum((1 for k, _ in days.values() if k == 'thing'))
    msg = f"build_card: {len(days)} day tiles ({n_thing} coloured, {len(days) - n_thing} grey), month {geo['month_w']:.1f} px, tile {geo['tile_w']:.1f} x {geo['tile_h']:.1f} px, strip {strip_h} px; {len(c.elements)} elements"
    if a['--no-render']:
        print(msg + ' (not rendered)')
        return 0
    info = render(hp, out / f'{stem}.png', W, H)
    (out / f'{stem}.png').rename(out / f'{stem}_{W}.png')
    info['image'], info['geometry'] = (1, geo)
    write_json(out / (stem.replace('__1of1', '') + '__render_info.json'), [info])
    nbad = sum((len(info[x]) for x in ('overflow_rows', 'stray', 'overlaps', 'outside', 'notin', 'invisible')))
    print(msg + f"; render: stray {len(info['stray'])}, overlaps {len(info['overlaps'])}, outside {len(info['outside'])}, invisible {len(info['invisible'])}, page height {info['height']}")
    return 4 if nbad or info['height'] > H else 0

def compose(c, stand_in, hl, held, ml, kl, sl, strip):
    bands = "<div class='bands'><div class='band cand'>" + c.el('span', 'band.cand', build_b.PROOF_BAND_TEXT_R15, 'band') + '</div>' + ("<div class='band standin'>" + c.el('span', 'band.standin', build_b.STAND_IN_TEXT_R15, 'band') + '</div>' if stand_in else '') + '</div>'
    body = c.el('div', 'kicker', KICKER, 'fixed', cls='kick') + "<h1 class='days'>" + hl + '</h1>' + "<div class='held'>" + held + '</div>' + "<div class='msgline'>" + ml + '</div>' + "<div class='legend'>" + kl + "</div><div class='legend'>" + sl + '</div>' + "<div class='stripwrap'>" + c.el('div', 'strip.label', STRIP_LABEL, 'fixed', cls='striplab') + strip + '</div>'
    if ENTRY:
        bands = ''
        c.elements = [e for e in c.elements if e['kind'] != 'band']
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>lead card</title><style>" + css(stand_in) + "</style></head><body><div id='wrap'>" + bands + "<div class='inner'>" + body + '</div>' + "<div class='foot'>" + c.el('span', 'foot.line', FOOT_CARD, 'fixed') + '</div></div></body></html>'
if __name__ == '__main__':
    sys.exit(main(sys.argv))
