# Part of the hand-over folder every_meeting_by_date: what it does and how to run it is in REDRAW.md.
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BAND_TEXT, FIXTURE_BAND_TEXT, FLOOR_LINE, PREFIX, STATE_WORDING, UNIVERSE_TMPL, AP, all_checked, band_css, band_html, esc, fmt_date, fmt_int, has_fixture_rows, month_index, need_columns, read_tsv, render, split_list, write_json, write_tsv
from common import DRAFT_BAND_TEXT, DRAFT_PREFIX, one_line, unsafe_name
from common import bar_or_street, lost_letter
from fig_schema import COUNT_B, FIG_B_COLUMNS, KIND_WORD, STATUS_B, STATUS_WORD, check_fig_b_values, meta_with_ids, OPEN_STATUS, reported_by_problem
from fig_schema import DAYS_META, day_counts
from fig_schema import DAYS_FILE, check_days_file, check_fig_b_r12, fill_of, is_r12, narrow_epstein_counts
from fig_schema import DAY_IS, is_r15, split_day_counts
W = 2400
PAD = 64
ROW_H = 36
FONT = 24
MAX_H = 3450
COL_GAP = 44
COL_W = (W - 2 * PAD - COL_GAP) // 2
PLOT_W = W - 2 * PAD
BOX_MAX = 820
DATE_W = 252
CHAR_W = 12.9
Q_CHAR_W = 14.2
A_CHAR_W = 12.4
BAND_EDGE = 54
FOOT_GAP = 26
S = 1.0
BOX_H = {}
FIXTURE = False
DRAFT = False
PER_DAY = False
DAYS = {}
DRAWN_TEXT = ('place_as_printed', 'people_as_printed', 'reported_by')
N_DAY_ROWS = 0
R12 = False
DAYS12 = {}
STAND_IN = False
CHAIN_STACK_MAX = 8
ST_TEXT = ('words', 'attribution', 'outlet')

def z(v):
    return round(v * S)

def row_h():
    return z(ROW_H)
PAPER, INK, MUTED, RULE, ROWBG = ('#f6f3ec', '#1c1c1c', '#6b665e', '#d9d3c7', '#eeeae1')
COL = {'reported_held': '#c9372c', 'set': '#2f6bc0', 'proposed': '#d9a441', 'called_off': '#8f8a80'}
TINT = {'reported_held': '#f6dcd8', 'set': '#dce6f5', 'proposed': '#f6e8c8', 'called_off': '#e7e4de'}
MAX_STATEMENTS = 4
STATEMENT_COLUMNS = ['statement_id', 'date', 'date_precision', 'outlet', 'speaker', 'attribution', 'words', 'words_found', 'saved_page', 'saved_page_sha256', 'row_status']
UNIT_LEAD = {'events': 'Meetings, meals, calls, travel and stays the documents date with Gates and Epstein both named as parties', 'fact_groups': 'Dated groups of meeting facts naming both men (a preview grouping and string match, not events)'}
UNIT_WIDER = {'events': 'Counting also those the pages put Gates at without saying Epstein was there: at least ', 'fact_groups': 'Counting also the groups that name Gates without naming Epstein: at least '}
UNIT_FOOT = {'events': 'Events as the Epstein project groups them (its events table); one row each, drawn only where the pages put Gates at it.', 'fact_groups': "Preview grouping: one reader's facts with the same date and kind make one row; not events. Who was there is a string match on that reader's names, not the Epstein project's reading."}
NOT_PARTY_FOOT = {'events': '{n} more events in which the pages do not put Gates are not drawn.', 'fact_groups': '{n} more fact groups that do not name Gates are not drawn.'}
FNO_SENTENCE = '{n} more are in documents that never print the name Gates, where the readers took a "Bill" or a "BG" for him; {m} of them with Epstein a party. They are not drawn and are outside every count above.'
FNO_FOOT = {'events': FNO_SENTENCE, 'fact_groups': FNO_SENTENCE}
MYO_SENTENCE = 'At least {n} more events dated only to a month or a year are not drawn: each falls in a period that holds a day-dated mark, and may be one of those marks.'
MYO_FOOT = {'events': MYO_SENTENCE, 'fact_groups': MYO_SENTENCE}
UNNAMED_SENTENCE = 'At least {n} of the events drawn as reported held are reported by an author the page does not name (under a redaction bar, a first name only, an address only, or no author line): those rows give the status words alone.'
UNNAMED_FOOT = {'events': UNNAMED_SENTENCE, 'fact_groups': UNNAMED_SENTENCE}
LINK_FOOT = 'Marks joined by a dashed link (on the time strip; in the list, a dashed sign before the numbers of the joined rows) may be one occasion: each joined group is counted once in every count above.'
UNIT_FOOT_DAYS = 'Events as the Epstein project groups them (its events table), drawn only where the pages put Gates at it: one dot each, in one row a day; an event dated only to a month has a row of its own.'
LINK_FOOT_DAYS = 'Marks joined by a dashed link on the time strip may be one occasion: each joined group is counted once in every count above.'
UNDATED_FOOT = {'events': '{n} more events with no date on the page are in the table and not drawn here.', 'fact_groups': '{n} more facts with no date on the page are in the table and not drawn here.'}
LEGEND = [('reported_held', 'reported held: a page reports it after the fact'), ('set', 'set: a page sets it for a date'), ('proposed', 'proposed: a page proposes it'), ('called_off', 'called off: a page calls it off')]
PARTY_LEGEND = [('yes', 'filled: the pages put Epstein at it'), ('not_stated', 'hollow: the pages do not say Epstein was there')]
PARTY_LEGEND_R12 = [('yes', "filled: the pages put Epstein at what the mark's colour reports"), ('not_stated', 'hollow: they do not put him at it')]
HELD_DAYS_R12 = 'A page reports one of them held on at least {h} of those days, on at least {he} with Epstein at it. Counted once per occasion: at least {s} set and at least {sh} shown held, of them at least {se} set and at least {she} shown held with Epstein at it.'
READER_GUARD_R12 = 'The second number counts days on which the pages make Epstein a party to anything they record; a mark is filled only where they put him at what its colour reports, so a day in that count may show no filled mark.'
PARTY_LEGEND_R13 = [('yes', 'filled: the pages put Epstein at it'), ('not_stated', 'hollow: they do not')]
DAYS_HEADLINE_R13 = 'On at least {d} different days the released pages put Bill Gates at a meeting, meal, call, trip or stay; on at least {dp} of them the pages make Epstein a party.'
HELD_LINE_R13 = 'A page reports one of them held on at least {h} of those days, on at least {he} with Epstein at it.'
FOOT_GROUPS_R13 = 'Counted once per occasion: at least {s} set and at least {sh} shown held, of them at least {se} set and at least {she} shown held with Epstein at it. Also at least {p} proposed and at least {c} called off.'
LINK_FOOT_R12 = 'Marks joined by a dashed link on the time strip may be one occasion: each joined group is counted once in every count above. Inside a month of more than 8 marks the links are left out.'
BASIS_TAG = {'document_date': 'doc. dated', 'derived': 'rel.'}
DAYS_HEADLINE = 'On at least {n} different days the released pages put Bill Gates at a meeting, meal, call, trip or stay, on at least {m} of them with Jeffrey Epstein'
MONTH_ONLY_DAYS = 'At least {n} more drawn marks are dated only to a month, with no day-dated mark in it; they are outside the count of days.'
DRAFT_CSS = "\n    .band.draft {{ left: {l}px; width: {w}px; top: {t}px; height: 110px; transform: rotate(-27deg);\n                 background: rgba(30,60,120,0.85); display: flex; align-items: center; justify-content: center;\n                 position: absolute; pointer-events: none; z-index: 51 }}\n    .band.draft span {{ color: #fff; font: 800 62px/1 'Inter', sans-serif; letter-spacing: 1px; white-space: nowrap }}\n"
GUARD_CSS = "\n    .guard { font: 500 26px/1.32 'Inter'; color: #4a463f; margin-top: 6px }"
STAND_IN_MARKER = 'LAYOUT_STAND_IN__NOT_A_TABLE_OF_THE_OWNER.txt'
STAND_IN_PREFIX = 'LAYOUT_STAND_IN__'
STAND_IN_TEXT = 'LAYOUT STAND-IN: NOT A TABLE OF THE OWNER; NO NUMBER HERE IS FOR USE'
STAND_IN_CSS = "\n    .band.standin {{ position: absolute; right: {r}px; top: {t}px; background: #f2c230; padding: 10px 18px; z-index: 52;\n               border: 3px solid #1c1c1c }}\n    .band.standin span {{ font: 800 26px/1 'Inter', sans-serif; color: #1c1c1c; letter-spacing: 0.5px }}\n"
DAYS_CSS = f"\n    .lead {{ font: 700 36px/1.22 'Inter'; margin-top: 10px; color: #2b2925 }}\n    .lead .num {{ color: {COL['reported_held']} }} .lead .numb {{ color: {COL['set']} }}\n"
PROOF_PREFIX = 'PROOF_NOT_FOR_POSTING__UNRULED__gates_epstein_'
PROOF_BAND_TEXT = 'UNRULED: the owner is splitting the day counts'
PROOF_HEADLINE_R14 = 'On at least {d} different days the released pages put a meeting, meal, call, trip or stay for Bill Gates on that day, or a message of that day plans or proposes one.'
SPLIT_LINE_R14 = "LAYOUT STAND-IN, NOT FOR USE: on {d1} of these days the page's own words give the day; {d2} are carried only by the day of a message"
MSG_TAG = 'message of this day'
BLOCK_HEADS_R14 = {'page_day': 'Days the pages put a meeting, meal, call, trip or stay on', 'message_only': 'Further days on which a message of that day plans or proposes one'}
STAGE14 = None
SPLIT = {}
R14_CSS = "\n    .band.cand {{ position: absolute; right: {r}px; top: {t}px; background: #f2c230; padding: 10px 18px; z-index: 52;\n               border: 3px solid #1c1c1c }}\n    .band.cand span {{ font: 800 30px/1 'Inter', sans-serif; color: #1c1c1c; letter-spacing: 0.5px }}\n    .splitbox {{ display: inline-block; background: #f2c230; border: 3px solid #1c1c1c; padding: 8px 16px; margin-top: 10px;\n                font: 700 27px/1.25 'Inter'; color: #1c1c1c }}\n    .dt.msgday {{ color: #a8a296; font-style: italic }}\n    .mtag {{ font: italic 600 {tag}px/1 'Inter'; color: #8f8a80; margin-right: 8px; border: 1.5px solid #b9b3a8;\n             border-radius: 4px; padding: 1px 5px }}\n    .ev.dy.small .dt, .ev.dy.small .who, .ev.dy.small .dc, .ev.dy.small .no {{ font-size: {small}px }}\n    .ev.dy.small .who, .ev.dy.small .dt {{ color: #6b665e }}\n    .blockhead {{ height: {rh}px; display: flex; align-items: flex-end; border-bottom: 2px solid #1c1c1c;\n                 font: 800 {bh}px/1.1 'Inter'; color: #1c1c1c; white-space: nowrap; overflow: hidden }}\n    .blockhead.second {{ color: #6b665e; font-size: {bh2}px }}\n"
R15 = False
STAGE15 = None
FORM15 = None
DAYKIND = {}
HEADLINE_R15 = 'The released pages put a meeting, meal, call, trip or stay for Bill Gates, held, set or proposed, on at least {dt} different days; on at least {dte} of them the pages make Epstein a party.'
SECOND_LINE_R15 = 'On at least {dm} further days a message plans or proposes one and the page names no day for it; on at least {dme} of them the message makes Epstein a party.'
SECOND_LINE_R15_HELD = 'On at least {dm} further days a message plans, proposes or reports one and the page names no day for it; on at least {dme} of them the message makes Epstein a party.'
HEADLINE_R15_PROPOSAL_OVERTAKEN = 'On at least {dt} different days the released pages put a meeting, meal, call, trip or stay for Bill Gates on that day; on at least {dm} more, a message of that day plans, proposes or reports one.'
HEADLINE_R15_OWNER_EXAMPLE = 'On at least {dt} different days the released pages put a meeting, meal, call, trip or stay for Bill Gates on that day. On at least {dm} further days a message plans or proposes one.'
ANSWERS = False
FLOOR_LINE_ruling20 = 'Every count is a floor: at least this many.'
UNIT_FOOT_DAYS_ruling20 = 'Events as the Epstein project groups them (its events table): one dot each, in one row a day; an event dated only to a month has a row of its own. A day is drawn only where a page names Gates as a party to the thing.'
UNIT_FOOT_EVENTS_ruling20 = 'Events as the Epstein project groups them (its events table); one row each. An event is drawn only where a page names Gates as a party to the thing.'
NOT_PARTY_FOOT_ruling20 = '{n} more events in which no page names Gates as a party are not drawn.'
REAL_PREFIX = 'FINAL_r15__final_proof__'
REAL_PREFIX_16 = 'FINAL_r16__final_proof__'
NO_KIND = set()
HELD_IN_SECOND = False
BLOCK_HEADS_R15 = {'page_day': 'Days the pages put a meeting, meal, call, trip or stay on', 'message_only': 'Further days: a message of that day plans or proposes one, and the page names no day for it.', 'month': 'Marks dated only to a month (outside every count of days)'}
BLOCK_HEAD_R15_HELD = 'Further days: a message of that day plans, proposes or reports one, and the page names no day for it.'
STAND_IN_TEXT_R15 = "LAYOUT STAND-IN FROM date_basis, NOT THE OWNER'S READING; NO NUMBER HERE IS FOR USE"
PARTY_LINE_R15 = 'on at least {n} of them the pages make Epstein a party'
PARTY_LINE_MSG_FINAL = 'on at least {n} of them the message makes Epstein a party'
PARTY_KEY_R15 = {'page_day': 'different_days_of_thing_epstein_party', 'message_only': 'different_days_of_message_only_epstein_party'}
HELD_PILL_R15 = 'reported held'
PROOF_BAND_TEXT_R15 = 'UNRULED: a proof layout the owner has not ruled on'
PERIOD_KIND_R15 = {'page_day': 'Days the pages put one on:', 'message_only': 'Further days:', 'month': 'Dated to a month:'}
R15_TOP_CSS = '\n    .inner {{ top: {t}px }}\n'
R15_BAND_CSS = "\n    .band.standin.r15 {{ position: absolute; right: {r}px; top: {t}px; background: #1c1c1c; padding: 8px 16px; z-index: 52 }}\n    .band.standin.r15 span {{ font: 800 24px/1 'Inter', sans-serif; color: #f2c230; letter-spacing: 0.4px }}\n"
ANSWERS16 = False
ENTRY = False
ENTRY_NAME = 'gates_epstein_'
RULED_ruling1 = {'legend.reported_held': ('reported held: a page reports it after the fact', 'reported held: a page reports it held or under way'), 'legend.set': ('set: a page sets it for a date', 'set: a page has it arranged'), 'legend.party.yes': ('filled: the pages put Epstein at it', 'filled: the pages make Epstein a party to it (one reported held: they put him at it)'), 'legend.party.not_stated': ('hollow: they do not', 'hollow: they do not'), 'foot.link': ('Marks joined by a dashed link on the time strip may be one occasion: each joined group is counted once in every count above. Inside a month of more than 8 marks the links are left out.', 'Marks joined by a dashed link on the time strip may be one occasion: each joined group is counted once in the counts per occasion below. Inside a month of more than 8 marks the links are left out.'), 'foot.fno': ('{n} more are in documents that never print the name Gates, where the readers took a "Bill" or a "BG" for him; {m} of them with Epstein a party. They are not drawn and are outside every count above.', '{n} more occasions are in documents that never print the name Gates and say only "Bill" or "BG"; {m} of them with Epstein a party. They are not drawn and are outside every count above.'), 'foot.docdated': ("'doc. dated': only the document's own date is known.", "'doc. dated': the date is the message's own.")}
DOCDATED_FOOT = RULED_ruling1['foot.docdated'][0]
DOC_TAG_ANY = False

