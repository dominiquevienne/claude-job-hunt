# Board adapter — JenPráce.cz (`www.jenprace.cz`, Czechia): shipped as `jenprace.py` — **a general board whose list holds two kinds of advert: 5 545 of its own with a closing date, and 20 154 marked «not-important» without one; the walk gave 25 699 distinct adverts for 25 701 stated**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jenprace.cz -->
<!-- script: jenprace.py -->
<!-- countries: CZ DE -->
<!-- terms-read: no-clause · https://www.jenprace.cz/obchodni-podminky-pro-uzivatele · 2026-12-10 -->
<!-- content: measured · **`jenprace.py list` (default sample), 2026-12-10 08:31:59–08:38:41Z, exit 0: 2 list pages, 199 distinct adverts, all the board's own, all opened, 199 emitted, 0 past their closing date, 0 unread (197 in Czechia, 2 in Germany). `jenprace.py list --full --no-open`, 2026-12-10 08:22:38–08:31:14Z, exit 0: 258 pages to the last, 25 699 distinct adverts (5 545 own, 20 154 marked «not-important») and 2 shown twice; 16 804 emitted from their cards (5 545 + 11 259), 8 895 of the second kind older than 60 days and counted apart** · 2026-12-10 -->
<!-- witness: the site's own total: «25 701» on the first page of the full walk, and 25 699 distinct + 2 shown twice = 25 701 read · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:10Z: The terms govern the account and the service contract; the search found no word on robots, copying or the database.

**What it is:** a national Czech board, run by Coweo Technologies s.r.o.

**The rules:** `robots.txt` names `Claude-User` and allows `/`. It refuses `/ucet/`, `/api/`, `/data/` and a few
others, none of which is asked. 2 s between requests.

**The route:** `/nabidky` states the total and shows 100 cards a page. Each page writes the address of the next and
the walk follows it; no address is composed. An advert pinned on page 1 comes back further on: it is
de-duplicated by id and the run says how many (1 or 2).

## Two kinds of advert, one after the other

| | The board's own | The second kind |
|---|---|---|
| In the full walk of 2026-12-10 | 5 545 | 20 154 |
| Its link on the card | `container-link` | `container-link not-important` |
| Id | never «u» on the 5 545 | begins with «u» on the 11 259 checked |
| In `sitemap/offers.xml` (08:18Z, 5 541 adverts) | all but 24 | none of the 11 259 checked |
| Closing date on its page | on each of the 199 opened | on none of the 14 opened |
| Card dates | 3 to 10 December | 10 July to 9 December |

**Are the second kind the labour office's adverts? The pages do not say so.** Their shape suggests it (occupation
names as titles, no closing date, a separate id series). But no field, no counter and no label names a source: on
the 14 pages opened by hand, 0 name the labour office. Over the 16 804 cards emitted, 12 carry its name, and there
it is the EMPLOYER («Úřad práce České republiky» hiring its own staff). So the row says `marked_not_important`,
which the page writes, and `mentions_labour_office`, which is a mention and not a source. The number of adverts
that name it as their source is 0. **Never add this board's total to `uradprace`'s**: that adapter reads the
register at its source, and the overlap is not measured.

**What is emitted:** one of the board's own is opened once and kept when its `validThrough` is today or later. One
of the second kind has no closing date to read: it is not opened, and is kept when its card is at most `--max-age`
days old (60 by default, strict).

**The default is a declared sample of 2 pages**, about 200 requests, and it holds only the board's own adverts,
which come first. `--full` walks every page and opens each own advert: more than three hours. `--no-open` reads
the cards alone; with `--full` it gives the whole list in about nine minutes, with `closes: null` and
`closing_date_read: false` on the board's own adverts, and the run line counts them.

**`posted` is the last renewal, not the first day.** Twelve adverts dated 3 December in the walk of 08:22Z read
10 December when opened after 08:38Z, in `datePosted` too. Their `validThrough` had not moved: five of the
twelve closed on 12 December.

**The record:** id, title, employer, place, region and postal code (opened adverts), the salary, the employment and
the «suitable for» labels as shown, both dates. The advert's text, the contact person, the number, the address and
the street are never emitted. Places abroad exist (Germany, Austria, the Netherlands, Slovakia on the cards):
`country` is the opened advert's own and is null on a card that was not opened.

**Not established:** the source of the second kind, its overlap with `uradprace`, and how many own adverts of the
whole list are past their date: none of the 199 opened was, the last 12 of the list among them.
