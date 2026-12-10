# Board measurement — Õpetajate Leht, töökuulutused (`www.opleht.ee`, Estonia): the vacancies of the teachers' newspaper — **29 notices over 2 pages, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.opleht.ee -->
<!-- script: none -->
<!-- countries: EE -->
<!-- content: measured · **`/tookuulutused/` (200, 08:43:58 UTC) gives 20 notices and `/tookuulutused/page/2/` (200, 08:44:14 UTC) 9 others, none in common; page 2 links no third page** · 2026-12-10 -->
<!-- witness: none: no total is stated; 29 is what the two pages hold · 2026-12-10 -->

**What it is:** School and kindergarten posts published by Estonia's teachers' weekly, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- The section has two sides, «pakun tööd» and «otsin tööd»: **the second is people seeking work, never read.**
- No `JobPosting`: title, employer and date are read from the page.
- **Terms:** <https://www.opleht.ee/kasutustingimused/>, read on 2026-12-10: no clause on robots, scraping or automated access. The page is mostly its cookie policy.

**Ticket:** #2280 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
