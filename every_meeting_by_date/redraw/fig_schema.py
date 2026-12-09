# Part of the hand-over folder every_meeting_by_date: what it does and how to run it is in REDRAW.md.
import datetime as _dt
import re as _re
FIG_B_COLUMNS = ['mark_id', 'mark_kind', 'key', 'value', 'seq', 'date', 'date_precision', 'date_basis', 'date_words', 'kind', 'status', 'reported_by', 'gates_party', 'epstein_party', 'place_as_printed', 'people_as_printed', 'n_unresolved_first_names', 'n_documents', 'documents', 'possibly_same_as', 'words', 'words_found', 'flagged_victim_or_minor', 'row_ids', 'row_status']
META_B = {'universe_documents', 'unit', 'state', 'events_drawn', 'groups_counted'}
DAYS_META = ('different_days', 'different_days_epstein', 'different_days_reported_held')
META_B = META_B | set(DAYS_META)

def day_counts(marks):
    days = [m for m in marks if m.get('date_precision') == 'day']
    return {'different_days': {m['date'] for m in days}, 'different_days_epstein': {m['date'] for m in days if m.get('epstein_party') == 'yes'}, 'different_days_reported_held': {m['date'] for m in days if m.get('status') == 'reported_held'}}
UNIT_B = {'events', 'fact_groups'}
COUNT_B = ['set', 'shown_held', 'proposed', 'called_off', 'set_epstein', 'shown_held_epstein', 'drawn', 'undated_not_drawn', 'gates_not_party_not_drawn']
COUNT_B_FIRST_NAME = ['first_name_only_not_drawn', 'first_name_only_epstein_not_drawn']
COUNT_B_OPTIONAL = ['month_or_year_only_not_drawn']
COUNT_B_ALL = COUNT_B + COUNT_B_FIRST_NAME + COUNT_B_OPTIONAL
FIG_B_OPTIONAL_COLUMNS = ['reported_by_not_named']
REPORTED_BY_NOT_NAMED = ('barred', 'first_name_only', 'address_only', 'no_author_printed')
OPEN_STATUS = 'open'
STATUS_B = ['reported_held', 'set', 'proposed', 'called_off']
STATUS_WORD = {'reported_held': 'reported held', 'set': 'set', 'proposed': 'proposed', 'called_off': 'called off'}
KIND_WORD = {'meeting': 'Meeting', 'meal': 'Meal', 'call': 'Call', 'travel': 'Travel', 'stay': 'Stay'}
PRECISION = {'day', 'month', 'year', 'none'}
DATE_BASIS = {'event_date', 'derived', 'document_date', 'not_in_preview'}
PARTY = {'yes', 'not_stated'}
FIG_C_COLUMNS = ['mark_id', 'mark_kind', 'key', 'role', 'label', 'title_as_printed', 'value', 'tier', 'possibly_same_as', 'flagged_victim_or_minor', 'row_ids', 'row_status']
META_C = {'universe_documents', 'state', 'tier_leaf_count', 'tier_leaf_max', 'tier_small_min', 'names_scope', 'flagged_left_out', 'documents_in_figure', 'left_out_open', 'left_out_flagged', 'names_and_subjects_scope'}
MARK_C = {'meta', 'total', 'year_segment', 'year_total', 'subject', 'name', 'names_rest', 'names_unresolved', 'universe_rest'}
ROLES_C = ['sent_by_gates', 'carries_his_message', 'sent_to_gates', 'carries_message_to_him', 'written_about', 'named_in_passing', 'first_name_or_initials']
HEADLINE_ROLES_C = ['sent_by_gates', 'carries_his_message', 'sent_to_gates', 'carries_message_to_him', 'written_about']
OUTSIDE_ROLES_C = ['named_in_passing', 'first_name_or_initials']
UNIVERSE_REST_C = ['named_in_passing', 'first_name_or_initials', 'foundation_or_companies_only', 'other_person_named_gates', 'not_there']
OUTSIDE_CLASSES_C = ['foundation_or_companies_only', 'other_person_named_gates', 'not_there']
SCOPE_ROLES_C = HEADLINE_ROLES_C + ['named_in_passing']
NAMES_AND_SUBJECTS_SCOPE_C = 'headline_roles'

