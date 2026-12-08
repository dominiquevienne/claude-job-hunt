# Board adapter — PunaJuaj (`www.punajuaj.com`, Albania): a national board — `punajuaj.py list`, **the whole list against its stated count: 664 = 664 on 23 pages — and most of it is old, so only the ads at most `--max-age` days old (60 by default) are emitted: 245; 419 older counted, never emitted**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.punajuaj.com, punajuaj.com -->
<!-- script: punajuaj.py -->
<!-- countries: AL -->
<!-- content: measured · **`punajuaj.py list` read `/` and `/page/2/…/page/23/` on 2026-12-08 23:39:26–23:43:51 UTC: 664 rows, 664 distinct ads, equal to «Showing 1–30 of 664 jobs»** — title on 664, employer 660, place 663, type 540, category 585; `posted` on 36 (2026-12-02…08), `posted_label` on 628 (349 «N years ago», 223 «N months ago», 56 «N weeks ago»); Tiranë 540, Durrës 44, Vlorë 23; contacts withheld on 2 · 2026-12-08 -->
<!-- content: measured · **with the window (`--max-age 60`, the default), 2026-12-08 23:51:24–23:54:42 UTC: 664 read = 664 stated; 245 emitted (114 «2 months ago», 39 «1 month ago», 56 «N weeks ago», 36 dated 2026-12-02…08); 419 older counted and never emitted — 70 «months» (3 and more), 349 «years»** · 2026-12-08 -->
<!-- witness: «Showing 1–30 of 664 jobs» on page 1, «661–664 of 664» on page 23 — 22 × 30 + 4 = 664, read equal · 2026-12-08 -->

**Second national board for Albania's second-adapter level, after `albaniajobs.py`; the
public service (`puna-gov-al.md`) serves our client a challenge. Measured 2026-12-08
23:33:34–23:43:51 UTC; issue #1853.**

```
rules        /robots.txt     `*` withholds /wp-admin/ only; / and /page/N/ open (certain);
                             no Crawl-delay — the pace is ours, 2 s
the list     /               «Jobs – PunaJuaj.com» (WordPress, theme noo-jobmonster):
                             30 `loadmore-item noo_job` cards a page, «Showing a–b of N jobs»
the pager    /page/2/ … /page/23/   the last holds 4
```

**The count is of the list, not of the open market**: the list keeps ads whose relative
date reads «6 years ago» — 572 of 664 were months or years old on the first run. The adapter
dates only what the card dates to the day (minutes, hours, days); «N weeks/months/years ago»
is kept verbatim as `posted_label`, never turned into a guessed date.

**The window** (`--max-age DAYS`, 60 by default; the pilot's decision of 2026-12-08, as
`jobmaldives.py` does with `--days`): the whole list is still walked and compared with the
stated count, but **only ads at most that old are emitted**; the older are counted by form
and printed — «older, counted and never emitted: 70 «months», 349 «years» — 419 in all» —
never emitted. A coarse form is aged at its **floor**: «N weeks» ≥ 7N days, «N months» ≥
30N, «N years» ≥ 365N. **At the edge**: «2 months ago» floors at exactly 60 and is emitted
by the default window, though its true age is 60 to 89 days (114 ads on the run); a
stricter reader passes `--max-age 59`. An ad the card does not date is emitted and counted
as undated.

**Not read**: the FEATURED carousel on page 1 (4 `nextajax-item` cards, outside the
counted list); the ad pages; logos; the bookmark and share tools (their nonces never
leave). Title and employer are scrubbed of contacts (2 rows on the run).
