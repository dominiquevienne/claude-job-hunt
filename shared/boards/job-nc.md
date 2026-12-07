# Board measurement — Job.nc (`job.nc`, New Caledonia): «Trouvez un emploi en Nouvelle Calédonie», the territory's private board — **10 offers per page on `/offres`, a pager to page 9**; rules open with `Crawl-delay: 10`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: job.nc -->
<!-- script: none -->
<!-- countries: NC -->
<!-- content: measured · **`https://job.nc/` 200 ×2 (49 476 B, md5 5b3d5c07c6c8 identical), nginx, «Job.nc – Trouvez un emploi en Nouvelle Calédonie». `https://job.nc/offres` 200 ×2 (46 245 B, md5 0d1bd5fba924 identical): 10 distinct `/offres/<slug>` links and a pager reaching `page=9`. Rules 90 lines (the page had counted 32 Allow, 36 Disallow), `/offres` open, `Crawl-delay: 10` honoured (reads 13 s apart)** · 2026-12-07 -->
<!-- witness: none — no total stated · 2026-12-07 -->
**Found by the New Caledonia search of #1381 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:35–08:38 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, each host's `Crawl-delay` honoured.** The
method is written on #1381; no composed host names. *A measurement, not an
adapter.*

```
_robots.allowed('job.nc', '/offres')   open, certain — Crawl-delay: 10
GET https://job.nc/offres              200 ×2 — 10 offers, pager to 9
```
