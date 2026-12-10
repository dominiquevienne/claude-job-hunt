# Board measurement — ResearchJobs.cz (`www.researchjobs.cz`, Czechia): a research and university board — **234 adverts in its sitemap, plain HTTP, 5 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.researchjobs.cz -->
<!-- script: none -->
<!-- countries: CZ -->
<!-- content: measured · **`sitemap-1.xml` (200, 07:23:36 UTC) holds 234 `/job/<slug>/` addresses; the list page `/pracovni-nabidky/` carries only 4 advert links in its HTML, the rest being filled by script** · 2026-12-10 -->
<!-- witness: the sitemap's 234; the list page states no total · 2026-12-10 -->

**What it is:** A board of research posts in Czechia, in no card and no issue before. Its rules ask for a 5 s delay.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- The list page is not the route: read the sitemap, then each advert.
- The advert read carries a `JobPosting` with `datePosted` 2026-11-27 and `validThrough` 2027-01-04. How many of the 234 are past theirs was not counted.
- Doctoral positions and grants may be mixed in: count them apart.

**Ticket:** #2124 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
