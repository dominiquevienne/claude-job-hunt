# Board measurement — jobs that make sense (`jobs.makesense.org`, France): social-impact and NGO jobs — **4 997 adverts in its sitemap, plain HTTP, 1 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.makesense.org -->
<!-- script: none -->
<!-- countries: FR -->
<!-- content: measured · **`sitemap-jobs.xml` (200, 08:17:38 UTC) holds 4 997 adverts in French and the same number in English, `lastmod` from 2026-10-27 to 2026-12-09; one category list states 69 and its two first pages hold 20 and 19, none in common** · 2026-12-10 -->
<!-- witness: the sitemap's 4 997; the site itself only says «more than 10 000» · 2026-12-10 -->

**What it is:** The job board of the makesense association, in no card and no issue before. Its rules ask for a 1 s delay.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Each advert has two addresses, French and English**: keep one.
- **`?items_page=1` is the second page**: the pager counts from zero.
- A list page weighs more than 5 MB: prefer the sitemap, then the adverts.
- Training adverts are inserted among the jobs; volunteering, civic service, internships and freelance work share the site: count them apart.
- `JobPosting` gives `datePosted`, `validThrough` and the employer.

**Ticket:** #2181 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
