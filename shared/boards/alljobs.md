# Board measurement — AllJobs (`www.alljobs.co.il`, Israel): the country's largest board — **«35,730 משרות באתר» stated**, and its current-jobs sitemaps list 35766 ids; but the search and advertisement pages answer the declared client with a Radware bot challenge, so no adapter is built (bound 2: a challenge is not worked around)

<!-- verified: 2026-12-07 -->

<!-- hosts: www.alljobs.co.il, alljobs.co.il -->
<!-- script: none -->
<!-- countries: IL -->
<!-- content: indeterminate · **2026-12-07 12:17–12:20 UTC (#1526): the rules (1 818 B) leave `*` open on `/`, `/Search/` and `/SearchResultsGuest.aspx`; the sitemap index (IIS) lists `JobsActual_PC_0…7.xml` — 7 × 5 000 + 766 = 35766 distinct `UploadSingle.aspx?JobID=<n>`, lastmods mostly 2026-12, against the 35,730 the root states (36 more, 0.1 %). But `SearchResultsGuest.aspx?page=1` and the advertisement `UploadSingle.aspx?JobID=5192561` both answered 200 with `server: rdwr` and the 118 266-byte «Radware Page — Verifying your browser before proceeding…» (`validate.perfdrive.com`), on one read each — the same size as the second root read of 07:24 UTC. The sitemaps carry only addresses: an adapter would emit ids without title or employer. Not worked around (bound 2); not declared closed (the owner's to declare)** · 2026-12-07 -->
<!-- witness: the page states «35,730 משרות באתר» · 2026-12-07 -->
**Measured for #1526, 2026-12-07 12:17–12:20 UTC — the adapter is not built.**

```
GET https://www.alljobs.co.il/robots.txt                     200, 1 818 B (IIS) — * open bar login, uploads, partner pages, the native API
GET https://www.alljobs.co.il/                               200 ×2 (IIS, 162 888 / 163 023 B)
GET https://www.alljobs.co.il/sitemap/sitemap.xml            200 (IIS) — Companies, JobsActual_Mobile_0…7, JobsActual_PC_0…7, search results
GET …/sitemap/JobsActual_PC_0.xml … _7.xml                   200 ×8 (IIS) — 35 766 distinct JobIDs
GET …/SearchResultsGuest.aspx?page=1&position=&type=&city=&region=   200, server: rdwr, 118 266 B — «Radware Page», a browser check
GET …/Search/UploadSingle.aspx?JobID=5192561                  200, server: rdwr, 118 266 B — the same check
```

**A challenge is a refusal at the transport, not a written one**: it is
recorded and not worked around (bound 2), and it does not make the host
«closed» — that is the owner's to declare. The sitemap count (35 766) and the
stated count (35,730) differ by 36, 0.1 %. *Not measured:* whether the
browser route (bound 0, the challenge seen from a real browser) passes, and
what the Mobile sitemaps add.

## The country search that found it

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
