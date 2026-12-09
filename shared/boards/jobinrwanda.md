# Board measurement — Job in Rwanda (`www.jobinrwanda.com`, Rwanda): jobs, tenders and consultancies under one `/job/` path — `/jobs/all` server-rendered, 98 entries on one page; adapter to build (#1981)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobinrwanda.com -->
<!-- script: none -->
<!-- countries: RW -->
<!-- content: measured · **`/jobs/all` (200, 341 853 B, 2026-12-09 15:45:45 UTC, Claude-User, no challenge marker): 98 distinct `/job/<slug>`, no pager; the root's tabs read «Featured 193, Jobs 98, Tenders 76, …» and link `/jobs/tender`, `/jobs/consultancy`, `/jobs/public-adverts`; `*` group allows them** · 2026-12-09 -->
<!-- witness: the tab counts the root states · 2026-12-09 -->

**Mixed natures:** jobs, tenders (some in Kinyarwanda) and consultancies share the `/job/` path.
The adapter keeps jobs by the site's own tab and counts what it sets aside. It never drops
anything silently.

**Also searched for RW the same day:** `jobportal.kora.rw` (RDB's Kora portal) fails TLS: the
certificate's hostname does not match. It was not bypassed, so it is indeterminate.
