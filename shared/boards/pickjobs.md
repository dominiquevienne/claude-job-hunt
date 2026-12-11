# Board adapter — PickJobs (`pick.jobs`, Croatia): a regional board (Croatia, Germany, Austria and more) EURES names for Croatia, read on its Croatian list through the XHR route its own pager calls — **412 pages walked of the 412 the list states, 4087 distinct ads**; the rules name `ClaudeBot` with `Allow: /`; adapter `pickjobs.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: pick.jobs -->
<!-- script: pickjobs.py -->
<!-- countries: HR -->
<!-- terms-read: no-clause · https://pick.jobs/me/info/pravne-napomene/uvjeti-i-odredbe · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1449): `/hr/poslovi` pages through `gotoFeedPage(n)`, which asks the same path with `?page=n&last_page=0` and an XHR header; the answer is JSON `{html, pagination, page, total_pages}`. `pickjobs.py list` (22:08–22:23 UTC): 5731 cards over 412 pages, 4087 distinct ad ids — 412 pages walked, the list states 412, equal. One promoted ad shows on every page and consecutive pages overlap by three cards; ids count once. Every card filled title, employer, category, place («…, Hrvatska») and the closing date («Otvoren do», 2026-12-17 to 2027-02-05). The Croatian job sitemap holds 5753 addresses at 22:07 UTC, more than the live list — printed, not compared. No contact on the card. Only the Croatian instance is exercised** · 2026-12-07 -->
<!-- witness: the pages walked against the `total_pages` the list returns, and the distinct ad ids read · 2026-12-07 -->
**Shipped 2026-12-07 for #1449.** Measured 22:06–22:23 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /hr/poslovi                            200 — 14 cards, a pager calling gotoFeedPage(n)
GET /hr/poslovi?page=2&last_page=0  (XHR)  200 JSON — page 2, total_pages 412
GET /sitemap/hr/job-posts.xml              200 — 5 753 <loc>
pickjobs.py list                           5731 cards over 412 of 412 pages — 4087 distinct
```

*What it never gives:* the other instances (`/rs/`, `/me/`, `/de/`, `/at/` …),
the ad page, contacts.

## Before the adapter — the country search that found it

**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('pick.jobs', '/')   open, certain
GET https://pick.jobs/                         200 ×2
GET https://pick.jobs/sitemap/hr/job-posts.xml 200 — 5 540 <url>
```

`countries: HR` only — the instance exercised; the other languages' sitemaps
are declared and unread.
