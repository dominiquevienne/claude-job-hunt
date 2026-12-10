# Board measurement — krippenstellen.ch (`krippenstellen.ch`, Switzerland): nursery and childcare jobs — **559 stated, read in a real tab, with the posting date and the workload on each row**

<!-- verified: 2026-12-10 -->

<!-- hosts: krippenstellen.ch, www.krippenstellen.ch -->
<!-- script: none -->
<!-- countries: CH -->
<!-- terms-read: personal-use · https://krippenstellen.ch/de/agbs · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:29:48 UTC: `/de/inserate` states «559 OFFENE STELLEN»; 15 rows at first, 30 after scrolling, each with its date, number, employer, place and workload** · 2026-12-10 -->
<!-- witness: the site's own 559 · 2026-12-10 -->
<!-- route: browser · 559 · 2026-12-10 -->

**What it is:** A Swiss childcare board, in no card and no issue before. The host has no rules file (404).

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/de/inserate` and scroll: the list grows by 15. Filter first with the page's own fields.

**Traps:**
- **Over plain HTTP the list is empty** («Laden ...»); the home page carries only the 18 newest.
- Apprenticeships and internships are mixed in: count them apart.
- No `JobPosting` and no closing date.
- The adverts may name a contact: never emitted.

**Ticket:** #2204 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
