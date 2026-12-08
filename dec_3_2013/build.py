#!/usr/bin/env python3
"""Draw the card "December 3, 2013: three released documents, one day" from strings.tsv and five page renders.

    python3 -I -B build.py --strings strings.tsv --pages pages --out out

What it reads: strings.tsv (tab-separated, csv quoting; one row per string read from the page images, with the column
may_be_set_in_type) and pages/ (five page renders at 200 dpi and pages/SHA256SUMS). Nothing else.
What it writes into --out: crops/*.png (pixel boxes cut from the renders with Pillow, resampled only to fit, never
edited), figure.html (the page the picture is rendered from), figure.png (3000 wide), figure_1200.png,
render_info.json (the layout facts measured in the browser), elements.tsv (every text element of the picture and
where its words come from) and crops.tsv (every crop box).
Refusals (exit 2, nothing rendered): a render whose sha256 differs from pages/SHA256SUMS; a string id the card names
that is not in strings.tsv; a row set in type whose may_be_set_in_type is not "yes"; a header field that is not a
field of its row; a curly quotation mark in the card's own words. Exit 4: a layout check failed (text wider than its
box, overlapping text, anything outside the picture, a height over 3750). Exit 0: drawn.
Rendering needs Python 3 with playwright and Pillow, and a Chromium: playwright's own, or the browser named by the
environment variable CHROME_PATH, or google-chrome, chromium or chromium-browser on PATH.
"""
import argparse
import csv
import hashlib
import html
import json
import os
import shutil
import sys
from pathlib import Path

W, HMAX = 3000, 3750
PAPER, CARD, INK, MUTED, RULE, RED, KICK2 = "#f6f3ec", "#fffdf9", "#1c1c1c", "#6b665e", "#ddd6c9", "#a3271c", "#a3412f"

# ------------------------------------------------------------------ the card's words
# kind "set": a string of strings.tsv, whole (field None) or one " | " field of a header (field = index).
# kind "label", "joining", "foot", "caption": the card's own words; check.py tests each against its rules.
TITLE = "December 3, 2013: three released documents, one day"
KICK = "U.S. Justice Department, Epstein releases"
SECOND = ('The 2013 thread prints only "Bill". Epstein\'s schedule for the same day prints "Appt w/Bill Gates(?)". '
          'In 2019 an email from Epstein\'s address to Bill Gates names the day, the city and the airport.')
FOOT = [
    ("foot.order", "The thread is shown in the page's own order, read from the bottom up: page 2, then page 1."),
    ("foot.arranges", "The thread arranges a meeting. The schedule lists the appointment as to be decided; the 2019 "
                      "email speaks of a meeting at the airport in Washington that day. None of these pages reports "
                      "the meeting held."),
    ("foot.bill", 'The thread prints "Bill"; no page of it prints "Gates".'),
    ("foot.type", "Lines in type are copied as printed; [bar] marks a black bar. Page crops are cut from renders at "
                  "200 dpi, black bars as released, nothing redrawn."),
    ("foot.source", "Source: U.S. Justice Department, Epstein releases: EFTA01752808 (pages EFTA01752808 and "
                    "EFTA01752809), EFTA00284873 (pages EFTA00284873 and EFTA00284874), EFTA02605231."),
]

# crops: id, render file, page number as printed, box (x0, y0, x1, y1; x1 and y1 exclusive), largest width shown
CROPS = {
    "c1": ("EFTA01752808-p-2.png", "EFTA01752809", (190, 1165, 1470, 1512), 1300),
    "c2": ("EFTA01752808-p-1.png", "EFTA01752808", (190, 190, 1220, 847), 1300),
    "c3": ("EFTA00284873-p-1.png", "EFTA00284873", (236, 1880, 660, 1917), 1300),
    "c4": ("EFTA00284873-p-2.png", "EFTA00284874", (236, 785, 1445, 1646), 1300),
    "c5": ("EFTA02605231-p-1.png", "EFTA02605231", (90, 222, 1610, 490), 1300),
}

