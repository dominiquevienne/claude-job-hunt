# Board measurement — Edarabia, jobs (`www.edarabia.com`, Kuwait, Oman): teaching jobs by country — **«446 Jobs in Kuwait» and «75 Jobs in Oman» stated, 25 reachable on each, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.edarabia.com -->
<!-- script: none -->
<!-- countries: KW OM -->
<!-- terms-read: permitted-in-writing · https://www.edarabia.com/terms-condition/ · 2026-12-10 -->
<!-- content: measured · **`/jobs/kuwait` (200, 08:37:27 UTC) states 446 and gives 25; `/jobs/oman` (200, 08:39:32 UTC) states 75 and gives 25; the pager is a script, so page 2 was not read** · 2026-12-10 -->
<!-- witness: the site's own totals; the route seen reaches 25 a country · 2026-12-10 -->

**Two texts of this publisher disagree.** Its terms, read on 2026-12-10 at 18:22Z, forbid automated access: «You have no right to, and agree not to scrape, crawl, or employ any automated means to extract data from the Site(s).» The page carries no date. The same host says the opposite in its `robots.txt`.

Allowed in writing: «AI crawlers - ALLOWED (owner decision 27 Nov 2026)»

**The reading:** the more permissive text applies, because it allows AI crawlers in words (`shared/reading-terms.md`, #2350). The
board is not off by default. No script is shipped yet.

**What it is:** An education portal with a jobs section, in no card and no issue before. Other Gulf countries were not read.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **`validThrough` is not credible**: the advert read has `datePosted` 2019-06-19 and `validThrough` 2027-01-08. Judge by `datePosted`.
- Cards show no date: each advert must be opened.
- **25 of 446 is what the route gives**: say it.

**Ticket:** #2237 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
