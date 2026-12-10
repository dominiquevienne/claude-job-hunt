# Board adapter — Zaplata (`www.zaplata.bg`, Bulgaria): the second national generalist (since 2004), read on its 42 category lists, each against its own offerCount — **1 643 distinct adverts against the 1 642 of its advert sitemap**; `/search/` refused and never used; adapter `zaplata.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.zaplata.bg, zaplata.bg -->
<!-- script: zaplata.py -->
<!-- countries: BG -->
<!-- terms-read: no-clause · https://www.zaplata.bg/terms/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1483): the rules refuse `/search/` and `/printadvert/` to `*`; the category lists of `sitemaps/sitemap-categories.xml` (36 categories, 6 IT tags) are served whole, 20 cards a page, `?page=N`, each with its own `AggregateOffer.offerCount`. `zaplata.py list` (15:55–16:00 UTC): 42 lists over 158 pages, 1 643 distinct adverts; 41 lists yield exactly their own offerCount, `it` yields 43 of 70 (its `?page=4`, linked, answers 404 — named); the advert sitemap `sitemap-ads-1.xml` lists 1 642, 1 636 of them read. Cards carry title, employer, city, salary as written («от 1150 до 1250 € бруто»), age; no contact** · 2026-12-07 -->
<!-- witness: each list's own offerCount against what it yielded, and the advert sitemap (1 642) against the distinct adverts read (1 643, 1 636 in common) — 2026-12-07 16:00 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1483.** Measured 15:40–16:00 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
robots.txt                      `/search/`, `/printadvert/` refused to `*` — never asked
GET /sitemaps/sitemap-categories.xml   42 lists (36 categories, 6 IT tags)
GET /proizvodstvo/              200 — 20 cards, AggregateOffer offerCount 387, ?page=2 linked
GET /it/?page=4                 404 — linked by page 3, taken as the end and named
zaplata.py list                 42 lists, 158 pages, 1 643 distinct; it 43/70; sitemap 1 642, 1 636 in common
```

*What it never gives:* the search, the advert pages, contacts, the 27
adverts the `it` list states past its broken page 4 (most surface in the IT
tag lists: the total meets the sitemap).

## Before the adapter — the country search that found it

**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.zaplata.bg', '/')   open, certain
GET https://www.zaplata.bg/              200 ×2
```