def case_once(xs):
    out, seen = ([], set())
    for x in xs:
        k = x.casefold()
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out

def places_of(xs):
    return case_once(xs) if ANSWERS16 else xs

def tag_drawn(row, day_is_first):
    if row['date_basis'] not in BASIS_TAG:
        return False
    return not (ANSWERS16 and row['date_basis'] == 'document_date' and day_is_first)
HEAD_CHARS_R15 = 64
R15_CSS = "\n    .blockhead {{ height: {rh}px; display: flex; align-items: flex-end; font: 800 {bh}px/1.1 'Inter'; color: #1c1c1c;\n                 white-space: nowrap; overflow: hidden; box-sizing: border-box; padding-bottom: 7px;\n                 border-bottom: none }}\n    .blockhead.last {{ border-bottom: 2px solid #1c1c1c }}\n    .blockhead.second, .blockhead.month {{ color: #3b3832 }}\n    .blockparty {{ height: {rh}px; display: block; line-height: {rh}px; font: italic 600 {pf}px/{rh}px 'Inter'; color: #4a463f;\n                  white-space: nowrap; overflow: hidden; box-sizing: border-box }}\n    .blockparty.last {{ border-bottom: 2px solid #1c1c1c; line-height: calc({rh}px - 6px) }}   /* final build 3: 6+ clear rows over the rule */\n    .hpill {{ font: 700 {pp}px/1 'Inter'; background: #f6dcd8; color: #7d1f18; border-radius: 5px; padding: 3px 7px;\n             margin-right: 9px }}\n    .period.r15 {{ display: block }} .period.r15 .pr {{ display: flex; justify-content: space-between; align-items: baseline }}\n    .period.r15 .pr + .pr {{ margin-top: 8px }}\n    .ev .no {{ padding: 1px 0 }}   /* ink test: a row number's pill leaves 6+ clear rows above the next */\n    .lead.msgline {{ font-weight: 600; margin-top: 6px }}\n    .period.r15 .pl1 {{ font: 800 34px/1.1 'Inter' }} .period.r15 .pk {{ font: 700 26px/1.1 'Inter'; color: {muted};\n                       margin-right: 14px }}\n"

def block_head_r15(kind):
    return BLOCK_HEAD_R15_HELD if kind == 'message_only' and HELD_IN_SECOND else BLOCK_HEADS_R15[kind]

def second_line_r15():
    return SECOND_LINE_R15_HELD if HELD_IN_SECOND else SECOND_LINE_R15

def held_keys_r15():
    if 'different_days_reported_held_of_thing' in DAYS12:
        return ('different_days_reported_held_of_thing', 'different_days_reported_held_with_epstein_of_thing')
    return ('different_days_reported_held', 'different_days_reported_held_with_epstein')

def r15_words_refusal(sd, marks, has_twins):
    for d in sorted(sd['different_days_of_thing']):
        if not any((m['date'] == d and m['day_is'] == 'day_of_thing' and (m['status'] in ('reported_held', 'set', 'proposed')) for m in marks)):
            return f'day {d} is of the first block but holds no day_of_thing mark held, set or proposed (the headline)'
    for d in sorted(sd['different_days_of_message_only']):
        if all((m['status'] == 'called_off' for m in marks if m['date'] == d)):
            return f"day {d} is of the second block but its marks are all called off (the second line: 'a message plans or proposes one')"
    extra = sd['different_days_of_message_only_epstein_party'] - sd['different_days_of_message_only']
    if extra:
        return f"different_days_of_message_only_epstein_party holds {len(extra)} day(s) not of the second block, first {min(extra)}: 'on at least ... of them the message makes Epstein a party' would not be true"
    if not has_twins and any((m['status'] == 'reported_held' and m['day_is'] == 'day_of_message' for m in marks)):
        return "the table has no twins and a held mark stands on a message's day: the held line's 'of those days' needs different_days_reported_held_of_thing"
    return ''

def r15_kind(d):
    if d['date_precision'] != 'day':
        return 'month'
    return DAYKIND[d['date']]

def head_lines(text):
    if len(text) <= HEAD_CHARS_R15:
        return [text]
    mid = len(text) // 2
    cut = min((i for i, c in enumerate(text) if c == ' '), key=lambda i: abs(i - mid))
    return [text[:cut], text[cut + 1:]]

def never_place(t):
    return unsafe_name(t) or bar_or_street(t)

def never_person(t):
    return unsafe_name(t) or lost_letter(t)

def bare_first_name(t):
    return bool(t) and len(t.replace(',', ' ').split()) < 2

def draft_band_html():
    return "<div class='band draft'><span data-eid='band.draft'>" + esc(DRAFT_BAND_TEXT) + '</span></div>' + (f"<div class='band standin'><span data-eid='band.standin'>{esc(STAND_IN_TEXT)}</span></div>" if STAND_IN else '')
LINK_MAX = 18

def nos_text(nos):
    if not nos:
        return ''
    t = _nos_text(nos)
    return t if len(t) <= LINK_MAX else f'{len(nos)} linked rows'

def _nos_text(nos):
    parts, i = ([], 0)
    while i < len(nos):
        j = i
        while j + 1 < len(nos) and nos[j + 1] == nos[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f'{nos[i]}-{nos[j]}')
        else:
            parts.extend((str(x) for x in nos[i:j + 1]))
        i = j + 1
    return ('No. ' if len(nos) == 1 else 'Nos. ') + ', '.join(parts)
COLLAPSE_SHORT = -20
LINK_SHORT = 2 * COLLAPSE_SHORT

def collapsed_text(tot, linked, budget=0):
    if budget <= LINK_SHORT and STAGE14 == 'A':
        return f'+{tot}'
    if budget <= COLLAPSE_SHORT:
        return f'+{tot} more'
    w = '1 name or place' if tot == 1 else f'{tot} names and places'
    return w + ('' if linked else ' in the table')

def mark_svg(status, d, cx, cy, extra='', party='yes'):
    r = d / 2
    c = COL[status]
    sw = max(2.0, d / 4.6)
    if party == 'yes':
        body = f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{c}'/>"
    else:
        body = f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r - sw / 2:.1f}' fill='{PAPER}' stroke='{c}' stroke-width='{sw:.1f}'/>"
    if status == 'called_off':
        k = r * 0.62
        lc = PAPER if party == 'yes' else c
        body += f"<line x1='{cx - k:.1f}' y1='{cy + k:.1f}' x2='{cx + k:.1f}' y2='{cy - k:.1f}' stroke='{lc}' stroke-width='{max(1.6, d / 6):.1f}'/>"
    return f'<g {extra}>{body}</g>'

class Page:

    def __init__(self, image):
        self.image = image
        self.elements = []

    def el(self, tag, eid, text, kind, mark_id='-', col='script', val='', cls='', style='', attrs=''):
        self.elements.append({'image': self.image, 'eid': eid, 'kind': kind, 'text': text, 'mark_id': mark_id, 'source_column': col, 'source_value': str(val) if val != '' else text})
        c = f" class='{cls}'" if cls else ''
        s = f" style='{style}'" if style else ''
        return f"<{tag}{c}{s} {attrs} data-eid='{esc(eid)}'>{esc(text)}</{tag}>"

def load(fig_path, st_path, days_path=None):
    global R12, DAYS12, R15
    head, rows = read_tsv(fig_path)
    need_columns(fig_path, head, FIG_B_COLUMNS)
    R12 = is_r12(head)
    R15 = is_r15(head)
    if R12:
        bad = check_fig_b_r12(head, rows)
        if bad:
            raise SystemExit(f'{fig_path}: stage-12 contract: {len(bad)} problems, first {bad[0][0]}: {bad[0][1]}')
    if st_path == 'none':
        sh, sts = (list(STATEMENT_COLUMNS), [])
    else:
        sh, sts = read_tsv(st_path)
    need_columns(st_path, sh, STATEMENT_COLUMNS)
    for r in rows:
        for c in DRAWN_TEXT:
            r[c] = one_line(r.get(c, ''))
    for r in sts:
        for c in ST_TEXT:
            r[c] = one_line(r.get(c, ''))
    meta = {r['key']: r for r in rows if r['mark_kind'] == 'meta'}
    counts = {r['key']: r for r in rows if r['mark_kind'] == 'count'}
    events = sorted((r for r in rows if r['mark_kind'] == 'event'), key=lambda r: int(r['seq']))
    for k in ('universe_documents', 'unit', 'state', 'events_drawn', 'groups_counted'):
        if k not in meta:
            raise SystemExit(f'{fig_path}: no meta row {k}')
    bad = check_fig_b_values(rows)
    if bad:
        raise SystemExit(f'{fig_path}: values outside the column contract: {bad[:5]}')
    bad = meta_with_ids(rows)
    if bad:
        raise SystemExit(f'{fig_path}: {bad[0]}; a meta row carries a value only')
    fno = [k for k in ('first_name_only_not_drawn', 'first_name_only_epstein_not_drawn') if k in counts]
    if len(fno) == 1:
        raise SystemExit(f'{fig_path}: count row {fno[0]} without its pair')
    if fno and int(counts['first_name_only_epstein_not_drawn']['value']) > int(counts['first_name_only_not_drawn']['value']):
        raise SystemExit(f'{fig_path}: first_name_only_epstein_not_drawn is larger than first_name_only_not_drawn')
    myo = counts.get('month_or_year_only_not_drawn')
    if myo and myo['value'] and (not str(myo['value']).isdigit()):
        raise SystemExit(f"{fig_path}: month_or_year_only_not_drawn {myo['value']!r} is not a whole number")
    for k in COUNT_B:
        if k not in counts:
            raise SystemExit(f'{fig_path}: no count row {k}')
    if R12:
        dp = Path(days_path) if days_path else Path(fig_path).parent / DAYS_FILE
        if not dp.is_file():
            raise SystemExit(f'{fig_path}: stage-12 table without its days file {dp}')
        dh, drows = read_tsv(dp)
        marks = [e for e in events if e['gates_party'] == 'yes']
        bad = check_days_file(dh, drows, marks)
        if bad:
            raise SystemExit(f'{dp}: {len(bad)} problems, first {bad[0][0]}: {bad[0][1]}')
        DAYS12 = {r['key']: (int(r['value']), f"{DAYS_FILE}:{r['key']}") for r in drows}
    for e in events:
        if e.get('row_status') == OPEN_STATUS:
            raise SystemExit(f"{fig_path}: {e['mark_id']} has row_status 'open'; an open row is never drawn")
        prob = reported_by_problem(e)
        if prob and prob != 'R8_reported_by_missing':
            raise SystemExit(f"{fig_path}: {e['mark_id']} reported_by {e['reported_by']!r}, reported_by_not_named {e.get('reported_by_not_named', '')!r}: {prob}")
        if e['status'] not in STATUS_B:
            raise SystemExit(f"{fig_path}: {e['mark_id']} has status {e['status']!r}")
        if e['gates_party'] not in ('yes', 'not_stated') or e['epstein_party'] not in ('yes', 'not_stated'):
            raise SystemExit(f"{fig_path}: {e['mark_id']} gates_party/epstein_party not yes or not_stated")
        if e['kind'] not in KIND_WORD:
            raise SystemExit(f"{fig_path}: {e['mark_id']} kind {e['kind']!r} is not one of {sorted(KIND_WORD)}")
        for t in split_list(e['people_as_printed']):
            if len(t.replace(',', ' ').split()) < 2:
                raise SystemExit(f"{fig_path}: {e['mark_id']} would draw the bare first name {t!r}")
    flagged = [r['mark_id'] for r in rows if r.get('flagged_victim_or_minor') != 'no']
    if flagged:
        raise SystemExit(f"{fig_path}: {len(flagged)} rows not marked flagged_victim_or_minor 'no' (first {flagged[0]}); nothing drawn")
    if len(sts) > MAX_STATEMENTS:
        raise SystemExit(f'{st_path}: {len(sts)} statements; the strip holds at most {MAX_STATEMENTS}')
    for st in sts:
        if st['words_found'] != 'whole':
            raise SystemExit(f"{st_path}: {st['statement_id']}: words_found {st['words_found']!r}, not 'whole'")
        last = st['speaker'].split()[-1] if st['speaker'].split() else ''
        if not last or last not in st['attribution']:
            raise SystemExit(f"{st_path}: {st['statement_id']}: attribution {st['attribution']!r} does not name the speaker {st['speaker']!r}")
    events = [e for e in events if e['gates_party'] == 'yes']
    if not events:
        raise SystemExit(f"{fig_path}: no event rows with gates_party 'yes'")
    if int(meta['events_drawn']['value']) != len(events):
        raise SystemExit(f"{fig_path}: meta events_drawn {meta['events_drawn']['value']}, but {len(events)} rows are drawn")
    dc = day_counts(events)
    for k in DAYS_META:
        if k in meta and (not str(meta[k]['value']).isdigit() or int(meta[k]['value']) != len(dc[k])):
            raise SystemExit(f"{fig_path}: meta {k} {meta[k]['value']!r}, but the drawn day-dated marks stand on {len(dc[k])} such days")
    if ('different_days' in meta) != ('different_days_epstein' in meta):
        raise SystemExit(f'{fig_path}: meta different_days and different_days_epstein come together')
    if R12:
        for key, (nar, old) in narrow_epstein_counts(events, counts).items():
            v = int(counts[key]['value'])
            if v != nar:
                raise SystemExit(f"{fig_path}: {key} {v}, the owner's narrow rule gives {nar}" + (' (the value of the old rule, any member with epstein_party yes)' if v == old else ''))
    ng = len(link_groups(events))
    states = sum((int(counts[k]['value']) for k in ('set', 'shown_held', 'proposed', 'called_off')))
    if not int(meta['groups_counted']['value']) == ng == int(counts['drawn']['value']) == states:
        raise SystemExit(f"{fig_path}: meta groups_counted {meta['groups_counted']['value']}, the links make {ng} groups among the drawn rows, count drawn {counts['drawn']['value']}, the four states sum to {states}: they must be equal")
    return (rows, sts, meta, counts, events, sorted(sts, key=lambda s: s['date']))

