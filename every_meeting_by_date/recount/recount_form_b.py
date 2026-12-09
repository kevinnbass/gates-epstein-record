#!/usr/bin/env python3
"""recount_form_b.py TABLES_DIR STATUS_TSV [DAYS_TSV]: recounts every number of the figure "every meeting by
date" from its tables. It reads events.tsv, event_documents.tsv, fig_b.tsv and fig_b_days.tsv in TABLES_DIR and
the status rulings (STATUS_TSV), and recounts the marks, the different days and the day counts, the groups
shown held and shown held with Epstein, and, fact by fact, that every mark reported held has a deciding fact the
status rulings list as held. With DAYS_TSV (the day rulings) it also recounts on which day each day-dated mark
stands (day_of_thing or day_of_message) and the split day counts. It prints one line per count (table value,
recount), ends "RECOUNT EQUAL" when every count agrees, and exits 1 on any difference. Reads only."""
import csv, sys, collections
T, S = sys.argv[1], sys.argv[2]
def rd(p, quoted=True):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t") if quoted else csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
ev = {r["event_id"]: r for r in rd(T + "/events.tsv")}
ed = rd(T + "/event_documents.tsv")
fb = rd(T + "/fig_b.tsv")
days = {r["key"]: r for r in rd(T + "/fig_b_days.tsv")}
st = {r["fact_id"]: r for r in rd(S, quoted=False)}
marks = [r for r in fb if r["mark_kind"] == "event"]
ids = [r["mark_id"].replace("b-event-", "") for r in marks]
bad = []
def cmp(name, table, mine):
    ok = str(table) == str(mine)
    print(("ok   " if ok else "DIFF ") + name + ": table " + str(table) + ", recount " + str(mine))
    if not ok: bad.append(name)
val = {r["key"]: r["value"] for r in fb if r["mark_kind"] in ("count", "meta")}
cmp("marks (events_drawn)", val["events_drawn"], len(marks))
missing = [i for i in ids if i not in ev]
cmp("marks that are rows of events.tsv", len(ids), len(ids) - len(missing))
M = [ev[i] for i in ids if i in ev]
cmp("marks checked, Gates a party, named by surname or thread", len(M), sum(1 for e in M if e["row_status"] == "checked" and e["gates_party"] == "yes" and e["gates_named_by"] in ("surname", "thread")))
dayM = [e for e in M if e["date_precision"] == "day"]
d_all = sorted({e["date"] for e in dayM})
d_party = sorted({e["date"] for e in dayM if e["epstein_party"] == "yes"})
d_held = sorted({e["date"] for e in dayM if e["status"] == "reported_held"})
d_heldE = sorted({e["date"] for e in dayM if e["status"] == "reported_held" and e["status_with_epstein"] == "yes"})
cmp("different_days", days["different_days"]["value"], len(d_all))
cmp("different_days_epstein_party", days["different_days_epstein_party"]["value"], len(d_party))
cmp("different_days_reported_held", days["different_days_reported_held"]["value"], len(d_held))
cmp("different_days_reported_held_with_epstein", days["different_days_reported_held_with_epstein"]["value"], len(d_heldE))
cmp("row_ids of different_days are the days", days["different_days"]["row_ids"].replace(" ", ""), ";".join(d_all))
by_year = collections.Counter(d[:4] for d in d_all)
for y in sorted(by_year): cmp("different_days_" + y, days.get("different_days_" + y, {}).get("value", "absent"), by_year[y])
cmp("years sum to different_days", len(d_all), sum(by_year.values()))
groups = collections.defaultdict(list)
for e in ev.values():
    if e["count_group"]: groups[e["count_group"]].append(e)
