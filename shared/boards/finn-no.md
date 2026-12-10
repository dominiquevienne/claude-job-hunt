# Board measurement — FINN jobb (`www.finn.no`, Norway): Norway's largest board — **«25 943 ledige stillinger i 12 336 annonser», 51 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.finn.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- content: measured · **`/job/search` (200, 07:20:09 UTC) states 25 943 positions in 12 336 adverts; pages 1 and 2 hold 51 adverts each, none in common** · 2026-12-10 -->
<!-- witness: the page's own two figures: 25 943 positions, 12 336 adverts · 2026-12-10 -->

**What it is:** The jobs section of Norway's classifieds site FINN.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Positions are not adverts**: the number to compare with is 12 336.
- The `JobPosting` sits under a `script:ld+json` key inside another object: a plain reader misses it.
- 3 cards a page are paid placements: each id counts once.
- The jobs sitemap holds search facets, not adverts. How far the pager goes, the terms of use and the overlap with NAV (`arbeidsplassen.md`) were not established.

**Ticket:** #2148 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
