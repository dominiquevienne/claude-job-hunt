# Board measurement — JobSearch.az (`jobsearch.az`, Azerbaijan): a general board — **30 adverts in the page, the rest loaded by script, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobsearch.az -->
<!-- script: none -->
<!-- countries: AZ -->
<!-- terms-read: none-found · https://jobsearch.az/ · 2026-12-10 -->
<!-- content: measured · **`/vacancies` (200, 08:41:44 UTC) gives 30 distinct adverts in the HTML; no page 2 is written there and no total is stated** · 2026-12-10 -->
<!-- witness: none: no total is stated · 2026-12-10 -->

**What it is:** An Azerbaijani board, in no card and no issue before. Its `robots.txt` is two lines and opens everything.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **30 is the first screen, not the board.** The rest loads by script: a tab that scrolls is the route to try, not the site's interface for programs.
- No `JobPosting` on the advert read.
- **Terms:** no page of terms was found in the pages read (2026-12-10).

**Ticket:** #2287 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
