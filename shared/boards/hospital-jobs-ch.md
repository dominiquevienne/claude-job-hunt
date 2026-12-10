# Board measurement — hospital-jobs.ch (`www.hospital-jobs.ch`, Switzerland): hospital and psychiatry jobs — **731 adverts stated, 10 a page, 74 pages, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hospital-jobs.ch -->
<!-- script: none -->
<!-- countries: CH -->
<!-- content: measured · **`/search?All` (200, 08:16:01 UTC) states «731 Stellenangebote» and gives 10; `/search?PageID=2` gives 10 others, none in common; the pager ends at 74** · 2026-12-10 -->
<!-- witness: the site's 731; 74 pages of 10 agree with it · 2026-12-10 -->

**What it is:** A Swiss board for hospitals, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- `JobPosting` gives `datePosted` and no `validThrough`: the age is said.
- 71 entries are training («Berufsausbildung & Weiterbildung»): count them apart.

**Ticket:** #2201 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
