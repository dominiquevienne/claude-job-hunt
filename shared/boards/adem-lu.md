# Board measurement — ADEM JobBoard (`adem.public.lu`, Luxembourg): the public employment service's vacancy board, a component on the agency's own site whose data route is `/ctie/jobboard?id=…` — **and `User-agent: *` is refused `Disallow: /*?*`, so the route the page itself declares is closed to every crawler by a WRITTEN rule**; the page is served, the list is not read; no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: adem.public.lu, jobboard.adem.lu -->
<!-- script: none -->
<!-- countries: LU -->
<!-- content: measured · **re-checked 2026-12-09 (level 6): `/en/jobboard.html` 200 ×2 (74 665 / 74 663 B, md5 79facf8a6266 / 72df5cd168b7, moving), 21:10:04Z, still declares `/ctie/jobboard?id=…`, `/search?id=…` and `/offer?id=…` — the announced V2 is not live; the guard on the data address still reads refused, certain, `Disallow: /*?*`. No `?id=` was requested** · 2026-12-09 -->
<!-- content: measured · **`/en/jobboard.html` 200 ×2 (73 516 B, md5 908a7a0bc5ca / b2e5e237487e — moving at the same size), «ADEM JobBoard - Online job offers»; no card in the markup: the list is a client component (`cmp-jobboard`) whose configuration declares `endpoint`, `searchEndpoint` and `offerEndpoint` all on `/ctie/jobboard…?id=<base64 of the JCR content path>`, `itemsPerPage: 20`, filters `duration`, `time`, `domain`, `canton`, `languages`, detail page `/en/jobboard/offre.html`. The guard on the exact data URL answers REFUSED — `Disallow: /*?*` in `*`, the group that applies to everyone (`bin/fetch-body.py` exit 7, 05:40 UTC); the 529-byte rules file re-opens only `/*?b=*`. No count is stated on the page** · 2026-12-07 -->
<!-- witness: none read — a government release of October 2026 is reported by a search engine as stating «2 500» offers available; reported, not measured · 2026-12-07 -->
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('adem.public.lu', '/en/jobboard.html')  open, certain
GET https://adem.public.lu/en/jobboard.html             200 ×2 — see the content line
GET https://adem.public.lu/ctie/jobboard?id=…           REFUSED by the guard: Disallow: /*?* (User-agent: *)
```

**A refusal written on our path binds every route** (`shared/robots-policy.md`),
the browser included, unless the user sets `override_robots`. Not «closed»: the
agency serves the page; what is refused is the query-string data route. The
same release reports a second version of the JobBoard for early December 2026 —
the route is to be re-measured on it before anything else.

## 2026-12-07 05:59 UTC — `jobboard.adem.lu`, the host the country page named

```
GET https://jobboard.adem.lu/   200 ×2 — redirected to https://adem.public.lu/fr.html (112 833 / 112 874 B)
```

The JobBoard's former address now lands on the agency's home page: it is this
card's host, not a second board.
