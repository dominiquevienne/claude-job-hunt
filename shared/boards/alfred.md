# Board adapter — Alfreð (`alfred.is`, Iceland): the national generalist, a Next.js site read through its job sitemap and each job page's own data — **483 open vacancies against the 472 the board states, and 45 standing general applications kept apart**; `/api/*` refused and never used; adapter `alfred.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: alfred.is -->
<!-- script: alfred.py -->
<!-- countries: IS -->
<!-- terms-read: competing-use · https://alfred-is.notion.site/skilmalar-notendur · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1456): the front's `__NEXT_DATA__` carries 27 jobs and `jobs.totalCount` 472 («Öll störf (472)»); `?page=2` serves page one again, and the client pages through `/api/*`, refused to `*`. The job sitemap `sitemap-jobs.xml` names 528 `/starf/<slug>` addresses; each page's `initialJobData.job` carries `expired`, `deadline`, `brand`, addresses, `jobTypes`. `alfred.py list` (16:50 UTC): 528 read, none expired or past deadline, 483 vacancies and 45 standing general applications («Almenn umsókn», slug `almenn-umsokn-<n>`, some from 2020) — 483 against 472: 11 more than the list states. `typeId` does NOT separate them (2 covers 316 entries). Descriptions scrubbed** · 2026-12-07 -->
<!-- witness: the board's `totalCount` against the open vacancies emitted — 483 against 472 on 2026-12-07 16:50 UTC, the 11 named as more than the list states · 2026-12-07 -->

**Terms of use**, read in a tab on 2026-12-10, clause 6.4.1 of the English text: «The user may not: […] extract or reuse in whole or in part data or information collected from the database for the purpose of making such data or information part of other databases ("Screen Scraping")». Clause 6.4.9 also forbids overloading the service through automated use. The ban on extraction is tied to feeding another database. This plugin reads adverts for one person's own search, at a slow pace, and republishes nothing; clause 2.2 lets a user access «information related to himself or jobs advertised by companies». This reading can be disputed; the site stays on with the clause quoted. The sanction the terms name is closing the account, with no sum of money in the clauses read.

**Shipped 2026-12-07 for #1456.** Measured 15:36–16:50 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET https://alfred.is/                 200 — __NEXT_DATA__ jobs: 27 cards, totalCount 472, totalPages 18
GET https://alfred.is/?page=2          200 — page one again
GET https://alfred.is/sitemap-jobs.xml 200 — 528 /starf/<slug> addresses (lastmods back to 2020)
GET https://alfred.is/starf/<slug>     200 — initialJobData.job: expired, deadline, typeId, brand, addresses
alfred.py list   528 read — 483 vacancies, 45 general applications (kind); 483 against 472: 11 more
```

One request a second (no `Crawl-delay` written): about nine minutes a run.
*What it never gives:* `/api/*`, contacts (scrubbed from the text), and a
vacancy the sitemap does not name yet.

**Since 2026-12-10 (#2169): no deadline and posted more than 60 days ago is not emitted** (`--max-age`).
That day it set aside 13 vacancies and 43 general applications. The run line counts them apart, and the
comparison with the board's `totalCount` still includes the old vacancies, because the board counts them.

## Before the adapter — the country search that found it

**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('alfred.is', '/')   open, certain
GET https://alfred.is/              200 ×2 — «Öll störf (450)»
```

`/api/*` is refused in writing: an adapter reads the page's own
`__NEXT_DATA__`, never the API behind it.
