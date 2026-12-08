# Board measurement — Jobnet (`jobnet.dk`, Denmark): the public employment service — **21 376 adverts behind an API that answers 401 to our client and 200 once the `X-CSRF: 1` header is sent**; whether to send it is a question to the pilot

<!-- verified: 2026-12-08 -->

<!-- hosts: jobnet.dk -->
<!-- script: none -->
<!-- countries: DK -->
<!-- content: indeterminate · **our client got HTTP 401 with an empty body on `/bff/FindJob/Search` (2026-12-08 16:20:03 UTC); in a tab the same GET answered 401 without a header and 200 with `X-CSRF: 1` (16:21:05 UTC), `totalJobAdCount` 21 376** — no adapter until the pilot rules whether sending the header is the API's contract or defeating a protection · 2026-12-08 -->
<!-- witness: the page states «21.375 stillinger» (a tab, 16:20:17 UTC) and the API's `totalJobAdCount` 21 376 (16:21:05 UTC) · 2026-12-08 -->

**The first of Denmark's order of market (the pilot's queue of 2026-12-08: the
countries with a single adapter — Jobindex — public service first), measured
2026-12-08 16:19–16:21 UTC; issue #1789.** Not to be confused with Jobnet in Israel
(`jobnet-il.md`) or in Myanmar (`jobnet-mm.md`).

```
rules        jobnet.dk/robots.txt                404 (a Next.js page) — no rules, certain
the page     /find-job                           200, rendered client-side; a tab states «21.375 stillinger»
the API      GET /bff/FindJob/Search?resultsPerPage=10&pageNumber=1&orderType=BestMatch
                 &kmRadius=50&searchString=&source=FindJob
             our client                          401, 0 B (16:20:03 UTC)
             a tab, no header                    401
             a tab, `X-CSRF: 1`                  200 — {jobAds, searchFacets, searchString, totalJobAdCount: 21376}
```

## The header

`X-CSRF: 1` is the anti-forgery header of the Duende BFF pattern: the server refuses
any API call without it, so that a form posted from another site cannot reach the API
with the visitor's cookies. It is a constant, not a token, and not a challenge. **Whether
our client may send it is not settled here** (§2 quater, bound 2: an antirobot is never
defeated); the question is with the pilot on #1789.

## What would never be emitted

An advert carries `workPlaceAddress` (the street) and `description`: neither would
leave. The fields an adapter would emit are the title, occupation, employer, municipality,
country, publication date, part-time flag, address (`jobAdUrl`) and `isExternal`.
