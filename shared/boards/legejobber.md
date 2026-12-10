# Board measurement — Legejobber (`www.legejobber.no`, Norway): the Medical Association journal's board — **216 adverts in its active list, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.legejobber.no -->
<!-- script: none -->
<!-- countries: NO -->
<!-- content: measured · **`/aktive-annonser/` (200, 07:27:20 UTC) lists 216 adverts on one page; its sitemap holds 471, expired ones included** · 2026-12-10 -->
<!-- witness: none — no total is stated; the active list is one page · 2026-12-10 -->

**What it is:** The doctors' job board of Tidsskrift for Den norske legeforening.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap keeps expired adverts**: one of them says its deadline has passed. Read the active list.
- Practice premises and locum pools are mixed in: count them apart.
- `JobPosting` with `datePosted` and `validThrough`; the page's deadline can differ by a few days.

**Ticket:** #2151 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
