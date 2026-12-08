"""The one-row-per-mark figure tables the build scripts read: the column contract agreed with the owner of the
input tables (its column answers of 2026-12-08 and the changes they asked for).

Form (b), fig_b.tsv: mark_kind is one of
  meta   key in META_B; value holds it
  count  key in COUNT_B; value is the number; row_ids are the event mark_ids behind it
  event  one row per event with gates_party 'yes' (others are only counted: count gates_not_party_not_drawn)
Form (c), fig_c.tsv: mark_kind is one of
  meta            key in META_C
  total           value: documents with a role in HEADLINE_ROLES_C (the five; never named_in_passing or
                  first_name_or_initials)
  year_segment    key: year ('none' for no printed year); role in ROLES_C; label (the legend's words); value; row_ids
  year_total      key: year; value: documents of that year in the headline roles; row_ids
  subject         key; label; value (documents); row_ids
  name            label (a full name as printed, never a principal, never a bare first name); title_as_printed;
                  value (documents in which it appears as a party or in a recorded fact); tier leaf | small
  names_rest      value: full names in the table not drawn one by one; label (optional)
  names_unresolved value: documents with first names not proven to be a person; label (supplied by the table)
  universe_rest   key in UNIVERSE_REST_C; value: documents of the universe outside the headline roles (the foot)

First-name rule (2026-12-08): a sixth role, first_name_or_initials (documents the
readers give Gates a role in, but no page of which prints "Gates": he is named by first name, initials or a handle).
It is drawn on (c) as a second lighter band below the line, outside every total (OUTSIDE_ROLES_C), and is a fifth
universe_rest key. Form (b) gains two count keys, first_name_only_not_drawn and first_name_only_epstein_not_drawn
(events resting only on such documents): printed in the foot, never marks. The checked documents.tsv gains
gates_named_by (GATES_NAMED_BY) with a detail column (GATES_NAMED_BY_DETAIL values). Anything else is refused.

Counted in groups (2026-12-08): two events that may be one occasion stay two rows, each naming the other in
possibly_same_as. Every count row of (b) counts the connected groups that possibly_same_as makes among the events it
covers (a group is shown held when any member is; else called off when its latest member is; else set when any member
is; else proposed; "with Epstein" when any member has epstein_party 'yes'); its row_ids are the event ids of all
members. fig_b gains two meta keys, events_drawn (the marks) and groups_counted (the groups the marks make);
events.tsv carries count_group (one id per group) and gates_named_by per event (EVENT_NAMED_BY). The detail column of
documents.tsv may come under either name (DETAIL_COLUMNS), with the values in GATES_NAMED_BY_DETAIL. A meta row of
either figure table carries a value only: its row_ids stay empty.

Round 4 (the owner's ROUND3_ANSWER.md, 2026-12-08T09:32Z):
(a) events.tsv carries status_as_of (the printed date of the message that states the event's status; ISO at the
precision rules of date: YYYY-MM-DD, YYYY-MM or YYYY; may be empty) and count_group_state (the state of its group,
the same on every member). The rule: shown held if any member is; else called off only when EVERY member with the
group's latest status_as_of is called off; else set if any member is; else proposed. "Latest" is taken from
status_as_of, never from the event id; a member with no status_as_of cannot make a group called off.
(b) A group may span the two classes (one document prints "Bill Gates", another only "Bill"): it is counted once,
as a drawn group, in the class of its named member; its first-name member is not a mark and is in neither
first-name key. events.tsv carries count_group_named_by: surname or thread if any member is, else
first_name_or_initials (the same on every member).
(c) drawn = groups_counted = the groups holding at least one mark; events_drawn = the marks;
set + shown_held + proposed + called_off = drawn; undated_not_drawn and gates_not_party_not_drawn count EVENTS; the
two first-name keys count groups whose every member is first-name only.
The detail column's values are a set: their order does not matter.

Round 5 (the owner's ROUND4_ANSWER.md, 2026-12-08T09:54Z):
(1) A group's state and its "with Epstein" are taken over its NAMED members only (gates_named_by surname or thread):
a first-name member is in the group so that nothing is counted twice, but its page does not show that its Bill is
Gates, so it cannot make a drawn group shown held, set, called off or "with Epstein". A group whose every member is
first-name only takes both over ALL its members. A count row's row_ids still hold every member (STATE_BASIS).
(2) Mixed precision is a TIE: a member is among the latest when no other member's status_as_of is STRICTLY later,
i.e. the other's earliest possible day comes after this one's latest possible day (a year covers Jan. 1 to Dec. 31,
a year and month its first to its last day: status_as_of_span). Called off only when every member of the state's
basis among the latest is called off (latest_members).
(3) count_group_named_by is the STRONGEST proof in the group, and only that: surname if any member is, else thread
if any member is, else first_name_or_initials (strongest_named_by).
(4) Form (c)'s folder carries a third table, names.tsv (name_as_printed, documents, principal, name_proof): the
checker's input for the names branch (check_c --names), never drawn (NAME_PROOF).

Round 6 (the owner's FOR_THE_DRAWING_LANE.md of 2026-12-08T10:42Z, with the checked tables):
(1) documents.tsv: gates_role is 'outside' for the three outside classes, and the class is in gates_role_read
(OUTSIDE_CLASSES_C); doc_class gives the class; an 'outside' row with an empty or unknown gates_role_read is refused.
(2) documents.tsv holds the checked, unflagged documents only; fig_c's meta rows left_out_open and left_out_flagged
carry the counts left out; universe_documents = the documents rows + those two (never the rows alone).
(3) names.tsv carries name_id, possibly_same_as (name ids) and doc_ids (NAMES_COLUMNS_V6). A name mark's key is its
row's name_id, value its documents, label its name_as_printed, possibly_same_as the mark_ids of the other drawn marks
its row links to directly. names_rest = the persons not drawn that do not hang on a drawn name (hanging_ids: a row
hangs when its possibly_same_as names a drawn row, or an undrawn row that hangs, followed through undrawn rows);
names_unresolved = the distinct documents in the doc_ids of the one_word rows. Rows with a principal and the four
other kinds are in neither count.
(4) Names and subjects are counted over documents_in_figure: the documents of the five headline roles and
named_in_passing; the first_name_or_initials documents are in neither.

Round 7 (the owner's FORM_C_FIGURE_CHECK_1.md, 2026-12-08T11:11Z): (4) is replaced. Subjects and names are counted
over the documents of the five headline roles only (the total mark's row_ids); a meta row names_and_subjects_scope
= headline_roles (value only) says so; documents_in_figure keeps its meaning (the five roles and named_in_passing).
"""
import datetime as _dt
import re as _re

