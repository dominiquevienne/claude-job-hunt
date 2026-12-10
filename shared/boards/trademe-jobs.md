# Board measurement — Trade Me Jobs (`www.trademe.co.nz`, New Zealand): one of the four boards MBIE's «Jobs Online» series measures — **the declared client is served with no challenge: «We have 7,293 jobs across New Zealand», server-rendered category lists — **but the `*` group, which governs Claude-User, refuses the pager (`Disallow: /a/*page=`)**; only each list's first page and the adverts are ours (#1962)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.trademe.co.nz -->
<!-- script: none -->
<!-- countries: NZ -->
<!-- content: measured · **`/a/jobs` (200 ×2, 533 023 / 533 006 B, 2026-12-09 14:49:02–14:49:06 UTC, Claude-User): «We have 7,293 jobs across New Zealand», one list per category; `/a/jobs/accounting` (200, 761 301 B, 14:49:36Z): «Showing 44 results», 22 distinct `…/listing/<id>` on page 1, pager `?page=2` written by the page — **refused to us under `*` (`/a/*page=`), not fetched**; no challenge marker** · 2026-12-09 -->
<!-- witness: the landing page's own «We have N jobs across New Zealand» · 2026-12-09 -->

**Measured 2026-12-09 for New Zealand's level 2; issue #1962.** MBIE's «Jobs Online»
measures online job advertisements from four boards: Seek, Trade Me Jobs, Education Gazette
and Kiwi Health Jobs.

**The rules** (`/robots.txt`, 200, 345 543 B, 14:56:20Z): a `*` group of 7 467 rules, then
named groups, ClaudeBot's among them. It hung `_robots` until #1842 was fixed. **Claude-User
is not named, so the `*` group governs (pilot, #1842).** We never present ourselves as
ClaudeBot because its group allows more. Under `*`, read rule by rule on the exact paths:

| path | `*` verdict | rule |
| :-- | :-- | :-- |
| `/a/jobs` | allowed | `Allow: /a/jobs$` |
| `/a/jobs/accounting` | allowed | `Allow: /a/jobs/accounting$` |
| `/a/jobs/accounting?page=2` | **refused** | `Disallow: /a/*page=` |
| `/a/jobs/…/listing/<id>` | allowed | `Allow: /a/jobs/*/listing` |

**So the pager is not ours.** An enumeration has each category's first page (and whatever
other `$`-allowed list pages the rules name), and nothing past it. «7,293» is the board's
count, not ours to reach. There is no crawl-delay.

**A question on the guard (the owner's Q41, #1965), measured here:** on origin/main 94134e2d, `allowed('www.trademe.co.nz',
'/a/jobs/accounting?page=2')` returns **True** with `group: claudebot`. `identity()` shows
`claude-user` refused under `*` by `/a/*page=`, yet picks the token `claudebot`. Until Q41 is
answered, the prudent form holds; no `?page=` URL was fetched.

**The record**, per advert: the listing URL carries category, sub-category, region, district,
work type and the listing id. The title, employer and salary are as rendered. Descriptions and
contacts stay unread. The page references `api.trademe.co.nz/graphql/`; it was not used and is
not proposed.

**Seek, the same minute:** `www.seek.co.nz/jobs` answers 403 «Just a moment...» ×2 (5 549 B,
md5 moving), a Cloudflare challenge to the client. Since the owner's
answer to Q40 (2026-12-10, «40: oui»), a tab that displays without a visible challenge would be a route;
none has been opened on this host.