drawn = {ev[i]["count_group"] for i in ids if i in ev}
def named(g): return [e for e in groups[g] if e["gates_named_by"] in ("surname", "thread") and e["row_status"] == "checked" and e["gates_party"] == "yes"]
held = [g for g in drawn if any(e["status"] == "reported_held" for e in named(g))]
heldE = [g for g in held if any(e["status"] == "reported_held" and e["status_with_epstein"] == "yes" for e in named(g))]
cmp("groups drawn", val["drawn"], len(drawn))
cmp("groups shown held", val["shown_held"], len(held))
cmp("groups shown held with Epstein", val["shown_held_epstein"], len(heldE))
cmp("set + shown_held + proposed + called_off = drawn", val["drawn"], sum(int(val[k]) for k in ("set", "shown_held", "proposed", "called_off")))
facts_of = collections.defaultdict(list)
for r in ed: facts_of[r["event_id"]].append(r)
no_basis = []; wrong_decider = []; heldE_no_basis = []
for e in M:
    if e["status"] != "reported_held": continue
    dec = [r for r in facts_of[e["event_id"]] if r.get("decides_status") == "yes" and r.get("status_used") == "reported_held"]
    listed = [r for r in dec if st.get(r["fact_id"], {}).get("held_for_figure") == "yes"]
    if not listed: no_basis.append(e["event_id"])
    if [r for r in dec if st.get(r["fact_id"], {}).get("held_for_figure") == "no"]: wrong_decider.append(e["event_id"])
    if e["status_with_epstein"] == "yes" and not [r for r in listed if st[r["fact_id"]]["epstein_at_it"] == "yes"]: heldE_no_basis.append(e["event_id"])
cmp("held marks without a deciding fact the status table lists as held", 0, len(no_basis))
cmp("held marks decided by a fact the status table lists as not held", 0, len(wrong_decider))
cmp("held-with-Epstein marks without a deciding fact listed with Epstein at it", 0, len(heldE_no_basis))
cmp("marks open for a status never re-read", 0, sum(1 for e in ev.values() if "status_not_reread" in e["open_fields"]))
if len(sys.argv) > 3 and "day_is" not in fb[0]:
    cmp("fig_b.tsv has the column day_is", "yes", "no")
