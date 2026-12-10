# Board measurement — CharityVillage (`www.charityvillage.com`, Canada): non-profit jobs — **1 159 stated, the same number in its sitemap, plain HTTP, 10 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.charityvillage.com, charityvillage.com -->
<!-- script: none -->
<!-- countries: CA -->
<!-- content: measured · **`/jobs` (200, 08:18:42 UTC) states «1,159 Jobs», 116 pages of 10; page 2 gives 10 others, none in common; the first file of its sitemap holds 1 159 `/job/` addresses** · 2026-12-10 -->
<!-- witness: the site's 1 159 and the sitemap's 1 159 · 2026-12-10 -->

**What it is:** A Canadian non-profit board, in no card and no issue before. Its rules ask for 10 s between requests.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- Volunteer posts share the `/job/` addresses: count them apart on the advert.
- `JobPosting` gives `datePosted` and `validThrough`.

**Ticket:** #2218 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
