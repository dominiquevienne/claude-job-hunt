# Board measurement — SUK, konkursi u državnoj upravi (`www.suk.gov.rs`, Serbia): the State's civil-service competitions — **20 competitions still open, read in a real tab, newest first; the rest of the 434 pages is an archive**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.suk.gov.rs -->
<!-- script: none -->
<!-- countries: RS -->
<!-- terms-read: personal-use · https://www.suk.gov.rs/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:27:57 UTC: the table shows 10 rows a page, newest first; pages 1 and 2 hold 20 competitions whose closing date is not past, page 3 holds none; the pager ends at 434. Each row gives the institution, the post, the posting date and the closing date** · 2026-12-10 -->
<!-- content: indeterminate · **`/konkursi/170` (200, 08:17:57 UTC) carries the column heads (institution, post, published, expires) and 0 rows; the host has no rules file (404)** · 2026-12-10 -->
<!-- witness: none — no competition was read · 2026-12-10 -->
<!-- route: browser · 20 · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 19:01Z: No terms page; the footer puts the site under Creative Commons BY-NC-ND 3.0 (RS): no commercial use, no derivative work. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**The list’s source**, a tab, 2026-12-10 at 19:18Z: the table of `/konkursi/170` is filled by `/get-applications` on the same host, and the page also loads a reCAPTCHA and an anti-bot script (`/TSPD/`). Our client does not ask for that address: the tab is the only route, and it stops if a challenge shows.

**What it is:** The Serbian government's human-resources service, which publishes civil-service competitions. In no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- The columns promise a posting date and a closing date on every row.
- The next measure is one real tab, without a sign-in.

## The tab of 2026-12-10

**The recipe.** Open `/konkursi/170`, read the rows, click «Следећи», and stop at the first page with no open row.
The order is by posting date: a long competition could sit lower, so say how many pages were read.
Some rows name the institution and no post.

**Ticket:** #2190 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