def doc_class(d):
    g = d.get('gates_role', '')
    if g != 'outside':
        return g
    c = d.get('gates_role_read', '')
    return c if c in OUTSIDE_CLASSES_C else f'outside?{c}'
GATES_NAMED_BY = {'surname', 'thread', 'first_name_or_initials'}
DETAIL_VALUES = sorted({'first_name', 'initials', 'handle', 'none_found', 'first_name_and_melinda'})
GATES_NAMED_BY_DETAIL = set(DETAIL_VALUES) | {''}
DETAIL_COLUMNS = ('gates_named_by_detail', 'gates_named_kind')
EVENT_NAMED_BY = {'first_name_or_initials', 'surname', 'thread'}
GROUP_STATES = ('set', 'shown_held', 'proposed', 'called_off')
GROUP_NAMED_BY = {'surname', 'thread', 'first_name_or_initials'}
COUNT_B_EVENT_KEYS = ('undated_not_drawn', 'gates_not_party_not_drawn')
STATUS_AS_OF_RE = _re.compile('^(\\d{4})(?:-(\\d{2})(?:-(\\d{2}))?)?$')

def status_as_of_key(v):
    v = (v or '').strip()
    if not v:
        return (None, '')
    m = STATUS_AS_OF_RE.match(v)
    if not m:
        return (None, f'status_as_of {v!r} is not YYYY-MM-DD, YYYY-MM or YYYY')
    y, mo, d = (m.group(1), m.group(2), m.group(3))
    try:
        _dt.date(int(y), int(mo or 1), int(d or 1))
    except ValueError:
        return (None, f'status_as_of {v!r} is not a real date')
    return ((y, mo or '13', d or '32'), '')
GATES_NAMED_BY_PREVIEW = 'not_in_preview'
NAMED = {'surname', 'thread', GATES_NAMED_BY_PREVIEW}
NAMES_COLUMNS = ['name_as_printed', 'documents', 'principal', 'name_proof']
NAMES_COLUMNS_V6 = ['name_id', 'name_as_printed', 'proven_variants', 'name_proof', 'principal', 'possibly_same_as', 'documents', 'doc_ids', 'proof_note']
NAME_PROOF = {'full_name', 'principal_short_form', 'possibly_principal', 'one_word', 'service', 'body'}

def check_names_table(header, rows):
    bad = [f'names.tsv: missing column {c!r}' for c in NAMES_COLUMNS if c not in header]
    if bad:
        return bad
    for j, r in enumerate(rows, start=2):
        if r['name_proof'] not in NAME_PROOF:
            bad.append(f"names.tsv line {j}: name_proof {r['name_proof']!r}")
        if not r['documents'].strip().isdigit():
            bad.append(f"names.tsv line {j}: documents {r['documents']!r}")
        if not r['name_as_printed'].strip():
            bad.append(f'names.tsv line {j}: empty name_as_printed')
        if 'doc_ids' in r and r['documents'].strip().isdigit() and (int(r['documents']) != len({x for x in r['doc_ids'].split(';') if x.strip()})):
            bad.append(f"names.tsv line {j}: documents {r['documents']} but {len(set(r['doc_ids'].split(';')))} distinct doc_ids")
    if 'name_id' in header:
        ids = [r['name_id'] for r in rows]
        if len(set(ids)) != len(ids) or any((not i.strip() for i in ids)):
            bad.append('names.tsv: name_id empty or not unique')
        known = set(ids)
        for r in rows:
            for x in (r.get('possibly_same_as') or '').split(';'):
                if x.strip() and x.strip() not in known:
                    bad.append(f"names.tsv {r['name_id']}: possibly_same_as names {x!r}, not a name_id of the table")
    return bad

def hanging_ids(rows, drawn):
    links = {r['name_id']: {x.strip() for x in (r.get('possibly_same_as') or '').split(';') if x.strip()} for r in rows}
    hang, grew = (set(), True)
    while grew:
        grew = False
        for i, ls in links.items():
            if i not in drawn and i not in hang and ls & (set(drawn) | hang):
                hang.add(i)
                grew = True
    return hang

def is_person_row(r):
    return r.get('name_proof') == 'full_name' and (not r.get('principal', '').strip())

