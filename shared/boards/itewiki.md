# Board adapter — ite wiki, työpaikat (`www.itewiki.fi`, Finland): IT jobs in a directory of IT companies — **2 503 addresses in its declared jobs sitemap, newest first back to 2017; a run opens the newest 30**

<!-- verified: 2026-12-18 -->

<!-- hosts: www.itewiki.fi -->
<!-- script: itewiki.py -->
<!-- countries: FI -->
<!-- terms-read: none-found · https://www.itewiki.fi/yksityisyys-ja-tietosuoja · 2026-12-10 -->
<!-- content: measured · **`itewiki.py list --max-ads 12`, 2026-12-18 16:28 UTC, exit 0: 2 503 addresses in the sitemap, 12 opened, 2 past their closing date, 10 emitted, 0 unread** · 2026-12-18 -->
<!-- witness: none — 2 503 is the number of addresses, not of open jobs · 2026-12-18 -->

**No terms of use found**, 2026-12-10 at 18:24Z: The site links a privacy page and a page about the service; no terms of use.

**What it is:** A Finnish directory of IT companies with job adverts. Issue #2131.

## The adapter

**The reading (2026-12-18, `code-europe`, 22 requests, the control runs included):** `robots.txt`, the jobs sitemap, two adverts (the sitemap's first and last), a run of 12 adverts, one advert without a town, then a run of 3 after a fix.

**The route.** The rules declare `write/sitemaps/index.xml`; its `write/sitemaps/jobs.xml` lists the adverts under `/rekryilmoitus/`, then each advert's `JobPosting` is read. **The rules refuse the lists to everyone** (`/list/`, `/job/`, `/search/`, `/haku/`, among others), **and no list is ever asked for**; the advert pages and the sitemap are permitted (`allowed()`, 2026-12-18, no `Crawl-delay`). The site declares the sitemap itself, so reading the adverts it names keeps to the intent of the refusals.

**Two facts read on the pages, denominator 13 adverts:**
- **The sitemap has no `lastmod`, and it comes newest first**: the first address was posted 2026-12-14, the last 2017-08-01, and the 12 opened in a row went down from 2026-12-14 to 2026-11-20. So a run opens the first `MAX_ADS` (30) and keeps the open ones; its last line says how many it left.
- **The town is not in the `JobPosting`**, which names the country only (`Finland`). The page states it in its own «Sijainti» row, read into `place`; the sidebar's other adverts have their own and are not read. 2 of the 12 had no such row, and their `place` is empty.

**Dates.** `validThrough` matched the page's «Hakuaika» on the advert compared. A past closing date sets an advert aside; without one, an advert posted more than 60 days ago is set aside (the 2017 advert has none).

**Never:** an account, a CV or a job-seeker section, a contact, a list page.
