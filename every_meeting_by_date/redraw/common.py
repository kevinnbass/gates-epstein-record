# Part of the hand-over folder every_meeting_by_date: what it does and how to run it is in REDRAW.md.
import csv
import hashlib
import html
import json
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent
BAND_TEXT = 'LAYOUT TEST ON AN UNCHECKED FIRST READING: NOT FOR POSTING'
PREFIX = 'PREVIEW_NOT_FOR_POSTING__'
FIXTURE_STATUS = 'fixture_made_up'
FIXTURE_BAND_TEXT = 'PREVIEW FROM FIXTURES: SOME ROWS ARE MADE UP'
DRAFT_BAND_TEXT = 'DRAFT ON TABLES THAT ARE UNRULED'
DRAFT_PREFIX = 'PREVIEW_NOT_FOR_POSTING__DRAFT_UNRULED__'

def one_line(s):
    return ' '.join(str(s).replace('\r\n', '\n').replace('\r', '\n').split('\n')) if s else s
UNIVERSE_TMPL = "the {n} released documents that this project's earlier Gates files cite"
FLOOR_LINE = "Every count is a floor: at least this many. The earlier files' reject list is still to be read."
FLOOR_LINE_C = 'The headline, the years, the subjects and the names are floors: at least this many. The documents the earlier files set aside have not yet been read from the page.'
COUNT_LINE_C = 'Each document is counted once, in the year it prints; under every subject its pages record, so subjects add up to more than the total. Names as the pages print them, merged only where two printings are proven to be one person; nothing under a redaction bar.'
FLAGGED_SENTENCE_C = ' Documents flagged for a victim, a minor or explicit content are left out.'
LEFT_OUT_WORDS_C = (' are left out: ', ' flagged for a victim, a minor or explicit content, and ', ' with a detail the two readings could not settle.')
PAIRS_PREFIX_C = 'Names that may be one person, counted apart: '

def pairs_line_end(last_label):
    return '' if last_label.rstrip().endswith('.') else '.'
