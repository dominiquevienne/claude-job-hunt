# Board measurement — Jobbsafari (`jobbsafari.no`, Norway): a general board that also aggregates — **«12 784 ledige stillinger», 20 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobbsafari.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- content: measured · **`/ledige-stillinger` (200, 07:26:47 UTC) states 12 784 openings; pages 1 and 2 hold 20 adverts each, none in common; the pager goes to 640** · 2026-12-10 -->
<!-- witness: the page's own 12 784, which fits 640 pages of 20 · 2026-12-10 -->

**What it is:** A Norwegian board run by Jobbland AS.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **It aggregates**: its adverts link out to Webcruiter, Jobbnorge and employers' sites. Keep the outgoing link as provenance and never sum it with FINN or NAV.
- Posts abroad are mixed in: one in Dubai led page 1.
- `JobPosting` with `datePosted` and `validThrough`. The sitemap holds facets only.

**Ticket:** #2149 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
