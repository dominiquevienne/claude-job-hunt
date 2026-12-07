# Board measurement — GOV.SI, Delovna mesta (`www.gov.si`, Slovenia): the State administration's own vacancy collection (internal and public competitions, posts abroad, international organisations), server-rendered, 20 a page through `?start=N`, a status filter «V teku / Zaključeno»; no count stated; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.gov.si -->
<!-- script: none -->
<!-- countries: SI -->
<!-- content: measured · **`/zbirke/delovna-mesta/` 200 ×2 (70 058 B, md5 931830ad9256 identical), «Delovna mesta | GOV.SI»; 20 vacancy links `/zbirke/delovna-mesta/<slug>/` on the page, pager `?start=0, 20, 40…`; filters by status (in progress / closed), type of notice (internal, public, abroad, international organisations, internal labour market), contract and institution. The 112-byte rules file refuses `/admin`, `/resources`, `/pomoc` and declares `Sitemap: https://www.gov.si/sitemap.xml`. No count stated** · 2026-12-07 -->
<!-- witness: none — the page states no count · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *A measurement,
not an adapter.*

```
_robots.allowed('www.gov.si', '/zbirke/delovna-mesta/')   open, certain
GET https://www.gov.si/zbirke/delovna-mesta/              200 ×2 — 20 vacancies on page 1
```

*The list holds closed notices beside open ones*: an adapter filters on the
status the page itself prints, never on a date it infers.
