# Board measurement — Helse- og sosialjobb (`helseogsosialjobb.no`, Norway): a health and social-care board — **148 adverts in its sitemap, 10 a page, plain HTTP; at least one comes from NAV**

<!-- verified: 2026-12-10 -->

<!-- hosts: helseogsosialjobb.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- content: measured · **`/jobb` (200, 07:26:47 UTC) and `?page=2` hold 10 adverts each, none in common; the pager goes to 15; the jobs sitemap holds 148** · 2026-12-10 -->
<!-- witness: the sitemap's 148, which fits 15 pages of 10 · 2026-12-10 -->

**What it is:** A Norwegian sector board on the CareerEye platform, which runs other sector sites too.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The advert read carries a `NAV-NO-…` identifier**: it comes from NAV, already covered (`arbeidsplassen.md`). Count those apart.
- `JobPosting` with `datePosted` and `validThrough`.

**Ticket:** #2152 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
