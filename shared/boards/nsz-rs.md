# Board measurement — NSZ, Nacionalna služba za zapošljavanje (`nsz.gov.rs`, Serbia): the public employment service — **386 adverts stated and walkable to the last page, with closing dates, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: nsz.gov.rs -->
<!-- script: none -->
<!-- countries: RS -->
<!-- content: measured · **`/employee/jobs/search` (200, 08:17:40 UTC) states «Послови ( 386 )», 20 a page; page 2 gives 20 others, none in common, and page 20 holds the last 6: 19 × 20 + 6 = 386** · 2026-12-10 -->
<!-- witness: the site's 386, confirmed by its own last page · 2026-12-10 -->

**What it is:** Serbia's public employment service, in no card and no issue before. Europass links it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Each row shows its closing date** («Оглас истиче»): judge by it. No posting date was found.
- No `JobPosting`: the advert is free text, where an employer's telephone may stand. **Never emitted.**
- Volunteering is one of the employment types: count it apart.
- The pages are in Cyrillic.

**Ticket:** #2187 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
