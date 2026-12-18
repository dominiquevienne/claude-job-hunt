# Board measurement — Eurofirms Spain (`jobs.eurofirms.com`): the staffing network's own job host, read through its offers sitemap and each advert's JobPosting

<!-- verified: 2026-12-18 -->

<!-- hosts: jobs.eurofirms.com -->
<!-- script: eurofirms.py -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.eurofirms.com/es/es/aviso-legal/ · 2026-12-12 -->
<!-- content: measured · **2026-12-18: `eurofirms.py discover` listed 1 356 distinct adverts from `sitemap_es-ES_offers.xml` (07:49:30Z); `search --since 2026-12-17 --limit 5` read 5 of 5 JobPosting, and the listing stated 1 373 resultados the same run (to 07:49:45Z).** · 2026-12-18 -->
<!-- witness: partial — the sitemap holds 1 356 distinct adverts and the search page states «1373 resultados» on the same minute, 17 apart; neither is copied as the board's size · 2026-12-18 -->

Opened under **#1025** (Spain's staffing networks). The network's other measurements — Adecco,
Randstad, Nortempo, and the corporate host — live in `agencias-es.md`.

## Why this host and not `www.eurofirms.com`

The corporate site, `www.eurofirms.es` and `www.eurofirms.com`, fails our client's TLS
verification. One read of the chain the server sends (`openssl s_client -showcerts`,
2026-12-18 07:38:45Z, verification untouched) showed it sends **only its own certificate**,
`CN=*.eurofirms.com`, without the «DigiCert Global G2 TLS RSA SHA256 2020 CA1» intermediate
that signs it: «Verify return code: 21». A browser fetches the missing link itself; our client
never does, and TLS verification is never weakened.

The offers are not there anyway. «Encuentra trabajo» leads to `jobs.eurofirms.com`, another
host whose chain is complete.

## The route, measured 2026-12-18

- `robots.txt` (07:39:15Z, 200, 64 B): `User-agent: *`, no `Disallow`, and
  `Sitemap: https://jobs.eurofirms.com/sitemap.xml`. No `Crawl-delay`; the adapter's 2 s are ours.
- `/sitemap.xml`: an index of 15 files, five per locale (`es-ES`, `ca-ES`, `pt-PT`): towns,
  functions, functions × provinces, functions × towns, offers. **Only `sitemap_es-ES_offers.xml`
  is read**: 1 356 `<loc>`, 1 356 distinct, all `/es/es/<town>/<slug>-<NNN>-<NNNNNN>`, each with
  its own `<lastmod>` (2026-12: 914, 2026-11: 437, older: 5), so `--since` filters before any
  advert is read. `ca-ES` is the same offers in Catalan. `pt-PT` is Portugal and is not exercised.
- The search page `/es/es/buscador-Ofertas-Empleo` states «N resultados»; `search` prints it
  beside the sitemap's count.

## The advert

`/es/es/<town>/<slug>-<id>`, ~105 KB, with a JSON-LD `JobPosting`: `title`, `description`,
`qualifications`, `datePosted`, `validThrough`, `hiringOrganization` («EUROFIRMS GROUP» — the
agency, never the client firm), `jobLocation.address` (town, province, `addressCountry: ES`),
`employmentType`, `workHours`, and `identifier.value`, which is **the same `NNN-NNNNNN` as the
address** (office, then number). The five read on 2026-12-18 were all `TEMPORARY`, posted
2026-12-17, closing 2027-01-01.

The description is never copied, only its length. No `tel:` and no e-mail address was found on
the advert read in full.

**One advert answered 404 to `fetch-body.py` at 07:39Z and 200 to the adapter at 07:49Z**
(`164-010872`). The adapter counts a 404 as gone and goes on; what caused that one was not
established.

## What the terms of use say

`personal-use`, read on the group's «Aviso legal» on 2026-12-12 (quoted in `agencias-es.md`):
«La PERSONA USUARIA únicamente tiene derecho a un uso privado de los mismos, sin ánimo de lucro».
No robot is named. One person reading for their own search, nothing published elsewhere, is a
private use.
