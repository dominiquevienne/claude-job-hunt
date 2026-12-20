# Board measurement — I Work for SA (`www.iworkfor.sa.gov.au`, Australia): the job board of the South Australian Government — **a real tab of 2026-12-20 showed 749 jobs, without a challenge**; the list is built by a script whose data address turns away calls that are not the board's own, so the route is the browser

<!-- verified: 2026-12-20 -->

<!-- hosts: iworkfor.sa.gov.au -->
<!-- script: none -->
<!-- countries: AU -->
<!-- terms-read: no-clause · https://www.iworkfor.sa.gov.au/iworkforsa/copyright.php · 2026-12-20 -->
<!-- content: measured · **a real tab, 2026-12-20 10:58Z: `/` shows «1 – 6 of 749 jobs», no challenge; the page's data came from `/iworkforsa/api/jobs.php`** · 2026-12-20 -->
<!-- witness: «1 – 6 of N jobs» (`#result-count`) once the page's script has run · 2026-12-20 -->
<!-- route: browser · 749 · 2026-12-20 -->

**The South Australian Government's job board.** Departments, SA Health and the emergency services advertise on it. Some roles are open only to current public-sector employees. Issue #2560.

**Rules:** both `iworkfor.sa.gov.au/robots.txt` (10:56:25Z) and `www.iworkfor.sa.gov.au/robots.txt` (10:56:52Z) read `User-agent: *` with an empty `Disallow:` and `Crawl-delay: 2`.

**Terms** (read 2026-12-20 10:56:56–10:57:02Z by `bin/fetch-body.py`): `/iworkforsa/copyright.php`, `/iworkforsa/disclaimer.php` and `/iworkforsa/privacy.php` have no clause on robots, scraping, crawling or automation. «automatic language translation» appears only as a risk to the user. The content is licensed under «the Creative Commons Australia Attribution 3.0 Licence». Class: `no-clause`.

## Why no script

The served HTML carries no job (`window.JOBS = []`). The page's script (`/iworkforsa/js/modern-adapter.js`, lines 1266–1271) has two ways to build the list:
- it calls `GET /iworkforsa/api/jobs.php` with the header `X-IWFSA-Modern: 1`. Its own comment says the header is «Required by the endpoint (it rejects calls not made by the board itself)»;
- its fallback POSTs the search form `page.php?pageID=842`, which carries a signed `jobboard_token` issued with each page.

**The pilote's decision (2026-12-20):** sending that header would get round a filter that exists to turn away other callers, and the signed token is outside Q60 (a public POST may be replayed). Neither route is taken over HTTP.

## The tab

A real tab showed no challenge at 10:58Z. It loaded the whole list, 749 jobs, from the API. Each job carries its agency, reference, classification, location, salary band, posted and closing days. Applications go through `page.php?pageID=570&AdvertID=<id>`, which needs an account and is never opened.
