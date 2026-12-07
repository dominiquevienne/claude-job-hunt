# Board measurement — Zaposlitev.info (`zaposlitev.info`, Slovenia): a WordPress job board running since 2013, **438 adverts `/delo/<slug>/` over the five job sitemaps its rules declare** (lastmod 2026-10-21 → 2026-12-04); `/wp-json/` refused; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: zaposlitev.info -->
<!-- script: none -->
<!-- countries: SI -->
<!-- content: measured · **`/` 200 ×2 (283 988 B, md5 b25e87372f5b identical), LiteSpeed, «Zaposlitev – Aktualna prosta delovna mesta», 40-odd `/delo/<slug>/` links on the front. The 456-byte rules file refuses PerplexityBot outright, opens `/` to `*`, refuses `/wp-json/`, `/?rest_route=`, `/zivljenjepis/` and `/baza-cv/` (the CV base), and declares `sitemap_index.xml` and `job-sitemap1.xml`; the index names `job-sitemap1…5.xml` — 101 + 100 + 100 + 100 + 38 = **439 `<url>`, 439 distinct, of which 438 `/delo/<slug>/`** and one the archive `/delo/`. No count stated** · 2026-12-07 -->
<!-- witness: none — the site states no count; 438 is the sitemaps', counted on `<url>` · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *A measurement,
not an adapter.*

```
_robots.allowed('zaposlitev.info', '/')   open, certain
GET https://zaposlitev.info/                         200 ×2
GET https://zaposlitev.info/job-sitemap{1..5}.xml    200 — 439 <url>
```

*Not measured:* whether a sitemap entry stays after its advert expires — the
lastmod span of six weeks says nothing about it either way.
