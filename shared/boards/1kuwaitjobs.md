# Board measurement — 1KuwaitJobs (`1kuwaitjobs.com`, Kuwait): a local free-posting board — **23 adverts a page, 206 pages back to 2018, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: 1kuwaitjobs.com -->
<!-- script: none -->
<!-- countries: KW -->
<!-- content: measured · **`/` (200, 08:37:26 UTC) and `/2`, its own pager, hold 23 adverts each, none in common, dated 9 and 10 December 2026; the last page, `/206`, goes back to 2018** · 2026-12-10 -->
<!-- witness: none: no total is stated, and 206 pages are an archive · 2026-12-10 -->

**What it is:** A Kuwaiti board, in no card and no issue before. Same build as 1qatarjobs.com.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **People looking for work post in the same list** («i'm a part time house driver»): those rows are set aside and counted, never opened.
- **Adverts print a telephone and a name: never emitted.**
- No `JobPosting`, no employer field, no closing date: the date on the card decides. Stop at the first one too old.

**Ticket:** #2234 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
