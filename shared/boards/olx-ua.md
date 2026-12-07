# Board measurement — OLX Робота (`www.olx.ua`, Ukraine): the classifieds' jobs category, served whole (3.5 MB) — **«Ми знайшли понад 1 000 оголошень»**, a floor as on `olx-pl.md`, not a count; per-category counts printed; rules open on `/uk/rabota/`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.olx.ua, olx.ua -->
<!-- script: none -->
<!-- countries: UA -->
<!-- content: measured · **`https://www.olx.ua/uk/rabota/` 200 ×2 (3 496 792 B, md5 b6a0b9b0eb61 / b423f0c3bd64), nginx; the page states «Ми знайшли понад 1 000 оголошень» (a floor) and prints category counts (Початок кар'єри / Студенти 422, Робота за кордоном 288 …). Rules 931 B, `*` open on the path, refusing `*/ajax/`, `*/account/`, `*/chat/` and others; `Sitemap: https://www.olx.ua/sitemap.xml`** · 2026-12-07 -->
<!-- witness: the floor «понад 1 000» — a floor, as on `olx-pl.md`, and the category counts · 2026-12-07 -->
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.olx.ua', '/uk/rabota/')   open, certain
GET https://www.olx.ua/uk/rabota/              200 ×2 — «понад 1 000 оголошень»
```
