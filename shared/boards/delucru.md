# Board measurement — Delucru.md («www.delucru.md», Moldova): a national generalist — served, **«14 436 Locuri de muncă» stated**, per-category counts printed; **its rules refuse every query string (`Disallow: /*?*`, `/*?page*`)**, so a walk must use path-shaped pages only; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.delucru.md, delucru.md -->
<!-- script: none -->
<!-- countries: MD -->
<!-- content: measured · **`/` 200 ×2 (494 609 / 494 650 B, md5 c5031b479ae5 / 161e6a10ae0f), nginx, «Lucru în Chișinău – Locuri de muncă noi, actualizate zilnic»; the front states «14 436 Locuri de muncă» and category counts («Achiziții / Import / Export 104 joburi» …). Rules 617 B: `*` open on `/`, refusing `/*?search*`, `/*?page*`, `/*?*`, `/*fbclid*` (the country page had read `/ru/` and `/en/` refused too)** · 2026-12-07 -->
<!-- witness: the front states «14 436 Locuri de muncă» · 2026-12-07 -->
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.delucru.md', '/')   open, certain
GET https://www.delucru.md/              200 ×2 — «14 436 Locuri de muncă»
```

The refusal of `?page` is written: pagination by query string is closed to us.
