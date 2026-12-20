# Board adapter — APSJobs (`www.apsjobs.gov.au`, Australia): the central board of the Australian Public Service — **559 jobs emitted on 2026-12-20, the whole stated count, from 114 agencies; the contact officer named on every record never leaves**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.apsjobs.gov.au -->
<!-- script: apsjobs.py -->
<!-- countries: AU -->
<!-- terms-read: no-clause · https://www.apsjobs.gov.au/s/terms-and-conditions · 2026-12-20 -->
<!-- content: measured · **`apsjobs.py list --max-age 9999`, 2026-12-20 09:25:05Z–09:26:24Z, exit 0: 38 pages of 15, 559 jobs read, the site stating 559; 559 emitted, posted 2023-07-05 to 2026-12-17, all closing on or after 2026-12-20; 114 agencies; pay on 448** · 2026-12-20 -->
<!-- witness: `jobListingCount` of the first page of each pass; a pass reads to it · 2026-12-20 -->

**The Australian Public Service's own board.** The Australian Public Service Commission runs it, and the agencies post on it. Added by issue #2543.

**Terms** (`/s/terms-and-conditions`, the footer's link, read in a tab on 2026-12-20): no clause names robots, scraping, crawling, automated means or AI. § 6.1 says «Material displayed on APSJobs is subject to copyright. No unauthorised use is permitted.» Class: `no-clause`.

**Rules** (`/robots.txt`, 2026-12-20): Salesforce's default file for its communities, `User-agent: *`, `Allow: /`, only `*/secur/forgotpassword.jsp?*` refused. `Sitemap: /s/sitemap.xml` lists the site's pages and managed content, and no job.

**Notice on the site, 2026-12-20:** «APSJobs will be closed from 17 December 2026 to 4 January 2027», with no new vacancy published in that time. The jobs already posted stay listed.

## The adapter

- **The route is the site's own search.** The site is a Salesforce community (Aura). `/s/job-search` posts `aura.ApexAction.execute` to `/s/sfsites/aura`: class `aps_jobSearchController`, method `retrieveJobListings`, and a `filter` (search words, filters, `offset`). The answer is JSON: `jobListingCount`, `jobListings` (15 a page) and `newOffset`. Nobody signs in. Class and parameters were read on a request the page sent itself in a tab, on 2026-12-20.
- **Aura wants two ids**, the framework's build (`fwuid`) and the community app's. They change with each Salesforce release. A run reads them first, from the addresses of the scripts in the page `/s/`: one GET, then one POST a page.
- **Order:** newest first, the page's default («Posted Date (Newest First)»). On 2026-12-20 the 559 came with no inversion.
- **A pass reads to the stated count and never stops on age.** Every job carries a closing day, and a job that has not closed is open however long ago it was posted. On 2026-12-20, 170 of the 559 were posted more than 60 days before, the oldest on 2023-07-05 (standing pools and registers), all still open.
- **`--query` goes to the site** as its search words, one pass per query. The site's search looks beyond the title: «data engineer» gave 13 jobs, 9 with either word in the title.
- **The record:** title, agency, place («Canberra ACT», or a list of cities and states), posted and closing day, type (full-time, part-time, casual) and category. The status (ongoing, non-ongoing) and the APS classification go into `tags`. Pay is the range in dollars a year. The address is `/s/job-details?Id=<id>`, which opens the job without the title in it (checked in a tab). **No job page is opened.**
- **The contact officer never leaves.** Each record carries a name (559 of 559), a telephone (552) and often an e-mail (444); 26 carry a selection-panel e-mail. None of them is emitted; `withheld_fields` names them (`contact:name`, `contact:phone`, `contact:email`, `selection_criteria:email`).

**Tests**: `tests/test_apsjobs.py`, offline.
