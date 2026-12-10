# Board adapter — Jobs.ua (`jobs.ua`, Ukraine): a Ukrainian generalist board, «20542 вакансій» stated, read through its own publication-period filter — **the 1-day window: 119 vacancies over the 6 pages it links**; the whole count printed, never compared; adapter `jobs_ua.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: jobs.ua -->
<!-- script: jobs_ua.py -->
<!-- countries: UA -->
<!-- terms-read: no-clause · https://jobs.ua/agreements · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1494): `/vacancy` states «20542 вакансій» over 1 028 pages of 20 cards, 2.3 MB each — a whole walk would be some 2.4 GB a run. The board's own filter `?period=N` («Показать за 7 дней», 14, 30, 90, 365) links its last page (`/vacancy/page-25?period=7`). `jobs_ua.py list --period 1` (17:20 UTC): 119 cards over 6 of the 6 pages the window links, 119 distinct vacancies. The keyword search `/vacancy/search?q=` answered without cards and is not used. Cards carry title, pay, employer, city, education, experience, schedule, hot/VIP labels; no contact. Rules: `/` open to `*`, registration, login, `/dev`, `/crb` refused** · 2026-12-07 -->
<!-- witness: the period's own pager — pages walked against the last page it links — and the distinct ids read; the board's «20542 вакансій» printed, not compared · 2026-12-07 -->
**Shipped 2026-12-07 for #1494.** Measured 17:10–17:25 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /vacancy                     200, 2 297 361 B — «20542 вакансій», pager to page-1028
GET /vacancy?period=7            200 — 20 cards, pager to page-25?period=7
GET /vacancy/search?q=python     200 — no card
jobs_ua.py list --period 1       119 cards over 6 of 6 pages — 119 distinct
```

*What it never gives:* the vacancies older than the window, the vacancy
page, contacts. A window is not the board, and the run says so.

## Before the adapter — the country search that found it

**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('jobs.ua', '/')   open, certain
GET https://jobs.ua/              200 ×2 — «20542 вакансій»
```