FIG_B_COLUMNS = ["mark_id", "mark_kind", "key", "value", "seq", "date", "date_precision", "date_basis", "date_words",
                 "kind", "status", "reported_by", "gates_party", "epstein_party", "place_as_printed",
                 "people_as_printed", "n_unresolved_first_names", "n_documents", "documents", "possibly_same_as",
                 "words", "words_found", "flagged_victim_or_minor", "row_ids", "row_status"]
META_B = {"universe_documents", "unit", "state", "events_drawn", "groups_counted"}
UNIT_B = {"events", "fact_groups"}
# set / shown_held / proposed / called_off: every drawn event (gates_party yes);
# *_epstein: those with epstein_party yes (the headline); gates_not_party_not_drawn: events not drawn
COUNT_B = ["set", "shown_held", "proposed", "called_off", "set_epstein", "shown_held_epstein", "drawn",
           "undated_not_drawn", "gates_not_party_not_drawn"]
# round 2: events the readers put Gates at only in documents that print his first name or initials, not "Gates";
# not marks; printed in the foot; optional (a table without them draws as before); any other count key is refused
COUNT_B_FIRST_NAME = ["first_name_only_not_drawn", "first_name_only_epstein_not_drawn"]
COUNT_B_ALL = COUNT_B + COUNT_B_FIRST_NAME
STATUS_B = ["reported_held", "set", "proposed", "called_off"]
STATUS_WORD = {"reported_held": "reported held", "set": "set", "proposed": "proposed", "called_off": "called off"}
KIND_WORD = {"meeting": "Meeting", "meal": "Meal", "call": "Call", "travel": "Travel", "stay": "Stay"}
PRECISION = {"day", "month", "year", "none"}
DATE_BASIS = {"event_date", "derived", "document_date", "not_in_preview"}
PARTY = {"yes", "not_stated"}

FIG_C_COLUMNS = ["mark_id", "mark_kind", "key", "role", "label", "title_as_printed", "value", "tier",
                 "possibly_same_as", "flagged_victim_or_minor", "row_ids", "row_status"]
META_C = {"universe_documents", "state", "tier_leaf_count", "tier_leaf_max", "tier_small_min", "names_scope",
          "flagged_left_out", "documents_in_figure", "left_out_open", "left_out_flagged",
          "names_and_subjects_scope"}     # round 7: names_and_subjects_scope (value headline_roles only)     # round 6: the last three     # other meta keys of the owner's table are read as values, never as ids
