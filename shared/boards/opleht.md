# Board measurement — Õpetajate Leht, töökuulutused (`www.opleht.ee`, Estonia): the vacancies of the teachers' newspaper — **29 notices over 2 pages, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.opleht.ee -->
<!-- script: none -->
<!-- countries: EE -->
<!-- terms-read: forbids-automation · https://www.opleht.ee/kasutustingimused/ · 2026-12-10 -->
<!-- content: measured · **`/tookuulutused/` (200, 08:43:58 UTC) gives 20 notices and `/tookuulutused/page/2/` (200, 08:44:14 UTC) 9 others, none in common; page 2 links no third page** · 2026-12-10 -->
<!-- witness: none: no total is stated; 29 is what the two pages hold · 2026-12-10 -->

**What it is:** School and kindergarten posts published by Estonia's teachers' weekly, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- The section has two sides, «pakun tööd» and «otsin tööd»: **the second is people seeking work, never read.**
- No `JobPosting`: title, employer and date are read from the page.
- **The terms refuse scraping and reserve text and data mining** — <https://www.opleht.ee/kasutustingimused/>, read on 2026-12-10: without written consent the content may not be used for «sisu kraapimist või reprodutseerimist», and the publisher keeps the rights «teksti- ja andmekaeve eesmärgil». Quoted, not interpreted: the owner decides. Nothing is asked of the host until then.

**Ticket:** #2280 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
