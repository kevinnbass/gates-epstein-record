# Bill Gates and Jeffrey Epstein: every meeting by date

![gates_epstein_lead_card__1of1](redraw/figure/gates_epstein_lead_card__1of1_1200.png)

Full size: [`redraw/figure/gates_epstein_lead_card__1of1_3000.png`](redraw/figure/gates_epstein_lead_card__1of1_3000.png)

![gates_epstein_days_formB__1of2](redraw/figure/gates_epstein_days_formB__1of2_1200.png)

Full size: [`redraw/figure/gates_epstein_days_formB__1of2_2400.png`](redraw/figure/gates_epstein_days_formB__1of2_2400.png)

![gates_epstein_days_formB__2of2](redraw/figure/gates_epstein_days_formB__2of2_1200.png)

Full size: [`redraw/figure/gates_epstein_days_formB__2of2_2400.png`](redraw/figure/gates_epstein_days_formB__2of2_2400.png)

## The count

The released pages put a meeting, meal, call, trip or stay for Bill Gates, held, set or proposed, on at least
64 different days; on at least 35 of them the pages make Epstein a party.

A page reports one of them held on at least 19 of those days, on at least 8 with Epstein at it.

On at least 35 further days a message plans or proposes one and the page names no day for it; on at least 31 of
them the message makes Epstein a party.

## Two kinds of day

A `day_of_thing` mark stands on the day the page gives for the meeting, meal, call, trip or stay itself. A
`day_of_message` mark stands on the day of the message that plans or proposes it, because the page names no day for the thing.

| Year | Days of the thing (`day_of_thing`) | Further days of a message only (`day_of_message`) |
|---|---:|---:|
| 2010 | 4 | 1 |
| 2011 | 10 | 4 |
| 2012 | 8 | 2 |
| 2013 | 20 | 13 |
| 2014 | 18 | 12 |
| 2015 | 2 | 0 |
| 2016 | 0 | 1 |
| 2017 | 2 | 1 |
| 2019 | 0 | 1 |
| **Total** | **64** | **35** |

## Marks and groups

266 marks are drawn: 213 on a `day_of_thing`, 44 on a `day_of_message` and 9 dated only
to a month. Marks that may be one occasion form one group, and every count below counts groups: 91 groups
are drawn.

| State (count row in `tables/fig_b.tsv`) | Groups | Of them with Epstein |
|---|---:|---:|
| `set` | 35 | 16 |
| `shown_held` | 20 | 8 |
| `proposed` | 35 |  |
| `called_off` | 1 |  |
| **`drawn`** | **91** | |

## Not drawn

The count rows of `tables/fig_b.tsv` for what is not drawn, as they are named there:

| Count row | Value |
|---|---:|
| `undated_not_drawn` | 200 |
| `gates_not_party_not_drawn` | 483 |
| `first_name_only_not_drawn` | 50 |
| `first_name_only_epstein_not_drawn` | 13 |
| `month_or_year_only_not_drawn` | 104 |

## Files

- `tables/`: the tables the figure was drawn from, as they are, and their `SHA256SUMS`.
  `fig_b.tsv` has one row for every mark and every count on the figure; `fig_b_days.tsv` the day counts, each with
  its days (`row_ids`); `events.tsv` the events with their date, status and `day_is`; `event_documents.tsv` the facts
  of each event and their documents; `events_month_or_year_only_not_drawn.tsv` the events dated only to a month or a
  year.
- `rulings/`: the two rulings tables the recount reads, one row per fact: `STATUS_CORRECTIONS-20261209T001651Z.tsv` (the status
  rulings) and `DAY_RULINGS-20261209T034105Z.tsv` (the day rulings).
- `recount/`: `recount_form_b.py`, which recounts every number of the figure from `tables/` and `rulings/`, and
  `RECOUNT.txt`, what it printed here.
- `redraw/`: the drawing program, the pictures, and the lists of every text and number on the figure:
  - `redraw/elements__gates_epstein_days_formB__1of2.tsv`
  - `redraw/elements__gates_epstein_days_formB__2of2.tsv`
  - `redraw/elements__gates_epstein_lead_card__1of1.tsv`
- `SHA256SUMS`: the sha256 of every file here.

## Recount

```
python3 recount/recount_form_b.py tables rulings/STATUS_CORRECTIONS-20261209T001651Z.tsv rulings/DAY_RULINGS-20261209T034105Z.tsv
```

It prints one line per count (the table's value, the recount) and ends `RECOUNT EQUAL`.

## Redraw

The pictures are drawn again from the tables by the commands of `redraw/REDRAW.md`, which says what each
reads and writes. In `redraw/`, first put a copy of this entry's tables beside the scripts:
`cp -r ../tables tables`. Then run, in `redraw/`:

```
python3 -I -B build_card.py --figure tables/fig_b.tsv --out redrawn/lead_card --elements redrawn/lead_card/elements__gates_epstein_lead_card__1of1.tsv --entry
python3 -I -B build_b.py --figure tables/fig_b.tsv --statements none --out redrawn/formB --elements redrawn/formB/elements_formB.tsv --layout B --entry --no-kind-word E0742
```

Source: U.S. Justice Department, Epstein releases (document numbers, EFTA followed by eight digits, in the tables).