def expected_tiers(docs_of, n_leaf, small_min):
    full = sorted(docs_of.items(), key=lambda x: (-x[1], x[0].lower()))
    cut = full[n_leaf - 1][1] if len(full) >= n_leaf else 0
    tie_over = sum((1 for _, v in full if v >= cut)) > n_leaf
    out = {}
    for k, v in full:
        leaf = v > cut if tie_over else v >= cut
        out[k] = 'leaf' if leaf else 'small' if v >= small_min else 'rest'
    return out

def status_as_of_span(v):
    k, prob = status_as_of_key(v)
    if k is None:
        return (None, prob)
    y, mo, d = (int(k[0]), k[1], k[2])
    if mo == '13':
        return ((_dt.date(y, 1, 1), _dt.date(y, 12, 31)), '')
    mo = int(mo)
    if d == '32':
        nxt = _dt.date(y + (mo == 12), mo % 12 + 1, 1)
        return ((_dt.date(y, mo, 1), nxt - _dt.timedelta(days=1)), '')
    day = _dt.date(y, mo, int(d))
    return ((day, day), '')

def latest_members(members, sao_of):
    span = {m: status_as_of_span(sao_of(m))[0] for m in members}
    have = [m for m in members if span[m] is not None]
    return [m for m in have if not any((span[o][0] > span[m][1] for o in have if o != m))]

def state_basis(members, named_of):
    named = [m for m in members if named_of(m) in NAMED]
    return named if named else list(members)

def strongest_named_by(values):
    v = set(values)
    for x in ('surname', 'thread'):
        if x in v:
            return x
    return 'first_name_or_initials' if v == {'first_name_or_initials'} else GATES_NAMED_BY_PREVIEW

def check_fig_c_values(rows):
    bad = []
    for r in rows:
        k = r.get('mark_kind')
        if k not in MARK_C:
            bad.append(f"{r.get('mark_id')}: mark_kind {k!r}")
        elif k == 'year_segment' and r.get('role') not in ROLES_C:
            bad.append(f"{r.get('mark_id')}: role {r.get('role')!r}")
        elif k == 'universe_rest' and r.get('key') not in UNIVERSE_REST_C:
            bad.append(f"{r.get('mark_id')}: universe_rest key {r.get('key')!r}")
    return bad

def check_fig_b_values(rows):
    bad = []
    for r in rows:
        k = r.get('mark_kind')
        if k not in ('meta', 'count', 'event'):
            bad.append(f"{r.get('mark_id')}: mark_kind {k!r}")
        elif k == 'count' and r.get('key') not in COUNT_B_ALL:
            bad.append(f"{r.get('mark_id')}: count key {r.get('key')!r}")
        elif k == 'meta' and r.get('key') not in META_B:
            bad.append(f"{r.get('mark_id')}: meta key {r.get('key')!r}")
    return bad

def detail_of(r):
    vals = [r[c] for c in DETAIL_COLUMNS if c in r]
    if len(set(vals)) > 1:
        return (vals[0], f'{DETAIL_COLUMNS[0]} {vals[0]!r} and {DETAIL_COLUMNS[1]} {vals[1]!r} differ')
    return (vals[0] if vals else '', '')

def check_named_by(rows):
    bad = []
    for r in rows:
        rid = r.get('doc') or r.get('event_id') or r.get('mark_id')
        v = r.get('gates_named_by', '')
        if v not in GATES_NAMED_BY and v not in (GATES_NAMED_BY_PREVIEW, ''):
            bad.append(f'{rid}: gates_named_by {v!r}')
        dv, prob = detail_of(r)
        if prob:
            bad.append(f'{rid}: {prob}')
        if dv not in GATES_NAMED_BY_DETAIL:
            bad.append(f'{rid}: gates_named_by_detail {dv!r}')
        if dv and v != 'first_name_or_initials':
            bad.append(f'{rid}: detail {dv!r} with gates_named_by {v!r}')
        if v == 'first_name_or_initials' and any((c in r for c in DETAIL_COLUMNS)) and (not dv):
            bad.append(f'{rid}: gates_named_by first_name_or_initials with an empty detail')
    return bad

def meta_with_ids(rows):
    return [f"{r.get('mark_id')}: meta {r.get('key')!r} carries row_ids" for r in rows if r.get('mark_kind') == 'meta' and r.get('row_ids', '').strip()]
