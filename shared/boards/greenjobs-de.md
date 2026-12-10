# Board measurement — greenjobs.de (`www.greenjobs.de`, Germany): a board for environmental jobs — **667 adverts stated and 667 in its sitemap, the whole list on one page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.greenjobs.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- content: measured · **`/angebote/index.html?z=alle`, the page's own link «alle 667 Angebote zeigen» (200, 07:27:15 UTC), lists 489 adverts of its own and links to 178 on its sister site eejobs.de; the sitemap holds 667 ids** · 2026-12-10 -->
<!-- witness: the page's own 667, equal to 489 + 178 and to the sitemap · 2026-12-10 -->

**What it is:** A German sector board, named by a national guide to job sites.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **178 of the 667 live on eejobs.de**: that host has its own rules, not read.
- The plain list shows only 64: use the link to all of them.
- Internships, apprenticeships and volunteer service are mixed in: count them apart.
- `JobPosting` with `datePosted` and `validThrough`.

**Ticket:** #2143 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
