# Board measurement — FINN jobb (`www.finn.no`, Norway): Norway's largest board — **«25 943 ledige stillinger i 12 336 annonser», 51 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.finn.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- terms-read: forbids-automation · https://www.finn.no/robots.txt · 2026-12-10 -->
<!-- content: measured · **`/job/search` (200, 07:20:09 UTC) states 25 943 positions in 12 336 adverts; pages 1 and 2 hold 51 adverts each, none in common** · 2026-12-10 -->
<!-- witness: the page's own two figures: 25 943 positions, 12 336 adverts · 2026-12-10 -->

**What it is:** The jobs section of Norway's classifieds site FINN.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Positions are not adverts**: the number to compare with is 12 336.
- The `JobPosting` sits under a `script:ld+json` key inside another object: a plain reader misses it.
- 3 cards a page are paid placements: each id counts once.
- The jobs sitemap holds search facets, not adverts. How far the pager goes and the overlap with NAV (`arbeidsplassen.md`) were not established.

**What the file itself says, and why there is no script.** `robots.txt` (200, 8 880 bytes, md5 b3fa88e7ae05,
2026-12-10 08:16:16 UTC) opens with a comment addressed to robots: «Notice: Crawling FINN.no is prohibited unless
you have written permission.» It quotes the site's terms: «Bruk av automatiserte tjenester (roboter, spidere,
indeksering m.m.) samt andre fremgangsmåter for systematisk eller regelmessig bruk er ikke tillatt uten eksplisitt
samtykke fra FINN.no.» (automated services, and any other systematic or regular use, are not allowed without
FINN.no's explicit consent). Further down, the group that names `ClaudeBot` and `anthropic-ai` refuses `/job/`. No
group names `Claude-User`, and the `*` group leaves `/job/search` open: the guard alone answers yes, the text
answers no. The work on the adapter stopped there, before any page of the board was fetched for it. Opening it
needs FINN's written permission or a decision by the owner of this repository; NAV (`arbeidsplassen.md`) carries
part of FINN's adverts by the public door.

**Ticket:** #2148 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
