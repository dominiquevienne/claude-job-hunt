# Board measurement — Caducee.net, annonces médicales (`www.caducee.net`, France): medical classifieds — **762 notices stated in the one section measured (administrative and technical staff), 30 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.caducee.net -->
<!-- script: none -->
<!-- countries: FR -->
<!-- content: measured · **the administrative and medico-technical section states «762 résultats» (200, 08:17:41 UTC), 403 of them permanent contracts; its pages 1 and 2 hold 30 each, 4 in common** · 2026-12-10 -->
<!-- witness: the site's own 762 for that section; the other sections were not measured · 2026-12-10 -->

**What it is:** A French medical news site with classifieds, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **One section only**: doctors, nurses, paramedics, pharmacists and dentists have their own.
- **Four notices appeared on both pages**: de-duplicate by id and say how many.
- No page per notice was seen and there is no `JobPosting`: the full text is in the list, with no closing date.
- Many notices lead to `softy.pro`, already covered (`softy`): never sum.
- Equipment, premises and practice sales sit beside the jobs: only the employment sections are read. **Names and telephones are in the text: never emitted.**

**Ticket:** #2183 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
