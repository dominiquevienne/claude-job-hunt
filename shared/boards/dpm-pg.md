# Board measurement — Department of Personnel Management (`www.dpm.gov.pg`, Papua New Guinea): the public service's own channel — **zero vacancies published: one «Vacancy Gazette» entry, with no file and no date**; nothing to adapt, to be remeasured

<!-- verified: 2026-12-08 -->

<!-- hosts: www.dpm.gov.pg -->
<!-- script: none -->
<!-- countries: PG -->
<!-- terms-read: none-found · https://www.dpm.gov.pg/ · 2026-12-13 -->
<!-- content: measured · **`GET /api/downloads` (2026-12-08 22:06:22 UTC, 200, JSON) — the «Vacancy Gazettes» classification holds one document, `{"name": "Vacancy Gazette January 2025", "url": "", "published_date": null}`**; zero vacancies published, the board's state and not a failure · 2026-12-08 -->
<!-- witness: the API's own «Vacancy Gazettes» list — 1 entry, `url` empty, `published_date` null — compared with `/jobs`, whose only way to a vacancy is a link to that list; the two agree on zero · 2026-12-08 -->

**Measured 2026-12-08 22:05:44–22:06:22 UTC (the provenance files' times), for Papua New
Guinea's order of market; issue #1843.** No national employment service portal turned up
(a web search the same evening); the Department of Personnel Management runs the public
service's workforce, and its site sends job seekers to its «vacancy gazettes». The data's
address was read in the page's own code; no tab was opened.

```
rules        www.dpm.gov.pg/robots.txt          `*` Allow: / (160 B)
the page     /jobs                              Next.js; «Check our vacancy gazettes» and a link — no vacancy
the gazettes /downloads                         rendered in the browser; its chunk calls GET /api/downloads
the data     /api/downloads                     8 classifications — «Vacancy Gazettes»: 1 document, no file,
                                                no date; the others (Circular Instructions 39, General Orders
                                                23, Media Release 35, …) are not vacancies
```

**Nothing is declared closed**: the host answers and opens everything; it publishes no
vacancy. Remeasure `/api/downloads` (due 15.12.2026): a gazette with a file is an adapter
issue. Papua New Guinea's vacancies are read meanwhile by `pngjobseek.py` and
`pngworkforce.py` (#1844).

## What the terms of use say

Read on 2026-12-13, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the department's home page. Nothing was found to quote; this is not a permission.
