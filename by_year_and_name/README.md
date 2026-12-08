# Bill Gates and Jeffrey Epstein: the documents by year, then by subject and name

![The figure](redraw/figure/c_1200.png)

Full size: [`redraw/figure/c.png`](redraw/figure/c.png).

## The headline: 901 documents

Counted in the 2,424 released documents that this project's earlier Gates files cite, each in the year it prints,
then by what its pages record and whom they name.

| Documents | |
|---:|---|
| 20 | sent by Bill Gates |
| 38 | carrying a message of his, in another's email |
| 194 | sent to him |
| 68 | carrying a message to him, in another's email |
| 581 | written about him |
| **901** | **the headline** |

Outside the headline:

| Documents | |
|---:|---|
| 216 | name Gates in passing |
| 384 | print only a first name, initials or a handle; no page prints "Gates" |
| 215 | name only his foundation or companies |
| 5 | name another person called Gates |
| 670 | do not name him |
| 23 | flagged for a victim, a minor or explicit content (left out of the tables) |
| 10 | with a detail the two readings could not settle (left out of the tables) |
| **2,424** | **all documents read, with the headline** |

## By year

Each document is counted once, in the year it prints.

| Year | Documents |
|---|---:|
| 2009 | 9 |
| 2010 | 36 |
| 2011 | 105 |
| 2012 | 78 |
| 2013 | 313 |
| 2014 | 256 |
| 2015 | 21 |
| 2016 | 8 |
| 2017 | 37 |
| 2018 | 3 |
| 2019 | 12 |
| 2020 | 3 |
| 2021 | 2 |
| 2023 | 1 |
| 2025 | 1 |
| no year printed | 16 |

## By subject

A document is counted under every subject its pages record, so subjects add up to more than the total.

| Subject | Documents |
|---|---:|
| statement | 332 |
| meeting | 287 |
| request | 211 |
| other | 167 |
| meal | 152 |
| advice | 138 |
| scheduling | 135 |
| travel | 121 |
| call | 103 |
| introduction | 65 |
| daf | 57 |
| payment | 50 |
| stay | 18 |
| gift | 16 |

## By name

The documents of the headline in which each person appears as a party or in a recorded fact. Full names as the
pages print them, merged only where two printings are proven to be one person; nothing under a redaction bar. Bill
Gates and Jeffrey Epstein themselves are left out.

| Name | Documents |
|---|---:|
| Larry Cohen | 191 |
| Boris Nikolic | 168 |
| Lesley Groff | 127 |
| Jes Staley | 53 |
| Larry Summers | 31 |
| Lyn fontanilla | 24 |
| Jojo fontanilla | 23 |
| Terje Rod-Larsen | 20 |
| Reid Hoffman | 19 |
| Kathy Ruemmler | 19 |
| Rich Barnett | 18 |
| Yeon Cramer | 16 |
| Tom Pritzker | 16 |
| Josh Harris | 15 |
| Larry Visoski | 15 |
| Joi Ito | 14 |
| Melinda Gates | 13 |
| Lauren Jiloty | 13 |
| PETER MANDELSON | 13 |
| Erdoes, Mary E | 12 |
| Richard Barnett | 11 |
| Ron Baron | 11 |
| Andrea Pfanzelter | 10 |
| Rachel Strege | 10 |
| Eva Dubin | 9 |
| Ian Osborne | 9 |
| Al Stallings | 8 |
| Francis Derby | 8 |
| Lowell Wood | 8 |
| Nasra Hassan | 7 |
| Karyna Shuliak | 7 |
| Walter Kemp | 7 |
| Landon Thomas | 7 |
| Michael Larson | 7 |
| Mark Tollison | 7 |
| Michael Wolff | 7 |
| Peggy Siegal | 7 |
| Robert Rosen | 7 |
| Woody Allen | 6 |
| Janusz Banasiak | 6 |
| Ehud Barak | 6 |
| Henry Rosovsky | 6 |
| Landon Thomas Jr. | 6 |
| Marilyn Valentine | 6 |
| Mort Zuckerman | 6 |
| Steven Sinofsky | 6 |
| A. de Rothschild | 5 |
| Joscha Bach | 5 |
| Leon Black | 5 |
| Christine Turner | 5 |
| merwin dela cruz | 5 |
| Melinda F. Gates | 5 |
| Gabrielle Fitzgerald | 5 |
| Lisa Summers | 5 |
| Nathan Myhrvold | 5 |

286 more full names appear in fewer documents; `tables/names.tsv` lists them.
435 documents name someone by one word only; they are not counted to a person.

## Files

- `tables/fig_c.tsv`: the figure table. One row for every mark on the figure, with its count (`value`) and the
  documents counted (`row_ids`).
- `tables/documents.tsv`: one row for every document read and kept, 2,391 rows. `gates_role` is how Gates
  figures in the document; `year_of_printed_date` its year; `subjects` what its pages record.
- `tables/names.tsv`: the names the headline documents print, each with the documents that print it.
- `tables/SHA256SUMS`: the sha256 of the three tables.
- `recount/recount_form_c.py`: recounts every number on the figure from the three tables.
  Run `python3 recount/recount_form_c.py tables`. It prints every count and ends `DIFFERENCES: none`.
  `recount/RECOUNT.txt` is what it printed here.
- `redraw/`: the drawing program, the figure it drew and the list of every text and number on it
  (`elements_c.tsv`). `redraw/REDRAW.md` gives the one command that redraws the figure from `tables/fig_c.tsv`.

Source: U.S. Justice Department, Epstein releases (document numbers in the tables).
