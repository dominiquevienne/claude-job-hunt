# Board measurement — Posturi.gov.ro (`posturi.gov.ro`, Romania): the national portal of public-administration vacancies — **3 160 notices stated, 12 a page, 264 pages, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: posturi.gov.ro -->
<!-- script: none -->
<!-- countries: RO -->
<!-- terms-read: none-found · https://posturi.gov.ro/ · 2026-12-10 -->
<!-- content: measured · **`/toate-posturile/` (200, 08:38:27 UTC) states «3160 anunțuri» and gives 12; `?pg_page=2`, its own pager, gives 12 others, none in common when read 3 s apart (08:41:43 and 08:41:46 UTC)** · 2026-12-10 -->
<!-- witness: the site's own 3 160; 264 pages of 12 agree with it · 2026-12-10 -->

**What it is:** The Romanian government's vacancies portal, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The order moves**: the same two pages read 69 s apart had 5 notices in common. Walk fast or walk the sitemap, de-duplicate by id and say how many.
- The sitemap has two files of notices; the first holds 2 000, the second was not read.
- `JobPosting` gives `datePosted` and `validThrough`: judge what is open by it.
- One notice can cover several posts. The archive is another host, not read.
- **Terms:** no page of terms was found on the home page (2026-12-10).

**Ticket:** #2245 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
