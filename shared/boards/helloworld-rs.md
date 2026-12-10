# Board measurement — HelloWorld.rs (`www.helloworld.rs`, Serbia): the IT board of the Infostud group — **166 adverts stated, 30 a page, plain HTTP; its sitemap is a year old**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.helloworld.rs -->
<!-- script: none -->
<!-- countries: RS -->
<!-- content: measured · **`/oglasi-za-posao/` (200, 08:21:55 UTC) states «Posao (166 oglasa)»; the first page holds 31 ids and the next, by its own pager, 30 others, none in common** · 2026-12-10 -->
<!-- witness: the site's own 166 · 2026-12-10 -->

**What it is:** A Serbian IT board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap is a trap**: its 471 entries are all dated 2025-10-23 and none of the 61 live ids is in it. Walk the list.
- **A deactivated advert still carries a `JobPosting`** («Job listing has been deactivated»): read the sentence and `validThrough`.
- The pager is an offset (`/stranica/30`), not a page number.
- Overlap with `infostud-rs` was not measured: never sum before it is. Internships are one category: count them apart.

**Ticket:** #2188 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
