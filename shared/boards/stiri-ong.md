# Board adapter — Știri.ONG (`www.stiri.ong`, Romania): shipped as `stiri_ong.py` — **vacancies of Romanian NGOs, two list pages a run at most because the terms bind the pace; title, link and posting day only**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.stiri.ong -->
<!-- script: stiri_ong.py -->
<!-- countries: RO -->
<!-- terms-read: personal-use · https://www.stiri.ong/despre-noi/termeni-si-conditii · 2026-12-10 -->
<!-- content: measured · **`stiri_ong.py list`, 2026-12-10 20:39:34–20:39:44Z, exit 0: 2 list pages, 40 distinct notices, 26 emitted (23 jobs, 2 internships, 1 consultancy), 14 posted more than 60 days ago, 0 unreadable** · 2026-12-10 -->
<!-- witness: none: no total is stated; the 151 pages are an archive back to 2008 · 2026-12-10 -->

**What it is:** the notices of Romanian NGOs, run by the civil-society foundation FDSC.

**The terms set a pace, and it binds** — <https://www.stiri.ong/despre-noi/termeni-si-conditii>, read on 2026-12-10: «sa nu
folositi nici un sistem automat, care acceseaza site-ul intr-o maniera care trimite mai multe mesaje de cereri» than a
person could in the same time. Read under `shared/reading-terms.md`: a limit on the pace, not a refusal of access. So
a run asks for two list pages at most, one at a time, 10 s apart, and nothing else. No option raises that number.

**They also forbid copying or keeping the materials without written consent.** The row holds the title, the link and the
date. The extract printed on the list is never emitted.

**The rules:** `robots.txt` has one group, `*`, and leaves the list open. We present ourselves as Claude-User.

**What the row does not know:** the employer (sometimes it is in the title) and **the closing date. Open the notice
before anything else.** A notice is kept for 60 days after its posting; older ones are counted. The second page is asked
for only when every notice of the first is recent.

**The kind:** the list mixes jobs with internships, calls for consultants and volunteering. `kind` is read in the
words of the title alone, and says «job» when none of them is there: a call for a consultant that does not say so in its
title is marked «job».

**Never emitted:** the text, the name of the person who posted the notice, a contact.
