"""Shared helpers for the drawing scripts of forms (b) and (c): tables, the fixed wording of the input tables'
owner, dates, names, rendering.

Everything here draws only from the tables passed on the command line. A figure drawn from tables that are not all
checked always carries BAND_TEXT across it and a file name that begins with PREFIX.
Rendering needs Python 3 with playwright and Pillow, and a Chromium: playwright's own (PLAYWRIGHT_BROWSERS_PATH as
playwright sets it) or, when that cannot start, the browser named by the environment variable CHROME_PATH or the
first google-chrome, chromium or chromium-browser on PATH.
"""
import csv
import hashlib
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

BAND_TEXT = "LAYOUT TEST ON AN UNCHECKED FIRST READING: NOT FOR POSTING"
PREFIX = "PREVIEW_NOT_FOR_POSTING__"
# a figure drawn from a table that holds made-up fixture rows (row_status FIXTURE_STATUS) carries a second
# band with these words, so no image of a fixture can be taken for the owner's reading
FIXTURE_STATUS = "fixture_made_up"
FIXTURE_BAND_TEXT = "PREVIEW FROM FIXTURES: SOME ROWS ARE MADE UP"

# The owner's wording (FIGURE_FORMS_ANSWER.md, section 1 "Wording that stays true").
UNIVERSE_TMPL = "the {n} released documents that this project's earlier Gates files cite"
FLOOR_LINE = "Every count is a floor: at least this many. The earlier files' reject list is still to be read."
# Round 7 (the owner's FORM_C_FIGURE_CHECK_1.md, 2026-12-08T11:11Z): form (c)'s wording. FLOOR_LINE above stays
# form (b)'s; check_wording.py compares each of these with the owner's file by script.
FLOOR_LINE_C = ("The headline, the years, the subjects and the names are floors: at least this many. The documents the "
                "earlier files set aside have not yet been read from the page.")          # point 6
COUNT_LINE_C = ("Each document is counted once, in the year it prints; under every subject its pages record, so "
                "subjects add up to more than the total. Names as the pages print them, merged only where two "
                "printings are proven to be one person; nothing under a redaction bar.")    # point 7
FLAGGED_SENTENCE_C = " Documents flagged for a victim, a minor or explicit content are left out."  # dropped by point 2
LEFT_OUT_WORDS_C = (" are left out: ", " flagged for a victim, a minor or explicit content, and ",
                    " with a detail the two readings could not settle.")                 # point 2: {33}{23}{10}
PAIRS_PREFIX_C = "Names that may be one person, counted apart: "                            # point 1


def pairs_line_end(last_label):
    """Round 8: the full stop that ends the line of linked pairs, left off when the last name already ends in one
    (a name printed 'Landon Thomas Jr.' would otherwise end the line with two)."""
    return "" if last_label.rstrip().endswith(".") else "."
SUBJ_NOTE_C = ("documents by subject, among the ", "; one document can carry several")    # point 8: {total}
NAMES_NOTE_C = ("documents among the ", " in which each appears as a party or in a recorded fact; full names as "
                "printed; Bill Gates and Jeffrey Epstein themselves left out")             # points 3 and 8: {total}
# tables without names_and_subjects_scope (the preview fixtures): the same notes without "among the <total>"
SUBJ_NOTE_C_NOSCOPE = "documents by subject; one document can carry several"
NAMES_NOTE_C_NOSCOPE = ("documents in which each appears as a party or in a recorded fact; full names as printed; "
                        "Bill Gates and Jeffrey Epstein themselves left out")
OLD_WORDS_C = ("Every count is a floor", "the Epstein project proved", "Gates and Epstein left out")
STATE_WORDING = {
    "checked": "Read twice from the page images, differences settled.",
    "first_reading": "First reading only: one reader, no row checked.",
}
# Phrases that may never stand on the face of a figure (outside a quotation of a public statement).
FORBIDDEN = [
    "the record", "whole release", "the whole record", "the release shows", "because", "in order to", "so that",
    "purpose", "motive", "to discuss", "secret", "cover-up", "covered up", "lied", "denied",
]
CURLY = "‘’‚‛“”„‟«»′″"

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
AP = {1: "Jan.", 2: "Feb.", 3: "March", 4: "April", 5: "May", 6: "June", 7: "July", 8: "Aug.", 9: "Sept.",
      10: "Oct.", 11: "Nov.", 12: "Dec."}

