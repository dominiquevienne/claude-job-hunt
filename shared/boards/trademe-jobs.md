# Board measurement — Trade Me Jobs (`www.trademe.co.nz`, New Zealand): one of the four boards MBIE's «Jobs Online» series measures — **the declared client is served with no challenge: «We have 7,293 jobs across New Zealand», server-rendered category lists with the page's own pager**; adapter to build (#1962)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.trademe.co.nz -->
<!-- script: none -->
<!-- countries: NZ -->
<!-- content: measured · **`/a/jobs` (200 ×2, 533 023 / 533 006 B, 2026-12-09 14:49:02–14:49:06 UTC, Claude-User): «We have 7,293 jobs across New Zealand», one list per category; `/a/jobs/accounting` (200, 761 301 B, 14:49:36Z): «Showing 44 results», 22 distinct `…/listing/<id>` on page 1, pager `?page=2`; no challenge marker** · 2026-12-09 -->
<!-- witness: the landing page's own «We have N jobs across New Zealand» · 2026-12-09 -->

**Measured 2026-12-09 for New Zealand's level 2; issue #1962.** MBIE's «Jobs Online»
measures online job advertisements from four boards: Seek, Trade Me Jobs, Education Gazette
and Kiwi Health Jobs.

**The rules:** a file of about 345 KB with long runs of `*`. It hung `_robots` until #1842 was
fixed. On origin/main 17d157c1, `allowed()` returns True, certain, `*` group, on `/a/jobs`
(1.5 s) and on a category. There is no crawl-delay.

**The record**, per advert: the listing URL carries category, sub-category, region, district,
work type and the listing id. The title, employer and salary are as rendered. Descriptions and
contacts stay unread. The page references `api.trademe.co.nz/graphql/`; it was not used and is
not proposed.

**Seek, the same minute:** `www.seek.co.nz/jobs` answers 403 «Just a moment...» ×2 (5 549 B,
md5 moving), a Cloudflare challenge to the client. That is the owner's Q40 case, so no route
while Q40 is open.
