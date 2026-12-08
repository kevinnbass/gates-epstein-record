"""Form (c): THE DOCUMENTS BY YEAR, THEN BY SUBJECT AND NAME (bars by year, then a fan from one total to every name
with its number).

Draws ONLY from a one-row-per-mark figure table (fig_schema.py, FIG_C_COLUMNS). Nothing is counted or typed here
except the fixed wording the owner set (common.py).

  a row of year bars, each stacked by the five roles of the headline total (sent by Gates, carrying a message of
  his, sent to him, carrying a message to him, written about him) with its total; named in passing hangs below the
  line as a lighter band, outside the total, and beside it a second band for the documents in which no page prints
  "Gates" (role first_name_or_initials), also outside every total; then a fan from the total (a black trunk) to two
  branches: what the pages record (subjects,
  each with its count of documents) and who they name (full names only, never Gates or Epstein: every leaf name with
  its count; the small list with counts; one count for the other full names and one for unresolved first names).
  The foot gives the rest of the universe as counts.
  Refuses (exit 2): a row flagged for a victim or a minor; a role it has no colour for; a universe_rest key or
  mark_kind outside fig_schema's lists; a drawn name that is a bare first name; a total or a year total that is not
  the sum of the five headline roles (named in passing and first_name_or_initials never count in any total); a
  meta row that carries row_ids (a meta row carries a count only).
  A table holding made-up fixture rows (row_status fixture_made_up) is drawn with a second band, "PREVIEW FROM
  FIXTURES: SOME ROWS ARE MADE UP".
  The elements table names, for each element drawn from a meta row (the universe, the state, the names scope), that
  row's own mark_id in the figure table.

Usage (read before running; there is no --help):
  build_c.py --figure FIG_C.tsv --out DIR [--elements PATH] [--no-band] [--no-render]
  --no-band is honored ONLY when every row has row_status 'checked'; otherwise the script refuses (exit 3) and
  writes nothing. Without --no-band the band "LAYOUT TEST ON AN UNCHECKED FIRST READING: NOT FOR POSTING" is drawn
  across the image and every file name begins PREVIEW_NOT_FOR_POSTING__.
Exit: 0 built; 2 usage or table error; 3 refused; 4 a layout check failed.
Render with a Python 3 that has playwright and Pillow (common.py says which browser it uses).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import pairs_line_end  # noqa: E402  (round 8)
from common import (BAND_TEXT, FIXTURE_BAND_TEXT, PREFIX, STATE_WORDING, UNIVERSE_TMPL,  # noqa
                    FLOOR_LINE_C, COUNT_LINE_C, FLAGGED_SENTENCE_C, LEFT_OUT_WORDS_C, PAIRS_PREFIX_C, SUBJ_NOTE_C,
                    NAMES_NOTE_C, SUBJ_NOTE_C_NOSCOPE, NAMES_NOTE_C_NOSCOPE,
                    all_checked, band_css, band_html, esc, fmt_int, has_fixture_rows, need_columns, read_tsv, render,
                    write_json, write_tsv)
from fig_schema import (FIG_C_COLUMNS, HEADLINE_ROLES_C, OUTSIDE_ROLES_C, ROLES_C, UNIVERSE_REST_C,  # noqa: E402
                        check_fig_c_values, meta_with_ids)

W = 2400
PAD = 64
BAND_EDGE = 54
PAPER, CARD, INK, MUTED, RULE = "#f6f3ec", "#fffdf9", "#1c1c1c", "#6b665e", "#ddd6c9"
ROLE_ORDER = HEADLINE_ROLES_C            # stacked above the line, bottom to top; named_in_passing hangs below
# Two mirror pairs share a hue: from him (red: his own, then his message carried in another's email) and to him
# (blue: sent to him, then a message to him carried in another's email); the carried one of each pair is the light
# shade. Written about him is gold. The two bands below the line are pale and edged: named in passing warm grey
# with a long dash, the first-name band lilac with a dotted edge, so neither reads as a headline role or as the other.
ROLE_COL = {"sent_by_gates": "#a3271c", "carries_his_message": "#ee8f72", "sent_to_gates": "#2f6bc0",
            "carries_message_to_him": "#93b6e6", "written_about": "#d9a441", "named_in_passing": "#d6ccbb",
            "first_name_or_initials": "#e3daf0"}
HANG_STROKE = {"named_in_passing": ("#b3a892", "4 3"), "first_name_or_initials": ("#7f6ba6", "2 3")}
HANG_NUM_COL = {"named_in_passing": "#6b665e", "first_name_or_initials": "#5c4d80"}
ROLE_FIRST = {"sent_by_gates": "sent by Bill Gates", "carries_his_message": "carrying a message of Bill Gates's",
              "sent_to_gates": "sent to Bill Gates", "carries_message_to_him": "carrying a message to Bill Gates",
              "written_about": "written about Bill Gates"}
ROLE_NEXT = {"sent_by_gates": "sent by him", "carries_his_message": "carrying a message of his",
             "sent_to_gates": "sent to him", "carries_message_to_him": "carrying a message to him",
             "written_about": "written about him"}
# The universe line of the foot: for first_name_or_initials the words after {n} are the owner's, word for word
# (2026-12-08, its point 7)
REST_WORDS = {"named_in_passing": ("", " name Gates in passing (below the line)"),
              "first_name_or_initials": ("", " print only a first name, initials or a handle that both readers took "
                                             "for him (the lighter band below the line)"),
              "foundation_or_companies_only": ("", " name only his foundation or companies"),
              "other_person_named_gates": ("", " name another person called Gates"),
              "not_there": ("", " do not name him")}
# The foot sentence that says what the lighter band is, word for word as the owner gave it (2026-12-08, point 6)
FNI_FOOT = ("The lighter band below the line, beside named in passing: documents in which no page prints the name "
            "Gates. Two readers each took a \"Bill\", a \"BG\" or a handle in them for him. They are outside every "
            "count in the headline and above the line.")
SUBJ_COL, NAME_COL = "#8c8272", "#2f6bc0"
LEAF_H = 44
BAR_MAX = 300
VAL_BAR_MAX = 430
NAMES_SCOPE_FOOT = {
    "documents_in_figure": "",
    "all_documents_read": "Preview: name counts are over every document read, not only the documents counted here.",
}


class Page:
    def __init__(self):
        self.elements = []

    def el(self, tag, eid, text, kind, mark_id="-", col="script", val="", cls="", style="", attrs=""):
        self.elements.append({"image": 1, "eid": eid, "kind": kind, "text": text, "mark_id": mark_id,
                              "source_column": col, "source_value": str(val) if val != "" else text})
        c = f" class='{cls}'" if cls else ""
        s = f" style='{style}'" if style else ""
        return f"<{tag}{c}{s} {attrs} data-eid='{esc(eid)}'>{esc(text)}</{tag}>"


def load(path):
    head, rows = read_tsv(path)
    need_columns(path, head, FIG_C_COLUMNS)
    bad = check_fig_c_values(rows)
    if bad:
        raise SystemExit(f"{path}: values outside the column contract: {bad[:5]}")
    bad = meta_with_ids(rows)
    if bad:
        raise SystemExit(f"{path}: {bad[0]}; a meta row carries a count only")
    meta = {r["key"]: r for r in rows if r["mark_kind"] == "meta"}
    for k in ("universe_documents", "state", "tier_leaf_count", "tier_leaf_max", "tier_small_min"):
        if k not in meta:
            raise SystemExit(f"{path}: no meta row {k}")
    sc = meta.get("names_and_subjects_scope")
    if sc is not None and sc["value"] != "headline_roles":      # round 7: the owner's one value
        raise SystemExit(f"{path}: names_and_subjects_scope {sc['value']!r}; this script draws only 'headline_roles' "
                         f"(subjects and names counted over the documents of the five headline roles)")
    tot = [r for r in rows if r["mark_kind"] == "total"]
    if len(tot) != 1:
        raise SystemExit(f"{path}: {len(tot)} total rows")
    segs = [r for r in rows if r["mark_kind"] == "year_segment"]
    for r in segs:
        if r["role"] not in ROLES_C:
            raise SystemExit(f"{path}: {r['mark_id']} role {r['role']!r} has no colour or verb")
    head_sum = sum(int(r["value"]) for r in segs if r["role"] in HEADLINE_ROLES_C)
    if int(tot[0]["value"]) != head_sum:
        raise SystemExit(f"{path}: total {tot[0]['value']} is not the sum of the headline roles ({head_sum}); "
                         f"named in passing and first_name_or_initials never count in it")
    for t in (r for r in rows if r["mark_kind"] == "year_total"):
        ys = sum(int(r["value"]) for r in segs if r["key"] == t["key"] and r["role"] in HEADLINE_ROLES_C)
        if int(t["value"]) != ys:
            raise SystemExit(f"{path}: year total {t['key']} is {t['value']}, its headline-role segments sum to {ys}; "
                             f"the bands below the line never count in it")
    flagged = [r["mark_id"] for r in rows if r.get("flagged_victim_or_minor") != "no"]
    if flagged:
        raise SystemExit(f"{path}: {len(flagged)} rows not marked flagged_victim_or_minor 'no' (first "
                         f"{flagged[0]}); nothing drawn")
    for r in rows:
        if r["mark_kind"] == "name" and len(r["label"].replace(",", " ").split()) < 2:
            raise SystemExit(f"{path}: {r['mark_id']} would draw the bare first name {r['label']!r}")
    return rows, meta, tot[0], segs


def year_keys(rows):
    ys = sorted({r["key"] for r in rows if r["mark_kind"] in ("year_total", "year_segment") and r["key"] != "none"})
    keys = [str(y) for y in range(int(ys[0]), int(ys[-1]) + 1)] if ys else []
    if any(r["key"] == "none" for r in rows if r["mark_kind"] == "year_total"):
        keys.append("none")
    return keys


def years_svg(P, rows, segs, width):
    keys = year_keys(rows)
    totals = {r["key"]: r for r in rows if r["mark_kind"] == "year_total"}
    vmax = max([int(r["value"]) for r in totals.values()] + [1])
    slot = width / len(keys)
    bw = min(78, slot * 0.62)
    top, base = 46, 46 + BAR_MAX
    parts = [f"<line x1='0' y1='{base}' x2='{width}' y2='{base}' stroke='{INK}' stroke-width='2' data-axis='{base}'/>"]
    roles_present = [g for g in ROLE_ORDER if any(s["role"] == g for s in segs)]
    hang_roles = [g for g in OUTSIDE_ROLES_C if any(s["role"] == g for s in segs)]
    hangs = {g: {s["key"]: s for s in segs if s["role"] == g} for g in hang_roles}
    hang_max = max([max(3.0, int(s["value"]) / vmax * BAR_MAX) for g in hang_roles for s in hangs[g].values()]
                   + [0.0])
    hang = any(hangs.values())
    lab_y = base + (hang_max + 34 if hang else 0)
    for i, y in enumerate(keys):
        cx = slot * (i + 0.5)
        yy = base
        for g in roles_present:
            s = next((s for s in segs if s["key"] == y and s["role"] == g), None)
            if not s:
                continue
            v = int(s["value"])
            h = max(3.0, v / vmax * BAR_MAX)
            yy -= h
            parts.append(f"<rect x='{cx - bw / 2:.1f}' y='{yy:.1f}' width='{bw:.1f}' height='{h - 1.5:.1f}' "
                         f"fill='{ROLE_COL[g]}' data-seg='{s['mark_id']}' data-value='{v}' data-h='{h:.2f}' "
                         f"data-role='{g}'/>")
        t = totals.get(y)
        if t and int(t["value"]):
            parts.append(P.el("text", f"ytot.{y}", fmt_int(t["value"]), "number", t["mark_id"], "value", t["value"],
                              attrs=f"x='{cx:.1f}' y='{yy - 10:.1f}' text-anchor='middle' font-size='26' "
                                    f"font-weight='700' fill='{INK}'"))
        # the bands below the line: one per outside role, side by side when both are in the table
        n_h = len(hang_roles)
        hw = (bw - 12) if n_h == 1 else min(46.0, slot * 0.30)
        for j, g in enumerate(hang_roles):
            s = hangs[g].get(y)
            if not s:
                continue
            hx = cx if n_h == 1 else cx + (j - (n_h - 1) / 2) * (hw + 10)
            v = int(s["value"])
            h = max(3.0, v / vmax * BAR_MAX)
            stroke, dash = HANG_STROKE[g]
            parts.append(f"<rect x='{hx - hw / 2:.1f}' y='{base + 3:.1f}' width='{hw:.1f}' height='{h - 1.5:.1f}' "
                         f"fill='{ROLE_COL[g]}' stroke='{stroke}' stroke-dasharray='{dash}' "
                         f"data-seg='{s['mark_id']}' data-value='{v}' data-h='{h:.2f}' data-role='{g}'/>")
            eid = f"yhang.{y}" if g == "named_in_passing" else f"yfni.{y}"
            parts.append(P.el("text", eid, fmt_int(v), "number", s["mark_id"], "value", v,
                              attrs=f"x='{hx:.1f}' y='{base + h + 24:.1f}' text-anchor='middle' font-size='19' "
                                    f"font-weight='600' fill='{HANG_NUM_COL[g]}'"))
        lab = "no printed year" if y == "none" else y
        if y == "none":
            parts.append(P.el("text", "ylab.none.1", "no printed", "axis", "-", "key", "none",
                              attrs=f"x='{cx:.1f}' y='{lab_y + 30}' text-anchor='middle' font-size='20' "
                                    f"fill='{MUTED}' font-weight='600'"))
            parts.append(P.el("text", "ylab.none.2", "year", "axis", "-", "key", "none",
                              attrs=f"x='{cx:.1f}' y='{lab_y + 52}' text-anchor='middle' font-size='20' "
                                    f"fill='{MUTED}' font-weight='600'"))
        else:
            parts.append(P.el("text", f"ylab.{y}", lab, "axis", "-", "key", y,
                              attrs=f"x='{cx:.1f}' y='{lab_y + 32}' text-anchor='middle' font-size='24' "
                                    f"fill='{INK}' font-weight='700'"))
    h = lab_y + 62
    return f"<svg width='{width}' height='{h}' viewBox='0 0 {width} {h}'>{''.join(parts)}</svg>", h, roles_present


def wrap_estimate(items, width, cw):
    line, lines = 0, 1
    for it in items:
        w = len(it) * cw + 30
        if line + w > width:
            lines += 1
            line = w
        else:
            line += w
    return lines


def drawn_names(rows):
    """The name marks in the order drawn: the leaves, then the small list, each by documents, then label."""
    key = (lambda r: (-int(r["value"]), r["label"].lower()))
    return sorted((r for r in rows if r["mark_kind"] == "name" and r["tier"] == "leaf"), key=key) + \
        sorted((r for r in rows if r["mark_kind"] == "name" and r["tier"] == "small"), key=key)


def linked_pairs(rows):
    """Round 7, the owner's point 1: each pair of drawn marks that possibly_same_as links, once, in the order of the
    list (the pair stands where its first member is drawn; its second member is the later one)."""
    order = drawn_names(rows)
    pos = {r["mark_id"]: j for j, r in enumerate(order)}
    pairs = []
    for r in order:
        for o in sorted((x for x in r.get("possibly_same_as", "").split(";") if x.strip() in pos),
                        key=lambda x: pos[x.strip()]):
            if pos[o.strip()] > pos[r["mark_id"]]:
                pairs.append((r, order[pos[o.strip()]]))
    return pairs


def fan_html(P, rows, total, width, small_h_measured=None, scoped=False):
    subs = [r for r in rows if r["mark_kind"] == "subject"]
    leaves = [r for r in rows if r["mark_kind"] == "name" and r["tier"] == "leaf"]
    small = [r for r in rows if r["mark_kind"] == "name" and r["tier"] == "small"]
    rest = [r for r in rows if r["mark_kind"] == "names_rest"]
    unres = [r for r in rows if r["mark_kind"] == "names_unresolved"]
    subs.sort(key=lambda r: (-int(r["value"]), r["label"]))
    leaves.sort(key=lambda r: (-int(r["value"]), r["label"].lower()))
    small.sort(key=lambda r: (-int(r["value"]), r["label"].lower()))
    X_LEAF, X_BAR, X_NUM = 1000, 1640, width - 30
    head_h = 54
    y = 30
    blocks = []
    sub_top = y + head_h
    y = sub_top + len(subs) * LEAF_H
    names_head = y + 50
    name_top = names_head + head_h
    y = name_top + len(leaves) * LEAF_H
    small_items = [f"{r['label']} {fmt_int(r['value'])}" for r in small]
    small_lines = wrap_estimate(small_items, width - X_LEAF - 30, 11.4) if small else 0
    small_top = y + 22
    small_h = (42 + small_lines * 31 + 14) if small else 0
    if small and small_h_measured:
        small_h = int(small_h_measured) + 6
    rest_top = small_top + small_h
    H = rest_top + (50 if rest else 0) + (42 if unres else 0) + 20
    # value scales: one per branch
    smax = max([int(r["value"]) for r in subs] + [1])
    nmax = max([int(r["value"]) for r in leaves + small] + [1])
    svg = []
    # trunk and the two branch bars
    sub_mid = (sub_top + sub_top + len(subs) * LEAF_H) / 2
    name_mid = (name_top + name_top + len(leaves) * LEAF_H) / 2
    trunk_top, trunk_bot = sub_mid - 40, name_mid + 40
    tx = 330
    svg.append(f"<rect x='{tx}' y='{trunk_top:.1f}' width='24' height='{trunk_bot - trunk_top:.1f}' fill='{INK}'/>")
    gx = 820
    for (mid, top_, n, col) in ((sub_mid, sub_top, len(subs), SUBJ_COL), (name_mid, name_top, len(leaves), NAME_COL)):
        bh = max(60, n * LEAF_H * 0.55)
        svg.append(f"<path d='M{tx + 24},{mid - 30:.1f} C{(tx + gx) / 2},{mid - 30:.1f} {(tx + gx) / 2},"
                   f"{mid - bh / 2:.1f} {gx},{mid - bh / 2:.1f} L{gx},{mid + bh / 2:.1f} C{(tx + gx) / 2},"
                   f"{mid + bh / 2:.1f} {(tx + gx) / 2},{mid + 30:.1f} {tx + 24},{mid + 30:.1f} Z' fill='{col}' "
                   f"opacity='0.22'/>")
        svg.append(f"<rect x='{gx}' y='{mid - bh / 2:.1f}' width='16' height='{bh:.1f}' fill='{col}'/>")
        for j in range(n):
            ly = top_ + (j + 0.5) * LEAF_H
            sy = mid - bh / 2 + (j + 0.5) * bh / max(n, 1)
            svg.append(f"<path d='M{gx + 16},{sy:.1f} C{(gx + X_LEAF) / 2},{sy:.1f} {(gx + X_LEAF) / 2},{ly:.1f} "
                       f"{X_LEAF - 22},{ly:.1f}' fill='none' stroke='{col}' stroke-width='2.2' opacity='0.55'/>")
    if small:
        sy = name_mid + max(60, len(leaves) * LEAF_H * 0.55) / 2 - 4
        ly = small_top + 22
        svg.append(f"<path d='M{gx + 16},{sy:.1f} C{(gx + X_LEAF) / 2},{sy:.1f} {(gx + X_LEAF) / 2},{ly:.1f} "
                   f"{X_LEAF - 22},{ly:.1f}' fill='none' stroke='{NAME_COL}' stroke-width='2.2' opacity='0.55' "
                   f"stroke-dasharray='6 5'/>")
    html = []
    # total label
    html.append(f"<div class='tot' style='top:{(trunk_top + trunk_bot) / 2 - 110:.0f}px'>"
                + P.el("div", "fan.name", "Bill Gates", "fixed", cls="tn")
                + P.el("div", "fan.atleast", "at least", "fixed", cls="ta")
                + P.el("div", "fan.total", fmt_int(total["value"]), "number", total["mark_id"], "value",
                       total["value"], cls="tv")
                + P.el("div", "fan.docs", "documents", "fixed", cls="td") + "</div>")
    # branch labels
    html.append(f"<div class='br' style='top:{sub_mid - 62:.0f}px'>"
                + P.el("div", "fan.br.subj", "What the pages record", "fixed", cls="bt")
                + branch_note(P, "subj2", SUBJ_NOTE_C, SUBJ_NOTE_C_NOSCOPE, total, scoped) + "</div>")
    html.append(f"<div class='br' style='top:{name_mid - 62:.0f}px'>"
                + P.el("div", "fan.br.names", "Who the pages name", "fixed", cls="bt")
                + branch_note(P, "names2", NAMES_NOTE_C, NAMES_NOTE_C_NOSCOPE, total, scoped)
                + "</div>")
    # headers over leaf blocks
    html.append(f"<div class='lh' style='top:{sub_top - 44}px'>"
                + P.el("span", "fan.h.subj", "SUBJECTS", "fixed") + "</div>")
    html.append(f"<div class='lh' style='top:{name_top - 44}px'>"
                + P.el("span", "fan.h.names", "NAMES", "fixed") + "</div>")

    def leaf(r, j, top_, vmax, col, kind):
        ly = top_ + j * LEAF_H
        v = int(r["value"])
        bl = max(2.0, v / vmax * VAL_BAR_MAX)
        svg.append(f"<rect x='{X_BAR}' y='{ly + 13}' width='{bl:.1f}' height='{LEAF_H - 26}' rx='3' fill='{col}' "
                   f"opacity='0.85' data-leaf='{r['mark_id']}' data-value='{v}' data-w='{bl:.2f}'/>")
        svg.append(f"<rect x='{X_LEAF - 22}' y='{ly + LEAF_H / 2 - 7}' width='14' height='14' rx='2' fill='{col}'/>")
        return (f"<div class='leaf fit' data-fit='{r['mark_id']}' style='top:{ly}px'>"
                + P.el("span", f"{r['mark_id']}.label", r["label"], kind, r["mark_id"], "label", cls="ll")
                + (P.el("span", f"{r['mark_id']}.title", r["title_as_printed"], "title", r["mark_id"],
                        "title_as_printed", cls="lt") if r.get("title_as_printed") else "")
                + "</div>"
                + f"<div class='num' style='top:{ly}px'>"
                + P.el("span", f"{r['mark_id']}.value", fmt_int(v), "number", r["mark_id"], "value", v) + "</div>")
    for j, r in enumerate(subs):
        html.append(leaf(r, j, sub_top, smax, SUBJ_COL, "subject"))
    for j, r in enumerate(leaves):
        html.append(leaf(r, j, name_top, nmax, NAME_COL, "name"))
    if small:
        lo, hi = min(int(r["value"]) for r in small), max(int(r["value"]) for r in small)
        items = "".join(f"<span class='si'>" + P.el("span", f"{r['mark_id']}.label", r["label"], "name",
                                                       r["mark_id"], "label", cls="sn")
                        + P.el("span", f"{r['mark_id']}.value", fmt_int(r["value"]), "number", r["mark_id"],
                               "value", r["value"], cls="sv") + "</span>" for r in small)
        html.append(f"<div class='small fitv' data-fit='small' style='top:{small_top}px; height:{small_h}px'>"
                    + "<div class='sh'>" + P.el("span", "small.n", fmt_int(len(small)), "number", "-",
                                                "count of small-tier name rows", len(small))
                    + P.el("span", "small.p1", " more names, each in ", "fixed")
                    + P.el("span", "small.lo", fmt_int(lo), "number", "-", "min value of small-tier rows", lo)
                    + P.el("span", "small.p2", " to ", "fixed")
                    + P.el("span", "small.hi", fmt_int(hi), "number", "-", "max value of small-tier rows", hi)
                    + P.el("span", "small.p3", " documents:", "fixed") + "</div>"
                    + f"<div class='sl'>{items}</div></div>")
    if rest:
        r = rest[0]
        html.append(f"<div class='rest' style='top:{rest_top}px'>"
                    + P.el("span", "rest.p0", "and ", "fixed")
                    + P.el("span", "rest.n", fmt_int(r["value"]), "number", r["mark_id"], "value", r["value"])
                    + P.el("span", "rest.p1", " " + (r["label"] or "more full names in fewer documents, listed in "
                                                     "the table"), "label", r["mark_id"], "label")
                    + "</div>")
    if unres:
        r = unres[0]
        html.append(f"<div class='rest' style='top:{rest_top + (50 if rest else 0)}px'>"
                    + P.el("span", "unres.n", fmt_int(r["value"]), "number", r["mark_id"], "value", r["value"])
                    + P.el("span", "unres.p1", " " + r["label"], "label", r["mark_id"], "label")
                    + "</div>")
    fan = (f"<div class='fan' style='height:{H}px'><svg class='fansvg' width='{width}' height='{H}' "
           f"viewBox='0 0 {width} {H}'>{''.join(svg)}</svg>{''.join(html)}</div>")
    return fan, H


def branch_note(P, part, words, words_noscope, total, scoped):
    """Round 7 (points 3 and 8): the branch notes say 'among the <total>', the number taken from the total mark,
    when the table counts subjects and names over the headline roles (names_and_subjects_scope); otherwise (the
    preview fixtures) the same note without it."""
    if not scoped:
        return P.el("div", f"fan.br.{part}", words_noscope, "fixed", cls="bs")
    return ("<div class='bs'>" + P.el("span", f"fan.br.{part}.p1", words[0], "fixed")
            + P.el("span", f"fan.br.{part}.n", fmt_int(total["value"]), "number", total["mark_id"], "value",
                   total["value"])
            + P.el("span", f"fan.br.{part}.p2", words[1], "fixed") + "</div>")


def css(H, band):
    return f"""
    html, body {{ margin: 0; padding: 0; background: {PAPER} }}
    body {{ font-family: 'Inter', sans-serif; color: {INK}; -webkit-font-smoothing: antialiased }}
    #wrap {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {PAPER} }}
    .inner {{ position: absolute; left: {PAD}px; top: {BAND_EDGE + 36 if band else 44}px; width: {W - 2 * PAD}px }}
    .kick {{ font: 700 26px/1.2 'Inter'; letter-spacing: 3px; color: {MUTED}; text-transform: uppercase;
             border-bottom: 1.5px solid {RULE}; padding-bottom: 12px }}
    .kick2 {{ font: 700 24px/1.2 'Inter'; letter-spacing: 2px; color: #a3412f; text-transform: uppercase;
              margin-top: 22px }}
    h1 {{ font: 700 66px/1.12 'Noto Serif', serif; margin: 10px 0 0; max-width: 2150px }}
    .sub {{ font: 400 29px/1.4 'Inter'; color: #4a463f; margin-top: 14px; max-width: 2200px }}
    .card {{ background: {CARD}; border: 1.5px solid {RULE}; border-radius: 10px; padding: 22px 30px;
             margin-top: 24px }}
    .card h2 {{ font: 700 27px/1.2 'Inter'; margin: 0 0 6px }}
    .legend {{ display: flex; gap: 34px; font: 500 24px/1.2 'Inter'; color: #3b3832; margin: 4px 0 4px }}
    .legend .li {{ white-space: nowrap }}
    .legend.below {{ margin-top: 10px }} .legend .lb {{ font-weight: 700; color: {MUTED} }}
    .legend .sw {{ display: inline-block; width: 22px; height: 22px; border-radius: 3px; vertical-align: -4px;
                  margin-right: 8px }}
    .fan {{ position: relative }}
    .fansvg {{ position: absolute; left: 0; top: 0 }}
    .tot {{ position: absolute; left: 0; width: 310px }}
    .tn {{ font: 700 38px/1.15 'Inter' }} .ta {{ font: 600 26px/1.2 'Inter'; color: {MUTED}; margin-top: 10px }}
    .tv {{ font: 700 64px/1.05 'Noto Serif', serif }} .td {{ font: 600 26px/1.2 'Inter'; color: {MUTED} }}
    .br {{ position: absolute; left: 400px; width: 400px }}
    .bt {{ font: 700 28px/1.2 'Inter' }} .bs {{ font: 400 22px/1.3 'Inter'; color: {MUTED}; margin-top: 4px }}
    .lh {{ position: absolute; left: 1000px; font: 700 22px/1 'Inter'; letter-spacing: 2px; color: #a3412f }}
    .leaf {{ position: absolute; left: 1000px; width: 620px; height: {LEAF_H}px; display: flex; align-items: center;
             gap: 12px; white-space: nowrap; overflow: hidden }}
    .ll {{ font: 700 27px/1 'Inter' }} .lt {{ font: 400 21px/1 'Inter'; color: {MUTED} }}
    .num {{ position: absolute; right: 30px; height: {LEAF_H}px; display: flex; align-items: center;
            font: 700 27px/1 'Inter' }}
    .small {{ position: absolute; left: 1000px; right: 30px; overflow: hidden }}
    .sh {{ font: 700 26px/1.3 'Inter'; margin-bottom: 8px }}
    .sl {{ font: 400 21px/1.48 'Inter'; color: #2b2925 }}
    .si {{ margin-right: 22px; white-space: nowrap; display: inline-block }}
    .sv {{ color: {MUTED}; margin-left: 6px; font-weight: 600 }}
    .rest {{ position: absolute; left: 1000px; font: 600 24px/1.3 'Inter'; color: #3b3832 }}
    .foot {{ position: absolute; left: {PAD}px; bottom: {(BAND_EDGE if band else 0) + 24}px; width: {W - 2 * PAD}px;
             border-top: 1.5px solid {RULE}; padding-top: 12px; font: 400 21px/1.42 'Inter'; color: #4a463f }}
    .foot b {{ color: {INK} }}
    {band_css(W, H) if band else ''}
    """


def build(rows, meta, total, segs, band, H, small_h=None, fixture=False):
    P = Page()
    roles_present = [g for g in ROLE_ORDER if any(s["role"] == g for s in segs)]
    verbs = [ROLE_FIRST[g] if j == 0 else ROLE_NEXT[g] for j, g in enumerate(roles_present)]
    phrase = ", ".join(verbs[:-1]) + (", or " if len(verbs) > 2 else (" or " if len(verbs) == 2 else "")) + verbs[-1]
    uni = UNIVERSE_TMPL.format(n=fmt_int(meta["universe_documents"]["value"]))
    keys = year_keys(rows)
    yrs = [k for k in keys if k != "none"]
    body = [P.el("div", "kicker", "Bill Gates and Jeffrey Epstein · the documents by year, then by subject and "
                 "name", "fixed", cls="kick"),
            P.el("div", "kicker2", f"{yrs[0]} to {yrs[-1]}, by the year each document prints", "fixed",
                 "-", "year range of year rows", f"{yrs[0]}|{yrs[-1]}", cls="kick2")]
    t = (P.el("span", "title.p1", "At least ", "fixed")
         + P.el("span", "title.total", fmt_int(total["value"]), "number", total["mark_id"], "value", total["value"])
         + P.el("span", "title.p2", f" documents {phrase}", "fixed", "-",
                "headline roles of year_segment rows", ",".join(roles_present)))
    body.append(f"<h1>{t}</h1>")
    s = (P.el("span", "sub.p1", "Counted in " + uni + ", each in the year it prints, then by what its pages record "
              "and whom they name. ", "fixed", meta["universe_documents"]["mark_id"], "value", meta["universe_documents"]["value"])
         + P.el("span", "sub.state", STATE_WORDING[meta["state"]["value"]], "state", meta["state"]["mark_id"], "value",
                meta["state"]["value"]))
    body.append(f"<div class='sub'>{s}</div>")
    ysvg, yh, _ = years_svg(P, rows, segs, W - 2 * PAD - 64)
    below = [g for g in OUTSIDE_ROLES_C if any(x["role"] == g for x in segs)]

    def lg_item(g):
        return (f"<span class='li'><span class='sw' style='background:{ROLE_COL[g]}"
                + (f"; border: 2px dashed {HANG_STROKE[g][0]}; box-sizing: border-box" if g in HANG_STROKE else "")
                + "'></span>"
                + P.el("span", f"legend.{g}", next(x["label"] for x in segs if x["role"] == g), "legend", "-",
                       "label of year_segment rows", g) + "</span>")
    lg = "<div class='legend'>" + "".join(lg_item(g) for g in roles_present) + "</div>"
    if below:
        # round 2: the bands below the line get a legend row of their own, so no one reads them into a stack
        lg += ("<div class='legend below'>" + P.el("span", "legend.below", "Below the line, outside every total:",
                                                   "fixed", cls="lb")
               + "".join(lg_item(g) for g in below) + "</div>")
    body.append("<div class='card'>" + P.el("h2", "years.h", "Documents each year, by how Gates figures in them",
                                            "fixed") + f"{lg}{ysvg}</div>")
    scoped = meta.get("names_and_subjects_scope", {}).get("value") == "headline_roles"
    fan, fh = fan_html(P, rows, total, W - 2 * PAD - 64, small_h, scoped)
    body.append(f"<div class='card'>{fan}</div>")
    left = "left_out_open" in meta and "left_out_flagged" in meta      # round 7, point 2
    foot = [P.el("b", "foot.floor", FLOOR_LINE_C, "fixed"),
            " " + P.el("span", "foot.count", COUNT_LINE_C + ("" if left else FLAGGED_SENTENCE_C), "fixed")]
    rest_rows = {r["key"]: r for r in rows if r["mark_kind"] == "universe_rest"}
    if rest_rows:
        parts = [P.el("span", "foot.rest.p0", "Also among the " + fmt_int(meta["universe_documents"]["value"])
                      + " documents: ", "fixed", meta["universe_documents"]["mark_id"], "value", meta["universe_documents"]["value"])]
        for j, k in enumerate([k for k in UNIVERSE_REST_C if k in rest_rows]):
            r = rest_rows[k]
            parts.append(P.el("span", f"foot.rest.{k}", fmt_int(r["value"]), "number", r["mark_id"], "value",
                              r["value"])
                         + P.el("span", f"foot.rest.{k}.w", REST_WORDS[k][1] + ("; " if j < len(rest_rows) - 1
                                                                                  or left else "."), "fixed"))
        if left:    # round 7, point 2: the line reaches the universe; the two counts from the meta rows
            fl, op = meta["left_out_flagged"], meta["left_out_open"]
            parts += [P.el("span", "foot.left.n", fmt_int(int(fl["value"]) + int(op["value"])), "number", "-",
                           "left_out_flagged+left_out_open", f"{fl['value']}+{op['value']}"),
                      P.el("span", "foot.left.w1", LEFT_OUT_WORDS_C[0], "fixed"),
                      P.el("span", "foot.left.flagged", fmt_int(fl["value"]), "number", fl["mark_id"], "value",
                           fl["value"]),
                      P.el("span", "foot.left.w2", LEFT_OUT_WORDS_C[1], "fixed"),
                      P.el("span", "foot.left.open", fmt_int(op["value"]), "number", op["mark_id"], "value",
                           op["value"]),
                      P.el("span", "foot.left.w3", LEFT_OUT_WORDS_C[2], "fixed")]
        foot.append("<br>" + "".join(parts))
    pairs = linked_pairs(rows)
    if pairs:       # round 7, point 1: a foot line made from possibly_same_as
        pp = [P.el("span", "foot.pairs.p0", PAIRS_PREFIX_C, "fixed")]
        for j, (a_, b_) in enumerate(pairs):
            pp += [P.el("span", f"foot.pairs.{j}.a.label", a_["label"], "name", a_["mark_id"], "label", a_["label"]),
                   P.el("span", f"foot.pairs.{j}.and", " and ", "fixed"),
                   P.el("span", f"foot.pairs.{j}.b.label", b_["label"], "name", b_["mark_id"], "label", b_["label"])]
            sep = "; " if j < len(pairs) - 1 else pairs_line_end(b_["label"])
            if sep:     # round 8: no empty span when the last name already ends the line with its own '.'
                pp.append(P.el("span", f"foot.pairs.{j}.sep", sep, "fixed"))
        foot.append("<br>" + "".join(pp))
    if any(x["role"] == "first_name_or_initials" for x in segs):
        foot.append("<br>" + P.el("span", "foot.fni", FNI_FOOT, "fixed", "-", "script: FNI_FOOT",
                                  "first_name_or_initials"))
    scope = meta.get("names_scope", {}).get("value", "documents_in_figure")
    if NAMES_SCOPE_FOOT.get(scope):
        foot.append(" " + P.el("span", "foot.scope", NAMES_SCOPE_FOOT[scope], "fixed", meta["names_scope"]["mark_id"], "value",
                               scope))
    foot.append("<br>" + P.el("span", "foot.src", "Source: U.S. Justice Department, Epstein releases (document "
                              "numbers in the table).", "sources"))
    doc = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>form c</title><style>" + css(H, band)
           + "</style></head><body><div id='wrap'><div class='inner'>" + "".join(body) + "</div><div class='foot'>"
           + "".join(foot) + "</div>" + (band_html(fixture) if band else "") + "</div></body></html>")
    if band:
        if fixture:
            P.elements.append({"image": 1, "eid": "band.fixture", "kind": "band", "text": FIXTURE_BAND_TEXT,
                               "mark_id": "-", "source_column": "script", "source_value": "FIXTURE_BAND_TEXT"})
        P.elements += [{"image": 1, "eid": f"band.{x}", "kind": "band", "text": BAND_TEXT, "mark_id": "-",
                        "source_column": "script", "source_value": "BAND_TEXT"} for x in ("diag", "top", "bottom")]
    return doc, P.elements


def parse_args(argv):
    a = {"--figure": None, "--out": None, "--elements": None, "--no-band": False, "--no-render": False}
    i = 1
    while i < len(argv):
        k = argv[i]
        if k in ("--no-band", "--no-render"):
            a[k] = True
            i += 1
        elif k in a and i + 1 < len(argv):
            a[k] = argv[i + 1]
            i += 2
        else:
            raise SystemExit(f"unknown or incomplete argument {k!r}; read the docstring of build_c.py")
    for k in ("--figure", "--out"):
        if not a[k]:
            raise SystemExit(f"missing {k}")
    return a


def main(argv):
    try:
        a = parse_args(argv)
        rows, meta, total, segs = load(a["--figure"])
    except SystemExit as e:
        print(f"build_c: {e}")
        return 2
    checked = all_checked(rows)
    if a["--no-band"] and not checked:
        bad = sum(1 for r in rows if r.get("row_status") != "checked")
        print(f"build_c: REFUSED: --no-band asked, but {bad} input rows are not 'checked'; nothing written")
        return 3
    band = not (a["--no-band"] and checked)
    fixture = has_fixture_rows(rows)
    prefix = PREFIX if band else ""
    out = Path(a["--out"])
    out.mkdir(parents=True, exist_ok=True)
    hp = out / f"{prefix}c.html"
    H = 6000
    doc, els = build(rows, meta, total, segs, band, H, fixture=fixture)
    hp.write_text(doc, encoding="utf-8")
    info = None
    if not a["--no-render"]:
        info = render(hp, None, W, H, shots=False)
        m = info["measures"]
        small_h = (m["sh"]["height"] + 8 + m["sl"]["height"] + 4) if m.get("sl") else None
        doc, els = build(rows, meta, total, segs, band, H, small_h, fixture=fixture)
        hp.write_text(doc, encoding="utf-8")
        info = render(hp, None, W, H, shots=False)
        inner_bottom = info["measures"]["inner"]["bottom"]
        foot_h = info["measures"]["foot"]["height"]
        H = int(math.ceil(inner_bottom + 30 + foot_h + 24 + (BAND_EDGE if band else 0)))
        doc, els = build(rows, meta, total, segs, band, H, small_h, fixture=fixture)
        hp.write_text(doc, encoding="utf-8")
        info = render(hp, out / f"{prefix}c.png", W, H)
        info["image"] = 1
        write_json(out / f"{prefix}c_render_info.json", [info])
    el_path = Path(a["--elements"]) if a["--elements"] else out / "elements_c.tsv"
    write_tsv(el_path, ["image", "eid", "kind", "text", "mark_id", "source_column", "source_value"], els)
    print(f"build_c: 1 image of {W}x{H} (band {'ON' if band else 'off'}); {len(els)} elements -> {el_path}")
    if info:
        o = sum(len(info[x]) for x in ("overflow_rows", "stray", "overlaps", "outside", "notin", "invisible"))
        print(f"  stray {len(info['stray'])}; rows too wide {len(info['overflow_rows'])}; overlaps "
              f"{len(info['overlaps'])}; outside {len(info['outside'])}; invisible {len(info['invisible'])}")
        if o:
            print("  detail:", {k: info[k][:4] for k in ("overflow_rows", "stray", "overlaps", "outside", "invisible")
                                if info[k]})
        return 4 if o else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