def link_graph(events):
    mark_of = {e['row_ids']: e['mark_id'] for e in events}
    g = {e['mark_id']: set() for e in events}
    for e in events:
        for x in split_list(e['possibly_same_as']):
            y = mark_of.get(x, 'id:' + x)
            if y == e['mark_id']:
                continue
            g.setdefault(y, set())
            g[e['mark_id']].add(y)
            g[y].add(e['mark_id'])
    return g

def links_among(events):
    g = link_graph(events)
    out = {}
    for e in events:
        m, got, seen, stack = (e['mark_id'], set(), {e['mark_id']}, [e['mark_id']])
        while stack:
            x = stack.pop()
            for y in g[x]:
                if y in seen:
                    continue
                seen.add(y)
                if y.startswith('id:'):
                    stack.append(y)
                else:
                    got.add(y)
        out[m] = sorted(got)
    return out

def link_groups(events):
    g = link_graph(events)
    seen, groups = (set(), [])
    for e in events:
        m = e['mark_id']
        if m in seen:
            continue
        comp, stack = ([], [m])
        seen.add(m)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in g[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        groups.append([x for x in comp if not x.startswith('id:')])
    return groups

def stack_sizes(events):
    n = {}
    for e in events:
        k = e['date'][:7] if e['date_precision'] in ('day', 'month') else 'y' + e['date'][:4]
        n[k] = n.get(k, 0) + 1
    return {e['mark_id']: n[e['date'][:7] if e['date_precision'] in ('day', 'month') else 'y' + e['date'][:4]] for e in events if e['date_precision'] != 'none'}

def chain_room(a, b, events):
    if not (R12 or PER_DAY):
        return True
    ss = stack_sizes(events)
    return ss.get(a, 0) <= CHAIN_STACK_MAX and ss.get(b, 0) <= CHAIN_STACK_MAX

def strip_chain(events):
    seq = {e['mark_id']: int(e['seq']) for e in events}
    dated = {e['mark_id'] for e in events if e['date_precision'] != 'none'}
    lk = links_among(events)
    seen, out = (set(), set())
    for e in events:
        m = e['mark_id']
        if m in seen or m not in dated:
            continue
        grp = sorted(({m} | set(lk.get(m, []))) & dated, key=lambda x: seq[x])
        seen |= set(grp)
        for x, y in zip(grp, grp[1:]):
            out.add(tuple(sorted((x, y))))
    return sorted(out)

def month_key(e):
    p = e['date_precision']
    if p in ('day', 'month'):
        return e['date'][:7]
    if p == 'year':
        return e['date'][:4] + '-13'
    return '9999-99'

def split_periods(events, cap, k, last_less=0):
    n = len(events)
    if k <= 1:
        return [events] if n <= cap - last_less else None

    def dkey(e):
        return month_key(e) + '|' + e['date']
    cand = [i for i in range(1, n) if dkey(events[i]) != dkey(events[i - 1])]
    yb = {i for i in cand if month_key(events[i])[:4] != month_key(events[i - 1])[:4]}
    mb = {i for i in cand if month_key(events[i]) != month_key(events[i - 1])}
    pts = [0] + cand + [n]
    aim = (n + last_less) / k
    best = {(0, 0): (0.0, None)}
    for seg in range(1, k + 1):
        for jx, j in enumerate(pts):
            if j == 0:
                continue
            for i in pts[:jx]:
                prev = best.get((seg - 1, i))
                if prev is None or j - i > cap - (last_less if j == n else 0):
                    continue
                cost = prev[0] + (j - i + (last_less if j == n else 0) - aim) ** 2 + (0 if j == n or j in yb else 60 if j in mb else 400) + (40 if FORM15 == 'B' and j < n and (not events[j].get('heading')) else 0)
                if cost < best.get((seg, j), (float('inf'), None))[0]:
                    best[seg, j] = (cost, i)
    if (k, n) not in best:
        return None
    cuts, j = ([], n)
    for seg in range(k, 0, -1):
        i = best[seg, j][1]
        cuts.append((i, j))
        j = i
    return [events[i:j] for i, j in reversed(cuts)]

def period_label(evs, prev_last=None, next_first=None):

    def one(e, other):
        p = e['date_precision']
        if p == 'day' and other is not None and (month_key(other) == month_key(e)):
            return fmt_date(e['date'], 'day')
        if p in ('day', 'month'):
            return f"{AP[int(e['date'][5:7])]} {int(e['date'][:4])}"
        return e['date'][:4]
    dated = [e for e in evs if e['date_precision'] != 'none']
    if not dated:
        return 'No date on the page'
    a, b = (one(dated[0], prev_last), one(dated[-1], next_first))
    return a if a == b else f'{a} to {b}'

def names_for_row(e, budget_chars):
    allp = places_of(split_list(e['place_as_printed']))
    places = [t for t in allp if not never_place(t)]
    people = [t for t in split_list(e['people_as_printed']) if not never_person(t)]
    n_places, n_people = (len(allp), len(split_list(e['people_as_printed'])))
    used, pl_shown = (0, [])
    for t in places:
        if len(t) + 3 > budget_chars * (0.45 if pl_shown else 0.6):
            break
        pl_shown.append(t)
        used += len(t) + 3
    shown = []
    for t in people:
        if used + len(t) + 3 > budget_chars - 9:
            break
        shown.append(t)
        used += len(t) + 3
    return (pl_shown, n_places - len(pl_shown), shown, n_people - len(shown))

def link_text(e, seq_of, links):
    return nos_text(sorted((seq_of[m] for m in links.get(e['mark_id'], []))))

def row_html(P, e, budget, seq_of=None, links=None):
    mid, st = (e['mark_id'], e['status'])
    lt = link_text(e, seq_of or {}, links or {})
    if lt and budget <= LINK_SHORT:
        lt = 'linked'
    lk = []
    if lt:
        budget -= len(lt) + 4
        lk = [f"<svg class='lkg' width='{z(24)}' height='{z(10)}' viewBox='0 0 24 10'><line x1='1' y1='5' x2='23' y2='5' stroke='{INK}' stroke-width='2' stroke-dasharray='4 3'/></svg>" + P.el('span', f'{mid}.link', lt, 'link', mid, 'possibly_same_as', e['possibly_same_as'], cls='lk')]
    pl, pl_more, pp, pp_more = names_for_row(e, budget)
    rb = '' if bare_first_name(e['reported_by']) else e['reported_by']
    sword = STATUS_WORD[st] + (f' by {rb}' if rb else '')
    n = int(e['n_documents'])
    parts = [P.el('span', f'{mid}.seq', str(int(e['seq'])), 'seq', mid, 'seq', cls='no')]
    dd = P.el('span', f'{mid}.date', fmt_date(e['date'], e['date_precision']), 'date', mid, 'date+date_precision', f"{e['date']}|{e['date_precision']}", cls='dt')
    if tag_drawn(e, e.get('day_is') == 'day_of_thing'):
        dd += P.el('span', f'{mid}.basis', BASIS_TAG[e['date_basis']], 'date_basis', mid, 'date_basis', e['date_basis'], cls='db')
    parts.append(f"<span class='dtw fit' data-fit='{mid}.date'>{dd}</span>")
    extra = f"data-mark='{mid}' data-status='{st}' data-party='{fill_of(e)}'"
    parts.append(f"<svg class='mk' width='{z(26)}' height='{z(26)}' viewBox='0 0 26 26'>" + mark_svg(st, 20, 13, 13, extra, fill_of(e)) + '</svg>')
    if e.get('row_ids') not in NO_KIND:
        parts.append(P.el('span', f'{mid}.kind', KIND_WORD.get(e['kind'], e['kind'].capitalize()), 'kind', mid, 'kind', e['kind'], cls='kd'))
    else:
        parts.append("<span class='kd'></span>")
    who = []
    if pl:
        who.append(P.el('span', f'{mid}.place', ' · '.join(pl), 'place', mid, 'place_as_printed', e['place_as_printed'], cls='pl'))
    if pl_more:
        who.append(P.el('span', f'{mid}.placemore', f'+{pl_more} place' + ('' if pl_more == 1 else 's'), 'more', mid, 'place_as_printed', str(pl_more), cls='more'))
    if pp:
        who.append(P.el('span', f'{mid}.people', ' · '.join(pp), 'people', mid, 'people_as_printed', e['people_as_printed'], cls='pp'))
    if pp_more:
        who.append(P.el('span', f'{mid}.more', f'+{pp_more} more', 'more', mid, 'people_as_printed', str(pp_more), cls='more'))
    nf = int(e['n_unresolved_first_names'] or 0)
    if nf:
        who.append(P.el('span', f'{mid}.firstnames', f'+{nf} first name' + ('' if nf == 1 else 's'), 'more', mid, 'n_unresolved_first_names', str(nf), cls='more'))
    if budget <= 0:
        tot = len(places_of(split_list(e['place_as_printed']))) + len(split_list(e['people_as_printed'])) + nf
        P.elements = [x for x in P.elements if not (x['mark_id'] == mid and x['eid'].rsplit('.', 1)[-1] in ('place', 'placemore', 'people', 'more', 'firstnames'))]
        who = [P.el('span', f'{mid}.collapsed', collapsed_text(tot, lt, budget), 'more', mid, 'place_as_printed+people_as_printed+n_unresolved_first_names', str(tot), cls='more')] if tot else []
    parts.append(f"<span class='who fit' data-fit='{mid}'>{''.join(lk + who)}</span>")
    if e.get('reported_by_not_named'):
        parts.append(P.el('span', f'{mid}.status', sword, 'status', mid, 'status+reported_by+reported_by_not_named', f"{st}|{e['reported_by']}|{e['reported_by_not_named']}", cls=f'sw s-{st}'))
    else:
        parts.append(P.el('span', f'{mid}.status', sword, 'status', mid, 'status+reported_by', f"{st}|{e['reported_by']}", cls=f'sw s-{st}'))
    parts.append(P.el('span', f'{mid}.docs', f'{n} doc' + ('' if n == 1 else 's'), 'docs', mid, 'n_documents', str(n), cls='dc'))
    return f"<div class='ev' data-row='{mid}'>{''.join(parts)}</div>"
MAX_DAY_KINDS = 2
MAX_DAY_MARKS = 6
DAY_MARKS_W = 176
ROW_TEXT_MIN = 24
DAY_DATE_W_R12 = 320
DAY_DOCS_W_R12 = 100
DAY_DATE_W_R13 = 322

def day_date_w():
    return DAY_DATE_W_R13 if R12 else DATE_W
DAY_TEXT_CSS_R12 = '\n    .ev.dy .no, .ev.dy .dt, .ev.dy .db, .ev.dy .more, .ev.dy .dc {{ font-size: {px}px }} .ev.dy .no {{ width: {no}px }}'

def day_css():
    if not PER_DAY:
        return ''
    return f'\n    .ev.dy .dc {{ white-space: nowrap; width: auto; min-width: {z(78)}px }}\n    .ev.dy {{ grid-template-columns: {z(62)}px {z(day_date_w())}px {z(DAY_MARKS_W)}px 1fr auto }}\n    .mks {{ display: flex; align-items: center; white-space: nowrap }} .ev.dy .kd {{ margin-right: 12px }}' + (DAY_TEXT_CSS_R12.format(px=z(ROW_TEXT_MIN), no=z(60)) if R12 else '')

def day_rows(events):
    rows, at = ([], {})
    for e in events:
        key = e['date'] if e['date_precision'] == 'day' else 'mo:' + e['mark_id']
        if key not in at:
            at[key] = {'mark_id': 'day-' + e['date'] if e['date_precision'] == 'day' else 'mo-' + e['mark_id'], 'date': e['date'], 'date_precision': e['date_precision'], '_events': []}
            rows.append(at[key])
        at[key]['_events'].append(e)
    for n, r in enumerate(rows, start=1):
        r['seq'] = str(n)
        bases = {e['date_basis'] for e in r['_events']}
        r['date_basis'] = bases.pop() if len(bases) == 1 else ''
    if STAGE14 in ('base', 'A', 'B'):
        for r in rows:
            r['day_kind'] = SPLIT[r['date']]['kind'] if r['date_precision'] == 'day' else 'page_day'
    if STAGE14 == 'B':
        first = [r for r in rows if r['day_kind'] == 'page_day']
        second = [r for r in rows if r['day_kind'] == 'message_only']
        for n, r in enumerate(first + second, start=1):
            r['seq'] = str(n)
        heads = []
        for kind, blk in (('page_day', first), ('message_only', second)):
            if blk:
                heads.append([{'mark_id': 'head-' + kind, 'heading': kind, 'date': blk[0]['date'], 'date_precision': blk[0]['date_precision'], '_events': [], 'seq': blk[0]['seq'], 'date_basis': ''}] + blk)
        rows = [r for blk in heads for r in blk]
    if FORM15 == 'B':
        for r in rows:
            r['day_kind'] = r15_kind(r)
        blocks = [(k, [r for r in rows if r['day_kind'] == k]) for k in ('page_day', 'message_only', 'month')]
        for n, r in enumerate([r for _, b in blocks for r in b], start=1):
            r['seq'] = str(n)
        out = []
        for kind, blk in blocks:
            if not blk:
                continue
            lines = head_lines(block_head_r15(kind))
            for j, t in enumerate(lines):
                out.append({'mark_id': f'head-{kind}-{j + 1}', 'heading': kind, 'head_text': t, 'head_last': j == len(lines) - 1 and (not (STAGE15 == 'B_party' and kind in PARTY_KEY_R15)), 'date': blk[0]['date'], 'date_precision': blk[0]['date_precision'], '_events': [], 'seq': blk[0]['seq'], 'date_basis': '', 'day_kind': kind})
            if STAGE15 == 'B_party' and kind in PARTY_KEY_R15:
                out.append({'mark_id': f'party-{kind}', 'heading': kind, 'party': True, 'head_last': True, 'date': blk[0]['date'], 'date_precision': blk[0]['date_precision'], '_events': [], 'seq': blk[0]['seq'], 'date_basis': '', 'day_kind': kind})
            out += blk
        rows = out
    return rows

def merged(evs, col):
    out = []
    for e in evs:
        for t in split_list(e[col]):
            if t not in out:
                out.append(t)
    return out

def day_names(places, people, budget):
    used, pl, pp = (0, [], [])
    safe_pl = [x for x in places if not never_place(x)]
    safe_pp = [x for x in people if not never_person(x)]
    for x in safe_pl:
        tail = 9 if len(places) - len(pl) - 1 else 0
        if used + len(x) + 3 + tail + (9 if people else 0) <= budget:
            pl.append(x)
            used += len(x) + 3
    for x in safe_pp:
        tail = 9 if len(people) - len(pp) - 1 else 0
        if used + len(x) + 3 + tail + (9 if len(places) > len(pl) else 0) <= budget:
            pp.append(x)
            used += len(x) + 3
    return (pl, len(places) - len(pl), pp, len(people) - len(pp))

def day_row_html(P, d, budget):
    rid, evs = (d['mark_id'], d['_events'])
    if d.get('heading') and FORM15:
        kind = d['heading']
        if d.get('party'):
            key = PARTY_KEY_R15[kind]
            n, mid_ = DAYS12[key]
            a, b = (PARTY_LINE_MSG_FINAL if ANSWERS and kind == 'message_only' else PARTY_LINE_R15).split('{n}')
            return f"<div class='blockparty{(' last' if d['head_last'] else '')}' data-row='{rid}'>" + P.el('span', f'{rid}.p1', a, 'fixed') + P.el('span', f'{rid}.n', fmt_int(n), 'number', mid_, 'value', n) + P.el('span', f'{rid}.p2', b, 'fixed') + '</div>'
        cls = {'page_day': '', 'message_only': ' second', 'month': ' month'}[kind]
        return f"<div class='blockhead{cls}{(' last' if d['head_last'] else '')} fit' data-fit='{rid}' data-row='{rid}'>" + P.el('span', f'{rid}.text', d['head_text'], 'fixed', '-', 'script', 'BLOCK_HEADS_R15') + '</div>'
    if d.get('heading'):
        return f"<div class='blockhead{(' second' if d['heading'] == 'message_only' else '')}' data-row='{rid}'>" + P.el('span', f'{rid}.text', BLOCK_HEADS_R14[d['heading']], 'fixed', '-', 'script', 'BLOCK_HEADS_R14') + '</div>'
    msg = d.get('day_kind') == 'message_only'
    parts = [P.el('span', f'{rid}.seq', str(int(d['seq'])), 'seq', rid, 'day row number', cls='no')]
    dd = P.el('span', f'{rid}.date', fmt_date(d['date'], d['date_precision']), 'date', rid, 'date+date_precision', f"{d['date']}|{d['date_precision']}", cls='dt msgday' if msg and STAGE14 == 'A' else 'dt')
    if msg and STAGE14 == 'A':
        pass
    elif tag_drawn(d, d['date_precision'] == 'day' and DAYKIND.get(d['date']) == 'page_day'):
        dd += P.el('span', f'{rid}.basis', BASIS_TAG[d['date_basis']], 'date_basis', rid, 'date_basis (every mark)', d['date_basis'], cls='db')
    parts.append(f"<span class='dtw fit' data-fit='{rid}.date'>{dd}</span>")
    shown = evs[:MAX_DAY_MARKS]
    svg = ''.join((mark_svg(e['status'], 17, 10 + 21 * j, 13, f"data-mark='{e['mark_id']}' data-status='{e['status']}' data-party='{fill_of(e)}'", fill_of(e)) for j, e in enumerate(shown)))
    mk = f"<svg class='mk' width='{21 * len(shown) + 2}' height='26' viewBox='0 0 {21 * len(shown) + 2} 26'>{svg}</svg>"
    if len(evs) > len(shown):
        mk += P.el('span', f'{rid}.marksmore', f'+{len(evs) - len(shown)}', 'more', rid, f'marks of the day beyond {MAX_DAY_MARKS}', str(len(evs) - len(shown)), cls='more')
    parts.append(f"<span class='mks'>{mk}</span>")
    kinds = []
    for e in evs:
        if e.get('row_ids') in NO_KIND:
            continue
        w = KIND_WORD.get(e['kind'], e['kind'].capitalize())
        if w not in kinds:
            kinds.append(w)
    kw = ', '.join(kinds[:MAX_DAY_KINDS])
    kmore = P.el('span', f'{rid}.kindsmore', f' +{len(kinds) - MAX_DAY_KINDS}', 'more', rid, f'kind words of the day beyond {MAX_DAY_KINDS}', str(len(kinds) - MAX_DAY_KINDS), cls='more') if len(kinds) > MAX_DAY_KINDS else ''
    who = [P.el('span', f'{rid}.kinds', kw, 'kind', rid, "kind (the day's marks, each once)", ';'.join((e['kind'] for e in evs if e.get('row_ids') not in NO_KIND)), cls='kd') + kmore]
    budget -= int(len(kw) * 1.1) + 2 + (5 if kmore else 0)
    if msg and STAGE14 == 'A':
        who.insert(0, P.el('span', f'{rid}.msgtag', MSG_TAG, 'fixed', rid, 'date_basis (every mark document_date: split_stand_in)', 'message_only', cls='mtag'))
        budget -= int(len(MSG_TAG) * 0.7) + 2
    if FORM15 == 'B' and d.get('day_kind') == 'message_only' and any((e['status'] == 'reported_held' for e in evs)):
        who.insert(0, P.el('span', f'{rid}.heldpill', HELD_PILL_R15, 'fixed', rid, 'status (a mark of the day reported_held)', 'reported_held', cls='hpill'))
        budget -= len(HELD_PILL_R15) + 3
    places, people = (places_of(merged(evs, 'place_as_printed')), merged(evs, 'people_as_printed'))
    pseudo = {'place_as_printed': ';'.join(places), 'people_as_printed': ';'.join(people)}
    pl, pl_more, pp, pp_more = day_names(places, people, budget)
    if budget > 0:
        if pl:
            who.append(P.el('span', f'{rid}.place', ' · '.join(pl), 'place', rid, 'place_as_printed (merged)', pseudo['place_as_printed'], cls='pl'))
        if pl_more:
            who.append(P.el('span', f'{rid}.placemore', f'+{pl_more} place' + ('' if pl_more == 1 else 's'), 'more', rid, 'place_as_printed (merged)', str(pl_more), cls='more'))
        if pp:
            who.append(P.el('span', f'{rid}.people', ' · '.join(pp), 'people', rid, 'people_as_printed (merged)', pseudo['people_as_printed'], cls='pp'))
        if pp_more:
            who.append(P.el('span', f'{rid}.more', f'+{pp_more} more', 'more', rid, 'people_as_printed (merged)', str(pp_more), cls='more'))
    else:
        tot = len(places) + len(people)
        if tot:
            who.append(P.el('span', f'{rid}.collapsed', collapsed_text(tot, False, budget), 'more', rid, 'place_as_printed+people_as_printed (merged)', str(tot), cls='more'))
    parts.append(f"<span class='who fit' data-fit='{rid}'>{''.join(who)}</span>")
    docs = []
    for e in evs:
        for x in split_list(e['documents']):
            if x not in docs:
                docs.append(x)
    parts.append(P.el('span', f'{rid}.docs', f'{len(docs)} doc' + ('' if len(docs) == 1 else 's'), 'docs', rid, "documents (the day's marks, each document once)", str(len(docs)), cls='dc'))
    small = ' small' if msg and STAGE14 == 'B' else ''
    return f"<div class='ev dy{small}' data-row='{rid}'>{''.join(parts)}</div>"

def statement_row(P, s):
    sid = s['statement_id']
    return f"<div class='stm fitv' data-fit='{sid}'>" + P.el('span', f'{sid}.date', fmt_date(s['date'], s.get('date_precision') or 'day'), 'date', sid, 'date', s['date'], cls='sdt') + P.el('span', f'{sid}.label', 'Public statement', 'fixed', cls='slab') + P.el('span', f'{sid}.attr', s['attribution'], 'attribution', sid, 'attribution', cls='sat') + f"<span class='sqw fit' data-fit='{sid}'>" + P.el('span', f'{sid}.words', s['words'], 'quote', sid, 'words', cls='sq') + '</span></div>'

def strip_svg(P, events, sts, img_events, y0, y1, shade=True):
    plot_w = PLOT_W
    months = (y1 - y0 + 1) * 12
    mw = plot_w / months
    d = max(6.0, min(11.5, mw - 3))
    pitch = d + 1.6
    x0m = y0 * 12
    stacks, yearonly = ({}, {})
    order = {s: i for i, s in enumerate(STATUS_B)}
    for e in sorted(events, key=lambda e: (order[e['status']], fill_of(e) != 'yes', int(e['seq']))):
        if e['date_precision'] in ('day', 'month'):
            stacks.setdefault(month_index(e['date']), []).append(e)
        elif e['date_precision'] == 'year':
            yearonly.setdefault(int(e['date'][:4]), []).append(e)
    maxstack = max([len(v) for v in stacks.values()] + [1])
    gap = 12
    boxes = []
    n = len(sts)
    cxs = [(month_index(s['date']) - x0m + 0.5) * mw for s in sts]
    for i, s in enumerate(sts):
        att = f"{s['attribution']}, {fmt_date(s['date'], 'day')}"
        bw = min(BOX_MAX, max(len(s['words']) * Q_CHAR_W, len(att) * A_CHAR_W) + 50)
        right = plot_w if i == n - 1 else min(plot_w, cxs[i + 1] - 18)
        left = right - bw
        if left > cxs[i] - 30:
            left = cxs[i] - 30
            right = left + bw
        if right > plot_w:
            right, left = (plot_w, plot_w - bw)
        wl = max(1, math.ceil(len(s['words']) * Q_CHAR_W / (bw - 44)))
        al = max(1, math.ceil(len(att) * A_CHAR_W * 1.06 / (bw - 44)))
        boxes.append([left, right, att, BOX_H.get(f"box_{s['statement_id']}", 26 + wl * 38 + al * 29 + 6)])
    tops, acc = ([0.0] * n, 0.0)
    for i in range(n - 1, -1, -1):
        tops[i] = acc
        acc += boxes[i][3] + gap
    need = 0
    for i in range(n):
        left, right, _, bh = boxes[i]
        m_lo, m_hi = (int(left // mw) + x0m, int(right // mw) + x0m)
        under = max([len(stacks.get(m, [])) for m in range(m_lo, m_hi + 1)] + [0])
        need = max(need, tops[i] + bh + 12 + under * pitch + 6)
    top = 8
    plot_h = max(220, maxstack * pitch + 8, need)
    axis_y = top + plot_h
    yo_y = axis_y + 66
    h = yo_y + 30 if yearonly else axis_y + 52
    ids = {e['mark_id'] for e in img_events}
    parts = []
    mis = [month_index(e['date']) for e in img_events if e['date_precision'] in ('day', 'month')]
    yrs = [int(e['date'][:4]) for e in img_events if e['date_precision'] == 'year']
    lo, hi = (mis + [y * 12 for y in yrs], mis + [y * 12 + 11 for y in yrs])
    if lo and shade:
        xa, xb = ((min(lo) - x0m) * mw, (max(hi) - x0m + 1) * mw)
        parts.append(f"<rect{(' class=' + chr(39) + 'shade' + chr(39) if FORM15 else '')} x='{xa:.1f}' y='0' width='{xb - xa:.1f}' height='{h:.1f}' fill='#e6dfd2'/>")
    for y in range(y0, y1 + 1):
        x = (y * 12 - x0m) * mw
        parts.append(f"<line x1='{x:.1f}' y1='{top}' x2='{x:.1f}' y2='{axis_y + 8}' stroke='{RULE}' stroke-width='1.5'/>")
        parts.append(P.el('text', f'axis.{y}', str(y), 'axis', '-', 'year range of rows and statements', attrs=f"x='{x + 6 * mw:.1f}' y='{axis_y + 38}' text-anchor='middle' font-size='24' fill='{MUTED}' font-weight='600'"))
    parts.append(f"<line x1='0' y1='{axis_y}' x2='{plot_w}' y2='{axis_y}' stroke='{INK}' stroke-width='2'/>")
    pos = {}
    for mi, evs in stacks.items():
        cx = (mi - x0m + 0.5) * mw
        for j, e in enumerate(evs):
            op = '1' if e['mark_id'] in ids else '0.28'
            pos[e['mark_id']] = (cx, axis_y - 4 - (j + 0.5) * pitch)
            parts.append(mark_svg(e['status'], d, cx, axis_y - 4 - (j + 0.5) * pitch, extra=f"data-dot='{e['mark_id']}' data-status='{e['status']}' data-party='{fill_of(e)}' opacity='{op}'", party=fill_of(e)))
    for y, evs in yearonly.items():
        for j, e in enumerate(evs):
            cx = (y * 12 - x0m + 6) * mw + (j - (len(evs) - 1) / 2) * pitch
            op = '1' if e['mark_id'] in ids else '0.28'
            pos[e['mark_id']] = (cx, yo_y)
            parts.append(mark_svg(e['status'], d, cx, yo_y, extra=f"data-dot='{e['mark_id']}' data-status='{e['status']}' data-party='{fill_of(e)}' opacity='{op}'", party=fill_of(e)))
    for a, b in strip_chain(events):
        if a not in pos or b not in pos:
            continue
        if not chain_room(a, b, events):
            continue
        if True:
            (x1, y1), (x2, y2) = (pos[a], pos[b])
            if abs(x1 - x2) < 1:
                qx, qy = (x1 + 2.4 * d, (y1 + y2) / 2)
            else:
                qx, qy = ((x1 + x2) / 2, min(y1, y2) - max(14.0, abs(x2 - x1) * 0.3))
            op = '1' if a in ids or b in ids else '0.35'
            parts.append(f"<path d='M{x1:.1f},{y1:.1f} Q{qx:.1f},{qy:.1f} {x2:.1f},{y2:.1f}' fill='none' stroke='{INK}' stroke-width='2' stroke-dasharray='5 4' opacity='{op}' data-link='{a}|{b}'/>")
    if yearonly:
        parts.append(P.el('text', 'axis.yearonly', 'dated to the year only:', 'axis', '-', 'script', attrs=f"x='4' y='{yo_y + 7}' font-size='20' fill='{MUTED}' font-style='italic'"))
    html_boxes = []
    for i, s in enumerate(sts):
        left, right, att, bh = boxes[i]
        sid = s['statement_id']
        by = top + tops[i]
        cx = cxs[i]
        parts.append(f"<line x1='{cx:.1f}' y1='{by + 20:.1f}' x2='{cx:.1f}' y2='{axis_y:.1f}' stroke='{INK}' stroke-width='2.5' data-pin='{sid}'/>")
        parts.append(f"<circle cx='{cx:.1f}' cy='{axis_y:.1f}' r='7' fill='{INK}'/>")
        html_boxes.append(f"<div class='sbox' id='box_{sid}' style='left:{left:.1f}px; top:{by:.1f}px; width:{right - left:.1f}px'>" + P.el('span', f'strip.{sid}.words', s['words'], 'quote', sid, 'words', cls='sbw', attrs=f"data-in='box_{sid}'") + P.el('span', f'strip.{sid}.attr', att, 'attribution', sid, 'attribution+date', f"{s['attribution']}|{s['date']}", cls='sba', attrs=f"data-in='box_{sid}'") + '</div>')
    svg = f"<svg class='strip' width='{plot_w}' height='{h:.0f}' viewBox='0 0 {plot_w} {h:.0f}'>{''.join(parts)}</svg>"
    return "<div class='stripplot'>" + svg + ''.join(html_boxes) + '</div>'

def css(H, band):
    return f"""\n    @page {{ margin: 0 }}\n    html, body {{ margin: 0; padding: 0; background: {PAPER} }}\n    body {{ font-family: 'Inter', sans-serif; color: {INK}; -webkit-font-smoothing: antialiased }}\n    #wrap {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {PAPER} }}\n    .inner {{ position: absolute; left: {PAD}px; top: {(BAND_EDGE + 40 if band else 48)}px; width: {W - 2 * PAD}px }}\n    .kick {{ font: 700 26px/1.2 'Inter'; letter-spacing: 3px; color: {MUTED}; text-transform: uppercase }}\n    h1 {{ font: 800 58px/1.12 'Inter'; margin: 12px 0 0; letter-spacing: -0.5px }}\n    h1 .num {{ color: {COL['reported_held']} }} h1 .numb {{ color: {COL['set']} }}\n    .sub {{ font: 400 29px/1.38 'Inter'; color: #4a463f; margin-top: 8px; max-width: 2200px }}\n    .wider {{ font: 600 31px/1.3 'Inter'; color: #2b2925; margin-top: 10px }}\n    .legend {{ display: flex; flex-wrap: wrap; gap: 8px 34px; margin: 12px 0 0; font: 500 24px/1.2 'Inter';\n               color: #3b3832; align-items: center }}\n    .legend .li {{ display: flex; align-items: center; gap: 9px }}\n    .stripwrap {{ margin-top: 18px; border-top: 2px solid {INK}; padding-top: 12px }}\n    .striplab {{ font: 600 23px/1.2 'Inter'; color: #3b3832; margin-bottom: 6px }}\n    .stripplot {{ position: relative }} .strip {{ display: block }}\n    .sbox {{ position: absolute; background: {INK}; border-radius: 6px; padding: 12px 22px 14px; box-sizing: border-box }}\n    .sbw {{ display: block; font: italic 400 29px/1.3 'Noto Serif', serif; color: #fff }}\n    .sba {{ display: block; font: 600 22px/1.3 'Inter'; color: #e9e4da; margin-top: 6px }}\n    .period {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 4px;\n               border-top: 2px solid {INK}; padding-top: 12px }}\n    .period .pl1 {{ font: 800 38px/1.1 'Inter' }} .period .pl2 {{ font: 600 26px/1.1 'Inter'; color: {MUTED} }}\n    .cols {{ display: grid; grid-template-columns: {COL_W}px {COL_W}px; column-gap: {COL_GAP}px; margin-top: 12px }}\n    .ev {{ display: grid; grid-template-columns: {z(62)}px {z(DATE_W)}px {z(30)}px {z(100)}px 1fr auto auto;\n           align-items: center; height: {row_h()}px; column-gap: 8px; font-size: {z(FONT)}px; line-height: 1 }}\n    .ev:nth-child(odd) {{ background: {ROWBG} }}{day_css()}\n    .no {{ justify-self: start; background: {INK}; color: #fff; font: 700 {z(19)}px/1 'Inter';\n           border-radius: {z(15)}px; padding: {z(5)}px 0; width: {z(56)}px; text-align: center }}\n    .dtw {{ white-space: nowrap; overflow: hidden }}\n    .dt {{ font: 600 {z(21)}px/1 'Inter'; color: {MUTED} }}\n    .db {{ font: 500 {z(16)}px/1 'Inter'; color: {MUTED}; margin-left: 6px }}\n    .mk {{ display: block }}\n    .kd {{ font-weight: 700 }}\n    .who {{ white-space: nowrap; overflow: hidden; min-width: 0 }}\n    .pl {{ font-style: italic; color: #4a463f; margin-right: 12px }}\n    .lkg {{ vertical-align: middle; margin-right: 5px }}\n    .lk {{ color: {INK}; font: 600 {z(18)}px/1 'Inter'; margin-right: 12px }}\n    .pp {{ color: {INK} }} .more {{ color: {MUTED}; font-size: {z(20)}px; margin: 0 12px 0 9px }}\n    .sw {{ font: 700 {z(19)}px/1 'Inter'; padding: {z(5)}px {z(9)}px; border-radius: 5px; white-space: nowrap }}\n    .s-reported_held {{ background: {TINT['reported_held']}; color: #7d1f18 }}\n    .s-set {{ background: {TINT['set']}; color: #1d4580 }}\n    .s-proposed {{ background: {TINT['proposed']}; color: #1d4580; box-shadow: inset 0 0 0 2px #9db7dd }}\n    .s-called_off {{ background: {TINT['called_off']}; color: #555049; text-decoration: line-through }}\n    .dc {{ font: 600 {z(20)}px/1 'Inter'; color: {MUTED}; width: {z(78)}px; text-align: right; padding-right: 6px }}\n    .stm {{ background: {INK}; color: #fff; border-radius: 6px; padding: 5px 14px; margin: 0;\n            display: grid; grid-template-columns: 170px 210px 1fr; row-gap: 3px; column-gap: 10px;\n            height: {2 * row_h() - 2}px; box-sizing: border-box; align-content: center; overflow: hidden }}\n    .sdt, .slab {{ font: 700 {z(21)}px/1.1 'Inter'; color: #e9e4da }}\n    .sat {{ font: 600 {z(21)}px/1.1 'Inter'; color: #e9e4da; white-space: nowrap; overflow: hidden }}\n    .sqw {{ grid-column: 1 / span 3; white-space: nowrap; overflow: hidden }}\n    .sq {{ font: italic 400 {z(24)}px/1.25 'Noto Serif', serif }}\n    .sq::before {{ content: '"' }} .sq::after {{ content: '"' }}\n    .foot {{ position: absolute; left: {PAD}px; bottom: {(BAND_EDGE if band else 0) + 24}px; width: {W - 2 * PAD}px;\n             border-top: 1.5px solid {RULE}; padding-top: 12px; font: 400 21px/1.42 'Inter'; color: #4a463f }}\n    .foot b {{ color: {INK} }}\n    {(band_css(W, H) if band else '')}{(DAYS_CSS if DAYS else '')}{(DRAFT_CSS.format(l=-W * 0.25, w=W * 1.5, t=H / 2 - 420) if DRAFT else '')}{(STAND_IN_CSS.format(r=PAD, t=BAND_EDGE + 30) if STAND_IN else '')}{(R14_CSS.format(r=PAD, t=18, tag=z(16), small=z(21), rh=row_h(), bh=z(26), bh2=z(24)) if STAGE14 or STAGE15 else '')}{(R15_CSS.format(rh=row_h(), bh=z(26), pf=z(22), pp=z(20), muted=MUTED) if FORM15 else '')}{(R15_BAND_CSS.format(r=PAD, t=82) if STAGE15 and STAND_IN else '')}{(R15_TOP_CSS.format(t=150) if STAGE15 else '')}\n    """

def old_title_lines(P, h, meta, counts, unit, yf, yl, cid, mid):
    t = P.el('span', 'title.lead', UNIT_LEAD[unit] + ', ', 'fixed', mid('unit'), 'value', unit) + P.el('span', 'title.y0', str(yf), 'number', '-', 'min(event year)', str(yf)) + P.el('span', 'title.to', ' to ', 'fixed') + P.el('span', 'title.y1', str(yl), 'number', '-', 'max(event year)', str(yl)) + P.el('span', 'title.p1', ': at least ', 'fixed') + P.el('span', 'title.set', fmt_int(counts['set_epstein']['value']), 'number', cid('set_epstein'), 'value', counts['set_epstein']['value'], cls='numb') + P.el('span', 'title.p2', ' set, at least ', 'fixed') + P.el('span', 'title.held', fmt_int(counts['shown_held_epstein']['value']), 'number', cid('shown_held_epstein'), 'value', counts['shown_held_epstein']['value'], cls='num') + P.el('span', 'title.p3', ' shown held', 'fixed')
    h.append(f"<div class='lead'>{t}</div>" if DAYS else f'<h1>{t}</h1>')
    w = P.el('span', 'wider.p1', UNIT_WIDER[unit], 'fixed', mid('unit'), 'value', unit) + P.el('span', 'wider.set', fmt_int(counts['set']['value']), 'number', cid('set'), 'value', counts['set']['value']) + P.el('span', 'wider.p2', ' set, at least ', 'fixed') + P.el('span', 'wider.held', fmt_int(counts['shown_held']['value']), 'number', cid('shown_held'), 'value', counts['shown_held']['value']) + P.el('span', 'wider.p3', ' shown held.', 'fixed')
    h.append(f"<div class='wider'>{w}</div>")

def header_html(P, meta, counts, events, i, k):
    unit = meta['unit']['value']
    years = [int(e['date'][:4]) for e in events if e['date_precision'] != 'none']
    yf, yl = (min(years), max(years))
    uni = UNIVERSE_TMPL.format(n=fmt_int(meta['universe_documents']['value']))
    h = [P.el('div', 'kicker', f'Bill Gates and Jeffrey Epstein · the days in the released pages · {i} of {k}' if STAGE15 else f'Bill Gates and Jeffrey Epstein · every meeting by date · {i} of {k}', 'fixed', '-', 'script+image', f'{i} of {k}', cls='kick')]
    cid = lambda key: counts[key]['mark_id']
    mid = lambda key: meta[key]['mark_id']
    if FORM15:
        dd = lambda e, k: (e, DAYS12[k][1], DAYS12[k][0])
        srcs = {'dt': dd('days.dt', 'different_days_of_thing'), 'dte': dd('days.dte', 'different_days_of_thing_epstein_party')}
        h.append("<h1 class='days'>" + split_fill(P, HEADLINE_R15, srcs, 'days') + '</h1>')
    elif STAGE14:
        dn, dmid, dcol = DAYS['different_days']
        a, c = PROOF_HEADLINE_R14.split('{d}')
        h.append("<h1 class='days'>" + P.el('span', 'days.p1', a, 'fixed') + P.el('span', 'days.n', fmt_int(dn), 'number', dmid, dcol, dn, cls='num') + P.el('span', 'days.p2', c, 'fixed') + '</h1>')
    elif DAYS and (not FORM15):
        a, rest = DAYS_HEADLINE_R13.split('{d}') if R12 else DAYS_HEADLINE.split('{n}')
        b, c = rest.split('{dp}' if R12 else '{m}')
        (dn, dmid, dcol), (en, emid, ecol) = (DAYS['different_days'], DAYS['different_days_epstein'])
        d = P.el('span', 'days.p1', a, 'fixed') + P.el('span', 'days.n', fmt_int(dn), 'number', dmid, dcol, dn, cls='num') + P.el('span', 'days.p2', b, 'fixed') + P.el('span', 'days.m', fmt_int(en), 'number', emid, ecol, en, cls='num') + P.el('span', 'days.p3', c, 'fixed')
        h.append(f"<h1 class='days'>{d}</h1>")
    if R12:
        h.append("<div class='lead'>" + r12_lines(P, counts) + '</div>')
    if FORM15:
        dd = lambda e, k: (e, DAYS12[k][1], DAYS12[k][0])
        srcs = {'dm': dd('msg.dm', 'different_days_of_message_only'), 'dme': dd('msg.dme', 'different_days_of_message_only_epstein_party')}
        h.append("<div class='lead msgline'>" + split_fill(P, second_line_r15(), srcs, 'msg') + '</div>')
    if STAGE14 in ('A', 'B'):
        d1 = sum((1 for v in SPLIT.values() if v['kind'] == 'page_day'))
        d2 = sum((1 for v in SPLIT.values() if v['kind'] == 'message_only'))
        srcs = {'d1': ('split.d1', '-', d1), 'd2': ('split.d2', '-', d2)}
        h.append("<div class='splitbox'>" + split_fill(P, SPLIT_LINE_R14, srcs, 'split', lambda k: '') + '</div>')
    t_old = not R12
    if t_old:
        old_title_lines(P, h, meta, counts, unit, yf, yl, cid, mid)
    if R12:
        s = P.el('span', 'sub.p1', 'Counted in ' + uni + '. ', 'fixed', mid('universe_documents'), 'value', meta['universe_documents']['value']) + P.el('span', 'sub.state', STATE_WORDING[meta['state']['value']], 'state', mid('state'), 'value', meta['state']['value'])
    else:
        s = P.el('span', 'sub.p1', 'Counted in ' + uni + '. Also at least ', 'fixed', mid('universe_documents'), 'value', meta['universe_documents']['value']) + P.el('span', 'sub.proposed', fmt_int(counts['proposed']['value']), 'number', cid('proposed'), 'value', counts['proposed']['value']) + P.el('span', 'sub.p2', ' proposed and at least ', 'fixed') + P.el('span', 'sub.calledoff', fmt_int(counts['called_off']['value']), 'number', cid('called_off'), 'value', counts['called_off']['value']) + P.el('span', 'sub.p3', ' called off. ', 'fixed') + P.el('span', 'sub.state', STATE_WORDING[meta['state']['value']], 'state', mid('state'), 'value', meta['state']['value'])
    nmo = sum((1 for e in events if e['date_precision'] in ('month', 'year')))
    if DAYS and nmo:
        a, b = MONTH_ONLY_DAYS.split('{n}')
        s += ' ' + P.el('span', 'sub.mo.p1', a, 'fixed') + P.el('span', 'sub.monthonly', fmt_int(nmo), 'number', '-', 'date_precision (drawn rows dated to a month or a year, counted)', nmo) + P.el('span', 'sub.mo.p2', b, 'fixed')
    h.append(f"<div class='sub'>{s}</div>")
    lg = []
    for st, words in LEGEND:
        lg.append(f"<span class='li'><svg width='24' height='24' viewBox='0 0 24 24'>{mark_svg(st, 20, 12, 12)}</svg>" + P.el('span', f'legend.{st}', words, 'legend') + '</span>')
    lg2 = []
    for party, words in PARTY_LEGEND_R13 if R12 else PARTY_LEGEND:
        lg2.append(f"<span class='li'><svg width='24' height='24' viewBox='0 0 24 24'>{mark_svg('set', 20, 12, 12, '', party)}</svg>" + P.el('span', f'legend.party.{party}', words, 'legend') + '</span>')
    lg2.append("<span class='li'>" + P.el('span', 'legend.italic', 'italic: place as printed; full names only, first names counted', 'legend') + '</span>')
    h.append(f"<div class='legend'>{''.join(lg)}</div><div class='legend'>{''.join(lg2)}</div>")
    return ''.join(h)

def split_fill(P, tmpl, srcs, pfx, numcls=lambda k: 'num'):
    out, rest, j = ([], tmpl, 0)
    while '{' in rest:
        a, b = rest.split('{', 1)
        key, rest = b.split('}', 1)
        eid, mid_, v = srcs[key]
        out.append(P.el('span', f'{pfx}.p{j}', a, 'fixed'))
        out.append(P.el('span', eid, fmt_int(v), 'number', mid_, 'value', v, cls=numcls(key)))
        j += 1
    out.append(P.el('span', f'{pfx}.p{j}', rest, 'fixed'))
    return ''.join(out)

def r12_lines(P, counts):
    kh, khe = held_keys_r15() if FORM15 else ('different_days_reported_held', 'different_days_reported_held_with_epstein')
    vals = {'h': DAYS12[kh], 'he': DAYS12[khe]}
    srcs = {'h': ('held.h',) + vals['h'][::-1], 'he': ('held.he',) + vals['he'][::-1]}
    return split_fill(P, HELD_LINE_R13, srcs, 'held')

def foot_groups_html(P, counts):
    srcs = {k: (eid, counts[key]['mark_id'], int(counts[key]['value'])) for k, eid, key in (('s', 'grp.set', 'set'), ('sh', 'grp.held', 'shown_held'), ('se', 'grp.se', 'set_epstein'), ('she', 'grp.she', 'shown_held_epstein'), ('p', 'grp.proposed', 'proposed'), ('c', 'grp.calledoff', 'called_off'))}
    return '<br>' + split_fill(P, FOOT_GROUPS_R13, srcs, 'foot.grp', lambda k: '')

def foot_html(P, meta, counts, sts, events):
    unit = meta['unit']['value']
    lines = [P.el('b', 'foot.floor', FLOOR_LINE, 'fixed'), ' ' + P.el('span', 'foot.unit', UNIT_FOOT_DAYS if PER_DAY else UNIT_FOOT[unit], 'fixed', meta['unit']['mark_id'], 'value', unit)]
    nnp = int(counts['gates_not_party_not_drawn']['value'])
    if nnp:
        a, b = NOT_PARTY_FOOT[unit].split('{n}')
        lines.append(' ' + P.el('span', 'foot.notparty', fmt_int(nnp), 'number', counts['gates_not_party_not_drawn']['mark_id'], 'value', nnp) + P.el('span', 'foot.np.p2', b, 'fixed'))
    if any(links_among(events).values()):
        lines.append(' ' + P.el('span', 'foot.link', LINK_FOOT_R12 if R12 else LINK_FOOT_DAYS if PER_DAY else LINK_FOOT, 'fixed', meta['groups_counted']['mark_id'], 'value', meta['groups_counted']['value']))
    if 'first_name_only_not_drawn' in counts and int(counts['first_name_only_not_drawn']['value']):
        n = int(counts['first_name_only_not_drawn']['value'])
        m = int(counts['first_name_only_epstein_not_drawn']['value'])
        a, rest = FNO_FOOT[unit].split('{n}')
        b, c = rest.split('{m}')
        lines.append(' ' + (P.el('span', 'foot.fno.p1', a, 'fixed') if a else '') + P.el('span', 'foot.fno', fmt_int(n), 'number', counts['first_name_only_not_drawn']['mark_id'], 'value', n) + P.el('span', 'foot.fno.p2', b, 'fixed') + P.el('span', 'foot.fnoe', fmt_int(m), 'number', counts['first_name_only_epstein_not_drawn']['mark_id'], 'value', m) + P.el('span', 'foot.fno.p3', c, 'fixed'))
    nund = int(counts['undated_not_drawn']['value'])
    if nund:
        a, b = UNDATED_FOOT[unit].split('{n}')
        lines.append(' ' + (P.el('span', 'foot.und.p1', a, 'fixed') if a else '') + P.el('span', 'foot.undated', fmt_int(nund), 'number', counts['undated_not_drawn']['mark_id'], 'value', nund) + P.el('span', 'foot.und.p2', b, 'fixed'))
    myo = counts.get('month_or_year_only_not_drawn')
    if myo and myo['value'] and int(myo['value']):
        n = int(myo['value'])
        a, b = MYO_FOOT[unit].split('{n}')
        lines.append(' ' + (P.el('span', 'foot.myo.p1', a, 'fixed') if a else '') + P.el('span', 'foot.myo', fmt_int(n), 'number', myo['mark_id'], 'value', n) + P.el('span', 'foot.myo.p2', b, 'fixed'))
    nun = sum((1 for e in events if e.get('reported_by_not_named')))
    if nun and (not (ANSWERS16 and FORM15 == 'B')):
        a, b = UNNAMED_FOOT[unit].split('{n}')
        lines.append(' ' + (P.el('span', 'foot.unnamed.p1', a, 'fixed') if a else '') + P.el('span', 'foot.unnamed', fmt_int(nun), 'number', '-', 'reported_by_not_named (drawn rows with it filled, counted)', nun) + P.el('span', 'foot.unnamed.p2', b, 'fixed'))
    if R12:
        lines.append(foot_groups_html(P, counts))
    lines.append('<br>' + P.el('span', 'foot.dates', 'A date is the date the page gives, at the precision it prints (day, month or year). Names and places as the pages print them; nothing under a redaction bar is drawn.', 'fixed'))
    if DOC_TAG_ANY if ANSWERS16 else any((e['date_basis'] == 'document_date' for e in events)):
        lines.append(' ' + P.el('span', 'foot.docdated', DOCDATED_FOOT, 'fixed'))
    if any((e['date_basis'] == 'derived' for e in events)):
        lines.append(' ' + P.el('span', 'foot.derived', "'rel.': the page gives the day relative to its own date.", 'fixed'))
    src = '; '.join((f"{s['outlet']}, {fmt_date(s['date'], 'day')}" for s in sts))
    if sts:
        lines.append('<br>' + P.el('span', 'foot.src', 'Sources: U.S. Justice Department, Epstein releases (document numbers in the table). Public statements: ' + src + ' (saved pages).', 'sources', '-', 'statements.outlet+date', src))
    else:
        lines.append('<br>' + P.el('span', 'foot.src', 'Sources: U.S. Justice Department, Epstein releases (document numbers in the table).', 'sources', '-', 'script'))
    return "<div class='foot'>" + ''.join(lines) + '</div>'

def col_split(img_events, n_sts):
    units = [1] * len(img_events) + [2] * n_sts
    half = math.ceil(sum(units) / 2)
    used, j = (0, 0)
    while j < len(units) and used + units[j] <= half:
        used += units[j]
        j += 1
    while 0 < j <= len(img_events) and img_events[j - 1].get('heading'):
        j -= 1
    return (j, sum(units[:j]), sum(units[j:]))

def build_page(i, k, img_events, events, sts_img, sts, meta, counts, band, budgets, y0, y1, H, prev_last=None, next_first=None):
    P = Page(i)
    body = [header_html(P, meta, counts, events, i, k)]
    img_marks = [e for d in img_events for e in d['_events']] if PER_DAY else img_events
    kinds_here = [k for k in ('page_day', 'message_only', 'month') if any((d.get('day_kind') == k and (not d.get('heading')) for d in img_events))] if FORM15 == 'B' else []
    shade = len(kinds_here) <= 1
    svg = strip_svg(P, events, sts, img_marks, y0, y1, shade)
    lab = ('Each dot on the strip is one mark in its month; each row below is one day (or one mark dated only to a month), its dots side by side.' + (' The shaded span is this image.' if shade else '') if FORM15 == 'B' else 'Each dot on the strip is one mark in its month; each row below is one day (or one mark dated only to a month), its dots side by side; the shaded span is this image.' if PER_DAY else 'Every row below is one mark in its month; the shaded span is this image.') + (" Gates's public statements stand on the same time axis." if sts else '')
    body.append("<div class='stripwrap'>" + P.el('div', 'strip.label', lab, 'fixed', cls='striplab') + svg + '</div>')
    real = [d for d in img_events if not d.get('heading')]
    first, last = (int(real[0]['seq']), int(real[-1]['seq']))
    plab = period_label(img_events, prev_last, next_first)
    if STAGE14 == 'B':
        segs = []
        for kind in ('page_day', 'message_only'):
            blk = [d for d in img_events if not d.get('heading') and d.get('day_kind') == kind]
            if blk:
                segs.append(period_label(blk))
        plab = '; then '.join(segs)
    if FORM15 == 'B':
        prs = []
        for kind in kinds_here:
            blk = [d for d in img_events if not d.get('heading') and d.get('day_kind') == kind]
            a_, b_ = (int(blk[0]['seq']), int(blk[-1]['seq']))
            prs.append("<div class='pr'><span>" + P.el('span', f'period.{kind}.kind', PERIOD_KIND_R15[kind], 'fixed', cls='pk') + P.el('span', f'period.{kind}.label', period_label(blk), 'period', '-', f'dates of the {kind} rows on this image', cls='pl1') + '</span>' + P.el('span', f'period.{kind}.nos', f'Rows {a_} to {b_} of {fmt_int(N_DAY_ROWS)}', 'number', '-', 'day rows (counted)', f'{a_}|{b_}|{N_DAY_ROWS}', cls='pl2') + '</div>')
        body.append("<div class='period r15'>" + ''.join(prs) + '</div>')
    else:
        body.append("<div class='period'>" + P.el('span', 'period.label', plab, 'period', '-', 'dates of rows on this image', cls='pl1') + (P.el('span', 'period.nos', f'Rows {first} to {last} of {fmt_int(N_DAY_ROWS)}', 'number', '-', 'day rows (counted)', f'{first}|{last}|{N_DAY_ROWS}', cls='pl2') if PER_DAY else P.el('span', 'period.nos', f"Nos. {first} to {last} of {fmt_int(meta['events_drawn']['value'])}", 'number', meta['events_drawn']['mark_id'], 'seq range+value', f"{first}|{last}|{meta['events_drawn']['value']}", cls='pl2')) + '</div>')
    seq_of = {e['mark_id']: int(e['seq']) for e in events}
    links = links_among(events)
    items = [day_row_html(P, e, budgets.get(e['mark_id'], budgets['_default'])) if PER_DAY else row_html(P, e, budgets.get(e['mark_id'], budgets['_default']), seq_of, links) for e in img_events]
    items += [statement_row(P, s) for s in sts_img]
    j = col_split(img_events, len(sts_img))[0]
    col1 = items[:j]
    body.append(f"<div class='cols'><div>{''.join(col1)}</div><div>{''.join(items[j:])}</div></div>")
    doc = "<!DOCTYPE html><html><head><meta charset='utf-8'><title>form b</title><style>" + css(H, band) + "</style></head><body><div id='wrap'><div class='inner'>" + ''.join(body) + '</div>' + foot_html(P, meta, counts, sts, events) + (band_html(FIXTURE) if band else '') + (draft_band_html() if DRAFT else '') + (f"<div class='band cand'><span data-eid='band.cand'>{esc(PROOF_BAND_TEXT)}</span></div>" if STAGE14 else '') + (f"<div class='band cand'><span data-eid='band.cand'>{esc(PROOF_BAND_TEXT_R15)}</span></div>" if STAGE15 and (not ENTRY) else '') + (f"<div class='band standin r15'><span data-eid='band.standin'>{esc(STAND_IN_TEXT_R15)}</span></div>" if STAGE15 and STAND_IN else '') + '</div></body></html>'
    if band and FIXTURE:
        P.elements.append({'image': i, 'eid': 'band.fixture', 'kind': 'band', 'text': FIXTURE_BAND_TEXT, 'mark_id': '-', 'source_column': 'script', 'source_value': 'FIXTURE_BAND_TEXT'})
    if DRAFT:
        P.elements.append({'image': i, 'eid': 'band.draft', 'kind': 'band', 'text': DRAFT_BAND_TEXT, 'mark_id': '-', 'source_column': 'script', 'source_value': 'DRAFT_BAND_TEXT'})
    if STAND_IN:
        P.elements.append({'image': i, 'eid': 'band.standin', 'kind': 'band', 'text': STAND_IN_TEXT_R15 if STAGE15 else STAND_IN_TEXT, 'mark_id': '-', 'source_column': 'script', 'source_value': 'STAND_IN_TEXT_R15' if STAGE15 else 'STAND_IN_TEXT'})
    if STAGE14:
        P.elements.append({'image': i, 'eid': 'band.cand', 'kind': 'band', 'text': PROOF_BAND_TEXT, 'mark_id': '-', 'source_column': 'script', 'source_value': 'PROOF_BAND_TEXT'})
    if STAGE15 and (not ENTRY):
        P.elements.append({'image': i, 'eid': 'band.cand', 'kind': 'band', 'text': PROOF_BAND_TEXT_R15, 'mark_id': '-', 'source_column': 'script', 'source_value': 'PROOF_BAND_TEXT_R15'})
    if band:
        P.elements += [{'image': i, 'eid': f'band.{x}', 'kind': 'band', 'text': BAND_TEXT, 'mark_id': '-', 'source_column': 'script', 'source_value': 'BAND_TEXT'} for x in ('diag', 'top', 'bottom')]
    return (doc, P.elements)

def parse_args(argv):
    a = {'--figure': None, '--statements': None, '--out': None, '--elements': None, '--no-band': False, '--no-render': False, '--max-images': '4', '--row-scale': '1', '--draft-first-set': False, '--rows-per-day': False, '--rows-per-event': False, '--stand-in': False, '--days': None, '--stage14': None, '--stage15': None, '--real-set-wordings': False, '--no-kind-word': '', '--final-wordings': False, '--entry': False}
    i = 1
    while i < len(argv):
        k = argv[i]
        if k == '--layout':
            k = '--stage15'
            argv = argv[:i] + [k] + argv[i + 1:]
        if k in ('--no-band', '--no-render', '--draft-first-set', '--rows-per-day', '--rows-per-event', '--stand-in', '--real-set-wordings', '--final-wordings', '--entry'):
            a[k] = True
            i += 1
        elif k in a and i + 1 < len(argv):
            a[k] = argv[i + 1]
            i += 2
        else:
            raise SystemExit(f'unknown or incomplete argument {k!r}; read the docstring of build_b.py')
    for k in ('--figure', '--statements', '--out'):
        if not a[k]:
            raise SystemExit(f'missing {k}')
    return a

def plan(events, sts, cap, kmax):
    st_units = 2 * len(sts)
    k = max(1, math.ceil((len(events) + st_units) / cap))
    groups = None
    while groups is None:
        groups = split_periods(events, cap, k, st_units)
        if groups is None:
            k += 1
    sts_by = {gi: [] for gi in range(len(groups))}
    for s in sts:
        mi, placed = (month_index(s['date']), False)
        for gi, g in enumerate(groups):
            ms = [month_index(e['date']) for e in g if e['date_precision'] in ('day', 'month')]
            if ms and min(ms) <= mi <= max(ms):
                sts_by[gi].append(s)
                placed = True
                break
        if not placed:
            sts_by[len(groups) - 1].append(s)
    over = [gi for gi, g in enumerate(groups) if len(g) + 2 * len(sts_by[gi]) > cap]
    if over:
        return plan(events, sts, cap - 2, kmax)
    return (groups, sts_by)

def r14_tag():
    if STAGE15 and ENTRY:
        return {'B': 'days_formB', 'events': 'per_event_list'}[STAGE15]
    if STAGE15:
        return ((REAL_PREFIX_16 if ANSWERS16 else REAL_PREFIX) if ANSWERS else '') + (STAND_IN_PREFIX if STAND_IN else '') + {'B': 'days_formB', 'B_party': 'days_formB_with_party_lines', 'events': 'per_event_list'}[STAGE15]
    return {'base': 'days', 'A': 'days_formA', 'B': 'days_formB', 'events': 'per_event_list'}[STAGE14]

def file_prefix():
    return ENTRY_NAME if ENTRY else PROOF_PREFIX

def write_pages(out, prefix, groups, sts_by, events, sts, meta, counts, band, budgets, y0, y1, H):
    k = len(groups)
    pages, elements = ([], [])
    for gi, g in enumerate(groups):
        doc, els = build_page(gi + 1, k, g, events, sts_by[gi], sts, meta, counts, band, budgets, y0, y1, H, groups[gi - 1][-1] if gi > 0 else None, groups[gi + 1][0] if gi + 1 < k else None)
        hp = out / (f'{file_prefix()}{r14_tag()}__{gi + 1}of{k}.html' if STAGE14 or STAGE15 else f"{prefix}b_{('days_' if PER_DAY else '')}{gi + 1}of{k}.html")
        hp.write_text(doc, encoding='utf-8')
        pages.append(hp)
        elements += els
    return (pages, elements)

def main(argv):
    global DRAFT, PER_DAY, DAYS, STAND_IN, STAGE14, STAGE15, FORM15, HELD_IN_SECOND, ANSWERS, FLOOR_LINE
    global UNIT_FOOT_DAYS, ANSWERS16, ENTRY, LEGEND, PARTY_LEGEND_R13, LINK_FOOT_R12, DOCDATED_FOOT
    try:
        a = parse_args(argv)
        rows, st_rows, meta, counts, events, sts = load(a['--figure'], a['--statements'], a['--days'])
    except SystemExit as e:
        print(f'build_b: {e}')
        return 2
    DRAFT, STAND_IN = (a['--draft-first-set'], a['--stand-in'])
    STAGE14 = a['--stage14']
    STAGE15 = a['--stage15']
    marker = (Path(a['--figure']).parent / STAND_IN_MARKER).is_file()
    if STAGE15 is not None:
        if a['--entry']:
            a['--real-set-wordings'] = a['--final-wordings'] = True
        if a['--final-wordings'] and (not a['--real-set-wordings']):
            print('build_b: REFUSED: --final-wordings stands on --real-set-wordings; nothing written')
            return 2
        if a['--final-wordings']:
            ANSWERS16, ENTRY = (True, a['--entry'])
            R = {k: v[1] for k, v in RULED_ruling1.items()}
            LEGEND = [(st, R.get(f'legend.{st}', w)) for st, w in LEGEND]
            PARTY_LEGEND_R13 = [(pt, R[f'legend.party.{pt}']) for pt, w in PARTY_LEGEND_R13]
            LINK_FOOT_R12, DOCDATED_FOOT = (R['foot.link'], R['foot.docdated'])
            FNO_FOOT['events'] = FNO_FOOT['fact_groups'] = R['foot.fno']
        if a['--real-set-wordings']:
            ANSWERS = True
            FLOOR_LINE, UNIT_FOOT_DAYS = (FLOOR_LINE_ruling20, UNIT_FOOT_DAYS_ruling20)
            UNIT_FOOT['events'], NOT_PARTY_FOOT['events'] = (UNIT_FOOT_EVENTS_ruling20, NOT_PARTY_FOOT_ruling20)
            NO_KIND.update((x for x in a['--no-kind-word'].split(',') if x))
        if STAGE15 == 'B_party' and ANSWERS16:
            print('build_b: REFUSED: --stage15 B_party: the owner dropped the variant (ruling1 d); nothing written')
            return 2
        if STAGE15 == 'B_party' and (not ANSWERS):
            print("build_b: REFUSED: --stage15 B_party is overtaken by the owner's ruling23 (the party counts stand in the ruled lines of the main proof); nothing written")
            return 2
        if STAGE15 not in ('B', 'events', 'B_party') or not R15 or STAGE14 or DRAFT or STAND_IN or a['--no-band'] or a['--rows-per-day'] or a['--rows-per-event']:
            print('build_b: REFUSED: --stage15 B|B_party|events draws a proof on a table carrying day_is, never with --no-band, --stage14, --draft-first-set, --stand-in, --rows-per-day or --rows-per-event; nothing written')
            return 2
        STAND_IN = marker
        if ENTRY and STAND_IN:
            print('build_b: REFUSED: --entry on a layout stand-in; nothing written')
            return 2
    elif a['--entry'] or a['--final-wordings']:
        print('build_b: REFUSED: --entry and --final-wordings need --layout (--stage15) B or events; nothing written')
        return 2
    if R15:
        FORM15 = 'events' if STAGE15 == 'events' or a['--rows-per-event'] else 'B'
        sd = split_day_counts([e for e in events if e['date_precision'] == 'day'])
        DAYKIND.clear()
        DAYKIND.update({d: 'page_day' for d in sd['different_days_of_thing']})
        DAYKIND.update({d: 'message_only' for d in sd['different_days_of_message_only']})
        dm_ = [e for e in events if e['date_precision'] == 'day']
        HELD_IN_SECOND = any((e['status'] == 'reported_held' and DAYKIND.get(e['date']) == 'message_only' for e in dm_))
        why = r15_words_refusal(sd, dm_, 'different_days_reported_held_of_thing' in DAYS12)
        if why:
            print(f'build_b: REFUSED: {why}; nothing written')
            return 2
    if STAGE14 is not None:
        if STAGE14 not in ('base', 'A', 'B', 'events') or not R12 or DRAFT or STAND_IN or a['--no-band'] or a['--rows-per-day'] or a['--rows-per-event']:
            print('build_b: REFUSED: --stage14 base|A|B|events draws a proof on a stage-12 table, never with --no-band, --draft-first-set, --stand-in, --rows-per-day or --rows-per-event; nothing written')
            return 2
        import split_stand_in
        SPLIT.clear()
        SPLIT.update(split_stand_in.split_days(rows))
    if a['--rows-per-day'] and a['--rows-per-event']:
        print('build_b: --rows-per-day and --rows-per-event together')
        return 2
    PER_DAY = not a['--rows-per-event'] if R12 else a['--rows-per-day']
    if STAGE14 == 'events' or STAGE15 == 'events':
        PER_DAY = False
    if PER_DAY and (not DRAFT) and (not R12):
        print('build_b: --rows-per-day is a proposal drawn only in the first-set draft mode (--draft-first-set) on a table of the old contract')
        return 2
    if (marker != STAND_IN or (STAND_IN and (not DRAFT))) and (not STAGE15):
        print(f'build_b: REFUSED: a layout stand-in is drawn only with --draft-first-set --stand-in, and --stand-in only on a stand-in (its folder holds {STAND_IN_MARKER}); nothing written')
        return 2
    if DRAFT and a['--no-band']:
        print('build_b: REFUSED: --no-band with --draft-first-set; a draft always carries its bands; nothing written')
        return 3
    el_name = Path(a['--elements']).name if a['--elements'] else ''
    if DRAFT and el_name in ('elements_b.tsv', ''):
        print("build_b: REFUSED: a draft needs its own --elements name (elements_b.tsv is a final build's); nothing written")
        return 2
    bare = [e['mark_id'] for e in events if bare_first_name(e['reported_by'])]
    if bare and a['--no-band']:
        print(f'build_b: REFUSED: {len(bare)} drawn rows give reported_by as a bare first name or initial (first {bare[0]}); the contract has reported_by_not_named first_name_only for them; nothing written')
        return 2
    dc = day_counts(events)
    if R12:
        DAYS = {'different_days': DAYS12['different_days'] + ('value',), 'different_days_epstein': DAYS12['different_days_epstein_party'] + ('value',)}
    elif 'different_days' in meta:
        DAYS = {k: (int(meta[k]['value']), meta[k]['mark_id'], 'value') for k in DAYS_META if k in meta}
    elif DRAFT:
        DAYS = {k: (len(dc[k]), '-', 'draft count: different dates of the drawn day-dated marks' + (' with epstein_party yes' if k.endswith('epstein') else ' with status reported_held' if k.endswith('held') else '')) for k in DAYS_META}
    else:
        DAYS = {}
    checked = all_checked(rows, st_rows)
    if a['--no-band'] and (not checked):
        bad = sum((1 for r in rows + st_rows if r.get('row_status') != 'checked'))
        print(f"build_b: REFUSED: --no-band asked, but {bad} input rows are not 'checked'; nothing written")
        return 3
    if a['--no-band'] and (not DAYS) and (meta['unit']['value'] == 'events'):
        print('build_b: REFUSED: the headline unit is days (the owner, ruling26), and the table has no meta row different_days; nothing written')
        return 2
    first_set = not DAYS and checked and (meta['unit']['value'] == 'events') and (meta['state']['value'] == 'checked') and (not any(('reported_by_not_named' in r for r in rows))) and ('month_or_year_only_not_drawn' not in counts)
    if not DRAFT and first_set:
        print('build_b: REFUSED: every row is checked and the unit is events, but the table has no meta row different_days (the headline unit is days, the owner, ruling26); draw it only with --draft-first-set; nothing written')
        return 2
    if a['--no-band'] and checked and (not R15):
        print('build_b: REFUSED: --no-band asked, but the table carries no day_is (a table of the stage-13 contract or older); a final build needs the stage-15 contract: day_is and the split count rows (CONTRACT_b.md); nothing written')
        return 2
    if a['--no-band'] and (not R12):
        print(f'build_b: REFUSED: --no-band asked, but the table is of the old contract (no status_with_epstein, no {DAYS_FILE}); a final build needs the stage-12 contract (CONTRACT_b.md); nothing written')
        return 2
    band = not (a['--no-band'] and checked)
    if STAGE14 or STAGE15:
        if not checked:
            print('build_b: REFUSED: --stage14 needs every row checked; nothing written')
            return 3
        band = False
    global FIXTURE
    FIXTURE = has_fixture_rows(rows, st_rows)
    prefix = (DRAFT_PREFIX + (STAND_IN_PREFIX if STAND_IN else '') if DRAFT else PREFIX) if band else ''
    if STAGE15:
        prefix = ''
    out = Path(a['--out'])
    out.mkdir(parents=True, exist_ok=True)
    kmax = int(a['--max-images'])
    years = [int(e['date'][:4]) for e in events if e['date_precision'] != 'none']
    y0 = min(years + [int(s['date'][:4]) for s in sts])
    y1 = max(years + [int(s['date'][:4]) for s in sts])
    global S, N_DAY_ROWS
    S = 1.0
    units = day_rows(events) if PER_DAY else events
    N_DAY_ROWS = sum((1 for u in units if not u.get('heading'))) if PER_DAY else 0
    global DOC_TAG_ANY
    DOC_TAG_ANY = any((u.get('date_basis') == 'document_date' and tag_drawn(u, u['date_precision'] == 'day' and DAYKIND.get(u['date']) == 'page_day' if PER_DAY else u.get('day_is') == 'day_of_thing') for u in units if not u.get('heading')))
    budgets = {'_default': int((COL_W - 62 - DATE_W - 30 - 100 - 6 * 8 - 150 - 78) / CHAR_W)}
    if not a['--no-render'] and sts:
        cap0 = 2 * ((MAX_H - 1100) // ROW_H)
        g0, s0 = plan(units, sts, cap0, kmax)
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='build_b_pass0_'))
        pages0, _ = write_pages(tmp, prefix, g0[:1], {0: []}, events, sts, meta, counts, band, budgets, y0, y1, MAX_H + 2000)
        BOX_H.update(render(pages0[0], None, W, MAX_H + 2000, shots=False)['boxes'])
    budgets = {'_default': int((COL_W - 62 - DATE_W - 30 - 100 - 6 * 8 - 150 - 78) / CHAR_W)}
    cap = 2 * ((MAX_H - 1100) // ROW_H)
    groups, sts_by = plan(units, sts, cap, kmax)
    H = MAX_H
    import tempfile
    tmp1 = Path(tempfile.mkdtemp(prefix='build_b_pass1_'))
    for attempt in range(4):
        pages, elements = write_pages(tmp1, prefix, groups, sts_by, events, sts, meta, counts, band, budgets, y0, y1, H + 2000)
        if a['--no-render']:
            break
        infos = [render(p, None, W, H + 2000, shots=False) for p in pages]
        cols_top = max((inf['measures']['cols']['top'] for inf in infos))
        foot_h = max((inf['measures']['foot']['height'] for inf in infos))
        bottom_room = foot_h + FOOT_GAP + 24 + (BAND_EDGE if band else 0)
        rows_fit = int((MAX_H - cols_top - bottom_room) // ROW_H)
        need = max((max(col_split(g, len(sts_by[gi]))[1:]) for gi, g in enumerate(groups)))
        if need <= rows_fit:
            if a['--row-scale'] == 'auto':
                S = max(1.0, min(1.15, math.floor(rows_fit / need * 20) / 20))
            else:
                S = float(a['--row-scale'])
                if need * row_h() > MAX_H - cols_top - bottom_room:
                    print(f'build_b: --row-scale {S} does not fit {need} rows a column')
                    return 4
            H = int(cols_top + need * row_h() + bottom_room + 8)
            break
        groups, sts_by = plan(units, sts, 2 * rows_fit, kmax)
        print(f'build_b: pass {attempt + 1}: {rows_fit} rows fit a column; re-split into {len(groups)} images')
    k = len(groups)
    if k > kmax:
        print(f'build_b: WARNING: {len(units)} rows need {k} images at this row size (more than {kmax}): two posts')
    default_budget = int((COL_W - z(62) - z(day_date_w()) - z(DAY_MARKS_W) - 5 * 8 - z(DAY_DOCS_W_R12 if R12 else 90)) / (CHAR_W * S)) if PER_DAY else int((COL_W - z(62) - z(DATE_W) - z(30) - z(100) - 6 * 8 - z(150) - z(78)) / (CHAR_W * S))
    budgets = {'_default': default_budget}
    infos = []
    for attempt in range(9):
        pages, elements = write_pages(out, prefix, groups, sts_by, events, sts, meta, counts, band, budgets, y0, y1, H)
        if a['--no-render']:
            break
        infos = [render(p, None, W, H, shots=False) for p in pages]
        over = sorted({m for inf in infos for m in inf['overflow_rows']})
        row_ids = {e['mark_id'] for e in units}
        if not over or all((m.startswith('tall:') or m not in row_ids or m.endswith('.date') for m in over)):
            break
        for mid in over:
            if mid in row_ids:
                b0 = budgets.get(mid, default_budget)
                budgets[mid] = max(0, int(b0 * 0.85) - 1) if b0 > 0 and attempt < 4 else max(0, int(b0 * 0.6) - 2) if b0 > 0 else COLLAPSE_SHORT if b0 > COLLAPSE_SHORT else LINK_SHORT
        print(f'build_b: fit {attempt + 1}: {len(over)} rows too wide; shortening their name lists')
    if not a['--no-render']:
        infos = []
        for gi, p in enumerate(pages):
            info = render(p, out / (p.stem + '.png'), W, H)
            info['image'] = gi + 1
            infos.append(info)
        if STAGE14 or STAGE15:
            for p in pages:
                (out / (p.stem + '.png')).rename(out / f'{p.stem}_{W}.png')
            write_json(out / f"{file_prefix()}{r14_tag()}__b_{('days_' if PER_DAY else '')}render_info.json", infos)
        else:
            write_json(out / f"{prefix}b_{('days_' if PER_DAY else '')}render_info.json", infos)
    el_path = Path(a['--elements']) if a['--elements'] else out / 'elements_b.tsv'
    write_tsv(el_path, ['image', 'eid', 'kind', 'text', 'mark_id', 'source_column', 'source_value'], elements)
    if ENTRY:
        for gi, p in enumerate(pages):
            write_tsv(el_path.parent / f'elements__{p.stem}.tsv', ['image', 'eid', 'kind', 'text', 'mark_id', 'source_column', 'source_value'], [e for e in elements if str(e['image']) == str(gi + 1)])
    if DRAFT:
        left = []
        if not any(('reported_by_not_named' in r for r in rows)):
            left.append('UNNAMED_SENTENCE (foot): the set has no column reported_by_not_named')
        if 'month_or_year_only_not_drawn' not in counts:
            left.append('MYO_SENTENCE (foot): the set has no count row month_or_year_only_not_drawn')
        if bare:
            left.append(f"reported_by of {len(bare)} rows ({', '.join(bare)}): a bare first name or initial; drawn as the status words alone")
        if STAND_IN:
            left.append(f"LAYOUT STAND-IN: status_with_epstein, reported_by_not_named, month_or_year_only_not_drawn and {DAYS_FILE} were filled by make_stand_in_r12.py's stated rules (S1 to S6), not by the owner; no number drawn here is for use")
        if 'different_days' not in meta and (not R12):
            left.append("meta different_days and different_days_epstein: absent; the headline's two numbers are this draft's own count of the drawn day-dated marks (" + str(DAYS['different_days'][0]) + ' and ' + str(DAYS['different_days_epstein'][0]) + ')')
        (out / f"{prefix}{('days_' if PER_DAY else '')}DRAFT_LEFT_OUT.txt").write_text(''.join((x + '\n' for x in left)), encoding='utf-8')
        print('build_b: draft: left out or counted here: ' + '; '.join(left))
    msg = [f"build_b: {(N_DAY_ROWS if PER_DAY else len(units))} {('day rows (' + str(len(events)) + ' marks)' if PER_DAY else 'rows')} in {k} images of {W}x{H}, row scale {S:.2f} (band {('ON' if band else 'off')}); {len(elements)} elements -> {el_path}"]
    bad = 0
    for info in infos:
        o = sum((len(info[x]) for x in ('overflow_rows', 'stray', 'overlaps', 'outside', 'notin', 'invisible')))
        bad += o
        msg.append(f"  image {info['image']}: stray {len(info['stray'])}; rows too wide {len(info['overflow_rows'])}; overlaps {len(info['overlaps'])}; outside {len(info['outside'])}; not in box {len(info['notin'])}; invisible {len(info['invisible'])}; fonts {','.join(info['fonts'])}")
    print('\n'.join(msg))
    return 4 if bad else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv))
