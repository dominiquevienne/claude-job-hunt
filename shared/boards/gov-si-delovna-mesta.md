# Board adapter — GOV.SI, Delovna mesta (`www.gov.si`, Slovenia): the State administration's own vacancy collection (internal and public competitions, posts abroad, international organisations) — shipped as `govsi.py`, the page's own «in progress» filter read 100 a page, every row kept only on the status it prints (50 on 2026-12-08); no count stated

<!-- verified: 2026-12-08 -->

<!-- hosts: www.gov.si -->
<!-- script: govsi.py -->
<!-- countries: SI -->
<!-- terms-read: none-found · https://www.gov.si/ · 2026-12-12 -->
<!-- content: measured · **`govsi.py list` read `/zbirke/delovna-mesta/?status=ongoing&nrOfItems=100&start=0` on 2026-12-08 10:42:57–10:42:58Z: 50 rows, one page, all 50 printed «V teku» and emitted (49 twenty seconds earlier, by `bin/fetch-body.py`) — title, institution, publication date and deadline on all 50, notice type on 47; one row prints a publication date of 9. 12. 2026, the day after the read, emitted as printed. The form's own parameters: `status` = `*` / `ongoing` / `complete`, `nrOfItems` 20 / 50 / 100.** Earlier: **`/zbirke/delovna-mesta/` 200 ×2 (70 058 B, md5 931830ad9256 identical), «Delovna mesta | GOV.SI»; 20 vacancy links `/zbirke/delovna-mesta/<slug>/` on the page, pager `?start=0, 20, 40…`; filters by status (in progress / closed), type of notice (internal, public, abroad, international organisations, internal labour market), contract and institution. The 112-byte rules file refuses `/admin`, `/resources`, `/pomoc` and declares `Sitemap: https://www.gov.si/sitemap.xml`. No count stated** · 2026-12-07 -->
<!-- witness: none — the page states no count; the run prints rows read, kept on their printed status and dropped · 2026-12-08 -->
<!-- witness: none — the page states no count · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *Measured 2026-12-07; the adapter `govsi.py` followed on 2026-12-08 (#1432). It never opens an advert page, which names each competition's contact person.*

```
_robots.allowed('www.gov.si', '/zbirke/delovna-mesta/')   open, certain
GET https://www.gov.si/zbirke/delovna-mesta/              200 ×2 — 20 vacancies on page 1
```

*The list holds closed notices beside open ones*: an adapter filters on the
status the page itself prints, never on a date it infers.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. Nothing was found to quote; this is not a permission.
