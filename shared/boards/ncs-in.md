# Board measurement — National Career Service (`ncs.gov.in`, India): the public employment service — **its search API accepts only payloads the page encrypts**; **we do not reproduce a page's encryption** (the pilot, 2026-12-08) — no route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.ncs.gov.in, ncs.gov.in, api.ncs.gov.in -->
<!-- script: none -->
<!-- countries: IN -->
<!-- terms-read: unreadable · https://www.ncs.gov.in/terms&condition · 2026-12-11 -->
<!-- content: indeterminate · **`POST api.ncs.gov.in/api/v1/job-posts/search?page=0&size=10` with the page's own body answered 400 «Invalid or unencrypted request payload» (2026-12-08 16:45:51 UTC)** — the application encrypts its requests (AES, a key from `/api/v1/login/get-key`); not attempted: we do not reproduce a page's encryption (the pilot, 2026-12-08 16:55 UTC, #1794) · 2026-12-08 -->

**The first of India's order of market (the pilot's queue of 2026-12-08, public
service first), measured 2026-12-08 16:41–16:46 UTC; issue #1794.** The data's
address was read in the bundle before any tab; no tab was opened.

```
rules        www.ncs.gov.in/robots.txt  → ncs.gov.in   200, 301 342 B — the application's page: no rules, not certain (#283)
             api.ncs.gov.in/robots.txt                 401 — no rules (#201)
the bundle   main-7W6VOWKW.js → chunk-FOJFGFEB.js (job-listing) → chunk-LBM7GHRN.js (its service)
             → chunk-Z3YNNA6O.js / chunk-KPTL6CJ3.js (environment: apiUrls https://api.ncs.gov.in/api)
the search   POST /api/v1/job-posts/search?page=&size=   {sortBy: "NEWEST", …}
our client   400, 67 B — «Invalid or unencrypted request payload» (16:45:51 UTC)
```

## No route: a page's encryption is not reproduced

The page encrypts each payload with a key it fetches and a random IV. **The pilot
ruled on 2026-12-08 (16:55 UTC), on the cautious side and without raising it: we
do not reproduce a page's encryption** — redoing an AES with a key drawn from a
«login» endpoint is more than sending a constant. Nothing was attempted. If the
owner rules otherwise on the class of Q32 (a header or a key the page sets
itself), the question reopens.

## The terms of use have not been read

Tried on 2026-12-11 (#2273). Outside a browser the address of the terms, linked by the site, returns the home page and no terms. Not read is not forbidden: they are to be read before any script.
