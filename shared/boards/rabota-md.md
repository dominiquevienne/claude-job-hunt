# Board measurement — Rabota.md («www.rabota.md», Moldova): the country's largest board — **«15 557 joburi» in its title**, served at `/ro/`; **«ejobs.md» and «www.jobs.md» both redirect to it** (one board, three names); rules open; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.rabota.md, rabota.md, ejobs.md, www.jobs.md, jobs.md -->
<!-- script: none -->
<!-- countries: MD -->
<!-- content: measured · **`https://www.rabota.md/` redirects to `/ro/`, 200 ×2 (856 518 B, md5 b03aec7e0fa8 / f8dee0127c34), nginx, title «Lucru în Moldova - 15 557 job|15 557 joburi|15 557 joburi în Chișinău pe site-ul de joburi — Rabota.md». `https://ejobs.md/` and `https://www.jobs.md/` land on the same `/ro/` page (856 518 B). Rules 531 B, `*` open on `/ro/`** · 2026-12-07 -->
<!-- witness: the title states «15 557 joburi» · 2026-12-07 -->
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.rabota.md', '/ro/')   open, certain
GET https://www.rabota.md/   200 ×2 via /ro/ — «15 557 joburi»
GET https://ejobs.md/        → www.rabota.md/ro/
GET https://www.jobs.md/     → www.rabota.md/ro/
```
