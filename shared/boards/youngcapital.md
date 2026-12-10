# Board measurement — YoungCapital (`www.youngcapital.nl`, Netherlands): a staffing agency's board for student and side jobs — **3 712 adverts in its declared `job_openings.xml`**, inactive adverts in a file of their own

<!-- verified: 2026-12-09 -->

<!-- hosts: www.youngcapital.nl -->
<!-- script: none -->
<!-- countries: NL -->
<!-- content: measured · **`/sitemap/job_openings.xml` (declared through `/sitemap.xml`, itself declared in `robots.txt`) 200, 831 531 B, 20:15:12 UTC: 3 712 `/vacatures/<id>-<slug>`, `lastmod` 2026-09 (246), 10 (672), 11 (1 084), 12 (1 300); `inactive_job_openings.xml` is a separate file. Guard `*`, allowed, certain, on each exact path** · 2026-12-09 -->
<!-- witness: the sitemap's own 3 712 entries · 2026-12-09 -->

**What it is:** YoungCapital's job site: student jobs, side jobs, traineeships, temporary work.

**Measured 2026-12-09, level 5 for the Netherlands.** `robots.txt` (200, 1 402 B) refuses `/api`,
`/zoeken?*`, `/*&search*`, the CV database, `/kandidaat*` and about twenty category facet prefixes.
The adverts' path `/vacatures/<id>-<slug>` is allowed. `/sitemap/job_guides/vacatures-in.xml`
(5 MB, 21 817 URLs) holds **facets by place, not adverts**, and is never an enumerator.

**Ticket:** #2068 (adapter). Inactive adverts are counted apart, never emitted.

**Never:** the refused facets, search, `/api`, the CV database, candidate paths, sign-in.
