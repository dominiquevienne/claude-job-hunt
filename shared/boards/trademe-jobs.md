# Board adapter — Trade Me Jobs (`www.trademe.co.nz`, New Zealand): shipped as `trademe_jobs.py` — one of the four boards MBIE's «Jobs Online» series measures — **7 794 distinct open adverts in a whole walk of 21 minutes, the site stating 7,406; the pager is read under the one name the rules open it to (#1962, #1965)**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.trademe.co.nz -->
<!-- script: trademe_jobs.py -->
<!-- countries: NZ -->
<!-- content: measured · **`trademe_jobs.py list --full`, 2026-12-10 07:57:15–08:18:15Z, exit 0: 371 pages over the 26 categories of the menu, 0 unread; 7 797 cards, 7 794 distinct adverts, all emitted, none past its end date; posted 2026-11-08 to 2026-12-10, closing by 2027-01-10** · 2026-12-10 -->
<!-- witness: the landing page's own «We have 7,406 jobs across New Zealand», lower than what its categories state between them (7 801) and than what was read · 2026-12-10 -->

**Measured 2026-12-09 for New Zealand's level 2; issue #1962.** MBIE's «Jobs Online»
measures online job advertisements from four boards: Seek, Trade Me Jobs, Education Gazette
and Kiwi Health Jobs.

**The rules, and the name each request carries.** `robots.txt` (200, 345 295 B on 2026-12-10) names
`ClaudeBot` and not `Claude-User`, which therefore falls under `*`. The two do not open the same paths:

| path | `Claude-User` (under `*`) | `ClaudeBot` (its own group) |
| :-- | :-- | :-- |
| `/a/jobs`, `/a/jobs/accounting` | allowed | allowed |
| `/a/jobs/accounting?page=2` | **refused**, `Disallow: /a/*page=` | **allowed**, `Allow: /a/` |
| my-trade-me, Buy, Sell, login, finance forms | refused | refused |

The owner decided on 2026-12-10 that the more permissive of our two names applies, **and that the request is
sent under that name** (#1965). So the adapter asks for `Claude-User` first, then for `ClaudeBot`, and sends
the one whose rules opened the URL: the first pages go out as `Claude-User`, the pager as `ClaudeBot`. A URL
open to neither is not sent. Neither group sets a `Crawl-delay`; the adapter waits 2 s.

**The walk:** `/a/jobs` holds a menu whose first tab lists the 26 categories. Page 1 of each is read, then the
`?page=N` its pages write; no number is composed. All first pages come before all second pages, so a bounded
run spreads over the categories.
- **The default reads a declared sample of 40 pages** (`--max-pages N`), and the run line says how many of the
  pages written were left.
- `--full` reads them all. A page that does not read is named, and the run exits 6.

**More than the headline, and why is not established.** The categories state 7 801 adverts between them and
7 794 were read, against the 7,406 of the landing page. It is not an overlap: 3 cards in 7 797 were repeats.
199 adverts share their title, employer and place with another one under a different id; each is the site's own
listing and is kept.

**An earlier walk was slower and shorter.** On 2026-12-09, reading only first pages under `*`, it took six hours
for 7 062 adverts, met 758 dead links and ended on a reset connection.

**The record** comes from the state each list page embeds (`<script id="frend-state">`): listing id, URL,
title, employer, region, district, work type, salary as shown (null on 5 103 of 7 794), `posted` and `closes`. An
advert past its end date is counted, never emitted. The same state carries the advert's text and the
advertiser's contact name and phone: **neither is ever emitted**. The page references
`api.trademe.co.nz/graphql/`; it was not used and is not proposed.

**Seek, the same minute:** `www.seek.co.nz/jobs` answers 403 «Just a moment...» ×2 (5 549 B,
md5 moving), a Cloudflare challenge to the client. Since the owner's
answer to Q40 (2026-12-10, «40: oui»), a tab that displays without a visible challenge would be a route;
none has been opened on this host.