MARK_C = {"meta", "total", "year_segment", "year_total", "subject", "name", "names_rest", "names_unresolved",
          "universe_rest"}
# Seventh role (2026-12-08): carries_message_to_him, an email sent by someone else to someone else that holds a
# message addressed to Gates (the mirror of carries_his_message); sent_to_gates stays "top addressee or copied". The
# headline total and every year total are the sum of the FIVE headline roles, in this order.
ROLES_C = ["sent_by_gates", "carries_his_message", "sent_to_gates", "carries_message_to_him", "written_about",
           "named_in_passing", "first_name_or_initials"]
HEADLINE_ROLES_C = ["sent_by_gates", "carries_his_message", "sent_to_gates", "carries_message_to_him",
                    "written_about"]
OUTSIDE_ROLES_C = ["named_in_passing", "first_name_or_initials"]     # hung below the line, outside every total
UNIVERSE_REST_C = ["named_in_passing", "first_name_or_initials", "foundation_or_companies_only",
                   "other_person_named_gates", "not_there"]
# round 6: in the checked documents.tsv these three carry gates_role 'outside'; the class is in gates_role_read
OUTSIDE_CLASSES_C = ["foundation_or_companies_only", "other_person_named_gates", "not_there"]
SCOPE_ROLES_C = HEADLINE_ROLES_C + ["named_in_passing"]     # documents_in_figure (its meaning is kept in round 7)
# Round 7 (the owner's FORM_C_FIGURE_CHECK_1.md): subjects and names are counted over the five headline roles (the
# total mark's row_ids); the meta row names_and_subjects_scope says so, with this one value.
NAMES_AND_SUBJECTS_SCOPE_C = "headline_roles"


def doc_class(d):
    """Round 6: the figure class of a documents.tsv row: its gates_role, or for an 'outside' row its gates_role_read
    when that is one of the three outside classes, else 'outside?<value>' (refused by the checker)."""
    g = d.get("gates_role", "")
    if g != "outside":
        return g
    c = d.get("gates_role_read", "")
    return c if c in OUTSIDE_CLASSES_C else f"outside?{c}"
# documents.tsv (checked) and the fixture documents tables: how a page names him
GATES_NAMED_BY = {"surname", "thread", "first_name_or_initials"}
# the detail values in the owner's order (2026-12-08: first_name, initials, handle, none_found; then
# first_name_and_melinda, a document that prints "Bill" and "Melinda" but nowhere "Gates"); empty on other rows
# round 4: the owner's values are a SET (their order is only the order his generator tests them in); a sorted list
# is kept for the fixtures, which deal the values out in turn
DETAIL_VALUES = sorted({"first_name", "initials", "handle", "none_found", "first_name_and_melinda"})
GATES_NAMED_BY_DETAIL = set(DETAIL_VALUES) | {""}
DETAIL_COLUMNS = ("gates_named_by_detail", "gates_named_kind")     # one column under two names; equal when both
EVENT_NAMED_BY = {"first_name_or_initials", "surname", "thread"}     # events.tsv, per event
# round 4: events.tsv per event; the state of its group (the same on every member) and the group's class
GROUP_STATES = ("set", "shown_held", "proposed", "called_off")
GROUP_NAMED_BY = {"surname", "thread", "first_name_or_initials"}
COUNT_B_EVENT_KEYS = ("undated_not_drawn", "gates_not_party_not_drawn")     # these two count events, not groups
STATUS_AS_OF_RE = _re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$")


def status_as_of_key(v):
    """(sortable key, problem) of a status_as_of value: '' -> (None, ''); YYYY-MM-DD, YYYY-MM or YYYY that is a real
    date -> (key, ''), a month after its days and a year after its months, as dates are ordered on the strip;
    anything else -> (None, problem)."""
    v = (v or "").strip()
    if not v:
        return None, ""
    m = STATUS_AS_OF_RE.match(v)
    if not m:
        return None, f"status_as_of {v!r} is not YYYY-MM-DD, YYYY-MM or YYYY"
    y, mo, d = m.group(1), m.group(2), m.group(3)
    try:
        _dt.date(int(y), int(mo or 1), int(d or 1))
    except ValueError:
        return None, f"status_as_of {v!r} is not a real date"
    return (y, mo or "13", d or "32"), ""
GATES_NAMED_BY_PREVIEW = "not_in_preview"      # the owner's preview rows carry no such column; marked, never guessed
NAMED = {"surname", "thread", GATES_NAMED_BY_PREVIEW}   # round 5: a named member (not_in_preview: the preview's own
                                                        # rows, every one of which prints the name; stand-in only)
