# Board measurement — academics.de (`www.academics.de`, Germany): an academic board linked with Forschung & Lehre — **473 adverts stated, 50 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.academics.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- content: measured · **`/stellenanzeigen` (200, 07:23:40 UTC) states «473 Suchergebnisse»; pages 1 and 2 hold 50 adverts each, none repeated; the pager goes to 10. Its sitemap holds 2 838 job addresses, old adverts probably included** · 2026-12-10 -->
<!-- witness: the page's own 473, which fits 10 pages of 50 · 2026-12-10 -->

**What it is:** A German board for university and research posts.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The list is the denominator, not the sitemap** (2 838).
- Posts in Austria are in the list: read the country on the advert.
- The page's deadline and `validThrough` can differ by a week (15.01.2027 against 2027-01-08): keep the page's.
- Doctoral positions are mixed in: keep the flag.

**Ticket:** #2144 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
