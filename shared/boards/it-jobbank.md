# Board measurement — it-jobbank (`www.it-jobbank.dk`, Denmark): an IT board of the Jobindex family — **154 adverts stated, the same number in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.it-jobbank.dk -->
<!-- script: none -->
<!-- countries: DK -->
<!-- content: measured · **`/jobsoegning` (200, 08:17:33 UTC) carries 25 adverts and a count of 154 in the JSON of the page itself; `googleforjobs.gz`, declared by its rules through `/sitemap.gz`, holds 154, the 25 included** · 2026-12-10 -->
<!-- witness: the page's 154 and the sitemap's 154 · 2026-12-10 -->

**What it is:** A Danish IT board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **It looks like a Jobindex site** (same page store, linked company page): the overlap with `jobindex` was not measured. Never sum the two before it is.
- The adverts are not in links: read the sitemap, then each advert.
- `JobPosting` gives `datePosted` and `validThrough`.

**Ticket:** #2186 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