# round 5 (4): names.tsv, the checker's input for form (c)'s names branch; nothing in it is drawn
NAMES_COLUMNS = ["name_as_printed", "documents", "principal", "name_proof"]
NAMES_COLUMNS_V6 = ["name_id", "name_as_printed", "proven_variants", "name_proof", "principal", "possibly_same_as",
                    "documents", "doc_ids", "proof_note"]     # round 6: the owner's names.tsv as sent
NAME_PROOF = {"full_name", "principal_short_form", "possibly_principal", "one_word", "service", "body"}
# the people: full_name with an empty principal; every other row (full_name with a principal, and the other five
# kinds) is never drawn


def check_names_table(header, rows):
    """Problems with a names.tsv (round 5): a missing column, a name_proof outside NAME_PROOF, a documents value that
    is not a whole number, an empty name; [] when clean."""
    bad = [f"names.tsv: missing column {c!r}" for c in NAMES_COLUMNS if c not in header]
    if bad:
        return bad
    for j, r in enumerate(rows, start=2):
        if r["name_proof"] not in NAME_PROOF:
            bad.append(f"names.tsv line {j}: name_proof {r['name_proof']!r}")
        if not r["documents"].strip().isdigit():
            bad.append(f"names.tsv line {j}: documents {r['documents']!r}")
        if not r["name_as_printed"].strip():
            bad.append(f"names.tsv line {j}: empty name_as_printed")
        if "doc_ids" in r and r["documents"].strip().isdigit() and \
                int(r["documents"]) != len({x for x in r["doc_ids"].split(";") if x.strip()}):     # round 6
            bad.append(f"names.tsv line {j}: documents {r['documents']} but {len(set(r['doc_ids'].split(';')))} "
                       f"distinct doc_ids")
    if "name_id" in header:
        ids = [r["name_id"] for r in rows]
        if len(set(ids)) != len(ids) or any(not i.strip() for i in ids):
            bad.append("names.tsv: name_id empty or not unique")
        known = set(ids)
        for r in rows:
            for x in (r.get("possibly_same_as") or "").split(";"):
                if x.strip() and x.strip() not in known:
                    bad.append(f"names.tsv {r['name_id']}: possibly_same_as names {x!r}, not a name_id of the table")
    return bad


def hanging_ids(rows, drawn):
    """Round 6: the name_ids of the undrawn rows that hang on a drawn name: a row hangs when its possibly_same_as
    (name ids, ';'-separated) names a drawn row, or names an undrawn row that hangs on one (followed through undrawn
    rows to a fixed point)."""
    links = {r["name_id"]: {x.strip() for x in (r.get("possibly_same_as") or "").split(";") if x.strip()}
             for r in rows}
    hang, grew = set(), True
    while grew:
        grew = False
        for i, ls in links.items():
            if i not in drawn and i not in hang and ls & (set(drawn) | hang):
                hang.add(i)
                grew = True
    return hang


def is_person_row(r):
    """A names.tsv row that may be drawn (as leaf or small) or counted in names_rest: full_name, empty principal."""
    return r.get("name_proof") == "full_name" and not r.get("principal", "").strip()


def expected_tiers(docs_of, n_leaf, small_min):
    """{name: 'leaf' | 'small' | 'rest'} by the stated rule (COLUMNS_ANSWER.md 5): the top n_leaf by documents are
    leaf, ties at the cut go small; the small list starts at small_min documents; the others are in the rest."""
    full = sorted(docs_of.items(), key=lambda x: (-x[1], x[0].lower()))
    cut = full[n_leaf - 1][1] if len(full) >= n_leaf else 0
    tie_over = sum(1 for _, v in full if v >= cut) > n_leaf
    out = {}
    for k, v in full:
        leaf = v > cut if tie_over else v >= cut
        out[k] = "leaf" if leaf else ("small" if v >= small_min else "rest")
    return out


def status_as_of_span(v):
    """((earliest, latest) possible day, problem) of a status_as_of value: '' -> (None, ''); a day is itself; a year
    and month covers its first to its last day; a year Jan. 1 to Dec. 31; anything else -> (None, problem)."""
    k, prob = status_as_of_key(v)
    if k is None:
        return None, prob
    y, mo, d = int(k[0]), k[1], k[2]
    if mo == "13":
        return (_dt.date(y, 1, 1), _dt.date(y, 12, 31)), ""
    mo = int(mo)
    if d == "32":
        nxt = _dt.date(y + (mo == 12), mo % 12 + 1, 1)
        return (_dt.date(y, mo, 1), nxt - _dt.timedelta(days=1)), ""
    day = _dt.date(y, mo, int(d))
    return (day, day), ""


