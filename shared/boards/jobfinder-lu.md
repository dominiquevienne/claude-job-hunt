# Board measurement — Jobfinder.lu (`www.jobfinder.lu`, Luxembourg): «The jobboard from Luxembourg», a Next.js list served whole at `/en/jobs` with its facet counts printed (Permanent 294 · Fixed term 33 · Other 8), adverts at `/jobs/<24-hex id>` without `JobPosting`, no sitemap; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.jobfinder.lu -->
<!-- script: none -->
<!-- countries: LU -->
<!-- content: measured · **`https://www.jobfinder.lu/` redirects to `/en/jobs`, 200 ×2 (201 119 B, md5 85992da62e99 / 21849140664b), Next.js (`__NEXT_DATA__`); the filter panel prints «Permanent ( 294 ) Fixed term ( 33 ) Freelance ( 0 ) Student job ( 0 ) Other ( 8 )»; adverts `/jobs/<24-hex>` — one read (200, 105 934 B) carries no `JobPosting`. Rules 117 B, open. `/sitemap.xml` answers 200 with the same 201 119-byte application page: no sitemap** · 2026-12-07 -->
<!-- witness: the facet counts on `/en/jobs` — 294 + 33 + 0 + 0 + 8 = 335 if the contract facets partition the list, which is not established · 2026-12-07 -->
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.jobfinder.lu', '/en/jobs')   open, certain
GET https://www.jobfinder.lu/                     200 ×2 via /en/jobs
GET https://www.jobfinder.lu/jobs/6b1187bff8326cc78f23f4b2   200, no JobPosting
```
