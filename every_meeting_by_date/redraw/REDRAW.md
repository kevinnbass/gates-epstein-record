# every_meeting_by_date: redraw the pictures from the figure tables

## What is in this folder
- build_b.py: draws form B (the days, two images) and the per-event list (three images) from the figure table.
- build_card.py: draws the lead card (one square image) from the same table; it uses build_b.py's words.
- The per-event list (three images) is not part of this folder; build_b.py draws it with --layout events.
- common.py, fig_schema.py: what the two scripts import (reading tables, fixed wording, dates, the column contract
  and its checks, rendering HTML to PNG).
- elements__gates_epstein_lead_card__1of1.tsv, elements__gates_epstein_days_formB__1of2.tsv and __2of2.tsv: one
  table per picture, every text element and number drawn on it, with the figure-table row and column it comes from.
  The commands below write them again (and, for form B, one table of both images, elements_formB.tsv).
- figure/: the pictures as built, without any band: the lead card at 3000 and 1200 px wide
  (gates_epstein_lead_card__1of1_3000.png, _1200.png) and form B's two images at 2400 and 1200 px wide.

## Put the tables here
In the published entry the tables are the folder tables/ beside redraw/ (one level up). Copy them into this folder
as tables/; in this folder run:

```
cp -r ../tables tables
```

tables/ then holds for_drawing_b: fig_b.tsv, fig_b_days.tsv, events.tsv, event_documents.tsv,
events_month_or_year_only_not_drawn.tsv and SHA256SUMS. Nothing here writes into tables/.
The pictures in figure/ were drawn from the fig_b.tsv whose sha256 is
2ebc26a1d011eca5daf6e7594c262cfe0c9458868971d2b3638a489e92d37e74
(`sha256sum tables/fig_b.tsv` must print it). The commands read only files in this folder and in tables/.

## The commands (run in this folder, in this order)

```
python3 -I -B build_card.py --figure tables/fig_b.tsv --out redrawn/lead_card --elements redrawn/lead_card/elements__gates_epstein_lead_card__1of1.tsv --entry
python3 -I -B build_b.py --figure tables/fig_b.tsv --statements none --out redrawn/formB --elements redrawn/formB/elements_formB.tsv --layout B --entry --no-kind-word E0742
```

The first draws the lead card, the second form B. Each draws into redrawn/ (made if absent): the HTML each image was rendered from, the image at full size (_3000 for
the card, _2400 for the lists) and at 1600, 1200 and 560 px wide, a render record (..render_info.json), and the
elements table named by --elements. Each checks the tables before it draws and prints, last, one line per image with 0
for every layout count (stray, rows too wide, overlaps, outside, not in box, invisible); exit 0. Exit 2: a table
refused (the line names the rule); exit 4: a layout check failed. --entry draws the final pictures (no band; it
refuses a table on which any row is not checked); --layout B draws form B, --layout events the per-event list;
--no-kind-word E0742 draws no kind word from the joined event of Feb. 19, 2014; --statements none draws no public
statement.

The pictures in figure/ are redrawn/'s files of the same names at 3000 or 2400 and at 1200; with the same tables they
are equal byte for byte (the commands were run so, three times, from a copy of this folder alone, and once more from a copy in a folder
holding nothing else, with an empty home folder).

## Build
Made with Python 3.14.4, playwright and Pillow, rendered by Google Chrome (the scripts use playwright's own Chromium
when it starts, else the browser named by the environment variable CHROME_PATH, else google-chrome, chromium or
chromium-browser on PATH), with the fonts Inter and Noto Serif installed. With another browser or other fonts the
pixels may differ; the elements tables stay the same when the text fits the same way, and every layout count must
still be 0.
