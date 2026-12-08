"""recount_form_c.py TABLES_DIR: recounts every number of the figure "the documents by year, then by subject
and name" from the tables. It reads fig_c.tsv, documents.tsv and names.tsv only, prints every count, and exits 1
when any count differs from the figure table. Written apart from the program that built the tables.
Subjects and names are counted over the documents of the five headline roles."""
import csv, sys, collections
D = sys.argv[1]
rd = lambda n: list(csv.DictReader(open(f"{D}/{n}", newline=""), delimiter="\t"))
fig, docs, names = rd("fig_c.tsv"), rd("documents.tsv"), rd("names.tsv")
H = ("sent_by_gates", "carries_his_message", "sent_to_gates", "carries_message_to_him", "written_about")
bad = []
def eq(what, a, b):
    if a != b: bad.append((what, a, b))
by = collections.defaultdict(list)
for r in fig: by[r["mark_kind"]].append(r)
meta = {r["key"]: r["value"] for r in by["meta"]}
eq("meta rows with ids", [r["key"] for r in by["meta"] if r["row_ids"].strip()], [])
eq("rows not checked or flagged", [d["doc"] for d in docs if d["row_status"] != "checked" or d["flagged_victim_or_minor"] != "no"], [])
role = collections.Counter(d["gates_role"] for d in docs)
head = [d for d in docs if d["gates_role"] in H]; hid = {d["doc"] for d in head}
eq("total", int(by["total"][0]["value"]), len(head))
eq("total row_ids", set(by["total"][0]["row_ids"].split(";")), hid)
seg = collections.Counter(); 
for r in by["year_segment"]: seg[(r["role"], r["key"])] = int(r["value"])
mine = collections.Counter((d["gates_role"], d["year_of_printed_date"] or "none") for d in docs if d["gates_role"] != "outside")
eq("year segments", dict(seg), dict(mine))
yt = {r["key"]: int(r["value"]) for r in by["year_total"]}
eq("year totals", yt, dict(collections.Counter(d["year_of_printed_date"] or "none" for d in head)))
rest = {r["key"]: int(r["value"]) for r in by["universe_rest"]}
mr = {"named_in_passing": role["named_in_passing"], "first_name_or_initials": role["first_name_or_initials"]}
mr.update(collections.Counter(d["gates_role_read"] for d in docs if d["gates_role"] == "outside"))
eq("universe rest", rest, mr)
eq("universe", int(meta["universe_documents"]), len(docs) + int(meta["left_out_open"]) + int(meta["left_out_flagged"]))
eq("documents_in_figure", int(meta["documents_in_figure"]), len(head) + role["named_in_passing"])
sub = collections.Counter()
for d in head:
    for s in [x for x in d["subjects"].split(";") if x]: sub[s] += 1
eq("subjects", {r["key"]: int(r["value"]) for r in by["subject"]}, dict(sub))
byid = {n["name_id"]: n for n in names}
people = [n for n in names if n["name_proof"] == "full_name" and not n["principal"].strip()]
drawn = {r["key"]: r for r in by["name"]}
for k, r in drawn.items():
    n = byid.get(k)
    if not n or n not in people: bad.append(("drawn mark is not a person row", k)); continue
    ids = set(x for x in n["doc_ids"].split(";") if x)
    eq("name value " + k, (int(r["value"]), r["label"]), (len(ids), n["name_as_printed"]))
    if not ids <= hid: bad.append(("name ids outside the headline", k))
vals = sorted((int(n["documents"]) for n in people), reverse=True)
leaf_n, small_min = int(meta["tier_leaf_count"]), int(meta["tier_small_min"])
cut = vals[leaf_n - 1] if len(vals) >= leaf_n else 0
tie = sum(1 for v in vals if v == cut) > 1 and sum(1 for v in vals if v >= cut) > leaf_n
for n in people:
    v = int(n["documents"]); want = None
    if v > cut or (v == cut and not tie): want = "leaf"
    elif v >= small_min: want = "small"
    got = drawn.get(n["name_id"], {}).get("tier")
    if want != got: bad.append(("tier", n["name_as_printed"], v, want, got))
def hangs(n, seen):
    for x in [y for y in n["possibly_same_as"].split(";") if y]:
        if x in drawn: return True
        if x in byid and x not in seen:
            seen.add(x)
            if hangs(byid[x], seen): return True
    return False
nrest = [n for n in people if n["name_id"] not in drawn and not hangs(n, set())]
eq("names_rest", int(by["names_rest"][0]["value"]), len(nrest))
ow = set()
for n in names:
    if n["name_proof"] == "one_word": ow.update(x for x in n["doc_ids"].split(";") if x)
eq("names_unresolved", int(by["names_unresolved"][0]["value"]), len(ow))
if not ow <= hid: bad.append(("names_unresolved ids outside the headline", len(ow - hid)))
pairs = sorted({tuple(sorted((r["mark_id"], x))) for r in by["name"] for x in r["possibly_same_as"].split(";") if x})
lab = {r["mark_id"]: r["label"] for r in by["name"]}
print("total", len(head), {h: role[h] for h in H}); print("below the line and outside:", mr)
print("left out: open", meta["left_out_open"], "flagged", meta["left_out_flagged"], "| universe", meta["universe_documents"], "| scope", meta.get("names_and_subjects_scope"))
print("detail:", dict(collections.Counter(d["gates_named_by_detail"] for d in docs if d["gates_named_by_detail"])))
print("year totals:", "; ".join(f"{k} {v}" for k, v in sorted(yt.items())))
print("subjects:", "; ".join(f"{k} {v}" for k, v in sub.most_common()))
print("names: drawn", len(drawn), "leaf", sum(1 for r in drawn.values() if r["tier"] == "leaf"), "small", sum(1 for r in drawn.values() if r["tier"] == "small"), "| names_rest", len(nrest), "| names_unresolved", len(ow))
print("leaves:", "; ".join(f"{r['label']} {r['value']}" for r in by["name"] if r["tier"] == "leaf"))
print("small:", "; ".join(f"{r['label']} {r['value']}" for r in by["name"] if r["tier"] == "small"))
print("linked pairs among drawn names:", [(lab[a], lab[b]) for a, b in pairs])
print("DIFFERENCES:", bad if bad else "none"); sys.exit(1 if bad else 0)
