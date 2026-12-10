# Board adapter — MojPosao (`www.mojposao.ba`, Bosnia and Herzegovina): Alma Career's Bosnian board, read through the search route its own front calls with the header that names the portal — **413 jobs emitted, the API and the search page both state 413**; the job sitemap is an archive of 14182; adapter `mojposao.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.mojposao.ba, mojposao.ba, kolektiv.ba -->
<!-- script: mojposao.py -->
<!-- countries: BA -->
<!-- terms-read: personal-use · https://www.mojposao.ba/info/uslovi-koristenja · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1511): the Nuxt front calls `GET /api/proxy/jobs/search?page=N` with an `x-app` header naming the portal. Without the header the same route on `www.mojposao.ba` answered for the CROATIAN portal (`total: 1081`, 11 pages, 377 of them in Zagreb); with `x-app: mojposao.ba` it answered `total: 413`, `totalPages: 5`, Sarajevo first — the 413 the server-rendered `/pretraga-poslova` carries in its `__NUXT_DATA__` store. `mojposao.py list` sends the header, walks the 5 pages (100 jobs each, in groups by employer): 413 jobs, 413 distinct uuids, equal, and the page's own count 413 too (run 12:04 UTC); when the two counts part it exits 6. `?page=N` on the search page serves page one again. `sitemap-job-1.xml` lists 14182 addresses with lastmods back to 2025: an archive, not the live list. `ad` reads `/api/proxy/jobs/<uuid>` (no `JobPosting` on the page). Rules: `*` `Allow: /`, a few `?source=` tracking variants refused, `Crawl-delay: 1` honoured. `kolektiv.ba` still fails TLS (Hostname mismatch, 07:12 UTC)** · 2026-12-07 -->
<!-- witness: the API's `total` and the search page's own `totalItems`, printed side by side by `mojposao.py` — «413 emitted, the board states 413 — equal» and «the search page of www.mojposao.ba states 413 too» on 2026-12-07 12:04 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1511.** Measured 11:58–12:08 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://www.mojposao.ba/robots.txt          200, 563 B — Allow: / ; ?source=… variants refused ; Crawl-delay: 1
GET https://www.mojposao.ba/sitemap-job-1.xml   200 — 14 182 <loc>, lastmods 2025 → 2026-12: an archive
GET https://www.mojposao.ba/pretraga-poslova    200 — store: totalItems 413, totalPages 5, 100 jobs in 67 groups
GET …/pretraga-poslova?page=2                   200 — the same page one
GET …/api/proxy/jobs/search                     200 — total 1081, 11 pages, Zagreb first (no x-app: Croatia)
GET …/api/proxy/jobs/search   (x-app: mojposao.ba)   200 — total 413, 5 pages, Sarajevo first
mojposao.py list   413 job(s) over 5 API page(s); 413 distinct id(s) — equal; the search page states 413 too
```

*Observed, not concluded:* the Croatian answer the proxy gave without the
header is the Croatian portal's (#1446) — `mojposao.md` is not changed here,
and that portal is not exercised.

## Before the adapter — the country search that found it

**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.mojposao.ba', '/')   open, certain
GET https://www.mojposao.ba/              200 ×2
GET https://kolektiv.ba/                  SSL: Hostname mismatch ×2
```

Its Croatian sister's sitemaps were an archive, not a live count
(`mojposao.md`): the same is to be checked here before any sweep.
