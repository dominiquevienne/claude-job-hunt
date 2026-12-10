# Board measurement — Nakuru County Public Service Board (`recruitment.nakuru.go.ke`, Kenya): a county's civil service — **32 vacancies on one page, all closing on 2026-12-24, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: recruitment.nakuru.go.ke -->
<!-- script: none -->
<!-- countries: KE -->
<!-- content: measured · **`/careers/vacancies` (200, 08:19:05 UTC) states «AVAILABLE VACANCIES (32)» and lists 32 distinct adverts, 154 posts in all** · 2026-12-10 -->
<!-- witness: the site's own 32, all on the page · 2026-12-10 -->

**What it is:** The recruitment portal of Nakuru county, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **One campaign**: outside a campaign the list may be empty, and that is a true zero, dated.
- **154 is posts, 32 is adverts.**
- The advert gives the posting date, the deadline, the salary and the job group; no `JobPosting`.

**Ticket:** #2209 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
