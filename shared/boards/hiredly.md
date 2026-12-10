# Board measurement — Hiredly (`my.hiredly.com`, Malaysia): a private board — **6 793 adverts in its sitemap, plain HTTP; its list page is empty in the HTML**

<!-- verified: 2026-12-10 -->

<!-- hosts: my.hiredly.com -->
<!-- script: none -->
<!-- countries: MY -->
<!-- content: measured · **`sitemap-jobs.xml` (200, 08:14:00 UTC) holds 6 793 adverts; the home page's HTML carries none; one advert read carries a `JobPosting` with `datePosted` 2026-12-10 and `validThrough` 2027-01-10** · 2026-12-10 -->
<!-- witness: the sitemap's 6 793; no total was read on the site · 2026-12-10 -->

**What it is:** A Malaysian board. Issue #67 cites it in passing; it had no card.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap's `lastmod` is the time it was generated**: it dates no advert.
- Up to 1 665 addresses contain «intern»: internships, to count apart on the advert, not on the address.
- `jobLocationType` holds a street address: do not read it as remote work.

**Ticket:** #2173 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
