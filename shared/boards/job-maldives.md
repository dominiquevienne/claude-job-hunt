# Board adapter — Job-Maldives.com (`www.job-maldives.com`, Maldives): the national board, a Blogger blog with one post per vacancy — shipped as `jobmaldives.py`, **the JSON summary feed its own page asks, newest first: 849 posts in the 30 days to 2026-12-08**, from an archive of 80 073 without expiry

<!-- verified: 2026-12-08 -->

<!-- hosts: www.job-maldives.com, www.blogger.com -->
<!-- script: jobmaldives.py -->
<!-- countries: MV -->
<!-- terms-read: personal-use · http://www.job-maldives.com/p/terms-and-conditions-for-job-maldivescom.html · 2026-12-10 -->
<!-- content: measured · **`jobmaldives.py list` read the summary feed on 2026-12-08 20:01:56–20:03:22 UTC: 85 pages, 849 posts published 2026-11-09 → 2026-12-08** — title, posted, address on all 849, employer on 842 before the «Opportunities at» form was read (848 after, on the same rows); no contact in any title · 2026-12-08 -->
<!-- witness: the feed's own `openSearch:totalResults` (80 073), printed, compared with nothing — the archive since the blog's first year, posts never expire; not a denominator · 2026-12-08 -->

**The Maldives' national board, after the public service MyCareer (`mycareer-mv.md`);
the pilot's order of 2026-12-08. Measured 2026-12-08 19:58–20:03 UTC; issue #1827.** The
data's address was read in the page before any tab; no tab was opened.

```
rules        www.job-maldives.com/robots.txt   200, 0 bytes — no rule written
             www.blogger.com/robots.txt        `*` refuses editing, comment and e-mail paths; /feeds/ open
the Atom     /feeds/posts/default (linked)     LOOPS: 302 → http://jobmaldives.blogspot.com/…, 301 → back
the summary  /feeds/posts/summary?alt=json-in-script&max-results=10&orderby=published&callback=…
                                               the page's own slider asks it: 200, 10 entries, totalResults
                                               80 073, `next` → www.blogger.com/feeds/<blog id>/posts/summary?
                                               …&start-index=11 — followed as written, never composed
an entry     title «<role(s)> Job Vacancy at <employer>», published, labels (department, «<employer>
             Jobs»), the post's address; the summary is EMPTY — no description, no contact
```

## The horizon

Posts never expire: «live» cannot be read. The run stops at the first post older than
`--days` (30 by default); the feed is ordered by publication. About 28 posts a day in the
30 days to 2026-12-08.

## What is never emitted

No post page is opened. A post naming several roles («Boat Mechanic, Waiter and Room
Attendant») is one record, its title as printed — not split.
