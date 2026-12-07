# Board measurement — AllJobs (`www.alljobs.co.il`, Israel): the country's largest board — served, **«35,730 משרות באתר» stated**; rules open, a sitemap declared; a Radware front answers the second read with a smaller page (162 806 → 118 266 B); no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.alljobs.co.il, alljobs.co.il -->
<!-- script: none -->
<!-- countries: IL -->
<!-- content: measured · **`/` 200 ×2 — 162 806 B (`server: Microsoft-IIS/10.0`) then 118 266 B (`server: rdwr`, Radware), md5 8866f35400f4 / 6990ebe7fb8e; «אתר הדרושים הגדול בישראל … :AllJobs»; the page states «35,730 משרות באתר». Rules 1 818 B, `*` open on `/`, `Sitemap: https://www.alljobs.co.il/sitemap/sitemap.xml`** · 2026-12-07 -->
<!-- witness: the page states «35,730 משרות באתר» · 2026-12-07 -->
**Found by the Israel search of #1374 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:24–07:26 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1374; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.alljobs.co.il', '/')   open, certain
GET https://www.alljobs.co.il/              200 ×2 — «35,730 משרות»
```

*Observed without concluding:* the two reads came from two different servers
(IIS, then Radware) with different bodies; what the smaller one omits is
unmeasured.
