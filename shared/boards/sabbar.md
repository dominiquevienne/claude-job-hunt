# Board measurement — Sabbar, صبّار (`sabbar.com`, Saudi Arabia): a national board on plain HTTP — **13 354 distinct adverts in its declared sitemap**

<!-- verified: 2026-12-10 -->

<!-- hosts: sabbar.com -->
<!-- script: none -->
<!-- countries: SA -->
<!-- content: measured · **the declared sitemap `/ar/jobs/sitemaps/job-details.xml` (200, 04:52:07 UTC, `bin/fetch-body.py`) holds 14 996 `<loc>` and 13 354 distinct advert ids; the English one holds the same ids. `/ar/jobs` gives 18 cards a page with a written pager; no tab** · 2026-12-10 -->
<!-- witness: the site's own total, written in the list's title: 13 463 on page 1 and 13 910 on page 2, the pages being cached at different times · 2026-12-10 -->

**What it is:** a Saudi job board, named by several 2026 job-board lists. Robots: `User-agent: *`, no rule
on the lists, the adverts or the sitemaps.

**An advert** carries a `JobPosting`: title, employer, `datePosted`, `validThrough`, employment type,
country. One advert was opened.

**Traps:**
- An advert open in several cities has one address per city: one row per id, cities as a field.
- Pages 1 and 2 shared 4 ids of 18, because they are cached apart. The sitemap is the denominator.
- Two path shapes exist, with and without a city. Read the id, not the path.
- `validThrough` decides whether an advert is open; how many of the 13 354 have passed it was not counted.

**Ticket:** #2091 (adapter).

**Never:** an account, the CV builder, a contact.
