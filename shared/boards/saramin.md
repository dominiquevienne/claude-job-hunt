# Board adapter — Saramin (`www.saramin.co.kr`, Korea): one of the two largest Korean boards, read through its own keyword search — **readable by query, not whole**: «python» states 2 635, 40 a page, a run reads to its cap and names the rest; adapter `saramin.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.saramin.co.kr, saramin.co.kr -->
<!-- script: saramin.py -->
<!-- countries: KR -->
<!-- terms-read: personal-use · https://www.saramin.co.kr/zf_user/help/terms-of-service · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1472), READABLE BY QUERY, NOT WHOLE: no route gives the whole board with its own count — the two declared sitemaps hold salary, report and company pages and no posting; `/zf_user/jobs/list/domestic` serves 78 promoted postings (no witness) and loads its list by JavaScript; the search without a keyword states «총 0건». With a keyword, `/zf_user/search/recruit?searchword=…&recruitPage=N&recruitPageCount=40` states its own total — «총 2,635건» for `python` at 16:40 UTC. `saramin.py list --keyword python --max-pages 3` (16:55 UTC): 120 distinct postings read, 2 515 named as beyond the cap. Every run prints «a keyword's view of Saramin, not the board». Rules 2 849 B: `*` open on the search** · 2026-12-07 -->
<!-- witness: the search's own «총 N건» against the distinct postings read, the part beyond --max-pages named — 120 of 2 635 for `python` at 3 pages on 2026-12-07 16:55 UTC; never a count of the board · 2026-12-07 -->
**Shipped 2026-12-07 for #1472 — readable by query, not whole.** Measured
16:10–16:55 UTC by the declared client, the adapter itself, through `_gated`:

```
GET /sitemap.xml, /sitemapindex.xml        200 — salary, report, company pages; no posting
GET /zf_user/jobs/list/domestic            200, 2.3 MB — 78 promoted postings, the list by JavaScript
GET /zf_user/search/recruit (no keyword)   200 — 20 cards, «총 0건»
GET /zf_user/search/recruit?searchword=python&recruitPage=1&recruitPageCount=40   200 — «총 2,635건», 40 cards
saramin.py list --keyword python --max-pages 3   120 read of 2 635 — 2 515 beyond the cap, named
```

The board is too large to sweep (thousands of pages); the route is the one
used for the largest boards: a question at a time. *What it never gives:*
the board as a whole, the posting page, contacts. Pages weigh 2.4 MB and
answer slowly: one 60 s timeout on 2026-12-07, 90 s since.

## Before the adapter — the country search that found it

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.saramin.co.kr', '/zf_user/')   open, certain
GET https://www.saramin.co.kr/                      200 ×2 via /zf_user/
```
