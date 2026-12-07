# Board measurement — Emploi.nc (`emploi.nc`, New Caledonia): the government's online employment service («Service en ligne du Gouvernement»), a single-page application — **served, no offer in the HTML; the offers load from a script**; rules open; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: emploi.nc -->
<!-- script: none -->
<!-- countries: NC -->
<!-- content: measured · **`https://emploi.nc/` 200 ×2 (75 257 B, md5 a6691023b327 identical), «Emploi.nc», «Rechercher une offre», «Espace employeur», «Espace candidat», «Service en ligne du Gouvernement»; the offer list is built by `/assets/job-offer-*.js`, not served in the HTML. Rules 2 lines, open. The country page had it synchronised with BOOST and ODE** · 2026-12-07 -->
<!-- witness: none — the list is not in the HTML · 2026-12-07 -->
**Found by the New Caledonia search of #1381 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:35–08:38 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, each host's `Crawl-delay` honoured.** The
method is written on #1381; no composed host names. *A measurement, not an
adapter.*

```
_robots.allowed('emploi.nc', '/')   open, certain
GET https://emploi.nc/              200 ×2 — an application shell
```

The route an adapter would take is the application's own data call, which is
the next measure.
