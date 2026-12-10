# Board measurement — Akademikernes Jobbank (`jobbank.dk`, Denmark): the graduates' board — **11 347 posts stated, the same number in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobbank.dk -->
<!-- script: none -->
<!-- countries: DK -->
<!-- content: measured · **`/job/` (200, 08:17:30 UTC) states «11.347 job og karriereopslag i dag», 20 a page, 568 pages; page 2 gives 20 others, none in common; `/sitemap/xml/jobs/` holds 11 347 ids** · 2026-12-10 -->
<!-- witness: the site's 11 347 and the sitemap's 11 347 · 2026-12-10 -->

**What it is:** A Danish board for graduates, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The total counts career posts too** («karriereopslag»), and 234 Ph.D. places: count them apart.
- Foreign employers are on it (CERN on page 1): read the place.
- 370 of the adverts of `sosu-nu` are also here, under the same ids: never sum the two.
- `JobPosting` gives `datePosted` and `validThrough`.

**Ticket:** #2184 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
