# Board adapter — Incruit (`job.incruit.com`, Korea): Korea's first online job portal (1998), served behind Cloudflare in **EUC-KR** — **read by keyword through its own search, «python»: 269 postings over 9 pages, the 10th empty; the search states no count**; `ClaudeBot` refused by name, `Claude-User` open; adapter `incruit.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: job.incruit.com, search.incruit.com -->
<!-- script: incruit.py -->
<!-- countries: KR -->
<!-- terms-read: no-clause · https://help.incruit.com/docs/terms.asp · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1474): the front's search form GETs `search.incruit.com`; the job results are `/list/search.asp?col=job&kw=K`, 30 rows a page by `startno`, `SortCd=reg` newest first, EUC-KR honoured. No total is stated anywhere on the page. `incruit.py list --keyword python` (23:10 UTC): 269 distinct postings over 9 pages, the 10th without posting — the walk stops there, at a page that brings nothing new, or at `--max-pages` (10), and says which. Every row filled title, employer, place, experience, education, contract type, categories, deadline as written. No contact on the row. Rules on `search.incruit.com` (499 B): `ClaudeBot` and five other AI agents `Disallow: /`, `Claude-User` not named, `*` open on `/list/`** · 2026-12-07 -->
<!-- witness: none stated — the pages walked and the distinct postings read, and why the walk stopped; a keyword's view, not the board · 2026-12-07 -->
**Shipped 2026-12-07 for #1474.** Measured 23:00–23:10 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET search.incruit.com/robots.txt                                 200 — ClaudeBot refused, * open
GET search.incruit.com/list/search.asp?col=job&kw=python          200 (euc-kr) — 30 rows, no count stated
incruit.py list --keyword python                                  269 distinct over 9 pages — page 10 without posting
```

*What it never gives:* the board whole, a count to compare, the posting
page, contacts.

## Before the adapter — the country search that found it

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('job.incruit.com', '/')   open, certain (ClaudeBot refused by name, Claude-User not)
GET https://job.incruit.com/              200 ×2 (EUC-KR)
```
