# Board adapter — Tvinna (`www.tvinna.is`, Iceland): the creative-industries board («Skapandi störf á Íslandi»), WordPress, `Allow: /` — a list that never drops an ad (**1 695 over 57 pages, back to 2010-12-30**), read newest first inside a publication window: **2 ads in the 90-day window on 2026-12-07**; adapter `tvinna.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.tvinna.is, tvinna.is -->
<!-- script: tvinna.py -->
<!-- countries: IS -->
<!-- terms-read: none-found · https://www.tvinna.is/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1458): `/jobs/` and `/jobs/page/N/`, 30 cards a page, sorted newest first. Walked whole (17:45 UTC): 1 695 ads over 57 pages, dated 2010-12-30 to 2026-11-09, one posted in the last thirty days — an archive, no expiry carried. `tvinna.py list` (21:25 UTC, `--window-days 90` by default): 30 cards over 1 page, 2 ads posted on or after 2026-09-08, 28 older not emitted, the older pages not walked. Cards carry title, employer, job type, date; no contact. Rules: 22 bytes, `User-agent: *` / `Allow: /`** · 2026-12-07 -->
<!-- witness: none stated — the pages walked, the distinct ads inside the window, and the cutoff said; the archive beyond is named, not read · 2026-12-07 -->
**Shipped 2026-12-07 for #1458.** Measured 17:35–17:45 and 21:20–21:25 UTC
by the declared client, `bin/fetch-body.py` then the adapter itself, through
`_gated` (#1607):

```
GET /jobs/ … /jobs/page/57/        200 — 1 695 ads, 2010-12-30 to 2026-11-09, newest first
tvinna.py list                     30 cards over 1 page — 2 inside the 90-day window, 28 older
```

*What it never gives:* the archive beyond the window, an expiry (none is
carried — an ad inside the window may be filled), the ad page, contacts.
A zero inside the window is the board's state that day, said as such.

## Before the adapter — the country search that found it

**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.tvinna.is', '/')   open, certain
GET https://www.tvinna.is/              200 ×2
```
