# Board adapter — Завод за запошљавање Републике Српске (`zzzrs.net`, Bosnia and Herzegovina): Republika Srpska's employment service; `zzzrs.py` makes the search page's own call, page by page — 87 of the 87 it stated on 2026-12-08

<!-- verified: 2026-12-08 -->

<!-- hosts: zzzrs.net, www.zzzrs.net -->
<!-- script: zzzrs.py -->
<!-- countries: BA -->
<!-- terms-read: none-found · https://zzzrs.net/ · 2026-12-12 -->
<!-- content: measured · **2026-12-08 08:39:56–08:40:04Z: `zzzrs.py jobs` read 5 pages of the 5 `/api/v1/job/search` states and 87 adverts of the 87 it states (`totalCount`) — 87 distinct, 0 unreadable; the answer carries no telephone, e-mail or description.** Earlier, 2026-12-07: `/` 200 ×2, a one-byte rules file · 2026-12-08 -->
<!-- witness: `totalCount` in `/api/v1/job/search`, the search page's own call — 87 · 2026-12-08 -->
**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement; the adapter followed on 2026-12-08 — see the last section.*

```
_robots.allowed('zzzrs.net', '/')   open, certain False (a one-byte rules file)
GET https://www.zzzrs.net/          200 ×2 via zzzrs.net
```

## The adapter, 2026-12-08 (#1509)

Each address read once, `bin/fetch-body.py`, the declared client, the guard first:

```
GET /                                          200  08:38:21Z — links «Прегледај све огласе за посао» → /oglasi/search
GET /oglasi/search                             200  08:38:28Z — Nuxt, «1-20 од 87», rows are buttons, no advert link
GET /_nuxt/DkgqKv6H.js                         200  08:38:52Z — the entry: route `oglasi/job/:id()`, no login middleware
GET /_nuxt/vkXiQ_jE.js                         200  08:39:00Z — the search chunk: `/api/v1/job/search` {PageNumber, PageSize}
GET /api/v1/job/search?PageNumber=1&PageSize=20 200 08:39:19Z — JSON: 20 items, totalCount 87, totalPages 5
GET /oglasi/job/01a24133-…                     200  08:39:31Z — the advert of that id («ARHITEKTA - PROJEKTANT»)
```

`zzzrs.py jobs` makes the search page's own call with the application's
default page size (20), up to the `totalPages` the host states, and reports
what it read against `totalCount`. The address is the application's own route,
`/oglasi/job/<id>`. Carried: title, employer, place(s) of work, contract,
vacancies, open-from and open-until. The answer carries no telephone, e-mail
or description, so none can be carried.

The Federation's vacancies are #1508 (`www.fzzz.ba`), whose own facets show
«Entitet RS (0)»: the two lists do not overlap.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. Its «Правилници» are the agency's own regulations. Nothing was found to quote; this is not a permission.