def latest_members(members, sao_of):
    """Round 5 (2): the members among the latest: those with a status_as_of that no other member's is strictly
    later than (the other's earliest possible day after this one's latest possible day). A member without one is
    never among them. sao_of(m) gives the member's status_as_of."""
    span = {m: status_as_of_span(sao_of(m))[0] for m in members}
    have = [m for m in members if span[m] is not None]
    return [m for m in have if not any(span[o][0] > span[m][1] for o in have if o != m)]


def state_basis(members, named_of):
    """Round 5 (1): the members a group's state and "with Epstein" are taken over: the named ones (NAMED) when the
    group has any, else all (a group whose every member is first-name only)."""
    named = [m for m in members if named_of(m) in NAMED]
    return named if named else list(members)


def strongest_named_by(values):
    """Round 5 (3): count_group_named_by of a group whose members carry `values`: surname if any is, else thread if
    any is, else first_name_or_initials when every member is; else not_in_preview (stand-in rows only)."""
    v = set(values)
    for x in ("surname", "thread"):
        if x in v:
            return x
    return "first_name_or_initials" if v == {"first_name_or_initials"} else GATES_NAMED_BY_PREVIEW


def check_fig_c_values(rows):
    """Problems with the closed lists of a fig_c table: unknown mark_kind, role, universe_rest key; [] when clean."""
    bad = []
    for r in rows:
        k = r.get("mark_kind")
        if k not in MARK_C:
            bad.append(f"{r.get('mark_id')}: mark_kind {k!r}")
        elif k == "year_segment" and r.get("role") not in ROLES_C:
            bad.append(f"{r.get('mark_id')}: role {r.get('role')!r}")
        elif k == "universe_rest" and r.get("key") not in UNIVERSE_REST_C:
            bad.append(f"{r.get('mark_id')}: universe_rest key {r.get('key')!r}")
    return bad


def check_fig_b_values(rows):
    """Problems with the closed lists of a fig_b table: unknown mark_kind or count key; [] when clean."""
    bad = []
    for r in rows:
        k = r.get("mark_kind")
        if k not in ("meta", "count", "event"):
            bad.append(f"{r.get('mark_id')}: mark_kind {k!r}")
        elif k == "count" and r.get("key") not in COUNT_B_ALL:
            bad.append(f"{r.get('mark_id')}: count key {r.get('key')!r}")
        elif k == "meta" and r.get("key") not in META_B:
            bad.append(f"{r.get('mark_id')}: meta key {r.get('key')!r}")
    return bad


def detail_of(r):
    """(value, problem) of the detail column, read under either of its names; a problem when the two differ."""
    vals = [r[c] for c in DETAIL_COLUMNS if c in r]
    if len(set(vals)) > 1:
        return vals[0], f"{DETAIL_COLUMNS[0]} {vals[0]!r} and {DETAIL_COLUMNS[1]} {vals[1]!r} differ"
    return (vals[0] if vals else ""), ""


def check_named_by(rows):
    """Problems with gates_named_by and its detail column (either name) in a documents, facts or events table; []
    when clean. A row whose readers give no role (not_there and the like) may leave gates_named_by empty."""
    bad = []
    for r in rows:
        rid = r.get("doc") or r.get("event_id") or r.get("mark_id")
        v = r.get("gates_named_by", "")
        if v not in GATES_NAMED_BY and v not in (GATES_NAMED_BY_PREVIEW, ""):
            bad.append(f"{rid}: gates_named_by {v!r}")
        dv, prob = detail_of(r)
        if prob:
            bad.append(f"{rid}: {prob}")
        if dv not in GATES_NAMED_BY_DETAIL:
            bad.append(f"{rid}: gates_named_by_detail {dv!r}")
        if dv and v != "first_name_or_initials":
            bad.append(f"{rid}: detail {dv!r} with gates_named_by {v!r}")
        if v == "first_name_or_initials" and any(c in r for c in DETAIL_COLUMNS) and not dv:
            bad.append(f"{rid}: gates_named_by first_name_or_initials with an empty detail")
    return bad


def meta_with_ids(rows):
    """Meta rows that carry row ids (a meta row carries a value only, never the ids behind it); [] when clean."""
    return [f"{r.get('mark_id')}: meta {r.get('key')!r} carries row_ids" for r in rows
            if r.get("mark_kind") == "meta" and r.get("row_ids", "").strip()]


TIER_C = {"leaf", "small"}
