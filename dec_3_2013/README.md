# December 3, 2013: three released documents, one day

![The card](figure/figure_1200.png)

Full size: [`figure/figure.png`](figure/figure.png).

Three documents of the U.S. Justice Department's Epstein releases, in their own words. The card counts nothing.

## The three documents

| Document | What it is | As printed |
|---|---|---|
| EFTA01752808 (pages EFTA01752808 and EFTA01752809) | an email thread | Subject: Last meeting at FBO tomorrow. Six of its messages are dated December 2, 2013. The top one is stamped Tuesday, December 3, 2013 3:34:46 AM. |
| EFTA00284873 (pages EFTA00284873 and EFTA00284874) | Epstein's schedule for December 2013 | The day is headed "Tuesday Dec. 3, 2013 NY". |
| EFTA02605231 | an email | From: `J <jeevacation@gmail.com>`. Sent: Sunday, January 13, 2019 3:29 PM. To: Bill Gates. |

## What the pages print

The thread, the day before:

> The meeting location is actually at the DCA airport. They have a private room where they can meet.
>
> Bill will need to depart no later than 6pm.

> Yes – let's have them meet at the planned/time location.
>
> I will not be there.

> The address for your mtg tmr is below.

Epstein's schedule for the day:

> 1:30pm Arrive Ronald Reagan National, Signature Flight Support, Washington National Airport, [bar])
>
> 3:00pm Appt w/Boris Nikolic ([bar])
>
> TBD Appt w/Bill Gates(?)
>
> 6:30pm Wheels up from Ronald Reagan National, Signature Flight Support, Washington Nat'l Airport, [bar]) to Teterboro, NY

The email of January 13, 2019, whole:

> dec 3 rd 2013, in wash,dc meeting=at airport. . larry said you have no recollection?= or at least he was not aware of your request and our conversations = odd ,

## What Bill Gates said in 2019

CNBC, September 10, 2019, reporting an interview Bill Gates gave The Wall Street Journal:

> "I met him. I didn't have any business relationship or friendship with him. I didn't go to New Mexico or Florida
> or Palm Beach or any of that," Gates told the newspaper in an interview published Tuesday.

Source: <https://www.cnbc.com/2019/09/10/bill-gates-met-with-jeffrey-epstein-to-connect-with-rich-people.html>
(read 2026-12-07; row in `statements.tsv`). The Wall Street Journal's own page was not read.

## What the pages do not say

The thread arranges a meeting. The schedule lists the appointment as to be decided; the 2019 email speaks of a
meeting at the airport in Washington that day. None of these pages reports the meeting held.

The thread prints "Bill"; no page of it prints "Gates".

## Files

- `strings.tsv`: every line set in type on the card, word for word as its page prints it, read from the page
  image. `[bar]` marks a black bar. A row with `may_be_set_in_type` = `no` shows only inside a page crop.
- `statements.tsv`: the public statement quoted above, word for word as its page prints it, with the address of
  the page and the day it was read.
- `pages/`: the five released pages, rendered at 200 dpi, black bars as released, with `pages/SHA256SUMS`.
- `figure/`: the card (`figure.png`, `figure_1200.png`), the page it is rendered from (`figure.html`), the five
  page crops it shows (`crops/`, `crops.tsv`) and the list of every text on it (`elements.tsv`).
- `build.py`, `selftest.py`, `REDRAW.md`: the program that draws the card from `strings.tsv` and `pages/`, its
  self-test, and the one command that draws it again.
- `MANIFEST.sha256`: the sha256 of the files of this folder as the drawing program left them.

Source: U.S. Justice Department, Epstein releases: EFTA01752808, EFTA00284873, EFTA02605231.