_CHROME_HOME = None


def system_chrome():
    """The browser to fall back on: CHROME_PATH, else the first Chrome or Chromium on PATH; None when there is none."""
    import os
    import shutil
    if os.environ.get("CHROME_PATH"):
        return os.environ["CHROME_PATH"]
    for name in ("google-chrome", "chromium", "chromium-browser"):
        w = shutil.which(name)
        if w:
            return w
    return None


# ---------------------------------------------------------------- tables
def read_tsv(path):
    """Rows of a tab-separated table written with csv quoting (the owner's preview tables are)."""
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f, delimiter="\t")
        rows = list(rd)
    head = rows[0]
    out = []
    for i, r in enumerate(rows[1:], start=2):
        if not r:
            continue
        if len(r) != len(head):
            raise ValueError(f"{path}: line {i} has {len(r)} fields, header has {len(head)}")
        out.append(dict(zip(head, r)))
    return head, out


def write_tsv(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(head)
        for r in rows:
            vals = [str(r.get(h, "")) for h in head]
            for v in vals:
                if "\n" in v or "\t" in v:
                    raise ValueError("tab or newline in a cell: " + v[:80])
            w.writerow(vals)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def need_columns(path, head, cols):
    missing = [c for c in cols if c not in head]
    if missing:
        raise SystemExit(f"{path}: missing columns {missing}")


def has_fixture_rows(*tables):
    return any(r.get("row_status") == FIXTURE_STATUS for rows in tables for r in rows)


def all_checked(*tables):
    """True only when every row of every table has row_status exactly 'checked'."""
    n = 0
    for rows in tables:
        for r in rows:
            n += 1
            if r.get("row_status") != "checked":
                return False
    return n > 0


# ---------------------------------------------------------------- text
def esc(s):
    return html.escape(str(s), quote=True)


def straighten(s):
    return (s.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"'))


def has_curly(s):
    return any(c in s for c in CURLY)


def fmt_int(n):
    return f"{int(n):,}"


def unsafe_name(s):
    """A string that may never be drawn as a name or place: under a bar, an address, a tag."""
    t = s.lower()
    return ("[bar]" in t) or ("@" in t) or ("<" in t) or (">" in t) or ("mailto" in t)


def split_list(s):
    return [t.strip() for t in s.split(";") if t.strip()]


# ---------------------------------------------------------------- dates
def fmt_date(date, precision):
    """The date at the precision the table gives, AP style: 'Oct. 21, 2013', 'Oct. 2013', '2013'."""
    if precision == "day":
        y, m, d = date.split("-")
        return f"{AP[int(m)]} {int(d)}, {int(y)}"
    if precision == "month":
        y, m = date.split("-")[:2]
        return f"{AP[int(m)]} {int(y)}"
    if precision == "year":
        return str(int(date[:4]))
    return "no date on the page"


def month_index(date):
    """Months since January 0000 for a day or month date; None for a year-only or empty date."""
    parts = date.split("-")
    if len(parts) < 2:
        return None
    return int(parts[0]) * 12 + int(parts[1]) - 1


# ---------------------------------------------------------------- html parsing (checkers)
EID_RE = re.compile(r"""<(span|div|text|tspan|p|b|i|h[1-6])\b([^>]*?)\sdata-eid=(["'])([^"']+)\3([^>]*)>([^<]*)</\1>""", re.S)


def html_elements(doc):
    """(eid, text) for every element that carries data-eid; such elements hold text only."""
    out = []
    for m in EID_RE.finditer(doc):
        out.append((m.group(4), html.unescape(m.group(6))))
    return out


def html_all_text(doc):
    body = doc.split("<body", 1)[-1]
    body = re.sub(r"<style.*?</style>", " ", body, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", body)
    return html.unescape(txt)


# ---------------------------------------------------------------- saved pages (statements)
def page_text(path):
    s = Path(path).read_text(encoding="utf-8", errors="replace")
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = straighten(s)
    s = re.sub(r"\s+", " ", s)
    return s


# ---------------------------------------------------------------- rendering
RENDER_JS = """() => {
  const W = %d, H = %d;
  const els = [...document.querySelectorAll('[data-eid]')].map(e => {
     const r = e.getBoundingClientRect();
     const lines = [...e.getClientRects()].map(q => ({x: q.x, y: q.y, w: q.width, h: q.height}));
     return {eid: e.dataset.eid, text: e.textContent, x: r.x, y: r.y, w: r.width, h: r.height, lines,
             band: !!e.closest('.band'), nolap: !!e.closest('[data-nolap]')};
  });
  const stray = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = tw.nextNode())) {
    if (n.textContent.trim() && !n.parentElement.closest('[data-eid]')) stray.push(n.textContent.trim());
  }
  const over = [...document.querySelectorAll('.fit')].filter(e => e.scrollWidth > e.clientWidth + 1)
                .map(e => e.dataset.fit || e.textContent.slice(0, 60))
        .concat([...document.querySelectorAll('.fitv')].filter(e => e.scrollHeight > e.clientHeight + 1)
                .map(e => 'tall:' + (e.dataset.fit || e.textContent.slice(0, 60))));
  const outside = els.filter(e => !e.band && (e.x < 0 || e.y < 0 || e.x + e.w > W + 0.5 || e.y + e.h > H + 0.5))
                .map(e => e.eid);
  const lap = [];
  const leaf = [];
  for (const e of els) {
    if (e.band || e.nolap) continue;
    for (const q of e.lines) if (q.w > 0 && q.h > 0) leaf.push({eid: e.eid, x: q.x, y: q.y, w: q.w, h: q.h});
  }
  leaf.sort((a, b) => a.y - b.y);
  for (let i = 0; i < leaf.length; i++) {
    const a = leaf[i];
    for (let j = i + 1; j < leaf.length; j++) {
      const b = leaf[j];
      if (b.y >= a.y + a.h) break;
      const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
      const iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
      // line boxes of one paragraph touch by a few pixels (content area taller than line height): not a clash
      if (ix > 2 && iy > Math.max(2, 0.2 * Math.min(a.h, b.h)) && a.eid !== b.eid)
        lap.push([a.eid, b.eid, Math.round(ix), Math.round(iy)]);
    }
  }
  const band = els.filter(e => e.band).map(e => ({eid: e.eid, x: e.x, y: e.y, w: e.w, h: e.h}));
  const wrap = document.getElementById('wrap');
  const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family);
  const q = s => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().toJSON() : null; };
  const notin = [];
  for (const e of document.querySelectorAll('[data-in]')) {
    const box = document.getElementById(e.dataset.in);
    if (!box) { notin.push([e.dataset.eid || '?', 'no box']); continue; }
    const a = e.getBoundingClientRect(), b = box.getBoundingClientRect();
    if (a.left < b.left - 0.5 || a.right > b.right + 0.5 || a.top < b.top - 0.5 || a.bottom > b.bottom + 0.5)
      notin.push([e.dataset.eid || '?', Math.round(a.right - b.right)]);
  }
  const invisible = els.filter(e => !e.band && (e.w <= 0 || e.h <= 0)).map(e => e.eid);
  const bx = [...document.querySelectorAll('.sbox')].map(e => [e.id, e.getBoundingClientRect()]);
  const boxlap = [];
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) {
    const a = bx[i][1], b = bx[j][1];
    if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1)
      boxlap.push([bx[i][0], bx[j][0]]);
  }
  const boxes = Object.fromEntries(bx.map(([id, r]) => [id, r.height]));
  return {W, H, height: wrap.scrollHeight, n_elements: els.length, stray, overflow_rows: over, outside,
          overlaps: lap.concat(boxlap), band, notin, invisible, boxes, fonts: [...new Set(fonts)],
          measures: {inner: q('.inner'), cols: q('.cols'), foot: q('.foot'), fan: q('.fan'), sl: q('.sl'), sh: q('.sh')}};
}"""


def render(html_path, png_path, W, H, widths=(1600, 1200, 560), shots=True):
    """Render one HTML page to PNG at W x H, then the narrower copies. Returns layout facts from the page."""
    import os
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
            browser = "playwright chromium"
        except Exception:
            # playwright's own Chromium cannot start (a sandbox can hide its cache): a system Chrome renders the same
            # page with the same system fonts; which one drew is recorded in the render info
            chrome = system_chrome()
            if chrome is None:
                raise
            global _CHROME_HOME
            if _CHROME_HOME is None:          # one profile folder per process, in the temp folder (a writable HOME)
                import tempfile
                _CHROME_HOME = tempfile.mkdtemp(prefix="chrome_home_")
            home = _CHROME_HOME
            env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home + "/cfg", XDG_CACHE_HOME=home + "/cache")
            b = p.chromium.launch(executable_path=chrome, env=env,
                                  args=["--disable-crash-reporter", "--disable-breakpad", "--disable-gpu"])
            browser = "system chrome"
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(Path(html_path).resolve().as_uri())
        pg.evaluate("document.fonts.ready.then(() => true)")
        pg.wait_for_timeout(200)
        info = pg.evaluate(RENDER_JS % (W, H))
        if shots:
            pg.screenshot(path=str(png_path), clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    made = []
    if shots:
        from PIL import Image
        im = Image.open(png_path).convert("RGB")
        stem = str(png_path)[:-4]
        for wd in widths:
            q = f"{stem}_{wd}.png"
            im.resize((wd, round(H * wd / W)), Image.LANCZOS).save(q, optimize=True)
            made.append(q)
    info["files"] = [str(png_path)] + made if shots else []
    info["browser"] = browser
    return info


def band_css(W, H, font=86):
    """CSS for the diagonal band and the two edge strips carrying BAND_TEXT."""
    return f"""
    .band {{ position: absolute; pointer-events: none; z-index: 50 }}
    .band.diag {{ left: {-W * 0.25}px; width: {W * 1.5}px; top: {H / 2 - 80}px; height: 160px;
                 transform: rotate(-27deg); background: rgba(201,55,44,0.80); display: flex; align-items: center;
                 justify-content: center }}
    .band.diag span {{ color: #fff; font: 800 {font}px/1 'Inter', sans-serif; letter-spacing: 1px; white-space: nowrap }}
    .band.edge {{ left: 0; width: {W}px; height: 54px; background: #c9372c; display: flex; align-items: center;
                 justify-content: center }}
    .band.edge span {{ color: #fff; font: 800 34px/1 'Inter', sans-serif; letter-spacing: 2px; white-space: nowrap }}
    .band.top {{ top: 0 }} .band.bottom {{ top: {H - 54}px }}
    .band.fixture {{ left: {-W * 0.25}px; width: {W * 1.5}px; top: {H / 2 + 230}px; height: 110px;
                 transform: rotate(-27deg); background: rgba(40,40,40,0.82); display: flex; align-items: center;
                 justify-content: center }}
    .band.fixture span {{ color: #fff; font: 800 {round(font * 0.72)}px/1 'Inter', sans-serif; letter-spacing: 1px;
                 white-space: nowrap }}
    """


def band_html(fixture=False):
    fx = ("<div class='band fixture'><span data-eid='band.fixture'>" + esc(FIXTURE_BAND_TEXT) + "</span></div>"
          if fixture else "")
    return (fx + "<div class='band diag'><span data-eid='band.diag'>" + esc(BAND_TEXT) + "</span></div>"
            "<div class='band edge top'><span data-eid='band.top'>" + esc(BAND_TEXT) + "</span></div>"
            "<div class='band edge bottom'><span data-eid='band.bottom'>" + esc(BAND_TEXT) + "</span></div>")


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- wording about the first-name documents
# The owner's rule (2026-12-08): the pages of these documents do not show that the Bill is Gates, so a sentence about
# them may say what the page prints and that the readers took it for him, never that he is named there.
FIRST_NAME_TOPIC = re.compile(r"first name|initials|a handle|\"bill\"|\"bg\"|never print|no page prints|"
                              r"first_name_or_initials", re.I)
NAMED_CLAIM = re.compile(r"\b(?:is|are|was|were|being|he's)\s+named\b|\bnamed\s+(?:only\s+)?by\b|"
                         r"\bnames?\s+him\b|\bcalls?\s+him\b|\bcalled\s+him\b|\bnamed\s+him\b", re.I)


def named_claims(text):
    """Sentences of text that speak of the first-name documents and say he is named there; [] when none."""
    out = []
    for sent in re.split(r"(?<=[.;:!?])\s+|\n", text):
        if FIRST_NAME_TOPIC.search(sent) and NAMED_CLAIM.search(sent):
            out.append(sent.strip())
    return out
