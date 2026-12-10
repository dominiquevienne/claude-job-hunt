# Board adapter — Careers.sl (`careers.sl`, Sierra Leone): shipped as `careers_sl.py`, through the plain GET the site's own list sends to `api.careers.sl` — **30 jobs emitted of 31 hits, equal to `estimatedTotalHits`; 1 consultancy set aside by the API's own type**

<!-- verified: 2026-12-09 -->

<!-- hosts: careers.sl, api.careers.sl -->
<!-- script: careers_sl.py -->
<!-- countries: SL -->
<!-- terms-read: no-clause · https://careers.sl/terms · 2026-12-10 -->
<!-- content: measured · **`careers_sl.py list`, 2026-12-09 17:34:30–17:34:32Z, exit 0: 2 pages of 20 (`offset` 0 and 20; the second carries no `nextOffset`), 31 distinct hits, the API states 31 — equal; 0 past their deadline; set aside by the API's own `listingType`: consultancy 1; 30 emitted. `orgSnapshot` carries `name`, `logoUrl`, `sector`, `verified` on every hit — no contact; only `name` is emitted; `summary` (the advert's prose) is never emitted.** · 2026-12-09 -->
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

## Shipped 2026-12-09 (#1985): `careers_sl.py`

**The route** is the one the site's own list sends, read by ab in its code and validated by the
pilot: `GET https://api.careers.sl/v1/search/listings?listingType=job&limit=20&offset=N`, from 0
until the answer carries no `nextOffset`. **No header is sent but our identity.** Without
personalisation the client sends no `Authorization`, and App Check goes only on methods other
than GET and HEAD. The client's random `X-Careers-Request-Id` is never sent; a test asserts the
header set. `api.careers.sl/robots.txt` answers 404, so there are no rules.

**What leaves, and what does not (#75).** Each hit carries `orgSnapshot` with `name`, `logoUrl`,
`sector` and `verified`, and no contact; only `name` is emitted. **`summary` is the advert's own
prose** and is never emitted. The record has id, title, employer, districts, categories,
contract, apply mode (`external_url`, `email`, `physical_dropoff`, as the API names it),
published and deadline days (UTC, as Sierra Leone is), and the URL `https://careers.sl/job/<slug>`.
A hit past its deadline is not emitted.

**Set aside:** a hit of another `listingType` (1 consultancy on the day, although only jobs were
asked). **Tenders and quick jobs are never asked.**

