# Board measurement — Careers.sl (`careers.sl`, Sierra Leone): «32 jobs», 8 adverts server-rendered on the root; `/jobs` is a client shell fed by `api.careers.sl`; adapter to build (#1985)

<!-- verified: 2026-12-09 -->

<!-- hosts: careers.sl, api.careers.sl -->
<!-- script: none -->
<!-- countries: SL -->
<!-- content: measured · **the data address, read in the site's own client: `GET https://api.careers.sl/v1/search/listings?listingType=job&limit=20` (then `&offset=20, 40…`), sent once by `fetch-body.py` as Claude-User with no other header — 200, 17 804 B, 16:03:39 UTC, 20 hits, `estimatedTotalHits: 32` equal to the root's «32 jobs», `nextOffset` present, `truncated: false`; api.careers.sl rules 404 (certain absence); no `Authorization` because `searchListings` passes `auth:false` without personalisation, `X-Firebase-AppCheck` only on non-GET methods** · 2026-12-09 -->
<!-- content: measured · **`/` (200, 213 001 B, 2026-12-09 15:57:39 UTC, Claude-User, no challenge marker) states «32 jobs» and shows 8 adverts `/job/<slug>`; `/jobs` (200, 67 612 B) is a Next.js client shell with no advert link, naming `https://api.careers.sl`; `*` group allows both** · 2026-12-09 -->
<!-- witness: the board's own «32 jobs» · 2026-12-09 -->

**What it is:** a Sierra Leonean job board that says it has run since 2013. It lists jobs, tenders
and «quick jobs».

**The open question:** the full list is drawn from `api.careers.sl`. Before any code, find the
address the page's own code uses, check it against that host's own rules, and report to the
pilot if it is a library's internal call. Until then the route is the root's 8 adverts.

**The data address (2026-12-09, validated by the pilot before the first read).** The site's own
client (`main-app` chunk) defines

`searchListings(){… return this.request("/v1/search/listings",{query:r,auth:!0===n&&void 0,signal:t.signal})}`

Without `personalize`, `auth` is `false`, so no `Authorization: Bearer` is attached. AppCheck is
attached only by `this.getAppCheckToken&&"GET"!==E&&"HEAD"!==E&&(…)&&(C["X-Firebase-AppCheck"]=y)`,
so never on a GET. The client also adds `X-Careers-Request-Id`, a random correlation UUID it
generates. **We never send it.** The `/jobs` page builds the query from `es()`: `{q, district,
contractType, closingSoon, listingType:"job", limit:20}`, with blanks omitted, and `offset =
(N-1)*20`. One read of offset 0 at 16:03:39 UTC: **20 hits, `estimatedTotalHits: 32` = the root's «32
jobs»**, `source: firestore_fallback`. Each hit carries `id`, `slug`, `title`, `summary`,
`contractType`, `categories`, `districts`, `publishedAt`, `deadlineAt`, `expiresAt`, `orgSnapshot`.
Contact fields that `orgSnapshot` may carry are never emitted.
