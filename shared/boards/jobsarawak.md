# Board measurement — JobSarawak (`job.sarawak.gov.my`, Malaysia): the Sarawak government's job portal — **the job search is behind sign-in: no route**

<!-- verified: 2026-12-20 -->

<!-- hosts: job.sarawak.gov.my, api.jobsarawak.com -->
<!-- script: none -->
<!-- route: none · the job search asks for an account, and we never sign in · 2026-12-20 -->
<!-- countries: MY -->
<!-- terms-read: personal-use · https://job.sarawak.gov.my/legal · 2026-12-20 -->
<!-- content: indeterminate · **2026-12-20: the search page's own call `api.jobsarawak.com/api/v1/jobs?page=1&rowPerPage=25&private=false` answered HTTP 500, `/api/jobseeker/job` answered HTTP 401 «Authentication is required.», and a tab on `/search` was sent to `/login`** — no job read · 2026-12-20 -->
<!-- witness: none — no list was read · 2026-12-20 -->

**What it is:** «Official Job Portal by the Sarawak Government», the state's job platform. A search named it on 2026-12-20. It is a page app (Angular) whose data comes from another host, `api.jobsarawak.com` (`jsApiUrl` in the bundle). Issue #2540.

**Terms** (`/legal`, linked from the root, read 2026-12-20): use is personal and non-commercial; the user «will not copy or distribute any part of JobSarawak in any medium without our prior written authorisation». No clause on robots, scraping or AI. Class: `personal-use`.

**Rules:** `job.sarawak.gov.my/robots.txt` refuses `/applynow/`, `/officers/` and `/fwjobs/` to `*`. `api.jobsarawak.com/robots.txt` allows `/` and refuses `/private/`.

**Why no route:**
- The search page signed out calls `GET /api/v1/jobs?…&private=false`; it answered HTTP 500 «An unexpected error occurred.» to our client.
- The other list call, `/api/jobseeker/job`, answered HTTP 401 «Authentication is required.»
- A tab on `/search` showed no challenge and went to `/login?returnUrl=%2Fsearch`. The site says so itself: «All Jobseekers must create an account with JobSarawak».

We never sign in. Nothing more is sent.

**Never:** an account, a CV, the apply path (`/applynow/`).

**Other Malaysian boards:** the federal public service MYFutureJobs (`myfuturejobs.md`) timed out again on 2026-12-20; the civil-service commission (`spa-my.md`) and Hiredly (`hiredly.md`) have adapters.
