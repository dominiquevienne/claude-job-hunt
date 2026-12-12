# Board adapter — Federalni zavod za zapošljavanje (`www.fzzz.ba`, Bosnia and Herzegovina): the Federation's employment service; `fzzz.py` reads its own vacancy list page by page and each advert once — 67 of the 67 its facets stated on 2026-12-08

<!-- verified: 2026-12-08 -->

<!-- hosts: www.fzzz.ba, fzzz.ba -->
<!-- script: fzzz.py -->
<!-- countries: BA -->
<!-- terms-read: none-found · https://www.fzzz.ba/ · 2026-12-12 -->
<!-- content: measured · **2026-12-08 08:32:17–08:34:46Z: `fzzz.py jobs` read 7 list pages of the 7 the pager states and 67 adverts of the 67 the canton facets state (Tuzla 56, Una-Sana 8, Brčko 2, Zenica-Doboj 1) — 67 emitted, 0 unreadable. Telephone, e-mail and address of the employer are never carried.** Earlier, 2026-12-07: `/` 200 ×2, rules addressed to PetalBot only · 2026-12-08 -->
<!-- witness: the facets' canton counts on `/joboffer`, summed — 67 · 2026-12-08 -->
**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement; the adapter followed on 2026-12-08 — see the last section.*

```
_robots.allowed('www.fzzz.ba', '/')   open, certain (rules addressed to PetalBot only)
GET https://www.fzzz.ba/              200 ×2
```

## The adapter, 2026-12-08 (#1508)

Each address read once, `bin/fetch-body.py`, the declared client, the guard first:

```
GET /                                     200  08:30:31Z — links «Svi oglasi za posao» → /joboffer
GET /joboffer                             200  08:30:39Z — 12 canton facets with counts, summing to 67
GET /joboffer/search                      200  08:30:53Z — the form, no row: the table is loaded by script
GET /joboffer/search?countyId=9578        200  08:31:01Z — the same shell, no row
GET /joboffer/search/joboffers?page=1     200  08:31:22Z — 10 rows, «1 od 7»: the page's own `searchJobOffers(page)`
GET /joboffer/embedded/2428               200  08:31:33Z — the advert: «Radno mjesto» and the rest
```

`fzzz.py jobs` makes the page's own call, `page=1` … up to the extent the pager
states, then reads each advert once for its title (the row's occupation cell
was empty on every row). Carried: title, kind of employment, posts sought,
canton, municipality, period, closing date, employer. **The advert also writes
the employer's address, telephone and e-mail; none is carried**, nor the free
description.

One advert of 67 writes a 13-digit number as its «Radno mjesto»: it is carried
as written and counted on the run's line, never replaced by a guess.

The list covers the Federation only: «Entitet RS (0)». The Republika Srpska's
vacancies are #1509 (`zzzrs.net`).

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. The privacy page it links was read too. Nothing was found to quote; this is not a permission.
