# December 3, 2013: three released documents, one day. How to draw the card again

## What is in this folder
- `strings.tsv`: the lines of the three documents as read from the page images, one row per string, with the column
  `may_be_set_in_type` (yes: may be set in type on the card; no: may show only inside a page crop). Tab-separated
  text with csv quoting (a cell holding a double quotation mark is wrapped in quotation marks and the mark doubled).
  A black bar on the page is written `[bar]`.
- `pages/`: the five page renders at 200 dpi the crops are cut from, and `pages/SHA256SUMS`.
- `build.py`: the drawing script. It reads only `strings.tsv` and `pages/`; its docstring lists what it refuses.
- `selftest.py`: draws the card again from a copy of this folder and compares it with `figure/`, then plants a fault.
- `figure/`: the card as built: `figure.png` (3000 by 3656 pixels), `figure_1200.png`, `figure.html` (the
  page the picture is rendered from), `crops/` (the five page crops it shows), `elements.tsv` (every text element:
  its id, its kind, the string id and header field it copies, whether it is set in red, its text), `crops.tsv`
  (each crop: the render, the page number, the pixel box x0 y0 x1 y1 with x1 and y1 exclusive, the scale, the
  sha256 of the crop) and `render_info.json` (the layout measured in the browser). `elements.tsv` and `crops.tsv`
  are tab-separated text with csv quoting.
- `MANIFEST.sha256`: the sha256 of every other file of this folder.

## The one command that draws the card
In this folder, with Python 3, playwright and Pillow installed, and a Chromium (playwright's own, or the browser
named by the environment variable CHROME_PATH, or google-chrome, chromium or chromium-browser on PATH):

```sh
python3 -I -B build.py --strings strings.tsv --pages pages --out redraw
```

It prints, first:

```text
build: 1 image of 3000x3656 (system chrome 158.0.8127.88); 51 text elements, 5 crops
```

and then the layout counts, each 0. Exit 0: drawn. Exit 2: an input refused (named in the printed line). Exit 4: a
layout check failed.

## What "the same" means, and the self-test

```sh
python3 -I -B selftest.py
```

It prints, among its lines:

```text
redraw: build exit 0; build: 1 image of 3000x3656 (system chrome 158.0.8127.88); 51 text elements, 5 crops
redraw: 8 of 8 files byte for byte the same (figure.html, elements.tsv, crops.tsv, 5 crops)
planted fault (6pm changed to 7pm in strings.tsv): build exit 0; caught: elements.tsv differs
selftest: PASS
```

The same means: the page the picture is rendered from (`figure.html`), the picture's strings (`elements.tsv`) and
its crop boxes (`crops.tsv` and every `crops/*.png`) byte for byte. `figure.png` is compared as well and the line says
whether its bytes are the same; they depend on the browser build and the fonts.

## The build it was made with
Python 3.14.4, playwright 1.62.0, Pillow 12.3.0, rendered by Google Chrome 158.0.8127.88 (playwright's own Chromium
was not installed, so the script used Chrome from PATH), with the fonts Inter and Noto Serif installed. With another
browser build or other fonts the pixels of `figure.png` may differ; `figure.html`, `elements.tsv`, `crops.tsv` and
the crops stay the same byte for byte, and the printed layout counts must still all be 0.
