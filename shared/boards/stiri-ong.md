# Board measurement — Știri.ONG, angajări (`www.stiri.ong`, Romania): jobs in NGOs — **20 notices a page, 151 pages back to 2008, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.stiri.ong -->
<!-- script: none -->
<!-- countries: RO -->
<!-- terms-read: personal-use · https://www.stiri.ong/despre-noi/termeni-si-conditii · 2026-12-10 -->
<!-- content: measured · **`/anunturi-ale-organizatiilor/angajari` (200, 08:38:30 UTC) gives 20 notices and `?page=2` 20 others, none in common; page 1 covers 15 October to 9 December 2026, page 2 goes back to 17 September, the last page to 2008** · 2026-12-10 -->
<!-- witness: none: no total is stated, and 151 pages are an archive · 2026-12-10 -->

**What it is:** The notices of Romanian NGOs, run by the civil-society foundation FDSC, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The poster's name is printed on the page: never emitted.**
- No `JobPosting`, no employer field, no closing date: the date on the list decides. Two pages are enough.
- Paid internships and calls for consultants are mixed in: count them apart.
- **The terms set a pace, and it binds** — <https://www.stiri.ong/despre-noi/termeni-si-conditii>, read on 2026-12-10: «sa nu folositi nici un sistem automat, care acceseaza site-ul intr-o maniera care trimite mai multe mesaje de cereri» than a person could in the same time. Read under `shared/reading-terms.md`: a limit on the pace, not a refusal of access. **So: two list pages a run at most, one request at a time, at least 10 s apart, and only the adverts the user wants.**
- **They also forbid copying or keeping the materials without written consent**: keep identifiers, links and the fields that are scored, never the text.

**Ticket:** #2246 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