SUBJ_NOTE_C = ('documents by subject, among the ', '; one document can carry several')
NAMES_NOTE_C = ('documents among the ', ' in which each appears as a party or in a recorded fact; full names as printed; Bill Gates and Jeffrey Epstein themselves left out')
SUBJ_NOTE_C_NOSCOPE = 'documents by subject; one document can carry several'
NAMES_NOTE_C_NOSCOPE = 'documents in which each appears as a party or in a recorded fact; full names as printed; Bill Gates and Jeffrey Epstein themselves left out'
OLD_WORDS_C = ('Every count is a floor', 'the Epstein project proved', 'Gates and Epstein left out')
STATE_WORDING = {'checked': 'Read twice from the page images, differences settled.', 'first_reading': 'First reading only: one reader, no row checked.'}
FORBIDDEN = ['the record', 'whole release', 'the whole record', 'the release shows', 'because', 'in order to', 'so that', 'purpose', 'motive', 'to discuss', 'secret', 'cover-up', 'covered up', 'lied', 'denied']
CURLY = '‘’‚‛“”„‟«»′″'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
AP = {1: 'Jan.', 2: 'Feb.', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'Aug.', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Dec.'}
_CHROME_HOME = None

def system_chrome():
    import os
    import shutil
    if os.environ.get('CHROME_PATH'):
        return os.environ['CHROME_PATH']
    for name in ('google-chrome', 'chromium', 'chromium-browser'):
        w = shutil.which(name)
        if w:
            return w
    return None

def read_tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        rd = csv.reader(f, delimiter='\t')
        rows = list(rd)
    head = rows[0]
    out = []
    for i, r in enumerate(rows[1:], start=2):
        if not r:
            continue
        if len(r) != len(head):
            raise ValueError(f'{path}: line {i} has {len(r)} fields, header has {len(head)}')
        out.append(dict(zip(head, r)))
    return (head, out)

def write_tsv(path, head, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(head)
        for r in rows:
            vals = [str(r.get(h, '')) for h in head]
            for v in vals:
                if '\n' in v or '\t' in v:
                    raise ValueError('tab or newline in a cell: ' + v[:80])
            w.writerow(vals)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def need_columns(path, head, cols):
    missing = [c for c in cols if c not in head]
    if missing:
        raise SystemExit(f'{path}: missing columns {missing}')

def has_fixture_rows(*tables):
    return any((r.get('row_status') == FIXTURE_STATUS for rows in tables for r in rows))

def all_checked(*tables):
    n = 0
    for rows in tables:
        for r in rows:
            n += 1
            if r.get('row_status') != 'checked':
                return False
    return n > 0

def esc(s):
    return html.escape(str(s), quote=True)

def straighten(s):
    return s.replace('‘', "'").replace('’', "'").replace('“', '"').replace('”', '"')

def has_curly(s):
    return any((c in s for c in CURLY))

def fmt_int(n):
    return f'{int(n):,}'

def unsafe_name(s):
    t = s.lower()
    return '[bar]' in t or '@' in t or '<' in t or ('>' in t) or ('mailto' in t)

def split_list(s):
    return [t.strip() for t in s.split(';') if t.strip()]
BAR_RE = re.compile('\\[bar\\]|\\[redacted\\]|\\(b\\)\\s*\\(\\s*[67]\\s*\\)|[█▓■▬]{2,}', re.I)
STREET_RE = re.compile("\\b[A-Z]{2}\\s+\\d{5}(?:-\\d{4})?\\b|\\bP\\.?\\s?O\\.?\\s+Box\\s+\\d+|\\b\\d{1,6}(?:\\s+[A-Za-z0-9'.\\-]+){0,4}?\\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|L(?:ane|n)|Place|Pl|Court|Ct|Way|Terrace|Parkway|Pkwy|Highway|Hwy|Square|Sq)\\b\\.?", re.I)
STREET_ZIP_RE = re.compile('\\b[A-Z]{2}\\s+\\d{5}(?:-\\d{4})?\\b')

def has_bar(s):
    return bool(BAR_RE.search(s or ''))

def has_street_address(s):
    s = s or ''
    if STREET_ZIP_RE.search(s):
        return True
    return any((m.group(0) and (not re.fullmatch('[A-Za-z]{2}\\s+\\d{5}(?:-\\d{4})?', m.group(0))) for m in STREET_RE.finditer(s)))

def bar_or_street(s):
    return has_bar(s) or has_street_address(s)
PRINCIPAL_FIRST = {'jeffrey', 'jeff', 'jeffery', 'j', 'je', 'jee', 'bill', 'william', 'b', 'bg', 'w'}

def principal_first_name(s):
    t = (s or '').strip().rstrip('.').strip().lower()
    return bool(t) and t in PRINCIPAL_FIRST
PRINCIPAL_NAMES = ('Jeffrey Epstein', 'Jeffrey E. Epstein', 'Jeff Epstein', 'Jeffery Epstein', 'Epstein', 'Bill Gates', 'William Gates', 'William H. Gates', 'Bill Gates III', 'Gates')

def lost_letter(s):
    return '=' in (s or '')

def principal_with_lost_letter(s):
    t = (s or '').strip()
    if '=' not in t:
        return False
    pat = ''.join(('[A-Za-z]?' if c == '=' else re.escape(c) for c in t))
    return any((re.fullmatch(pat, n, re.I) for n in PRINCIPAL_NAMES))

def fmt_date(date, precision):
    if precision == 'day':
        y, m, d = date.split('-')
        return f'{AP[int(m)]} {int(d)}, {int(y)}'
    if precision == 'month':
        y, m = date.split('-')[:2]
        return f'{AP[int(m)]} {int(y)}'
    if precision == 'year':
        return str(int(date[:4]))
    return 'no date on the page'

def month_index(date):
    parts = date.split('-')
    if len(parts) < 2:
        return None
    return int(parts[0]) * 12 + int(parts[1]) - 1
EID_RE = re.compile('<(span|div|text|tspan|p|b|i|h[1-6])\\b([^>]*?)\\sdata-eid=(["\'])([^"\']+)\\3([^>]*)>([^<]*)</\\1>', re.S)

def html_elements(doc):
    out = []
    for m in EID_RE.finditer(doc):
        out.append((m.group(4), html.unescape(m.group(6))))
    return out

def html_all_text(doc):
    body = doc.split('<body', 1)[-1]
    body = re.sub('<style.*?</style>', ' ', body, flags=re.S)
    txt = re.sub('<[^>]+>', ' ', body)
    return html.unescape(txt)

def page_text(path):
    s = Path(path).read_text(encoding='utf-8', errors='replace')
    s = re.sub('<script.*?</script>', ' ', s, flags=re.S | re.I)
    s = re.sub('<style.*?</style>', ' ', s, flags=re.S | re.I)
    s = re.sub('<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = straighten(s)
    s = re.sub('\\s+', ' ', s)
    return s
RENDER_JS = "() => {\n  const W = %d, H = %d;\n  const els = [...document.querySelectorAll('[data-eid]')].map(e => {\n     const r = e.getBoundingClientRect();\n     const lines = [...e.getClientRects()].map(q => ({x: q.x, y: q.y, w: q.width, h: q.height}));\n     return {eid: e.dataset.eid, text: e.textContent, x: r.x, y: r.y, w: r.width, h: r.height, lines,\n             band: !!e.closest('.band'), nolap: !!e.closest('[data-nolap]')};\n  });\n  const stray = [];\n  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);\n  let n; while ((n = tw.nextNode())) {\n    if (n.textContent.trim() && !n.parentElement.closest('[data-eid]')) stray.push(n.textContent.trim());\n  }\n  const over = [...document.querySelectorAll('.fit')].filter(e => e.scrollWidth > e.clientWidth + 1)\n                .map(e => e.dataset.fit || e.textContent.slice(0, 60))\n        .concat([...document.querySelectorAll('.fitv')].filter(e => e.scrollHeight > e.clientHeight + 1)\n                .map(e => 'tall:' + (e.dataset.fit || e.textContent.slice(0, 60))));\n  const outside = els.filter(e => !e.band && (e.x < 0 || e.y < 0 || e.x + e.w > W + 0.5 || e.y + e.h > H + 0.5))\n                .map(e => e.eid);\n  const lap = [];\n  const leaf = [];\n  for (const e of els) {\n    if (e.band || e.nolap) continue;\n    for (const q of e.lines) if (q.w > 0 && q.h > 0) leaf.push({eid: e.eid, x: q.x, y: q.y, w: q.w, h: q.h});\n  }\n  leaf.sort((a, b) => a.y - b.y);\n  for (let i = 0; i < leaf.length; i++) {\n    const a = leaf[i];\n    for (let j = i + 1; j < leaf.length; j++) {\n      const b = leaf[j];\n      if (b.y >= a.y + a.h) break;\n      const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);\n      const iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);\n      // line boxes of one paragraph touch by a few pixels (content area taller than line height): not a clash\n      if (ix > 2 && iy > Math.max(2, 0.2 * Math.min(a.h, b.h)) && a.eid !== b.eid)\n        lap.push([a.eid, b.eid, Math.round(ix), Math.round(iy)]);\n    }\n  }\n  const band = els.filter(e => e.band).map(e => ({eid: e.eid, x: e.x, y: e.y, w: e.w, h: e.h}));\n  const wrap = document.getElementById('wrap');\n  const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family);\n  const q = s => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().toJSON() : null; };\n  const notin = [];\n  for (const e of document.querySelectorAll('[data-in]')) {\n    const box = document.getElementById(e.dataset.in);\n    if (!box) { notin.push([e.dataset.eid || '?', 'no box']); continue; }\n    const a = e.getBoundingClientRect(), b = box.getBoundingClientRect();\n    if (a.left < b.left - 0.5 || a.right > b.right + 0.5 || a.top < b.top - 0.5 || a.bottom > b.bottom + 0.5)\n      notin.push([e.dataset.eid || '?', Math.round(a.right - b.right)]);\n  }\n  const invisible = els.filter(e => !e.band && (e.w <= 0 || e.h <= 0)).map(e => e.eid);\n  const bx = [...document.querySelectorAll('.sbox')].map(e => [e.id, e.getBoundingClientRect()]);\n  const boxlap = [];\n  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) {\n    const a = bx[i][1], b = bx[j][1];\n    if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1)\n      boxlap.push([bx[i][0], bx[j][0]]);\n  }\n  const boxes = Object.fromEntries(bx.map(([id, r]) => [id, r.height]));\n  return {W, H, height: wrap.scrollHeight, n_elements: els.length, stray, overflow_rows: over, outside,\n          overlaps: lap.concat(boxlap), band, notin, invisible, boxes, fonts: [...new Set(fonts)],\n          measures: {inner: q('.inner'), cols: q('.cols'), foot: q('.foot'), fan: q('.fan'), sl: q('.sl'), sh: q('.sh')}};\n}"

def render(html_path, png_path, W, H, widths=(1600, 1200, 560), shots=True):
    import os
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
            browser = 'playwright chromium'
        except Exception:
            chrome = system_chrome()
            if chrome is None:
                raise
            global _CHROME_HOME
            if _CHROME_HOME is None:
                import tempfile
                _CHROME_HOME = tempfile.mkdtemp(prefix='chrome_home_')
            home = _CHROME_HOME
            env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home + '/cfg', XDG_CACHE_HOME=home + '/cache')
            b = p.chromium.launch(executable_path=chrome, env=env, args=['--disable-crash-reporter', '--disable-breakpad', '--disable-gpu'])
            browser = 'system chrome'
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto(Path(html_path).resolve().as_uri())
        pg.evaluate('document.fonts.ready.then(() => true)')
        pg.wait_for_timeout(200)
        info = pg.evaluate(RENDER_JS % (W, H))
        if shots:
            pg.screenshot(path=str(png_path), clip={'x': 0, 'y': 0, 'width': W, 'height': H}, timeout=180000)
        b.close()
    made = []
    if shots:
        from PIL import Image
        im = Image.open(png_path).convert('RGB')
        stem = str(png_path)[:-4]
        for wd in widths:
            q = f'{stem}_{wd}.png'
            im.resize((wd, round(H * wd / W)), Image.LANCZOS).save(q, optimize=True)
            made.append(q)
    info['files'] = [str(png_path)] + made if shots else []
    info['browser'] = browser
    return info

def band_css(W, H, font=86):
    return f"\n    .band {{ position: absolute; pointer-events: none; z-index: 50 }}\n    .band.diag {{ left: {-W * 0.25}px; width: {W * 1.5}px; top: {H / 2 - 80}px; height: 160px;\n                 transform: rotate(-27deg); background: rgba(201,55,44,0.80); display: flex; align-items: center;\n                 justify-content: center }}\n    .band.diag span {{ color: #fff; font: 800 {font}px/1 'Inter', sans-serif; letter-spacing: 1px; white-space: nowrap }}\n    .band.edge {{ left: 0; width: {W}px; height: 54px; background: #c9372c; display: flex; align-items: center;\n                 justify-content: center }}\n    .band.edge span {{ color: #fff; font: 800 34px/1 'Inter', sans-serif; letter-spacing: 2px; white-space: nowrap }}\n    .band.top {{ top: 0 }} .band.bottom {{ top: {H - 54}px }}\n    .band.fixture {{ left: {-W * 0.25}px; width: {W * 1.5}px; top: {H / 2 + 230}px; height: 110px;\n                 transform: rotate(-27deg); background: rgba(40,40,40,0.82); display: flex; align-items: center;\n                 justify-content: center }}\n    .band.fixture span {{ color: #fff; font: 800 {round(font * 0.72)}px/1 'Inter', sans-serif; letter-spacing: 1px;\n                 white-space: nowrap }}\n    "

def band_html(fixture=False):
    fx = "<div class='band fixture'><span data-eid='band.fixture'>" + esc(FIXTURE_BAND_TEXT) + '</span></div>' if fixture else ''
    return fx + "<div class='band diag'><span data-eid='band.diag'>" + esc(BAND_TEXT) + "</span></div><div class='band edge top'><span data-eid='band.top'>" + esc(BAND_TEXT) + "</span></div><div class='band edge bottom'><span data-eid='band.bottom'>" + esc(BAND_TEXT) + '</span></div>'

def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
FIRST_NAME_TOPIC = re.compile('first name|initials|a handle|\\"bill\\"|\\"bg\\"|never print|no page prints|first_name_or_initials', re.I)
NAMED_CLAIM = re.compile("\\b(?:is|are|was|were|being|he's)\\s+named\\b|\\bnamed\\s+(?:only\\s+)?by\\b|\\bnames?\\s+him\\b|\\bcalls?\\s+him\\b|\\bcalled\\s+him\\b|\\bnamed\\s+him\\b", re.I)

def named_claims(text):
    out = []
    for sent in re.split('(?<=[.;:!?])\\s+|\\n', text):
        if FIRST_NAME_TOPIC.search(sent) and NAMED_CLAIM.search(sent):
            out.append(sent.strip())
    return out
