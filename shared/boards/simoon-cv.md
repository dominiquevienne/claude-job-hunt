# Board adapter — Simoon CV, Niger (`simoon-cv.com`, Niger): a West African board's Niger page — **«711 offres en ligne actuellement», of which the page itself carries 200**; `simooncv.py` reads those 200 as a DECLARED SAMPLE, and never asks `/api/`, which the rules refuse to everyone

<!-- verified: 2026-12-08 -->

<!-- hosts: simoon-cv.com -->
<!-- script: simooncv.py -->
<!-- countries: NE -->
<!-- terms-read: no-clause · https://simoon-cv.com/legal · 2026-12-10 -->
<!-- content: measured · **2026-12-08 08:25:13–08:25:29Z: `simooncv.py jobs` read the 200 offers `/emplois/pays/niger` serves of the 711 it states (`totalOffres`) — 200 distinct, 0 unreadable, 95 without a date, all 200 addressed by the site's own offer sitemaps. A DECLARED SAMPLE: the other 511 are fetched by the browser from `/api/`, which the rules refuse to every robot (bound 1) and which is never asked; which 200 is not established.** Earlier, 2026-12-07 12:37–12:42 UTC (#1571): the same 200 of 711, `?page=2` the same, `/2` a 404 · 2026-12-08 -->
<!-- witness: the page's own `totalOffres: 711`, against the 200 it serves — 511 behind `Disallow: /api/` · 2026-12-07 -->
**Measured for #1571, 2026-12-07 12:37–12:42 UTC. The adapter was built on 2026-12-08 as a declared sample — see the last section.**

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

## The adapter, 2026-12-08 — a declared sample (#1571)

The pilot's rule of 2026-12-08: a sample of public pages, DECLARED as such, is
built rather than left at zero (JobMaster #1658, kimeta, Jooble already are).
So `simooncv.py jobs [--pays niger]` reads the page's server payload,
`offresInitiales`, against its `totalOffres`, and says on every run, in every
record's `listing_scope`, and above its `RUN_CONTRACT`, that it is 200 of 711
and that **which 200 is not established**: on 2026-12-08, 95 of the 200 carried
no date (`$undefined`) and the 105 dated ones were not in date order (25 rises
between consecutive dated offers).

**`/api/` is never asked**, and the guard refuses it even if the rules one day
open it. **No address is composed from a title**: the page links 20 of its 200
offers, and the site's own offer sitemaps (`/sitemap-offres.xml`, six members,
29 944 addresses for every country, read 08:24:25–08:24:36Z) name all 200 as
`/emplois/offre/<slug>-<uuid>`. An offer they would not name is emitted with the
country page as its `url` and counted, and the run exits 6.

Carried: title, employer, place, contract, domain, date. The description is a
reference into another part of the payload, and it is neither copied nor carried.

