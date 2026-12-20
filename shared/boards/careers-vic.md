# Board adapter — Careers Vic (`www.careers.vic.gov.au`, Australia): the job site of the Victorian public sector — **1114 jobs stated on 2026-12-20, read to the count on 75 pages; 1111 emitted from 72 employers, the 2 cards then unread now read**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.careers.vic.gov.au -->
<!-- script: careers_vic.py -->
<!-- countries: AU -->
<!-- terms-read: no-clause · https://www.careers.vic.gov.au/disclaimer · 2026-12-20 -->
<!-- content: measured · **`careers_vic.py list`, 2026-12-20 09:53:34Z–09:56:05Z, exit 6: 75 pages of 15, 1114 cards read, the site stating 1114; 1 met twice; 2 cards that did not read (addresses ending without a number, read since); 1111 jobs emitted, closing 2026-12-20 to 2060-01-01, from 72 employers; pay on 412** · 2026-12-20 -->
<!-- witness: «Displaying 1 to 15 of N results» on the first page of each pass; a pass reads to it · 2026-12-20 -->

**The Victorian public sector's own job site**, run by the Victorian Public Sector Commission: departments, agencies, health services and schools post on it. Added by issue #2546.

**Terms** (`/disclaimer` and `/privacy`, the footer's links, read on 2026-12-20): no clause names robots, scraping, crawling or automated means. Class: `no-clause`.

**Rules** (`/robots.txt`, Drupal's default, 2026-12-20): `*` refuses `/search/`, `/search?` and Drupal's own paths. `/jobs` is open.

## The adapter

- **The route is the site's own list**, a Drupal view: `/jobs?keywords=<words>&page=<n>`, 15 jobs a page, newest first («Newest to oldest», the default). The pager counts from 0. Plain HTTP, no challenge, no key.
- **A pass reads to the stated count** («Displaying 1 to 15 of 1114 results»). A run without `--query` reads 75 pages, about two and a half minutes at the reader's pace.
- **No posted day.** A card carries only its closing day («Sunday 10 January 2027»), so no window of age can be applied. A job is set aside only when its closing day has passed. One job closed on «Thursday 1 January 2060»: a standing recruitment.
- **`--query` goes to the site** as `keywords`, one pass per query.
- **The record:** title, organisation, location (a Victorian region), work type («Ongoing - Full-time», «Fixed-term - Part-time», «Casual»…), occupation, grade (in `tags`) and closing day. **Pay** only as a yearly range («$100,000 - $120,000», both ends above 10 000); «Salary not specified» and any other form are left out. The card's summary is never emitted: it can name a contact.
- **The id** is the number that ends the address `/job/<slug>-<id>`. Two of the 1114 addresses ended without one (long titles cut short), and the whole slug is their id.
- **No job page is opened.**

**Tests**: `tests/test_careers_vic.py`, offline.
