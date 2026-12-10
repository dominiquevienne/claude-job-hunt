# Board measurement — Alberta Public Service (`jobpostings.alberta.ca`, Canada): a provincial civil service — **141 vacancies stated, 25 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobpostings.alberta.ca -->
<!-- script: none -->
<!-- countries: CA -->
<!-- content: measured · **`/go/All-Jobs-GoA/2617217/` (200, 08:27:15 UTC) states «Results 1 – 25 of 141» and gives 25 ids; page 2 was not read** · 2026-12-10 -->
<!-- witness: the site's own 141 · 2026-12-10 -->

**What it is:** The vacancies of the government of Alberta, in no card and no issue before. **It runs on SAP SuccessFactors**, which `successfactors.py` reads: try it as a tenant first.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **`/viewalljobs/` lists 20 categories, not jobs.**
- No advert was read: the dates are not established.

**Ticket:** #2220 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
