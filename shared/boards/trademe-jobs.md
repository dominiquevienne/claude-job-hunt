# Board adapter — Trade Me Jobs (`www.trademe.co.nz`, New Zealand): shipped as `trademe_jobs.py` — one of the four boards MBIE's «Jobs Online» series measures — **the pager is refused to us in writing (`Disallow: /a/*page=`), so the adapter reads the first page of each list the rules open; the lists overlap enough that a whole walk read 7 062 distinct adverts of the 7 293 stated (#1962)**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.trademe.co.nz -->
<!-- script: trademe_jobs.py -->
<!-- countries: NZ -->
<!-- terms-read: forbids-automation · https://help.trademe.co.nz/hc/en-us/articles/360007001532-Trade-Me-site-terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **whole walk, 2026-12-09 15:44–21:46Z: 7 062 distinct open adverts read of 7 293 stated, posted 2026-11 to 2026-12, 758 dead links, ended by a reset connection. Default sample of 40 lists, 2026-12-10: 556 emitted of 7 406 stated, 3 lists unread (network).** First reading: **`/a/jobs` (200 ×2, 533 023 / 533 006 B, 2026-12-09 14:49:02–14:49:06 UTC, Claude-User): «We have 7,293 jobs across New Zealand», one list per category; `/a/jobs/accounting` (200, 761 301 B, 14:49:36Z): «Showing 44 results», 22 distinct `…/listing/<id>` on page 1, pager `?page=2` written by the page — **refused to us under `*` (`/a/*page=`), not fetched**; no challenge marker** · 2026-12-10 -->
<!-- witness: the landing page's own «We have N jobs across New Zealand», printed beside the distinct adverts read · 2026-12-10 -->
<!-- terms: forbids-automation · § 3.3 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3.3:

> «No scraping: You may not use a robot, spider, scraper or other unauthorised automated means to access the Site or information featured on it for any purpose.»

<https://help.trademe.co.nz/hc/en-us/articles/360007001532-Trade-Me-site-terms-and-conditions>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Read in a tab, since the help site answers 403 to our client; no challenge was shown.

**Off by default.** Until the user writes `boards.trademe-jobs.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `trademe_jobs.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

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
other `$`-allowed list pages the rules name), and nothing past it. There is no crawl-delay;
the adapter waits 2 s.

**The walk:** from `/a/jobs`, the adapter follows the list links the pages write and keeps those that an
exact `Allow: …$` rule of `*` opens. It never sends `page=` nor any query string, whatever a guard
answers, and it fetches no advert: the card carries the record.

**First pages only, and still most of the board.** Each list shows about 22 cards, but the lists cut the
same adverts by sub-category, region, district and work type. The whole walk of 2026-12-09 read **7 062
distinct adverts of the 7 293 the site stated**. It took six hours and a reset connection ended it, so it
was not finished. Hence:
- **the default reads a declared sample of 40 list pages**, the categories first (`--max-pages N`);
- `--full` walks every permitted list;
- a list lost to the network is named as unread and the walk goes on; three in a row end it.

**Dead links the site writes:** 758 list links answered 404 on that walk, each one a work type placed
before a region and a district (`…/full-time/auckland/auckland-city`). They are counted apart.

**A question on the guard (the owner's Q41, #1965), measured here:** on origin/main 94134e2d, `allowed('www.trademe.co.nz',
'/a/jobs/accounting?page=2')` returns **True** with `group: claudebot`. `identity()` shows
`claude-user` refused under `*` by `/a/*page=`, yet picks the token `claudebot`. Until Q41 is
answered, the prudent form holds; no `?page=` URL was fetched.

**The record** comes from the state each list page embeds (`<script id="frend-state">`): listing id, URL,
title, employer, region, district, work type, salary as shown, `posted` and `closes`. An advert past its
end date is counted, never emitted. The same state carries the advert's text and the advertiser's contact
name and phone: **neither is ever emitted**. The page references `api.trademe.co.nz/graphql/`; it was not used and is
not proposed.

**Seek, the same minute:** `www.seek.co.nz/jobs` answers 403 «Just a moment...» ×2 (5 549 B,
md5 moving), a Cloudflare challenge to the client. Since the owner's
answer to Q40 (2026-12-10, «40: oui»), a tab that displays without a visible challenge would be a route;
none has been opened on this host.
