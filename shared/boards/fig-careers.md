# Board measurement — Falkland Islands Government Careers (`jobs.gov.fk`, Falkland Islands): the islands' largest employer publishes its vacancies through a JGP applicant-tracking site — **its RSS feed `ats-fig.jgp.co.uk/vacancies.rss` is served, one item («Systems Accountant»)**; the government's HR page links the same; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: jobs.gov.fk, ats-fig.jgp.co.uk -->
<!-- script: none -->
<!-- countries: FK -->
<!-- content: measured · **`https://jobs.gov.fk/` 200 ×2 (10 352 B, md5 79f050b8ae30 identical), Apache, «Falkland Islands Government Careers» («Our vacancies», «Working here»). `https://ats-fig.jgp.co.uk/vacancies.rss` 200 ×2 (6 782 B, md5 9d12051491ec identical), «Falkland Islands Government Vacancies», one `<item>` — «Systems Accountant»; that host's rules path answers 207 bytes that are not rules (`certain: False`). `https://www.falklands.gov.fk/humanresources/fig-job-opportunities` redirects to `https://www.gov.fk/humanresources/fig-job-opportunities/`, 200 ×2 (54 166 B), «FIG Job Opportunities»** · 2026-12-07 -->
<!-- witness: the RSS feed's own item count · 2026-12-07 -->
**Found by the Falkland Islands search of #1370 (a country never searched) — the
country page named no national host; one search — measured 2026-12-07 07:51 UTC
by the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1370; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('jobs.gov.fk', '/')                   open, certain
GET https://jobs.gov.fk/                              200 ×2
GET https://ats-fig.jgp.co.uk/vacancies.rss           200 ×2 — 1 item
GET https://www.falklands.gov.fk/humanresources/fig-job-opportunities   200 ×2 via www.gov.fk
```

The State as employer: a feed with one item is the whole list today, and an
adapter reads the feed rather than the pages.
