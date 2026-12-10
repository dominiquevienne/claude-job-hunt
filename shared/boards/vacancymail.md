# Board adapter — Vacancy Mail (`vacancymail.co.zw`, Zimbabwe): the list its own site renders, **126 open of 506 listed (2026-12-09)** — 380 past the closing date their own card states (#1913)

<!-- verified: 2026-12-09 -->

<!-- hosts: vacancymail.co.zw -->
<!-- script: vacancymail.py -->
<!-- countries: ZW -->
<!-- terms-read: personal-use · https://vacancymail.co.zw/terms_conditions_privacy/ · 2026-12-10 -->
<!-- content: measured · **506 distinct adverts over the 51 pages the pager names, 2026-12-09 09:38:39–09:40:19Z: 126 emitted, 380 past the closing date their card states (not emitted), 0 without one, 0 unreadable.** The list states no total. · 2026-12-09 -->
<!-- witness: the list's own pager (51 pages) · 2026-12-09 -->

**Named by the Zimbabwe page** («indéterminé — la racine n'a jamais été prise», 05.09.2026:
its sitemap answered 500). **Read 2026-12-09 by the declared client, `bin/fetch-body.py`:**
`/robots.txt` 200 (09:31:21Z), `/` 200 (09:31:22Z, 42 079 B), `/jobs/` 200 (09:37:19Z).

**The rules have no `User-agent` line:** seven `Disallow` (`/login/`, `/static/`,
`/register/`, `/candidate/`, `/employer_admin/`, `/admin/`, `/vacancy/apply/`). `_robots`
opens `/` and `/jobs/` and returns indeterminate on the written paths; the adapter requests
none of them. 2 s between requests are ours.

## Shipped 2026-12-09 — `vacancymail.py` (#1913)

**The route:** `/jobs/?page=N`, ten `a.job-listing` cards a page, up to the last page the
pager names. A card carries the title, a summary, the place, **«Expires 18 Dec 2026»**, the
type, the salary («TBA») and «Posted …». Footer items are read by their **icon**, never by
position, so a card without a place shifts no other field.

**The list keeps expired adverts: 380 of 506 on 2026-12-09.** The adapter reads each card's
closing date and never emits one past it; an advert closing today is emitted. The run names
both counts. Harare 83, Marondera 6, Mutare 6 the most frequent places among the open ones;
closing dates 2026-12-09 to 2027-12-11.

**The summary is scrubbed** of e-mail addresses and telephone numbers, declared in
`withheld_fields` (1 of 126 on 2026-12-09).
