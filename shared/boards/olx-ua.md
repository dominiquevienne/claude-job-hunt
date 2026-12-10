# Board adapter — OLX Робота (`www.olx.ua`, Ukraine): the classifieds' jobs category, read on the offers API its pages call — **it states 46 533 and pages no query past 1 000; partitioned by region then child category, 44 530 distinct read on 2026-12-07, the 2 003 short named by cause**; poster and contacts never emitted; adapter `olx_ua.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.olx.ua, olx.ua -->
<!-- script: olx_ua.py -->
<!-- countries: UA -->
<!-- terms-read: competing-use · https://help.olx.ua/olxuahelp/s/article/%D0%BF%D1%80%D0%B0%D0%B2%D0%B8%D0%BB%D0%B0-%D1%81%D0%B5%D1%80%D0%B2%D1%96%D1%81%D1%83-olxua-V1 · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1493): `/api/v1/offers/?category_id=6` answers JSON, 50 a call, with `visible_total_count` (46 533 at 23:31 UTC) and `total_elements: 1000`, the most one query pages. The page says only «понад 1 000». Facets on request: the 24 region facets sum to the stated total exactly; a region above the cap is split by its direct child categories (`category_without_exclusions`, by URL depth), recursively. `olx_ua.py list`, 23:31–23:55 UTC, 1 467 calls: 44 530 distinct against 46 533 — 2 003 short: three leaves above the cap read to 1 000 each (Kyiv › Продавець 2 103, Kyiv › Виробництво › Інше 1 425, Dnipro › Служба в Силах оборони 1 554) and 20 offers filed above every child category. Employer (`user.company_name`) on 9 814; 2 company names were digits only, one a phone — a phone-shaped run is cut. Never emitted: `user.name`, `contact`, `description`, `map`, photos. A 5xx is retried twice (one 500 at offset 900 ended a first run); a slice that still fails is named and the run exits partial. Rules (931 B) refuse six `/api/v1/` sub-paths, not `/api/v1/offers/`; facet limit above 100 → HTTP 400** · 2026-12-07 -->
<!-- witness: the stated `visible_total_count` against the distinct offers read, the shortfall named by cause (capped leaves, offers above the children, unread slices) · 2026-12-07 -->

**Terms of use**, read on 2026-12-10: «Заборонена будь-яка агрегація, обробка даних та іншої інформації, яка доступна на Веб-сайті, з метою її подальшої передачі третім особам на інших сайтах і за межами Інтернету.» Aggregating is forbidden for passing the data on to third parties. This plugin passes nothing on: one person reads the adverts for their own search. Read in a tab.

**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.olx.ua', '/uk/rabota/')   open, certain
GET https://www.olx.ua/uk/rabota/              200 ×2 — «понад 1 000 оголошень»
```
