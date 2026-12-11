# Board adapter — Optius (`www.optius.com`, Slovenia): the career portal launched in 2019 as the successor of mojazaposlitev.si — shipped as `optius.py`, its own paged list read against the total it states (1 050 on 2026-12-07)

<!-- verified: 2026-12-07 -->

<!-- hosts: www.optius.com -->
<!-- script: optius.py -->
<!-- countries: SI -->
<!-- terms-read: no-clause · https://www.optius.com/splosni-pogoji-uporabe/ · 2026-12-10 -->
<!-- content: measured · **`optius.py jobs` read 1 050 of the 1 050 the list states («Aktualna prosta delovna mesta: 1050»), 53 pages, 2026-12-07 23:30:27–23:34:49Z.** Earlier the same day: **`/` 200 ×2 (123 052 / 122 982 B, md5 95a13e9827eb / c061b06d8689), nginx, «Optius.com - Zaposlitev, prosta delovna mesta in kariera»; facets printed — «zaposlitev za nedoločen čas (609)», «za določen čas (348)», education levels (34, 212, 319, 615, 601, 303, 208 …). Rules 85 B, open, `Sitemap: https://www.optius.com/sitemap.xml` — an index of 17 members; `…/sitemap/Job/1` 200 (295 964 B) holds 1 000 `<url>` and `…/sitemap/Job/2` 19: **1 019 distinct adverts** `/iskalci/prosta-delovna-mesta/<slug>-<id>-<id>/`** · 2026-12-07 -->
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

## Shipped 2026-12-07 — `optius.py` (#1433)

**The route is the list, not the sitemap.** `/iskalci/prosta-delovna-mesta/` states «Aktualna prosta delovna mesta: 1050» and its own pager steps `?s=20`, `?s=40` … by twenty. Each row carries the title, a teaser, «Prijave do» (the deadline), «Kraj dela» (the place) and the employer by name, so 53 requests replace 1 050. The declared job sitemaps (`/sitemap.xml/sitemap/Job/1` and `/2`) held the same 1 050 `<loc>` that evening.

**Run against the live host, 2026-12-07 23:30:27–23:34:49Z: 53 pages, 1 050 distinct of the 1 050 stated**, every one with a title, an employer and a place; 986 with a deadline; 20 promoted (`is-exposed`), 0 repeated across pages, 0 unreadable.

**The rate.** The rules write no `Crawl-delay`, yet at 2 s a request the list answered **HTTP 429 on its 32nd page** (23:28Z, about 62 s in). The adapter keeps 5 s of its own, and waits a 429 out ONCE for the host's `Retry-After` (capped at 300 s, 60 s when absent) before stopping. At 5 s the full sweep met no 429.

**Contacts.** The teaser is free text: e-mail and telephone (8+ digits, dates kept) are withheld and declared; none on 1 050 that evening. `ad --url` reads the advert's JSON-LD JobPosting and counts its description instead of copying it.

