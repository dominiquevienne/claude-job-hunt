# Board adapter — ANOFM (`mediere.anofm.ro`, Romania): the public employment service — shipped as `anofm.py`, the JSON its own vacancy page posts to, **every offer read against the API's own total**; no advert page, no contact

<!-- verified: 2026-12-08 -->

<!-- hosts: mediere.anofm.ro, www.anofm.ro -->
<!-- script: anofm.py -->
<!-- countries: RO -->
<!-- terms-read: none-found · https://www.anofm.ro/ · 2026-12-12 -->
<!-- content: measured · **`anofm.py list` posted 36 pages of 250 to `/api/entity/vw_public_job_posting` on 2026-12-08 16:07:50–16:09:01 UTC: 8 785 distinct offers = the API's `total`**, 40 881 positions; title, employer, positions, place and expiry on all 8 785, the minimum pay on 7 954; București 1 544, Ilfov 570, Cluj 554 · 2026-12-08 -->
<!-- witness: the page's own `totalJobs = 8785` and `totalPositions = 40881` (16:06:44 UTC), and the API's `total` — the 8 785 rows read equal the first, their positions add up to the second exactly · 2026-12-08 -->

**The first of Romania's order of market (the pilot's queue of 2026-12-08: the
countries with a single adapter, public service first), measured 2026-12-08
16:04–16:09 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1785.** Not to be confused with Moldova's ANOFM
(`anofm.md`, and its list on the host angajat.md, #1498).

```
rules        www.anofm.ro/robots.txt                    200, 113 B — `*` Disallow /wp-admin/ only
             mediere.anofm.ro/robots.txt                404 — no rules, certain
the portal   www.anofm.ro/locuri-de-munca-vacante/      200 — «Vezi locuri de munca vacante» → the application
the page     mediere.anofm.ro/app/module/mediere/jobs   200, 30 796 B — totalJobs = 8785, totalPositions = 40881,
                                                        the first 20 rows embedded; page sizes 20/50/100/250
the API      POST /api/entity/vw_public_job_posting     {current, rowCount, sort} → {rows, total}
the adapter  anofm.py list                              36 × 250, 8 785 = total, 16:07:50–16:09:01 UTC
```

The weekly press release counts **positions**, not offers («35.763 locuri de
muncă la nivel naţional», 02.12.2026): a different unit and an older day, never
compared with the run.

## What is never emitted

The list rows carry no contact (id, occupation, positions, employer, place,
expiry, minimum pay, apprenticeship qualification). **The advert page
(`/app/module/mediere/job/<id>`) is never opened.** The place is the county, the
town and the locality as given — no street.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. The two «regulament» links are the agency's internal rules. Nothing was found to quote; this is not a permission.
