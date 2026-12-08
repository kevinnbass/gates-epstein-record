# Form (c): redraw the figure from its figure table

## What is in this folder
- build_c.py: the drawing script. It draws only from the figure table; nothing on the figure is counted or typed by
  it except fixed wording. Its own docstring lists every refusal.
- fig_schema.py: the column contract the script reads (columns, closed lists of values, the checks it applies).
- common.py: what the script imports (reading tables, fixed wording, rendering HTML to PNG).
- elements_c.tsv: every text element and number on the figure, with the figure-table row and column it comes from,
  as the command below writes it from the checked figure table.
- figure/: the figure as built by the command below: c.png (2400 pixels wide) with c_1600.png, c_1200.png and
  c_560.png, the HTML it was rendered from (c.html) and c_render_info.json (the layout test's record).

## The input
fig_c.tsv of the checked folder of form (c), the file whose sha256 is

```
3f52e8eef3cf824cfc90ae06c49ddea1a93591fded69060141625f190908373b
```

(the folder's SHA256SUMS lists it). The script reads that one table: documents.tsv and names.tsv are the checker's
input, never read by it.

## The one command
Put that fig_c.tsv in this folder, then run, in this folder:

```
python3 -B build_c.py --figure fig_c.tsv --out figure --elements elements_c.tsv --no-band
```

It printed, last, when the figure here was built:

```
build_c: 1 image of 2400x4040 (band off); 270 elements -> elements_c.tsv
  stray 0; rows too wide 0; overlaps 0; outside 0; invisible 0
```

Exit 0: drawn. Exit 2: a table error, named in the printed line (for example a value outside the column contract, a
row flagged for a victim or a minor, a count that does not add up). Exit 3: refused: --no-band draws the figure
without the "not for posting" band, and the script does so only when every row of the table has row_status exactly
`checked`; otherwise nothing is written. Exit 4: a layout check failed (text too wide, overlapping, outside the
image). It writes figure/ and elements_c.tsv as above, over the copies here; on the same machine set-up the bytes of
c.png, c.html and elements_c.tsv are the same as the copies here.

## The names branch
The names are drawn from the name, names_rest and names_unresolved rows of fig_c.tsv. A name mark's possibly_same_as
(the other drawn marks its row links to) is carried in the table and is not drawn on the figure.

## Build
Made with Python 3.14.4, playwright 1.62.0, Pillow 12.3.0, rendered by Google Chrome 158.0.8127.88, with
the fonts Inter and Noto Serif installed. The script uses playwright's own Chromium when it starts, else the browser
named by the environment variable CHROME_PATH, else google-chrome, chromium or chromium-browser on PATH. With another
browser or other fonts the pixels may differ; elements_c.tsv, the table of what is drawn, stays the same byte for byte
when the text fits the same way, and the printed line must still show 0 for every layout count.
Files: build_c.py, fig_schema.py, common.py.
