# Board measurement — Dealls (`dealls.com`, Indonesia): a board that also sells mentoring — **2 464 adverts in its sitemap, 18 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: dealls.com -->
<!-- script: none -->
<!-- countries: ID -->
<!-- content: measured · **`sitemap-dynamic.xml` holds 2 464 adverts, the same again in English; a category list (200, 08:14:40 UTC) gives 18 adverts and `?page=2` 18 others, none in common** · 2026-12-10 -->
<!-- witness: the sitemap's 2 464; 34 of the 36 listed adverts are in it, but none of the 18 of the home page, so it is not complete · 2026-12-10 -->

**What it is:** An Indonesian board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The `/en/` addresses are the same adverts**: keep one of each.
- The adverts read carry a `JobPosting` with `datePosted` and no `validThrough`; an open one was dated 2025-01-27. The age is said, never hidden.
- The sitemap gives no `lastmod` for adverts.
- Mentors and courses share the site: never read as jobs.

**Ticket:** #2171 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
