# Board measurement — Lebakonect (`lebakonect.gov.vu`, Vanuatu): a government job board supported by IOM — **on 2026-12-18 `/search` serves its list again (200, 114 job links with posting and closing dates)**, after HTTP 500 on every page on 2026-12-09; its rules path answers 404 (`absent`); no adapter yet

<!-- verified: 2026-12-18 -->

<!-- hosts: lebakonect.gov.vu -->
<!-- script: none -->
<!-- countries: VU -->
<!-- terms-read: unreadable · https://lebakonect.gov.vu/ · 2026-12-10 -->
<!-- content: measured · **re-measured 2026-12-18 16:44:30 UTC, one read: `/search` answers 200, 538 316 B, «Leba Konect», 114 distinct `/job/<slug>` links, each card with «Posted N days ago», «Apply before: <date>» and the employer — the application that failed with HTTP 500 on 2026-12-09 serves its list again; an HTTP route is now possible (no adapter yet)** · 2026-12-18 -->
<!-- content: indeterminate · **re-measured 2026-12-09 04:15:28–04:17:50 UTC, one read each: `/robots.txt` 404 (absent, certain); `/search`, `/job/list` (the menu's «Find Jobs») and `/` all answer HTTP 500, 12 174 B, the ASP.NET page «Error. An error occurred while processing your request.» with a Request ID — each after about 45 s; 0 job links** — the host that timed out on 2026-12-07 now answers, and its application fails on every page · 2026-12-09 -->
<!-- content: indeterminate · **`https://lebakonect.gov.vu/search`: `TimeoutError: The read operation timed out` on two reads at 20 s (09:09 UTC); its rules path answered 404 (`absent`, certain). A search showed Port Vila listings with application deadlines in July 2025** · 2026-12-07 -->
<!-- witness: none read · 2026-12-09 -->

**The terms were not read**, 2026-12-10: The home page answered HTTP 500 to our client. Read them before any script.

**Found by the Vanuatu search of #1387 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
09:09–09:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1387; no composed
host names. *A measurement, not an adapter.*

```
GET https://lebakonect.gov.vu/search   read timeout ×2
```

**Re-measured 2026-12-09 (issue #1586), one read per path:**

```
GET https://lebakonect.gov.vu/robots.txt   404 — absent (certain)
GET https://lebakonect.gov.vu/search       500, 12 174 B — «An error occurred while processing your request.»
GET https://lebakonect.gov.vu/job/list     500, 12 174 B — the same page (the menu's «Find Jobs»)
GET https://lebakonect.gov.vu/             500, 12 174 B — the same page
```

**An application in error, not a refusal**: the page is the framework's generic error page with
a fresh Request ID each time (the md5 moves with it), on the home page as on the lists; it
names no client and no challenge. It says the board's own application failed on that night,
from where our client runs. Not retried in a loop; a later re-measure — or a tab — says whether
it is back.
