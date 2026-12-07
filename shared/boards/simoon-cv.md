# Board measurement — Simoon CV, Niger (`simoon-cv.com`, Niger): a West African board's Niger page — **«711 offres en ligne actuellement», of which the page itself carries 200**; the rest is fetched from `/api/`, which the rules refuse to everyone; no adapter (a fifth of the list, chosen by an order not established)

<!-- verified: 2026-12-07 -->

<!-- hosts: simoon-cv.com -->
<!-- script: none -->
<!-- countries: NE -->
<!-- content: measured · **2026-12-07 12:37–12:42 UTC (#1571): `/emplois/pays/niger` 200 (625 835 B, Next.js RSC) carries `offresInitiales` — 200 offers with id, title, description, company, location, contract, domain, publication date — and `totalOffres: 711`. `?page=2` serves the same 200; `/emplois/pays/niger/2` is a 404; the page links no city or sector facet. The other 511 are fetched by the client from `/api/`, and the rules (one group for every robot, `Claude-User` included) write `Disallow: /api/` — refused, certain (bound 1). The 200 are not the newest: 95 carry no publication date and the 105 dated ones are not in date order, so a daily run on them would not see every new offer. The offers sitemap (`sitemap-offres/offres-1…6.xml`) lists every country's offers without one, and `pays.xml` lists 24 country pages** · 2026-12-07 -->
<!-- witness: the page's own `totalOffres: 711`, against the 200 it serves — 511 behind `Disallow: /api/` · 2026-12-07 -->
**Measured for #1571, 2026-12-07 12:37–12:42 UTC — the adapter is not built.**

```
GET https://simoon-cv.com/robots.txt                 200, 2 340 B — one group for all robots: Disallow /account/ /cv/ /api/ …
_robots.allowed('simoon-cv.com', '/api/…')           refused, certain — `Disallow: /api/` (bound 1)
GET https://simoon-cv.com/emplois/pays/niger         200 — RSC: offresInitiales 200, totalOffres 711
GET …/emplois/pays/niger?page=2                       200 — the same 200
GET …/emplois/pays/niger/2                            404
GET https://simoon-cv.com/sitemap-offres.xml          200 — pays.xml (24 country pages) + offres-1…6.xml (every country)
```

**What an adapter could read is 200 of 711, and which 200 is not
established**: 95 carry no publication date, and the 105 dated ones are not
in date order — so they are not «the newest 200», and a daily run would not
see every new offer. The rest is behind a written refusal. *An adapter that
declared this window could be built if the owner wants a partial one; it is
not built by default.*

## The country search that found it

**Found by the Niger search of #1382 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:42–08:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1382; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('simoon-cv.com', '/emplois/pays/niger')   open, certain
GET https://simoon-cv.com/emplois/pays/niger              200 ×2 — «711 offres»
```
