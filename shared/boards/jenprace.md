# Board measurement — JenPráce.cz (`www.jenprace.cz`, Czechia): a general board — **«25 696 nabídek» stated, 100 a page, 257 pages, plain HTTP; its rules name `Claude-User` and allow it**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jenprace.cz -->
<!-- script: none -->
<!-- countries: CZ -->
<!-- content: measured · **`/nabidky` (200, 07:22:43 UTC) states «25 696 nabídek» and links to page 257; page 1 and `?page=2` hold 100 advert ids each, one in common; `sitemap/offers.xml` holds far fewer (5 937 addresses)** · 2026-12-10 -->
<!-- witness: the site's own 25 696; 257 pages of 100 agree with it · 2026-12-10 -->

**What it is:** A national Czech board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- The sitemap is **not** the denominator: it holds about a fifth of the stated total.
- One advert carries a `JobPosting` with `datePosted` and `validThrough`: judge what is open by it.
- The last pages look like labour-office adverts republished here: an inference from their shape, to check before counting them as the board's own.
- One id appeared on both pages 1 and 2: de-duplicate by id and say how many.

**Ticket:** #2122 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