TIER_C = {'leaf', 'small'}

def reported_by_problem(r):
    v = r.get('reported_by_not_named', '') or ''
    by = r.get('reported_by', '') or ''
    if v and v not in REPORTED_BY_NOT_NAMED:
        return 'R8_reported_by_not_named_value'
    if v and r.get('status') != 'reported_held':
        return 'R8_reported_by_not_named_not_held'
    if v and by:
        return 'R8_reported_by_and_not_named'
    if r.get('status') == 'reported_held' and r.get('row_status') == 'checked' and (not by) and (not v):
        return 'R8_reported_by_missing'
    return ''

def _day(s):
    try:
        return _dt.date.fromisoformat(s)
    except ValueError:
        return None

def link_problem(a, b):
    pa, pb = (a.get('date_precision'), b.get('date_precision'))
    if pa == 'day' and pb == 'day':
        if 'not_in_preview' in (a.get('date_basis'), b.get('date_basis')):
            return ''
        da, db = (_day(a.get('date', '')), _day(b.get('date', '')))
        if da is None or db is None:
            return 'R4_link_days_apart'
        gap = abs((da - db).days)
        if gap == 0 or (gap == 1 and 'derived' in (a.get('date_basis'), b.get('date_basis'))):
            return ''
        return 'R4_link_days_apart'
    if (pa == 'day') != (pb == 'day'):
        return 'R4_link_day_to_period'
    x = a.get('date', '') if pa != 'none' else ''
    y = b.get('date', '') if pb != 'none' else ''
    return '' if x.startswith(y) or y.startswith(x) else 'R4_link_across_periods'

def period_of(r):
    p = r.get('date_precision')
    return r.get('date', '')[:7] if p == 'month' else r.get('date', '')[:4] if p == 'year' else None
FIG_B_COLUMNS_R12 = FIG_B_COLUMNS + ['reported_by_not_named', 'status_with_epstein']
STATUS_WITH_EPSTEIN = ('yes', 'no', '')
META_B_R12 = {'universe_documents', 'unit', 'state', 'events_drawn', 'groups_counted'}
COUNT_B_R12_REQUIRED = COUNT_B + ['month_or_year_only_not_drawn']
DAYS_FILE = 'fig_b_days.tsv'
DAYS_FILE_COLUMNS = ['key', 'value', 'row_ids']
DAYS_KEYS_R12 = ('different_days', 'different_days_epstein_party', 'different_days_reported_held', 'different_days_reported_held_with_epstein')
DAYS_YEAR_RE = _re.compile('^different_days_(\\d{4})$')
STATE_STATUS = {'shown_held': 'reported_held', 'set': 'set', 'proposed': 'proposed', 'called_off': 'called_off'}
EVENTS_R12_AFTER = ('open_fields', 'status_with_epstein', 'reported_by_not_named')

def is_r12(header_or_row):
    return 'status_with_epstein' in header_or_row

def swe_of(r):
    if 'status_with_epstein' in r:
        return r.get('status_with_epstein') or ''
    if not (r.get('status') or ''):
        return ''
    return 'yes' if r.get('epstein_party') == 'yes' else 'no'

def fill_of(r):
    return 'yes' if swe_of(r) == 'yes' else 'not_stated'

def with_epstein_narrow(members, state, status_of, swe, named_of):
    want = STATE_STATUS[state]
    basis = state_basis(members, named_of)
    return any((status_of(m) == want and swe(m) == 'yes' for m in basis))

def with_epstein_old(members, epstein_of, named_of):
    return any((epstein_of(m) == 'yes' for m in state_basis(members, named_of)))

def day_counts_r12(marks):
    days = [m for m in marks if m.get('date_precision') == 'day']
    out = {'different_days': {m['date'] for m in days}, 'different_days_epstein_party': {m['date'] for m in days if m.get('epstein_party') == 'yes'}, 'different_days_reported_held': {m['date'] for m in days if m.get('status') == 'reported_held'}, 'different_days_reported_held_with_epstein': {m['date'] for m in days if m.get('status') == 'reported_held' and swe_of(m) == 'yes'}}
    for y in sorted({m['date'][:4] for m in days}):
        out[f'different_days_{y}'] = {m['date'] for m in days if m['date'][:4] == y}
    if any((DAY_IS in m for m in marks)):
        out.update(split_day_counts(days))
    return out
