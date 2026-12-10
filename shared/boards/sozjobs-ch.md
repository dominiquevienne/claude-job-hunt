# Board measurement — sozjobs.ch (`www.sozjobs.ch`, Switzerland): social and health-care jobs — **1 054 adverts in its sitemap, plain HTTP, 100 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.sozjobs.ch -->
<!-- script: none -->
<!-- countries: CH -->
<!-- content: measured · **`jobOffer.xml` (200, 08:20:35 UTC) holds 1 054 distinct adverts, `lastmod` from 2026-11-10 to 2026-12-10; `/suche` carries 24, of which 22 are in it** · 2026-12-10 -->
<!-- witness: the sitemap's 1 054; the site states no overall total in the HTML read · 2026-12-10 -->

**What it is:** A Swiss board for social work and care, in no card and no issue before. **Its rules ask for 100 s between requests.**

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **100 s a request: 1 054 adverts would take more than a day.** Read the sitemap, filter on the addresses with the user's words, then read few adverts.
- `JobPosting` gives `datePosted` and `validThrough`.

**Ticket:** #2200 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
