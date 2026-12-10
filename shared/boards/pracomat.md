# Board measurement — Pracomat (`www.pracomat.cz`, Czechia): a general board — **36 184 adverts in its sitemap, of which 33 683 carry an id shaped like the labour office's, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.pracomat.cz -->
<!-- script: none -->
<!-- countries: CZ -->
<!-- content: measured · **`/nove` (200, 07:22:44 UTC) gives 15 adverts a page and a pager to 666; `/nove/2` gives 15 others, none in common; `sitemap/sitemap-nabidky-prace.xml` holds 36 184 distinct ids, 33 683 of them long numbers of the labour-office shape** · 2026-12-10 -->
<!-- witness: the sitemap's 36 184 ids; the pager's 666 × 15 is 9 990, a ceiling, not a total · 2026-12-10 -->

**What it is:** A Czech board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **It probably republishes the labour office** (`uradprace`, already covered): 33 683 of 36 184 ids have that shape. That is an inference. Emit the ids it owns apart, and never sum the two boards.
- The pager stops at 666 pages: the sitemap is the walk.
- `JobPosting` gives `datePosted` and no `validThrough`; one advert read was dated 2025-07-31. The age decides, and is said.

**Ticket:** #2123 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