DAY_IS = 'day_is'
DAY_IS_VALUES = ('day_of_thing', 'day_of_message')
FIG_B_COLUMNS_R15 = FIG_B_COLUMNS_R12 + [DAY_IS]
SPLIT_KEYS_R15 = ('different_days_of_thing', 'different_days_of_message_only', 'different_days_of_thing_epstein_party', 'different_days_of_message_only_epstein_party')
TWIN_KEYS_R15 = ('different_days_reported_held_of_thing', 'different_days_reported_held_with_epstein_of_thing')
DAYS_SPLIT_YEAR_RE = _re.compile('^different_days_(of_thing|of_message_only)_(\\d{4})$')

def is_r15(header_or_row):
    return DAY_IS in header_or_row

def split_day_counts(days):
    thing = {m['date'] for m in days if m.get(DAY_IS) == 'day_of_thing'}
    alld = {m['date'] for m in days}
    out = {'different_days_of_thing': thing, 'different_days_of_message_only': {d for d in alld if d not in thing and all((m.get(DAY_IS) == 'day_of_message' for m in days if m['date'] == d))}, 'different_days_of_thing_epstein_party': {m['date'] for m in days if m.get(DAY_IS) == 'day_of_thing' and m.get('epstein_party') == 'yes'}}
    out['different_days_of_message_only_epstein_party'] = {m['date'] for m in days if m.get(DAY_IS) == 'day_of_message' and m.get('epstein_party') == 'yes' and (m['date'] not in out['different_days_of_thing_epstein_party'])}
    for y in sorted({d[:4] for d in alld}):
        out[f'different_days_of_thing_{y}'] = {d for d in out['different_days_of_thing'] if d[:4] == y}
        out[f'different_days_of_message_only_{y}'] = {d for d in out['different_days_of_message_only'] if d[:4] == y}
    out['different_days_reported_held_of_thing'] = {m['date'] for m in days if m.get(DAY_IS) == 'day_of_thing' and m.get('status') == 'reported_held'}
    out['different_days_reported_held_with_epstein_of_thing'] = {m['date'] for m in days if m.get(DAY_IS) == 'day_of_thing' and m.get('status') == 'reported_held' and (swe_of(m) == 'yes')}
    return out

def check_fig_b_r15(header, rows):
    bad = []
    if DAY_IS not in header:
        return bad
    if list(header)[-1] != DAY_IS:
        bad.append(('R20_day_is_not_last', f'fig_b.tsv: day_is is column {list(header).index(DAY_IS) + 1} of {len(header)}, after it {list(header)[list(header).index(DAY_IS) + 1:][:3]}'))
    for r in rows:
        v, mid, mk = (r.get(DAY_IS, '') or '', r.get('mark_id'), r.get('mark_kind'))
        if v and v not in DAY_IS_VALUES:
            bad.append(('R20_day_is_value', f'fig_b.tsv {mid}: day_is {v!r} (day_of_thing or day_of_message)'))
        elif mk in ('count', 'meta') and v:
            bad.append(('R20_day_is_on_count_or_meta', f'fig_b.tsv {mid}: {mk} row carries day_is {v!r}'))
        elif mk == 'event' and r.get('date_precision') != 'day' and v:
            bad.append(('R20_day_is_on_month_mark', f"fig_b.tsv {mid}: date_precision {r.get('date_precision')!r} and day_is {v!r} (empty on month-dated marks)"))
        elif mk == 'event' and r.get('date_precision') == 'day' and (not v):
            bad.append(('R20_day_is_missing', f"fig_b.tsv {mid}: a day-dated mark ({r.get('date')}) without day_is"))
    return bad

