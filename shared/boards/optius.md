# Board measurement — Optius (`www.optius.com`, Slovenia): the career portal launched in 2019 as the successor of mojazaposlitev.si — server-rendered, facet counts printed, **1 019 adverts in the job sitemap its rules declare**, `/iskalci/prosta-delovna-mesta/<slug>-<id>-<id>/`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.optius.com -->
<!-- script: none -->
<!-- countries: SI -->
<!-- content: measured · **`/` 200 ×2 (123 052 / 122 982 B, md5 95a13e9827eb / c061b06d8689), nginx, «Optius.com - Zaposlitev, prosta delovna mesta in kariera»; facets printed — «zaposlitev za nedoločen čas (609)», «za določen čas (348)», education levels (34, 212, 319, 615, 601, 303, 208 …). Rules 85 B, open, `Sitemap: https://www.optius.com/sitemap.xml` — an index of 17 members; `…/sitemap/Job/1` 200 (295 964 B) holds 1 000 `<url>` and `…/sitemap/Job/2` 19: **1 019 distinct adverts** `/iskalci/prosta-delovna-mesta/<slug>-<id>-<id>/`** · 2026-12-07 -->
<!-- witness: the facet counts on the root — 609 + 348 = 957 on two contract facets, which need not partition the list; 1 019 is the sitemap's, counted on `<url>` · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *A measurement,
not an adapter.*

```
_robots.allowed('www.optius.com', '/')   open, certain
GET https://www.optius.com/              200 ×2
GET https://www.optius.com/sitemap.xml/sitemap/Job/{1,2}   200 — 1 000 + 19 <url>
```
