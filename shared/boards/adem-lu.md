# Board adapter — ADEM JobBoard (`adem.public.lu`, Luxembourg): shipped as `adem.py` — the public employment service's list is behind `Disallow: /*?*`, so it is read **only under the user's own `boards.adem.override_robots: true`**, and it has never been run against the refused path

<!-- verified: 2026-12-10 -->

<!-- hosts: adem.public.lu, jobboard.adem.lu -->
<!-- script: adem.py -->
<!-- route: http -->
<!-- countries: LU -->
<!-- terms-read: personal-use · https://adem.public.lu/fr/support/aspects-legaux.html · 2026-12-10 -->
<!-- content: measured · **re-checked 2026-12-09 (level 6): `/en/jobboard.html` 200 ×2 (74 665 / 74 663 B, md5 79facf8a6266 / 72df5cd168b7, moving), 21:10:04Z, still declares `/ctie/jobboard?id=…`, `/search?id=…` and `/offer?id=…` — the announced V2 is not live; the guard on the data address still reads refused, certain, `Disallow: /*?*`. No `?id=` was requested** · 2026-12-09 -->
<!-- content: measured · **`/en/jobboard.html` 200 ×2 (73 516 B, md5 908a7a0bc5ca / b2e5e237487e — moving at the same size), «ADEM JobBoard - Online job offers»; no card in the markup: the list is a client component (`cmp-jobboard`) whose configuration declares `endpoint`, `searchEndpoint` and `offerEndpoint` all on `/ctie/jobboard…?id=<base64 of the JCR content path>`, `itemsPerPage: 20`, filters `duration`, `time`, `domain`, `canton`, `languages`, detail page `/en/jobboard/offre.html`. The guard on the exact data URL answers REFUSED — `Disallow: /*?*` in `*`, the group that applies to everyone (`bin/fetch-body.py` exit 7, 05:40 UTC); the 529-byte rules file re-opens only `/*?b=*`. No count is stated on the page** · 2026-12-07 -->
<!-- witness: none read — a government release of October 2026 is reported by a search engine as stating «2 500» offers available; reported, not measured · 2026-12-07 -->

**The terms**, read on 2026-12-10 at 18:24Z: «Les documents ne peuvent être utilisés qu'à titre personnel, pour information et dans un cadre strictement privé». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

## 2026-12-10 — the adapter (#1423)

**Never run against the refused path.** No session of this project requested `/ctie/jobboard?id=…`.
Owner, 2026-12-10 (Q39): «&nbsp;le plugin doit offrir à l'utilisateur la possibilité de passer outre mais
doit lui afficher un disclaimer&nbsp;».

- **Without the key**, `adem.py` requests nothing and exits 7, naming the rule and the line to write:

```yaml
boards:
  adem:
    enabled: true
    override_robots: true    # the user's line, in the user's name
```

- **With it**, two requests: the open page `/en/jobboard.html`, for the `endpoint` it declares, then that
  endpoint exactly as written. The crossing is printed on every run and repeated in the scan report. The
  first refusal (401, 403, 429) stops the run: no retry, no other route.
- **Where the shape comes from:** the page's `data-config` (08:00:21Z) and the component's own code,
  `…/dynamic-components/jobboard/less/jobboard.249874ee.js` (43 329 B, 08:01:15Z), both open. The answer
  is one `application/x-ndjson` stream: a `meta` line with `total`, then `items` lines. The component
  reads `ref`, `title`, `offerType`, `employer`, `commune`, `canton`, `domain`, `contract`, `duration`,
  `time`, `hours`, `languages` and `publicationDate`, and builds an advert's address as
  `/en/jobboard/offre/<title>-<ref>.html`.
- **What could not be verified:** how many adverts there are, how often each field is filled, whether a
  built address opens. If the answer has another shape, the run stops with exit 6 and says so.
- **Not served by the list:** a deadline. An advert published more than 60 days ago is counted, not
  emitted (`--max-age`). An employer the board hides is null. The application details are on another
  service, `/ctie/jobboard/offer`, which is never called.
- A second version of the JobBoard was announced for early December 2026. On 2026-12-10 the page still
  declares the same routes.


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
