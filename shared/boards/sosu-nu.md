# Board measurement — SOSU.nu (`sosu.nu`, Denmark): health and social-care jobs — **1 948 adverts stated, the same number in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: sosu.nu -->
<!-- script: none -->
<!-- countries: DK -->
<!-- content: measured · **`/job/` (200, 08:18:57 UTC) states «1.948 ledige SOSU-job», 50 a page, 39 pages; `?page=2` gives 50 others, none in common; `/sitemap/xml/jobs/` holds 1 948 ids** · 2026-12-10 -->
<!-- witness: the site's 1 948 and the sitemap's 1 948 · 2026-12-10 -->

**What it is:** A Danish board for care workers, in no card and no issue before. Akademikernes Jobbank links it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **370 of the 1 948 ids are also in Akademikernes Jobbank**: de-duplicate by id across the two, and say how many.
- Trainee places («elevpladser») are mixed in: count them apart.
- `JobPosting` gives `datePosted` and `validThrough`: an advert of 2025-11-20 was still open.

**Ticket:** #2185 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
