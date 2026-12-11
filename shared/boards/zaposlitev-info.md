# Board adapter — Zaposlitev.info (`zaposlitev.info`, Slovenia): a WordPress (WPJobBoard) job board running since 2013 — shipped as `zaposlitevinfo.py`, its own job list page by page (423 postings, 29 pages, 2026-12-08) read against the job sitemaps its rules declare (424)

<!-- verified: 2026-12-08 -->

<!-- hosts: zaposlitev.info -->
<!-- script: zaposlitevinfo.py -->
<!-- countries: SI -->
<!-- terms-read: no-clause · https://zaposlitev.info/pogoji-uporabe/ · 2026-12-10 -->
<!-- content: measured · **`zaposlitevinfo.py list` read 423 distinct postings over 29 pages of `/prosta-delovna-mesta/` (15 a page), 2026-12-08 10:20:38–10:21:47Z, every one with title, employer, place, type and category, 417 with the board's job number; the five job sitemaps listed 424 — 0 listed but not in the sitemaps, 1 in the sitemaps but not listed (`komercialist-vodja-nabave-m-z`, whose page still says `validThrough` 2026-12-12 — why the list omits it is not established). The sitemaps DROP expired adverts: 438 on 2026-12-07, 424 on 2026-12-08, and the oldest still listed (lastmod 2026-10-21) has `validThrough` 2026-12-20.** Earlier: **`/` 200 ×2 (283 988 B, md5 b25e87372f5b identical), LiteSpeed, «Zaposlitev – Aktualna prosta delovna mesta», 40-odd `/delo/<slug>/` links on the front. The 456-byte rules file refuses PerplexityBot outright, opens `/` to `*`, refuses `/wp-json/`, `/?rest_route=`, `/zivljenjepis/` and `/baza-cv/` (the CV base), and declares `sitemap_index.xml` and `job-sitemap1.xml`; the index names `job-sitemap1…5.xml` — 101 + 100 + 100 + 100 + 38 = **439 `<url>`, 439 distinct, of which 438 `/delo/<slug>/`** and one the archive `/delo/`. No count stated** · 2026-12-07 -->
<!-- witness: the declared job sitemaps — 424 `/delo/<slug>/` against the 423 the list shows, the difference printed by slug-set on every run; the site itself states no count · 2026-12-08 -->
<!-- witness: none — the site states no count; 438 is the sitemaps', counted on `<url>` · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *Measured 2026-12-07; the adapter `zaposlitevinfo.py` followed on 2026-12-08 (#1434): it walks the list, never `/wp-json/` (refused), never an advert page, and never emits the card's description excerpt — free text a poster may fill with a contact.*

```
_robots.allowed('zaposlitev.info', '/')   open, certain
GET https://zaposlitev.info/                         200 ×2
GET https://zaposlitev.info/job-sitemap{1..5}.xml    200 — 439 <url>
```

*Not measured:* whether a sitemap entry stays after its advert expires — the
lastmod span of six weeks says nothing about it either way.