elif len(sys.argv) > 3:
    import re, datetime
    dt = {r["fact_id"]: r for r in rd(sys.argv[3], quoted=False)}
    fbm = {r["mark_id"].replace("b-event-", ""): r for r in marks}
    cmp("day_is is the last column of fig_b.tsv and of events.tsv", "day_is day_is", list(fb[0].keys())[-1] + " " + list(next(iter(ev.values())).keys())[-1])
    def facts(e): return [x for x in e["fact_ids"].split(";") if x]
    def expect(e):
        if e["date_precision"] != "day": return ""
        if e["date_basis"] in ("event_date", "derived"): return "day_of_thing"
        r = [dt.get(f, {}).get("day_is_ruling", "NOT LISTED") for f in facts(e)]
        r = [x for x in r if x != "no_thing_for_gates"]
        if not r: return "NO FACT LEFT"
        if "day_of_thing" in r: return "day_of_thing"
        return "day_of_message" if all(x == "day_of_message" for x in r) else "NOT LISTED"
    wrong = [i for i in ids if i in ev and (fbm[i]["day_is"] != expect(ev[i]) or ev[i]["day_is"] != fbm[i]["day_is"])]
    cmp("marks whose day_is differs from the owner's rule or between the two tables", 0, len(wrong))
    if wrong: print("     first: " + "; ".join(i + " table " + repr(fbm[i]["day_is"]) + " rule " + repr(expect(ev[i])) for i in wrong[:6]))
    cmp("count and meta rows and month-dated marks with a day_is", 0, sum(1 for r in fb if r["day_is"] and (r["mark_kind"] != "event" or r["date_precision"] != "day")))
    gone = {f for f, r in dt.items() if r["day_is_ruling"] == "no_thing_for_gates"}
    cmp("marks resting only on facts ruled no_thing_for_gates", 0, sum(1 for e in M if facts(e) and all(f in gone for f in facts(e))))
    cmp("events of only such facts that are open with owner_no_thing_for_gates", sum(1 for e in ev.values() if facts(e) and all(f in gone for f in facts(e))), sum(1 for e in ev.values() if facts(e) and all(f in gone for f in facts(e)) and e["row_status"] == "open" and "owner_no_thing_for_gates" in e["open_fields"]))
    cmp("marks open for a day never read", 0, sum(1 for e in ev.values() if "day_not_read" in e["open_fields"]))
    where = collections.defaultdict(set)
    for e in ev.values():
        for f in facts(e): where[f].add(e["date"])
    cmp("facts with a date ruling that stand in no event of that date", 0, sum(1 for f, r in dt.items() if r["date_ruling"] and r["date_ruling"] not in where.get(f, set())))
    D = collections.defaultdict(list)
    for e in dayM: D[e["date"]].append(e)
    thing = sorted(d for d, es in D.items() if any(e["day_is"] == "day_of_thing" for e in es))
    mess = sorted(d for d in D if d not in thing)
    thingP = sorted(d for d, es in D.items() if any(e["day_is"] == "day_of_thing" and e["epstein_party"] == "yes" for e in es))
    messP = sorted(d for d in d_party if d not in thingP)
    heldT = sorted(d for d, es in D.items() if any(e["status"] == "reported_held" and e["day_is"] == "day_of_thing" for e in es))
    heldET = sorted(d for d, es in D.items() if any(e["status"] == "reported_held" and e["status_with_epstein"] == "yes" and e["day_is"] == "day_of_thing" for e in es))
    def row(k, mine):
        cmp(k, days.get(k, {}).get("value", "absent"), len(mine))
        cmp("row_ids of " + k, days.get(k, {}).get("row_ids", "absent").replace(" ", ""), ";".join(mine))
    row("different_days_of_thing", thing); row("different_days_of_message_only", mess)
    row("different_days_of_thing_epstein_party", thingP); row("different_days_of_message_only_epstein_party", messP)
    row("different_days_reported_held_of_thing", heldT); row("different_days_reported_held_with_epstein_of_thing", heldET)
    cmp("of_thing + of_message_only = different_days", len(d_all), len(thing) + len(mess))
    cmp("the two Epstein-party rows = different_days_epstein_party", len(d_party), len(thingP) + len(messP))
    for y in sorted(by_year):
        ty = [d for d in thing if d[:4] == y]; my = [d for d in mess if d[:4] == y]
        cmp("different_days_of_thing_" + y, days.get("different_days_of_thing_" + y, {}).get("value", "absent"), len(ty))
        cmp("different_days_of_message_only_" + y, days.get("different_days_of_message_only_" + y, {}).get("value", "absent"), len(my))
    cmp("held marks that stand on a message's day only", 0, sum(1 for e in dayM if e["status"] == "reported_held" and e["day_is"] != "day_of_thing"))
    def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower().replace("=", ""))
    docd = [(datetime.date.fromisoformat(e["date"]), norm(e["words"]), e["event_id"]) for e in dayM if e["date_basis"] == "document_date" and len(norm(e["words"])) >= 12]
    twice = sorted({tuple(sorted((a[2], b[2]))) for a in docd for b in docd if a[1] == b[1] and abs((a[0] - b[0]).days) == 1})
    cmp("one sentence drawn on two neighbouring message days", 0, len(twice))
    if twice: print("     " + "; ".join(a + "/" + b for a, b in twice[:6]))
    print("split: " + str(len(thing)) + " days of the thing (" + str(len(thingP)) + " with Epstein a party), " + str(len(mess)) + " days of a message only (" + str(len(messP)) + "); held " + str(len(d_held)) + " (" + str(len(heldT)) + " of the thing), with Epstein " + str(len(d_heldE)) + " (" + str(len(heldET)) + ")")
print("RECOUNT " + ("EQUAL" if not bad else "DIFFERS: " + "; ".join(bad)))
sys.exit(1 if bad else 0)
