# Board adapter — Angajat.md («angajat.md», Moldova): the National Employment Agency's portal — **a Vue shell whose own bundle names its API host, «api.angajat.md», and the search its list calls: 9 347 active offers read = the 9 347 it states**, 7 125 of them relayed from Rabota.md and Cariere.gov.md; no contact emitted; adapter `angajat_md.py`

<!-- verified: 2026-12-08 -->

<!-- hosts: angajat.md, www.angajat.md, api.angajat.md -->
<!-- script: angajat_md.py -->
<!-- countries: MD -->
<!-- terms-read: competing-use · https://angajat.md/terms · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1498): `POST https://api.angajat.md/Search/GetJobOffers` — the route the public `jobOffers` chunk calls, its host named by the app's own `constants.json` — with the page's own status filter, `pageFrom` a record offset, 100 per request. `angajat_md.py list` (09:37–09:41 UTC): 94 requests, 9 347 distinct offers, the search's `rowCount` 9 347 — equal; 19 834 posts over them; 7 125 relayed from another system (Rabota.md 6 713, Cariere.gov.md 412), their own `jobOfferLink` emitted as given, and the 6 713 Rabota.md relays carry `duplicate_of: rabotamd:<n>` — the id `rabotamd.py` (#1500) keys them on. Pay bounds on 5 451, kind as the front classifies it (fixed 5 438, negotiable 3 908, by agreement 1). Contacts (`companyEmail`, `companyPhone`, `email`, `companyWebsite`) and both description texts are never emitted. `api.angajat.md/robots.txt` 404 — no rules, certain** · 2026-12-08 -->
<!-- content: measured · **`https://angajat.md/` 200 ×2 (7 059 B, md5 996d95213aee identical), nginx, title «app», «We're sorry but app doesn't work properly without JavaScript enabled»; `/robots.txt` answers the same 7 059-byte shell — `_robots.allowed` → open, `certain: False` (state `unrecognised`)** · 2026-12-07 -->
<!-- witness: the search's own `rowCount` against the distinct offer ids read — 9 347 = 9 347 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

**Terms of use**, read on 2026-12-10: 4.7: «sunteți de acord să nu folosiți niciun program, aplicație sau orice alt mijloc de accesare automată a site-ului, în vederea spamming-ului, flood-ului, furtului de date, modificării sau alterării website-ului». The ban is tied to spam, flooding, data theft and altering the site. 6.5.8: «Site-ul se va utiliza doar în interes personal și non-comercial»: one person's own search is that use. This reading can be disputed; the site stays on with the clause quoted. Read in a tab.

**Shipped 2026-12-08 for #1498.** Measured 09:34–09:41 UTC by the declared
client, `bin/fetch-body.py` for the shell and the bundle, then the adapter
itself, through `_gated` (#1607):

```
GET  https://angajat.md/js/app.58c4b2f5.js        constants.json: APP_API_DOMAIN https://api.angajat.md
GET  https://angajat.md/js/jobOffers.2497c61a.js  SearchApi.GetJobOffers = POST /Search/GetJobOffers
GET  https://api.angajat.md/robots.txt            404 — absent, certain
POST /Search/GetJobOffers  {pageFrom, pageSize, elasticFilters:[status=1]}
                           pageFrom:1 starts at the 2nd record — an offset
                           firstRowOnPage/lastRowOnPage/pageCount describe pages, not read
angajat_md.py list         94 × 100 → 9 347 distinct = rowCount 9 347
```

**Not read on purpose**: the offer page (`/jobPosition/<id>`, an application
route) and every relayed `jobOfferLink` — the list carries what the record needs.
**The overlap with Rabota.md is declared, not left to the reader.** Rabota.md
(`rabota-md.md`) has its own adapter, `rabotamd.py` (#1500, PR #1692), and
supplies 6 713 of these 9 347 offers: **a user who switches both on meets those
6 713 twice.** Each Rabota.md relay links `rabota.md/ro/locuri-de-munca/<slug>/<n>`,
and `rabotamd.py` keys its ledger on that `<n>` — so the record carries
`duplicate_of: rabotamd:<n>` (6 713 of 6 713 matched on 2026-12-08), the field
job-scan reads before scoring (`skills/job-scan/SKILL.md`, «Cross-board
duplicates: read `duplicate_of` first»). The 412 Cariere.gov.md relays carry
none: that board has no adapter.

*History — the measurement of 2026-12-07, before the route was read:*

**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('angajat.md', '/')   open, certain False (the rules path serves the app)
GET https://angajat.md/              200 ×2 — an application shell
```