def check_events_r15(ev_header, ev_rows, fig_rows):
    h = list(ev_header)
    if DAY_IS not in h:
        return [('R20_events_columns', 'events.tsv has no column day_is (fig_b.tsv has it)')]
    bad = []
    if h[-1] != DAY_IS:
        bad.append(('R20_day_is_not_last', f'events.tsv: day_is is column {h.index(DAY_IS) + 1} of {len(h)}'))
    elif REPORTED_BY_PRINCIPAL in h:
        if h[-2:] != [REPORTED_BY_PRINCIPAL, DAY_IS] or h[-3] != 'reported_by_not_named':
            bad.append(('R20_rbp_position', f'events.tsv: reported_by_principal is column {h.index(REPORTED_BY_PRINCIPAL) + 1} of {len(h)}; it stands after reported_by_not_named and before day_is (ruling24 G (2)); the last three are {h[-3:]}'))
    elif h[-2] != 'reported_by_not_named':
        bad.append(('R20_events_columns', f'events.tsv: before day_is stands {h[-2]!r}, want reported_by_not_named'))
    by = {}
    for r in ev_rows:
        v, eid = (r.get(DAY_IS, '') or '', r.get('event_id', '?'))
        by[eid] = v
        if v and v not in DAY_IS_VALUES:
            bad.append(('R20_day_is_value', f'events.tsv {eid}: day_is {v!r} (day_of_thing or day_of_message)'))
        elif v and r.get('date_precision') != 'day':
            bad.append(('R20_day_is_on_month_mark', f"events.tsv {eid}: date_precision {r.get('date_precision')!r} and day_is {v!r}"))
    for r in fig_rows:
        if r.get('mark_kind') != 'event':
            continue
        eid = r.get('row_ids') or ''
        if eid in by and (r.get(DAY_IS, '') or '') != by[eid]:
            bad.append(('R20_day_is_differs_from_events', f"{eid}: fig_b.tsv day_is {r.get(DAY_IS, '')!r}, events.tsv {by[eid]!r}"))
    return bad

def check_days_split_r15(seen):
    bad = []
    val = lambda k: int(seen[k]['value']) if k in seen and str(seen[k]['value']).isdigit() else None
    ids = lambda k: {x.strip() for x in (seen[k].get('row_ids') or '').split(';') if x.strip()}
    for whole, a, b, rule in (('different_days', 'different_days_of_thing', 'different_days_of_message_only', 'R20_days_split_sum'), ('different_days_epstein_party', 'different_days_of_thing_epstein_party', 'different_days_of_message_only_epstein_party', 'R20_days_party_split_sum')):
        if None not in (val(whole), val(a), val(b)) and val(a) + val(b) != val(whole):
            bad.append((rule, f'{a} {val(a)} + {b} {val(b)} = {val(a) + val(b)}, {whole} {val(whole)}'))
    for k in sorted(seen):
        m = DAYS_YEAR_RE.match(k)
        if not m:
            continue
        a, b = (f'different_days_of_thing_{m.group(1)}', f'different_days_of_message_only_{m.group(1)}')
        if None not in (val(k), val(a), val(b)) and val(a) + val(b) != val(k):
            bad.append(('R20_days_year_split_sum', f'{a} {val(a)} + {b} {val(b)}, {k} {val(k)}'))
    for a, b in (('different_days_of_thing', 'different_days_of_message_only'), ('different_days_of_thing_epstein_party', 'different_days_of_message_only_epstein_party')):
        if a in seen and b in seen and ids(a) & ids(b):
            bad.append(('R20_days_split_overlap', f'{len(ids(a) & ids(b))} days in both {a} and {b}, first {sorted(ids(a) & ids(b))[0]}'))
    return bad

def check_days_file(header, rows, marks):
    bad = []
    if list(header) != DAYS_FILE_COLUMNS:
        return [('R17_days_file_columns', f'columns {list(header)}, want {DAYS_FILE_COLUMNS}')]
    want = day_counts_r12(marks)
    seen = {}
    for r in rows:
        k = r['key']
        if k in seen:
            bad.append(('R17_days_key_duplicate', k))
        seen[k] = r
        if k not in want and (not DAYS_YEAR_RE.match(k)):
            bad.append(('R17_days_key_unknown', k))
    r15 = any((DAY_IS in m for m in marks))
    for k in want:
        if k not in seen and k not in TWIN_KEYS_R15:
            split = k in SPLIT_KEYS_R15 or DAYS_SPLIT_YEAR_RE.match(k)
            bad.append(('R20_days_split_key_missing' if r15 and split else 'R17_days_key_missing', k))
    for k, r in seen.items():
        w = want.get(k, set())
        if not str(r['value']).isdigit() or int(r['value']) != len(w):
            bad.append(('R17_days_value_differs', f"{k}: value {r['value']!r}, the drawn day-dated marks give {len(w)}"))
        ids = {x.strip() for x in (r.get('row_ids') or '').split(';') if x.strip()}
        if ids != w:
            bad.append(('R17_days_row_ids', f'{k}: row_ids are not the {len(w)} days recounted ({len(ids - w)} extra, {len(w - ids)} missing)'))
    yrs = [r for k, r in seen.items() if DAYS_YEAR_RE.match(k)]
    if 'different_days' in seen and all((str(r['value']).isdigit() for r in yrs + [seen['different_days']])):
        if sum((int(r['value']) for r in yrs)) != int(seen['different_days']['value']):
            bad.append(('R17_days_years_sum', f"the yearly rows sum to {sum((int(r['value']) for r in yrs))}, different_days {seen['different_days']['value']}"))
    if r15:
        bad += check_days_split_r15(seen)
    return bad

