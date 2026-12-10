# Board measurement — Government of Nova Scotia (`jobs.novascotia.ca`, Canada): a provincial civil service — **86 vacancies stated, 25 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.novascotia.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: no-clause · https://novascotia.ca/terms/ · 2026-12-10 -->
<!-- content: measured · **`/go/All-Opportunities/502817` (200, 08:15:27 UTC) states «Results 1 – 25 of 86»; page 2, by its own link, gives 25 others, none in common** · 2026-12-10 -->
<!-- witness: the site's own 86 · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:23Z: The text is about comments and what users post; nothing on copying adverts or on automated access.

**What it is:** The vacancies of the government of Nova Scotia, in no card and no issue before. **It runs on SAP SuccessFactors**, which `successfactors.py` reads: try it as a tenant first.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **`validThrough` is not credible** (2028-01-01 on an advert that says «Posted Until Filled»): read the text.
- The `JobPosting` is in microdata.

**Ticket:** #2219 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
