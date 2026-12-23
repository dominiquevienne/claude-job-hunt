# Board adapter — Shaqodoon (`shaqodoon.net`, Somalia): «Somalia's No.1 Job Portal» — `shaqodoon.py`, on its own list and pager: **92 read against «of 92 jobs», equal; 52 emitted, 40 past their closing date (2026-12-23)** (#2777)

<!-- verified: 2026-12-23 -->

<!-- hosts: shaqodoon.net -->
<!-- script: shaqodoon.py -->
<!-- countries: SO -->
<!-- terms-read: personal-use · https://shaqodoon.net/terms-of-service/ · 2026-12-23 -->
<!-- content: measured · **`shaqodoon.py list`, 2026-12-23 10:15:08–10:15:36Z, exit 0, under Claude-User: 10 list pages, 92 distinct jobs against «Showing 1–10 of 92 jobs», equal; 52 emitted, 40 past their closing date (not emitted), 0 unreadable.** Employers: MSF, the Federal Ministry of Finance, NGOs, firms · 2026-12-23 -->
<!-- witness: stated — «Showing 1–10 of 92 jobs»; read 92, equal · 2026-12-23 -->
<!-- route: http · 52 · 2026-12-23 -->

**What it is:** Shaqodoon, a WordPress board on the Jobmonster theme, with jobs from UN agencies, NGOs, ministries and
Somali firms in Mogadishu, Hargeisa, Baidoa and elsewhere. Found on 2026-12-23 by a web search during the coverage pass
on Somalia. Issue #2777.

## The rules and the terms

- **`robots.txt`** (10:13:21Z, 200, 117 B): `*` refuses `/wp-admin/` only; one sitemap; no `Crawl-delay`. Our `Pace`
  keeps 2 s.
- **Terms** (`/terms-of-service/`, linked from `/`, read 10:13:46Z, before the list): the common template, «Permission
  is granted to temporarily download one copy of the materials … for personal, non-commercial transitory viewing only».
  Nothing on robots, scraping or automated access. `personal-use`: the user reads for their own job search, so the
  board is on. The root's «Disclaimer» link answered 404.

## The route

`/jobs/` (linked from `/`) states «Showing 1–10 of N jobs» and links its pager `/jobs/page/K/` up to the last page.
A card is `<article class="… noo_job …" data-url="/jobs/<slug>/">` with the title, company, place and «dd/mm/yyyy -
dd/mm/yyyy», posted and closing.

- **The ledger key is `shaqodoon:<slug>`.**
- The walk reads every page the list's own pager names (10 on 2026-12-23). Nothing else is requested: no job page, no
  search query.
- **By date:** a job past its closing date is counted and not emitted (40 of 92 on 2026-12-23).
- A count that differs from the stated N, a short page before the last, a card that does not read or a failed page
  makes the run partial (exit 6). A pager over 60 pages is not walked.