def check_fig_b_r12(header, rows):
    bad = []
    h12 = [c for c in header if c != DAY_IS]
    if h12 != FIG_B_COLUMNS_R12:
        miss = [c for c in FIG_B_COLUMNS_R12 if c not in header]
        bad.append(('R17_columns', f'missing {miss}' if miss else f"columns not in the contract's order or with extra columns: {[c for c in header if c not in FIG_B_COLUMNS_R12]}"))
        if miss:
            return bad
    bad += check_fig_b_r15(header, rows)
    for r in rows:
        v = r.get('status_with_epstein', '')
        mid = r.get('mark_id')
        if v not in STATUS_WITH_EPSTEIN:
            bad.append(('R17_swe_value', f'{mid}: status_with_epstein {v!r}'))
        elif r.get('mark_kind') in ('count', 'meta') and v:
            bad.append(('R17_swe_on_count_or_meta', f"{mid}: {r.get('mark_kind')} row carries {v!r}"))
        elif r.get('mark_kind') == 'event' and (r.get('status') or '') and (not v):
            bad.append(('R17_swe_missing', f"{mid}: status {r.get('status')!r} and no status_with_epstein"))
        rb = r.get('reported_by_not_named', '')
        if rb and rb not in REPORTED_BY_NOT_NAMED:
            bad.append(('R17_rbnn_value', f'{mid}: reported_by_not_named {rb!r}'))
        if r.get('mark_kind') in ('count', 'meta') and rb:
            bad.append(('R17_rbnn_on_count_or_meta', f'{mid}'))
        if r.get('mark_kind') == 'meta' and r.get('key') not in META_B_R12:
            bad.append(('R17_meta_key', f"{mid}: meta {r.get('key')!r} (the days are in {DAYS_FILE})"))
    keys = {r.get('key') for r in rows if r.get('mark_kind') == 'count'}
    for k in COUNT_B_R12_REQUIRED:
        if k not in keys:
            bad.append(('R17_count_row_missing', k))
    return bad

def narrow_epstein_counts(events, counts, named_of=None):
    by = {e['mark_id']: e for e in events}
    rid_of = {e['row_ids']: e['mark_id'] for e in events}
    links = {m: set() for m in by}
    for e in events:
        for x in (e.get('possibly_same_as') or '').split(';'):
            x = x.strip()
            if not x:
                continue
            x = rid_of.get(x, ('undrawn', x))
            links.setdefault(x, set())
            links[e['mark_id']].add(x)
            links[x].add(e['mark_id'])
    seen, groups = (set(), [])
    for m in list(by):
        if m in seen:
            continue
        g, todo = ([], [m])
        while todo:
            x = todo.pop()
            if x in seen:
                continue
            seen.add(x)
            if x in by:
                g.append(x)
            todo += list(links[x])
        if g:
            groups.append(g)
    out = {}
    for state, key in (('set', 'set_epstein'), ('shown_held', 'shown_held_epstein')):
        ids = {x.strip() for x in (counts.get(state, {}).get('row_ids') or '').split(';') if x.strip()}
        gs = [g for g in groups if {by[m]['row_ids'] for m in g} & ids]
        nar = sum((1 for g in gs if with_epstein_narrow(g, state, lambda m: by[m]['status'], lambda m: swe_of(by[m]), lambda m: 'surname')))
        old = sum((1 for g in gs if with_epstein_old(g, lambda m: by[m]['epstein_party'], lambda m: 'surname')))
        out[key] = (nar, old)
    return out
