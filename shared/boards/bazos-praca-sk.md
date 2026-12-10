# Board measurement — Bazoš Práca (`praca.bazos.sk`, Slovakia): the jobs section of a large classifieds site — **6 256 notices stated, 6 254 in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: praca.bazos.sk -->
<!-- script: none -->
<!-- countries: SK -->
<!-- content: measured · **`/` (200, 07:20:06 UTC) states «Zobrazených 1-40 inzerátov z 6 256» and gives 40 notices; `/40/`, its own pager, gives 40 others, none in common; the two declared detail sitemaps hold 6 254 distinct ids** · 2026-12-10 -->
<!-- witness: the site's own 6 256 against 6 254 ids in its sitemaps · 2026-12-10 -->

**What it is:** The Slovak classifieds site's jobs section, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **No `JobPosting`**: title, price, place and date come from the card. **The advertiser's name and telephone are on the pages: never emitted.**
- Promoted notices («TOP») sit above the others: count each id once.
- Not every notice is a job at an employer: massage and night-club notices are mixed in. Whether job seekers' own notices share the list is not established.
- No closing date: the age of the notice is the only sign.

**Ticket:** #2121 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
