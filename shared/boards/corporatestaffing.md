# Board adapter — Corporate Staffing (`www.corporatestaffing.co.ke`, Kenya): a recruitment agency's board, its own adverts and its clients' — **199 open adverts emitted from the last 30 days, 450 past their deadline**; adapter `corporatestaffing.py` (#2611)

<!-- verified: 2026-12-20 -->

<!-- hosts: www.corporatestaffing.co.ke -->
<!-- script: corporatestaffing.py -->
<!-- countries: KE -->
<!-- terms-read: none-found · https://www.corporatestaffing.co.ke/privacy-policy/ · 2026-12-20 -->
<!-- content: measured · **`corporatestaffing.py list` (30 days), 2026-12-20 16:55:26–17:12:14Z, under Claude-User — 199 emitted, 450 past their deadline, 2 answering 404 and 410 while still listed, 68 cards older than 2026-11-20 not read; 18 list pages.** Posted 2026-11-20 to 2026-12-18, closing 2026-12-20 to 2027-04-23; 198 with a salary line, 30 naming the employer the agency recruits for. That run exited 6 on the two gone adverts; they are counted as gone since, and the run is no longer partial on them · 2026-12-20 -->
<!-- witness: each card's `<time class="entry-date published">` on the list, against the «Deadline» of its advert · 2026-12-20 -->
<!-- route: http · 199 · 2026-12-20 -->

**What it is:** Corporate Staffing Services is a Kenyan recruitment agency. Its site publishes adverts, its own and its
clients', about twenty a day. A search named it on 2026-12-20, while Kenya had seven adapters. Issue #2611.

## The rules, the terms and the name we send

`robots.txt` (200, 817 B, 2026-12-20 16:36:14Z) is `User-agent: *` / `Disallow:` (empty), so nothing is refused. The
request goes out under **Claude-User**. `/` links a privacy policy and no terms of use. The policy (read 16:36:24Z) has no
clause on automated access, copying or AI, so: `none-found`.

## The route

`/jobs/` shows about 40 `<article>` cards per page, newest first. Each card has its advert's address (`/job/<slug>/`) and
its publication time. The page's head writes `<link rel="next">`, and the pager reaches page 50, years back. The adapter
follows `rel=next` and stops at the first page whose newest card is older than `--days` (**30** by default; about 18
pages, roughly 700 adverts, 17 minutes at 1.5 s). An advert older than that is closed.

**Each advert in the window** is read for its header block: «Job Title», «Date Posted», «Job Type», «Job Level», «Employer»
(the agency), «Industry», «Salary», «Location» and «Deadline» (dd/mm/yyyy). The id comes from the page's
`<body class="… postid-N">`. **Only some adverts carry a JSON-LD `JobPosting`**: on the first run, 146 records came from it
and 505 adverts that lacked it were wrongly counted as unreadable, which is why the header block is the source. When there
is one, its `hiringOrganization.sameAs`, if it is a name and not an address, is the employer the agency recruits for.

**The record:** id, title, employer (when named), agency, place, sector, contract, level, salary as written, posting date,
deadline, and the advert's address. The description is never read into it: it carries the application address. An advert
past its deadline is set aside and counted. An advert the list still shows but that answers 404 or 410 is counted as gone.
An advert with no post id or no title makes the run partial.
