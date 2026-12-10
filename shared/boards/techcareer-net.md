# Board measurement — Techcareer.net (`www.techcareer.net`, Turkey): an IT board — **116 open adverts stated, 20 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.techcareer.net -->
<!-- script: none -->
<!-- countries: TR -->
<!-- content: measured · **`/jobs` (200, 07:21:59 UTC) carries a count of 116 and 20 adverts; page 2, by the site's own pager, gives 20 others, none in common; `sitemap-jobs.xml` holds 119** · 2026-12-10 -->
<!-- witness: the page's own count, 116, against 119 ids in the sitemap · 2026-12-10 -->

**What it is:** A Turkish IT board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The closing date is only in the page's `__NEXT_DATA__`** (`endDate`); there is no `JobPosting`.
- Closed adverts have their own list: read the open one (`isCompleted` false).
- Some employers are hidden, and internships are mixed in: keep the flag, count them apart.

**Ticket:** #2126 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