ROWS = [
    {
        "n": "1", "kick": "The day before", "date": "Dec. 2, 2013", "datenote": "Six of its messages are dated December 2, 2013. The top one is stamped Tuesday, December 3, 2013 "
                    "3:34:46 AM.",
        "doc": "EFTA01752808 · an email thread",
        "items": [
            ("set", "T1", 3, "subj"),
            ("set", "T6", 0, "hdr"),
            ("set", "T8", None, "q"),
            ("set", "T9", None, "red"),
            ("set", "T10", 0, "hdr"),
            ("set", "T11", None, "q"),
            ("set", "T12", None, "q"),
            ("label", "A signature on the thread:", None, "hdr"),
            ("set", "T14", None, "q"),
            ("set", "T17", 0, "hdr"),
            ("set", "T18", None, "q"),
            ("set", "T19", 0, "hdr", "r1.c1"),
            ("set", "T19", 3, "hdr"),
            ("set", "T19", 1, "hdr"),
            ("set", "T20", None, "q"),
        ],
        "crops": [("c1", "EFTA01752809 (page 2 of the thread), as released"),
                  ("c2", "EFTA01752808 (page 1 of the thread, top), as released")],
    },
    {
        "n": "2", "kick": "The day", "date": "Dec. 3, 2013", "datenote": "A Tuesday.",
        "doc": "EFTA00284873 · Epstein's schedule for December 2013",
        "items": [
            ("set", "S1", None, "hdr"),
            ("set", "S3", None, "q"),
            ("set", "S4", None, "q"),
            ("set", "S5", None, "red"),
            ("set", "S6", None, "q"),
        ],
        "crops": [("c3", "EFTA00284873, the day's header, as released"),
                  ("c4", "EFTA00284874, the same day, as released")],
    },
    {
        "n": "3", "kick": "Five years later", "date": "Jan. 13, 2019", "datenote": "",
        "doc": "EFTA02605231 · an email",
        "items": [
            ("set", "E1", 0, "hdr"),
            ("set", "E1", 1, "hdr"),
            ("set", "E1", 2, "hdr"),
            ("set", "E2", None, "red"),
        ],
        "crops": [("c5", "EFTA02605231, as released")],
    },
]

CURLY = "‘’‚‛“”„‟«»"


