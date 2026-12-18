# Board measurement — Jobaat, Djibouti (`jobaat.com/dj/`, Djibouti): a multi-country board whose Djibouti instance the country page had read as one advert of June 2025 — **`/dj/posts.xml` answers 404 «Page non trouvée» today, and the posts member of the declared Djibouti sitemap answers 503**; indeterminate for this country; no adapter yet

<!-- verified: 2026-12-18 -->

<!-- hosts: jobaat.com -->
<!-- script: none -->
<!-- countries: DJ -->
<!-- terms-read: none-found · https://jobaat.com/ · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-18 16:49:11 UTC: the declared advert sitemap `/dj/sitemaps/posts.xml` now answers 200 (368 B) after three 503 — and holds ONE address, `recrutement-imicc-6729.html`, `lastmod` 2025-06-19: served, but no live advert in it** · 2026-12-18 -->
<!-- content: indeterminate · **`https://jobaat.com/dj/posts.xml` 404 ×2 (10 774 B, md5 7e339a9e77a7 identical), «Page non trouvée»; the 2 913-byte rules file opens the path and declares 57 per-country sitemaps (`/za/sitemaps.xml`, `/dz/sitemaps.xml` …), among them `https://jobaat.com/dj/sitemaps.xml`. That declared index answers 200 ×2 (477 B, md5 5cfb96a67e00 identical) with four members — pages, categories, cities, posts — and `/dj/sitemaps/posts.xml` answered 503 (468 B) at 07:47 UTC. The country page had read the older `/dj/posts.xml` on 2026-09-04: 1 advert, the newest from 2025-06-18** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**No terms of use found**, 2026-12-10 at 19:01Z: In a tab, 118 links: none to terms of use.

**Found by the Djibouti search of #1369 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:46–07:47 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1369; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('jobaat.com', '/dj/posts.xml')   open, certain
GET https://jobaat.com/dj/posts.xml              404 ×2 «Page non trouvée»
GET https://jobaat.com/dj/sitemaps.xml           200 ×2 — four members
GET https://jobaat.com/dj/sitemaps/posts.xml     503
```

`countries: DJ` only — the instance this search concerns; the other countries'
sitemaps are declared and unread.
