# Board measurement — JobMatch.ps (`www.jobmatch.ps`, Palestine): the Ministry of Labour's job-matching portal, launched in December 2025 — **an application shell whose own bundle calls `api.jobmatch.ps/api/v1/jobs` with a key it sends on every visitor's request; the route needs that key — decision pending (the owner's)**; no call made to the API

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobmatch.ps, jobmatch.ps, api.jobmatch.ps -->
<!-- script: none -->
<!-- countries: PS -->
<!-- content: indeterminate · **`https://www.jobmatch.ps/` 200, 2 388 B, «Job Match», an empty `#app` and one module `/assets/e-index-…js` (2 512 895 B, fetched under the guard at 14:42:40 UTC): an axios client with `baseURL https://api.jobmatch.ps/api/v1` whose request interceptor sets an `X-API-Key` header on every call; the public routes are `jobs.base /jobs`, `jobs.search /jobs/search`, `jobs.featured /jobs/featured`, `jobs.detail /jobs/<id>`. The API was NOT called: route needs the page's key, decision pending** · 2026-12-08 -->
<!-- witness: none — nothing read from the API; a press interview (Anadolu, 2026) reports about 590 000 registered job seekers and 42 000 businesses — reported, not measured · 2026-12-08 -->

**Found by the search of the countries at zero (the pilot's list of 2026-12-08),
measured 2026-12-08 14:40–14:42 UTC by the declared client, the guard on the exact
path first, `bin/fetch-body.py`.**

```
rules        /robots.txt                 serves the shell — no rules, `certain: False` (#283: open)
the front    /                           200, 2 388 B — «Job Match», an empty #app
the bundle   /assets/e-index-…js         200, 2.5 MB — baseURL https://api.jobmatch.ps/api/v1,
                                         an X-API-Key set by the interceptor on every request
```

## Why no call was made

The key is written in the public bundle and sent by every visitor's browser —
the same shape as ZRSZ (`ess.gov.si`), where the owner decided (Q23, 2026-12-08)
that an adapter may send the key the page sends to everyone. **The pilot did not
extend Q23 to this host: it is the owner's question, asked on 2026-12-08.** Until
the answer, nothing is sent to `api.jobmatch.ps`. The key is never printed nor
written — not here, not in the issue.

- **If yes**: an adapter re-reads the key from the bundle on every run (it
  rotates with the build), sends it only to `api.jobmatch.ps`, walks `/jobs`
  against the count the API states, and never emits the employer contacts.
- **If no**: the host stays measured with no route; the card says so, dated.
