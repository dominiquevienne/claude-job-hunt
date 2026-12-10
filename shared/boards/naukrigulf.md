# Board measurement — Naukrigulf, Libya (`www.naukrigulf.com`, Libya): the Gulf board's Libya listing, named by a search — **the read times out on two attempts**; no rules read; indeterminate, a measure to redo; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.naukrigulf.com -->
<!-- script: none -->
<!-- countries: LY -->
<!-- terms-read: forbids-automation · https://www.naukrigulf.com/terms-and-conditions · 2026-12-10 -->
<!-- content: indeterminate · **`https://www.naukrigulf.com/jobs-in-libya`: `TimeoutError: The read operation timed out` on two reads at 25 s (08:20 UTC), and again on two reads at 60 s (14:48 and 14:51 UTC, #1562); the rules file times out too (`no-rules-timeout`, `certain: False`). Four reads, four timeouts, two different limits: the host does not answer this client — indeterminate, not closed** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 19:00Z: «Using or attempting to use any automated program, software or system or any similar or equivalent process (including spiders, robots, crawlers etc.) to access, navigate, search, copy, monitor, download, scrape, crawl or otherwise extract in any manner, any data or content». No script is shipped, and no request goes to this host (#2273).

**Remeasured 2026-12-07 for #1562 — still no answer.** By the declared
client, `bin/fetch-body.py --timeout 60`, two reads:

```
_robots.allowed('www.naukrigulf.com', '/jobs-in-libya')   open, NOT certain — no-rules-timeout
GET https://www.naukrigulf.com/jobs-in-libya   14:48:08 UTC  TimeoutError (60 s)
GET https://www.naukrigulf.com/jobs-in-libya   14:51:00 UTC  TimeoutError (60 s)
```

Nothing is concluded beyond that: a host that does not answer is
indeterminate, not closed, and an indeterminate is not probed further. No
adapter until it answers.

**Found by the Libya search of #1377 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:19–08:20 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1377; no composed
host names. *A measurement, not an adapter.*

```
GET https://www.naukrigulf.com/jobs-in-libya   read timeout ×2
```