REPORTED_BY_PRINCIPAL = 'reported_by_principal'
RBP_VALUES = ('epstein', 'gates', '')
CLEANUP_RULES = ('R18_reporter_principal_first_name', 'R18_place_bar_or_street', 'R18_principal_lost_letter')

def check_reported_by_principal(header, rows, id_col='event_id'):
    if REPORTED_BY_PRINCIPAL not in header:
        return ([], None)
    out = []
    for r in rows:
        v = r.get(REPORTED_BY_PRINCIPAL, '') or ''
        eid = r.get(id_col, '?')
        if v not in RBP_VALUES:
            out.append(('R18_rbp_value', f'events.tsv {eid}: reported_by_principal {v!r} (epstein, gates or empty)'))
        elif v and ((r.get('reported_by') or '') or (r.get('reported_by_not_named') or '') != 'first_name_only'):
            out.append(('R18_rbp_needs_first_name_only', f"events.tsv {eid}: reported_by_principal {v!r} with reported_by {r.get('reported_by', '')!r} and reported_by_not_named {r.get('reported_by_not_named', '')!r} (want empty and first_name_only)"))
    return (out, header.index(REPORTED_BY_PRINCIPAL) + 1)

def cleanup_refusals(fig_rows, ev_rows):
    from common import bar_or_street, principal_first_name, principal_with_lost_letter, split_list
    found = {}

    def judge(r, eid, where):
        rb = (r.get('reported_by') or '').strip()
        if rb and principal_first_name(rb) and ((r.get('reported_by_not_named') or '') != 'first_name_only'):
            found.setdefault(('R18_reporter_principal_first_name', eid), []).append(f"{where}: reported_by {rb!r}, reported_by_not_named {r.get('reported_by_not_named', '')!r}")
        pl = split_list(r.get('place_as_printed') or '')
        bad = [t for t in pl if bar_or_street(t)]
        if bad and len(bad) < len(pl):
            found.setdefault(('R18_place_bar_or_street', eid), []).append(f'{where}: place {bad[0]!r} beside {next((t for t in pl if not bar_or_street(t)))!r}')
        ll = [t for t in split_list(r.get('people_as_printed') or '') if principal_with_lost_letter(t)]
        if ll:
            found.setdefault(('R18_principal_lost_letter', eid), []).append(f'{where}: people_as_printed {ll[0]!r}')
    for r in fig_rows:
        if r.get('mark_kind') == 'event':
            judge(r, r.get('row_ids') or r.get('mark_id'), 'fig_b.tsv')
    for r in ev_rows:
        if r.get('event_id'):
            judge(r, r['event_id'], 'events.tsv')
    out = []
    for (rule, eid), ds in sorted(found.items(), key=lambda x: (x[0][1], CLEANUP_RULES.index(x[0][0]))):
        tables = [d.split(': ', 1)[0] for d in ds]
        out.append((rule, eid, ' and '.join(dict.fromkeys(tables)) + ': ' + ds[0].split(': ', 1)[1]))
    return out

def read_acknowledged(path):
    import csv as _csv
    rows, probs = ([], [])
    with open(path, newline='', encoding='utf-8') as f:
        rd = _csv.DictReader(f, delimiter='\t')
        if not rd.fieldnames or [c.strip() for c in rd.fieldnames[:3]] != ['rule', 'event_id', 'owner_message_id']:
            return ([], [f'{path}: the header must be rule, event_id, owner_message_id (tab-separated)'])
        for n, r in enumerate(rd, start=2):
            rule, eid, mid = ((r.get('rule') or '').strip(), (r.get('event_id') or '').strip(), (r.get('owner_message_id') or '').strip())
            if not (rule and eid and mid):
                probs.append(f'{path} line {n}: rule, event_id and owner_message_id are all needed')
            elif rule not in CLEANUP_RULES:
                probs.append(f"{path} line {n}: {rule} is not one of the three clean-up rules ({', '.join(CLEANUP_RULES)})")
            else:
                rows.append((rule, eid, mid))
    return (rows, probs)
