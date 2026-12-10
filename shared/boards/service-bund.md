# Board measurement — service.bund.de, Stellenangebote (`www.service.bund.de`, Germany): the federal administration's notices — **its job list is refused in writing (`Disallow: /stellenangebote`)**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.service.bund.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- content: indeterminate · **the `*` group, which governs us, says `Disallow: /stellenangebote` and a 30 s delay (guard of 2026-12-10). No list page was asked; only the home page was read (200, 07:20:08 UTC)** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** The German federal portal of public tenders and vacancies.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The rule binds every route, a tab included.** Only an `override_robots` set by the user would reopen it.

**Ticket:** #2153 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
