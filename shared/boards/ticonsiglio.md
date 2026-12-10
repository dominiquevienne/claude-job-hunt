# Board measurement — TiConsiglio (`www.ticonsiglio.com`, Italy): an editorial site on public competitions and jobs — **«1.183 concorsi aperti» stated, about 30 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ticonsiglio.com -->
<!-- script: none -->
<!-- countries: IT -->
<!-- content: measured · **`/concorsi-pubblici/` (200, 08:14:51 UTC) states «1.183 concorsi aperti» and gives 33 cards, `/page/2/` 30, 3 in common; `/offerte-di-lavoro/` gives 30 and 30, none in common** · 2026-12-10 -->
<!-- witness: the site's own 1 183 for competitions; none is stated for private jobs · 2026-12-10 -->

**What it is:** An Italian editorial site, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **It is a secondary source**: it draws on inPA, already covered, and the official gazette. Keep the source, never sum with `inpa`. The overlap was not measured.
- **One article can cover several competitions**: one row per article, the number of posts as a field.
- Three competitions appeared on both pages: de-duplicate and say how many.
- No `JobPosting`: the closing date is on the card. «Lavora con noi» guides, training and grants stand beside the jobs: not adverts.

**Ticket:** #2205 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
