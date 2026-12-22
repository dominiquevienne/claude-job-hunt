# Board adapter — Õpetajate Leht, töökuulutused (`www.opleht.ee`, Estonia): the school and kindergarten posts of Estonia's teachers' weekly — **33 read on 2026-12-22 over 2 pages, against the 33 the list states; off by default, the terms refuse scraping**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.opleht.ee -->
<!-- script: opleht.py -->
<!-- countries: EE -->
<!-- terms-read: forbids-automation · https://www.opleht.ee/kasutustingimused/ · 2026-12-10 -->
<!-- terms: forbids-automation · Kasutustingimused · 2026-12-10 -->
<!-- content: measured · **one reading under Q56 by `bin/fetch-body.py`, 2026-12-22 10:35:11–10:35:13Z: `/tookuulutused/` (20 posts) and `/tookuulutused/page/2/` (13), «Leiti 33 tulemust» on both, «Pakun Tööd» as the heading; `opleht.py` applied to the two bodies read 33 of 33, school, county and day on all 33; Harjumaa 20, Tartumaa 7** · 2026-12-22 -->
<!-- content: measured · `/tookuulutused/` (200, 08:43:58 UTC) gave 20 notices and `/tookuulutused/page/2/` (200, 08:44:14 UTC) 9 others, none in common; page 2 linked no third page · 2026-12-10 -->
<!-- witness: «Leiti N tulemust», stated on every page of the list and printed beside the number read · 2026-12-22 -->

**What it is:** the school and kindergarten posts published by Estonia's teachers' weekly. It was in no card and no issue before 2026-12-10 (`ab`). Issue #2280.

**Rules:** the host's `robots.txt` was read by the tool before each page, and both list paths were open.

## Refused in writing by the publisher

> «sisu kraapimist või reprodutseerimist»

<https://www.opleht.ee/kasutustingimused/>, read 2026-12-10 by `bin/fetch-body.py`.

In English: scraping or reproducing the content, without the publisher's written consent.

The same terms keep the publisher's rights «teksti- ja andmekaeve eesmärgil» (for text and data mining). No sum of money is set. The page is mostly its cookie policy.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.opleht.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.

## The adapter (2026-12-22, #2280)

**Written from one reading** (owner, 2026-12-14, Q56): the pilot lifted the host's pause line for the two list pages, 10:35:11–10:35:13Z, then put it back.

`opleht.py list` reads `/tookuulutused/`, then `/tookuulutused/page/N/` as long as the page links the next one. It checks the «Pakun Tööd» heading on each page. The guard sends nothing else.

- **The other side, «otsin tööd», is people seeking work.** It is never read, and a page whose heading is not «Pakun Tööd» stops the run.
- **The record:** id (the `/work/<slug>/` slug), address, title (the posts offered, `amet`, or the school when it names none), employer (the school), place (the county, `maakond`), posted (the day of `<time datetime>`).
- **No post page is opened.** No contact or text of the post is carried.
- The list states its total, «Leiti N tulemust». A run that reads fewer exits 6.

**Never:** an account, a CV or a job-seeker section, a contact.