def die(msg, code=2):
    print("build: " + msg)
    sys.exit(code)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_strings(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    head = rows[0]
    out = {}
    for r in rows[1:]:
        if not r:
            continue
        if len(r) != len(head):
            die(f"{path}: a row has {len(r)} fields, the header {len(head)}")
        d = dict(zip(head, r))
        out[d["string_id"]] = d
    return out


def piece(row, field):
    if field is None:
        return row["text_as_printed"]
    parts = row["text_as_printed"].split(" | ")
    if field >= len(parts):
        die(f"{row['string_id']}: no field {field}")
    return parts[field]


def esc(s):
    return html.escape(s, quote=True)


def check_pages(pages):
    sums = {}
    for line in (pages / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = h
    for f, _, _, _ in CROPS.values():
        if f not in sums:
            die(f"{f} is not listed in SHA256SUMS")
        if sha256_file(pages / f) != sums[f]:
            die(f"{f}: sha256 differs from SHA256SUMS")
    return sums


def cut_crops(pages, out):
    from PIL import Image
    (out / "crops").mkdir(parents=True, exist_ok=True)
    info = {}
    for cid, (f, efta, box, maxw) in CROPS.items():
        im = Image.open(pages / f).convert("RGB")
        x0, y0, x1, y1 = box
        if not (0 <= x0 < x1 <= im.size[0] and 0 <= y0 < y1 <= im.size[1]):
            die(f"{cid}: box {box} is not inside {f} {im.size}")
        c = im.crop(box)
        scale = min(1.0, maxw / c.size[0])
        if scale < 1.0:
            c = c.resize((round(c.size[0] * scale), round(c.size[1] * scale)), Image.LANCZOS)
        p = out / "crops" / f"{cid}.png"
        c.save(p, optimize=False)
        info[cid] = {"file": f, "page_efta": efta, "box": box, "scale": round(scale, 4), "w": c.size[0],
                     "h": c.size[1], "png": f"crops/{cid}.png", "sha256": sha256_file(p)}
    return info


def build_html(strings, crops):
    elements = []   # eid, kind, string_id, field, red, text

    def el(eid, kind, text, sid="", field="", red="no"):
        if kind != "set" and any(c in text for c in CURLY):
            die(f"{eid}: a curly mark in the card's own words")
        elements.append({"eid": eid, "kind": kind, "string_id": sid, "field": "" if field is None else str(field),
                         "red": red, "text": text})
        return f"data-eid='{esc(eid)}'"

    parts = []
    parts.append(f"<div class='kick' {el('kick', 'label', KICK)}>{esc(KICK)}</div>")
    parts.append(f"<h1 {el('title', 'joining', TITLE)}>{esc(TITLE)}</h1>")
    parts.append(f"<div class='second' {el('second', 'joining', SECOND, red='yes')}>{esc(SECOND)}</div>")
    for ri, row in enumerate(ROWS, start=1):
        r = f"r{ri}"
        left = (f"<div class='left'><div class='num' {el(r + '.num', 'label', row['n'])}>{esc(row['n'])}</div>"
                f"<div class='rk' {el(r + '.kick', 'label', row['kick'])}>{esc(row['kick'])}</div>"
                f"<div class='rd' {el(r + '.date', 'label', row['date'])}>{esc(row['date'])}</div>")
        if row["datenote"]:
            left += f"<div class='rn' {el(r + '.datenote', 'label', row['datenote'])}>{esc(row['datenote'])}</div>"
        left += "</div>"
        mid = [f"<div class='doc' {el(r + '.doc', 'label', row['doc'])}>{esc(row['doc'])}</div>"]
        reds = 0
        k = 0
        for item in row["items"]:
            kind, ref, field, cls = item[:4]
            if len(item) > 4:       # an element with its own id; the numbered elements are counted without it
                eid = item[4]
            else:
                k += 1
                eid = f"{r}.{k:02d}"
            if kind == "label":
                mid.append(f"<div class='{cls}' {el(eid, 'label', ref)}>{esc(ref)}</div>")
                continue
            if ref not in strings:
                die(f"{eid}: string {ref} is not in strings.tsv")
            srow = strings[ref]
            if srow["may_be_set_in_type"] != "yes":
                die(f"{eid}: string {ref} is marked {srow['may_be_set_in_type']!r}: not for set type")
            text = piece(srow, field)
            red = "yes" if cls == "red" else "no"
            reds += cls == "red"
            mid.append(f"<div class='{cls}' {el(eid, 'set', text, ref, field, red)}>{esc(text)}</div>")
        if reds != 1:
            die(f"{r}: {reds} red phrases; one per row")
        right = ["<div class='right'>"]
        for cid, cap in row["crops"]:
            c = crops[cid]
            right.append(f"<figure><img data-crop='{cid}' src='{c['png']}' width='{c['w']}' height='{c['h']}' "
                         f"alt=''><figcaption {el(cid + '.cap', 'caption', cap)}>{esc(cap)}</figcaption></figure>")
        right.append("</div>")
        parts.append(f"<div class='row' id='{r}'>{left}<div class='mid'>{''.join(mid)}</div>{''.join(right)}</div>")
        if ri < len(ROWS):
            parts.append("<div class='link'><div class='stem'></div><div class='tip'></div></div>")
    foot = "".join(f"<p {el(eid, 'foot', t)}>{esc(t)}</p>" for eid, t in FOOT)
    parts.append(f"<div class='foot'>{foot}</div>")

    css = f"""
    html, body {{ margin: 0; padding: 0; background: {PAPER} }}
    body {{ font-family: 'Inter', sans-serif; color: {INK}; -webkit-font-smoothing: antialiased }}
    #wrap {{ position: relative; width: {W}px; background: {PAPER}; overflow: hidden }}
    .inner {{ padding: 56px 70px 48px }}
    .kick {{ font: 700 30px/1.2 'Inter'; letter-spacing: 3px; color: {MUTED}; text-transform: uppercase }}
    h1 {{ font: 700 88px/1.22 'Noto Serif', serif; margin: 14px 0 0 }}
    .second {{ font: 700 44px/1.32 'Inter'; color: {RED}; margin-top: 22px; max-width: 2800px }}
    .row {{ display: flex; gap: 44px; background: {CARD}; border: 2px solid {RULE}; border-radius: 14px;
            padding: 28px 40px; margin-top: 30px }}
    .link {{ height: 40px; margin: 0 0 -30px 120px; position: relative }}
    .link .stem {{ position: absolute; left: 0; top: 0; width: 8px; height: 28px; background: {RED} }}
    .link .tip {{ position: absolute; left: -12px; top: 26px; width: 0; height: 0; border-left: 16px solid transparent;
                  border-right: 16px solid transparent; border-top: 20px solid {RED} }}
    .left {{ width: 400px; flex: none }}
    .num {{ width: 96px; height: 96px; border-radius: 48px; background: {INK}; color: #fff;
            font: 800 58px/96px 'Inter'; text-align: center }}
    .rk {{ font: 800 34px/1.2 'Inter'; letter-spacing: 3px; text-transform: uppercase; color: {KICK2}; margin-top: 26px }}
    .rd {{ font: 700 76px/1.22 'Noto Serif', serif; margin-top: 14px }}
    .rn {{ font: 500 30px/1.3 'Inter'; color: {MUTED}; margin-top: 18px }}
    .mid {{ width: 1000px; flex: none }}
    .doc {{ font: 800 32px/1.25 'Inter'; color: {INK}; border-bottom: 2px solid {RULE}; padding-bottom: 12px;
            margin-bottom: 8px }}
    .subj {{ font: 600 32px/1.3 'Inter'; color: {MUTED}; margin: 8px 0 6px }}
    .hdr {{ font: 600 29px/1.3 'Inter'; color: {MUTED}; margin-top: 16px; overflow-wrap: anywhere }}
    .q {{ font: 400 37px/1.34 'Inter'; color: {INK}; border-left: 6px solid {RULE}; padding-left: 20px;
          margin-top: 8px; overflow-wrap: anywhere }}
    .red {{ font: 700 48px/1.32 'Noto Serif', serif; color: {RED}; border-left: 6px solid {RED}; padding-left: 20px;
            margin-top: 10px; overflow-wrap: anywhere }}
    .right {{ flex: 1; display: flex; flex-direction: column; gap: 30px; align-items: flex-start }}
    figure {{ margin: 0 }}
    figure img {{ display: block; outline: 2px solid {RULE} }}
    figcaption {{ font: 600 26px/1.3 'Inter'; color: {MUTED}; margin-top: 10px }}
    .foot {{ margin-top: 34px; border-top: 2px solid {RULE}; padding-top: 18px }}
    .foot p {{ font: 400 29px/1.4 'Inter'; color: #4a463f; margin: 6px 0 0 }}
    """
    doc = ("<!doctype html><html><head><meta charset='utf-8'><style>" + css + "</style></head><body>"
           "<div id='wrap'><div class='inner'>" + "".join(parts) + "</div></div></body></html>\n")
    return doc, elements


MEASURE_JS = """() => {
  const W = %d;
  const H = document.getElementById('wrap').getBoundingClientRect().height;
  const els = [...document.querySelectorAll('[data-eid]')].map(e => {
    const r = e.getBoundingClientRect();
    return {eid: e.dataset.eid, text: e.textContent, x: r.x, y: r.y, w: r.width, h: r.height,
            lines: [...e.getClientRects()].map(q => ({x: q.x, y: q.y, w: q.width, h: q.height})),
            clipped: e.scrollWidth > e.clientWidth + 1};
  });
  const imgs = [...document.querySelectorAll('img[data-crop]')].map(e => {
    const r = e.getBoundingClientRect();
    return {eid: 'crop.' + e.dataset.crop, x: r.x, y: r.y, w: r.width, h: r.height,
            natural: [e.naturalWidth, e.naturalHeight], complete: e.complete && e.naturalWidth > 0};
  });
  const stray = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = tw.nextNode())) {
    if (n.textContent.trim() && !n.parentElement.closest('[data-eid]')) stray.push(n.textContent.trim());
  }
  const boxes = [];
  for (const e of els) for (const q of e.lines) if (q.w > 0 && q.h > 0) boxes.push({eid: e.eid, ...q});
  for (const i of imgs) boxes.push({eid: i.eid, x: i.x, y: i.y, w: i.w, h: i.h});
  const lap = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    if (a.eid === b.eid) continue;
    const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    if (ix > 2 && iy > Math.max(2, 0.2 * Math.min(a.h, b.h))) lap.push([a.eid, b.eid, Math.round(ix), Math.round(iy)]);
  }
  const all = els.map(e => ({eid: e.eid, x: e.x, y: e.y, w: e.w, h: e.h})).concat(imgs);
  const outside = all.filter(e => e.x < 0 || e.y < 0 || e.x + e.w > W + 0.5 || e.y + e.h > H + 0.5).map(e => e.eid);
  const invisible = els.filter(e => e.w <= 0 || e.h <= 0).map(e => e.eid);
  const clipped = els.filter(e => e.clipped).map(e => e.eid);
  const broken = imgs.filter(i => !i.complete).map(i => i.eid);
  const scaled = imgs.filter(i => Math.abs(i.w - i.natural[0]) > 0.5 || Math.abs(i.h - i.natural[1]) > 0.5).map(i => i.eid);
  const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family);
  return {W, H: Math.round(H), elements: els.map(e => ({eid: e.eid, x: Math.round(e.x), y: Math.round(e.y),
          w: Math.round(e.w), h: Math.round(e.h)})), crops: imgs.map(i => ({eid: i.eid, x: Math.round(i.x),
          y: Math.round(i.y), w: Math.round(i.w), h: Math.round(i.h)})),
          stray, overlaps: lap, outside, invisible, clipped, broken_images: broken, scaled_images: scaled,
          fonts_inter: document.fonts.check('30px Inter'), fonts_noto_serif: document.fonts.check("30px 'Noto Serif'")};
}"""


def launch(p):
    try:
        return p.chromium.launch(), "playwright chromium"
    except Exception:
        chrome = os.environ.get("CHROME_PATH") or next(
            (shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser") if shutil.which(n)), None)
        if chrome is None:
            raise
        import tempfile
        home = tempfile.mkdtemp(prefix="chrome_home_")
        env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home + "/cfg", XDG_CACHE_HOME=home + "/cache")
        b = p.chromium.launch(executable_path=chrome, env=env,
                              args=["--disable-crash-reporter", "--disable-breakpad", "--disable-gpu"])
        return b, "system chrome"


def render(out):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b, kind = launch(p)
        version = b.version
        pg = b.new_page(viewport={"width": W, "height": HMAX}, device_scale_factor=1)
        pg.goto((out / "figure.html").resolve().as_uri())
        pg.evaluate("document.fonts.ready.then(() => true)")
        pg.wait_for_timeout(300)
        info = pg.evaluate(MEASURE_JS % W)
        H = info["H"]
        pg.set_viewport_size({"width": W, "height": H})
        pg.wait_for_timeout(200)
        info = pg.evaluate(MEASURE_JS % W)
        pg.screenshot(path=str(out / "figure.png"), clip={"x": 0, "y": 0, "width": W, "height": info["H"]})
        b.close()
    info["browser"] = f"{kind} {version}"
    if True:
        im = Image.open(out / "figure.png").convert("RGB")
        im.resize((1200, round(im.size[1] * 1200 / W)), Image.LANCZOS).save(out / "figure_1200.png", optimize=True)
    return info


def write_tsv(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(head)
        for r in rows:
            vals = [str(r.get(h, "")) for h in head]
            if any("\t" in v or "\n" in v for v in vals):
                die("tab or newline in a cell")
            w.writerow(vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strings", required=True)
    ap.add_argument("--pages", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pages, out = Path(a.pages), Path(a.out)
    strings = read_strings(a.strings)
    check_pages(pages)
    out.mkdir(parents=True, exist_ok=True)
    crops = cut_crops(pages, out)
    doc, elements = build_html(strings, crops)
    (out / "figure.html").write_text(doc, encoding="utf-8")
    write_tsv(out / "elements.tsv", ["eid", "kind", "string_id", "field", "red", "text"], elements)
    crow = []
    for cid, c in crops.items():
        x0, y0, x1, y1 = c["box"]
        crow.append({"crop_id": cid, "render": c["file"], "page_efta": c["page_efta"], "x0": x0, "y0": y0, "x1": x1,
                     "y1": y1, "scale": c["scale"], "shown_w": c["w"], "shown_h": c["h"], "png": c["png"],
                     "png_sha256": c["sha256"]})
    write_tsv(out / "crops.tsv", list(crow[0].keys()), crow)
    info = render(out)
    bad = {k: info[k] for k in ("stray", "overlaps", "outside", "invisible", "clipped", "broken_images",
                                "scaled_images") if info[k]}
    if info["H"] > HMAX:
        bad["height"] = info["H"]
    if not (info["fonts_inter"] and info["fonts_noto_serif"]):
        bad["fonts"] = [info["fonts_inter"], info["fonts_noto_serif"]]
    info["files"] = ["figure.png", "figure_1200.png", "figure.html", "elements.tsv", "crops.tsv"]
    info["layout_failures"] = bad
    (out / "render_info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"build: 1 image of {W}x{info['H']} ({info['browser']}); {len(elements)} text elements, {len(crops)} crops")
    print(f"  stray {len(info['stray'])}; overlaps {len(info['overlaps'])}; outside {len(info['outside'])}; "
          f"invisible {len(info['invisible'])}; clipped {len(info['clipped'])}; broken images "
          f"{len(info['broken_images'])}; resized by the browser {len(info['scaled_images'])}")
    if bad:
        print("build: LAYOUT FAILED: " + json.dumps(bad)[:600])
        sys.exit(4)


if __name__ == "__main__":
    main()
