# Board measurement — BestJobs («www.bestjobs.md» → `www.bestjobs.eu`, Moldova): the Moldovan address redirects to the regional board's Romanian list; **its own Moldova and Chișinău pages (filed under «Străinătate») served 24 cards each on 2026-12-08, all «Remote», none located in Moldova** — no adapter

<!-- verified: 2026-12-08 -->

<!-- hosts: www.bestjobs.md, bestjobs.md -->
<!-- script: none -->
<!-- countries: MD -->
<!-- content: out-of-domain · **owner's decision, 2026-12-08 (Q22, «&nbsp;22 oui&nbsp;»): BestJobs leaves the Moldova page.** The Moldovan address is not a Moldovan board: it redirects to the regional board's Romanian list, and that board's own Moldova and Chișinău pages served 24 cards each on 2026-12-08 (09:01:03Z, 09:01:34Z), every one located «Remote», none in Moldova. The measurement it rests on is the previous `content:` line, kept below as dated history · 2026-12-08 -->
<!-- content-2026-12-08-measured: measured · **2026-12-08 09:01:03Z and 09:01:34Z: `/ro/locuri-de-munca-in-chisinau` (named by the city sitemap) and `/ro/locuri-de-munca-in-moldova` (its breadcrumb) served 24 cards each from `__NEXT_DATA__`, every one located «Remote», none in Moldova; the breadcrumb files Moldova under «Străinătate».** Earlier, 2026-12-07: the Moldovan address redirects to `/locuri-de-munca`, rules open · 2026-12-08 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.bestjobs.eu', '/locuri-de-munca')   open, certain
GET https://www.bestjobs.md/   200 ×2 via www.bestjobs.eu/locuri-de-munca
```

`countries: MD` claims only the address exercised; the share of Moldovan
adverts on the regional list is the next measure.

## Remeasured 2026-12-08 (#1503) — the Moldovan pages list remote work only

Read once each with `bin/fetch-body.py`, the declared client, the guard first:

```
GET https://www.bestjobs.eu/robots.txt                          200  09:00:40Z — `*` Disallow: (empty)
GET the Moldovan address (root)                                 200  09:00:43Z — → /locuri-de-munca; «Moldova» 0, «Chișinău» 0
GET /sitemap/sitemap.xml                                        200  09:00:48Z — 13 members, jobs_by_cities among them
GET /sitemap/sitemap.jobs_by_cities.ro.xml                      200  09:00:53Z — 2 284 places; /ro/locuri-de-munca-in-chisinau named
GET /ro/locuri-de-munca-in-chisinau                             200  09:01:03Z — 24 cards, 24 «Remote»
GET /ro/locuri-de-munca-in-moldova                              200  09:01:34Z — 24 cards, 24 «Remote»
```

The page's own breadcrumb is Locuri de muncă › **Străinătate** › Moldova › Chișinău: the board files
Moldova abroad, and both pages answer with the remote-work cards a Romanian visitor would see
(German, Polish and Dutch support roles, «Model videochat»). **Not one card is located in Moldova.**
«Ungheni» in the city sitemap names Romanian and Moldovan towns alike, so it was not read as Moldovan.

There is nothing Moldovan for an adapter to read. *This is a measurement of the first page of each,
on one day; the owner decides whether the board stays on the Moldova page.*

## Décision du propriétaire, 08.12 (Q22) : « 22 oui » — sort de la page Moldavie

The owner decided on 2026-12-08 that BestJobs leaves the Moldova page. The card keeps `countries: MD`,
because MD is what was asked and measured. It declares `content: out-of-domain` for that page, so it
leaves the table and both denominators, and appears as a dated note under the table instead of a row
(`bin/country-boards.py`, `out_of_domain_of`). An empty `countries:` would have made it «undeclared»
instead, a count of cards that say nothing, which is not what the owner decided.

