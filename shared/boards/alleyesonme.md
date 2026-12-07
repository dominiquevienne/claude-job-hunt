# Board measurement — All eyes on me (`alleyesonme.jobs`, Luxembourg): the employer-branding board — **its Luxembourg front (`luxembourg.alleyesonme.jobs`, Webflow) is served, and the board it links to (`alleyesonme.jobs/en/jobs`) answers 429 «Vercel Security Checkpoint» ×2**, its job sitemap the same; nothing of the list was read; a challenge is consigned, never defeated (borne 2); no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: alleyesonme.jobs, luxembourg.alleyesonme.jobs -->
<!-- script: none -->
<!-- countries: LU -->
<!-- content: indeterminate · **`https://luxembourg.alleyesonme.jobs/en` 200 ×2 (40 713 B, md5 2c167023306f identical), a Webflow site titled «Work in Luxembourg: Jobs, Municipalities & Resources» whose «Find a job» links lead to `https://alleyesonme.jobs/en/jobs`; that page answers 429 ×2 (25 123 / 25 118 B, `server: Vercel`, «Vercel Security Checkpoint … Enable JavaScript to continue»). `alleyesonme.jobs/robots.txt` (215 B) opens `/` and refuses facet paths (`*/contractType/`, `*/employment/`, …); its declared `/sitemap.xml` is served (200, 349 B, three members: pages, jobs, companies) and `/jobs/sitemap.xml` answers the same 429 checkpoint. The Luxembourg front's rules file answers 200 with 0 bytes (`certain: False`)** · 2026-12-07 -->
<!-- witness: none read — a search engine reports «over 2,000 job offers already published»; reported, not measured · 2026-12-07 -->
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('luxembourg.alleyesonme.jobs', '/en')   open, certain False (empty rules file)
GET https://luxembourg.alleyesonme.jobs/en              200 ×2
GET https://alleyesonme.jobs/en/jobs                    429 ×2 «Vercel Security Checkpoint»
GET https://alleyesonme.jobs/sitemap.xml                200 — three members
GET https://alleyesonme.jobs/jobs/sitemap.xml           429 — the same checkpoint
```

The checkpoint answers the board and its job sitemap alike; the index above it is
served. A tab next — never a solver.
