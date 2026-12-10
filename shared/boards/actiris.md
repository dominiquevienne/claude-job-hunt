# Board adapter — Actiris (`www.actiris.brussels`, Belgium): the Brussels-Capital Region's public employment service — `actiris.py list`, **the newest offers page by page, through the call its own offers page makes**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.actiris.brussels -->
<!-- script: actiris.py -->
<!-- countries: BE -->
<!-- terms-read: no-clause · https://www.actiris.brussels/fr/citoyens/mentions-legales/ · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`actiris.py list` (default `--pages 5`) on 2026-12-09 06:26:36–06:26:45 UTC: 5 pages of 10, 50 distinct offers, all posted 2026-12-09, title, postcode, locality, contract, regime, offer type and dates filled on 50 of 50, employer on 0 of 50 (the answer sends the string «None»), against «total 28660»** — a declared sample; the stated total is printed, never the denominator · 2026-12-09 -->
<!-- witness: the site's `total` printed beside the pages read — never this run's denominator · 2026-12-09 -->

**Belgium's second public-service adapter, for the country's level 3. Measured 2026-12-09
06:23–06:26 UTC; issue #1876.** The address comes from search results on `actiris.brussels`;
nothing was composed.

**The rules:** `/robots.txt` answers 404, a certain absence of rules (06:23:13 UTC).

**The list** is not in the page: `/fr/citoyens/offres-d-emploi/` renders no offer, and its
bundle (`/scripts/actiris.bundle.js`) calls `POST /api/Offer/GetAllOffers` on the same host.
The body's default state is in the bundle — `pageOption {page, from: 0, pageSize: 10}`,
`offreFilter` with every filter empty, `localisation "Tout"`, `keywordSearchType "Partout"` —
and the only headers are `Content-Type` and `Accept-Language`; no token, no key. The page's
reCAPTCHA is called for form submission only, never for the list. The adapter sends that body
and changes only `page`; page 2 shared 0 of its 10 references with page 1.

**The answer** is `{"total": N, "offers": [...]}`, newest first. An offer carries reference,
French and Dutch titles, employer, company number, postcode, municipality, country, contract
type and label, working regime, duration, domain code, offer type, creation and modification
times. No contact field was seen; the record is an allow-list all the same, and the company
number is not in it. The detail URL is built the way the bundle builds it,
`/fr/citoyens/detail-offre-d-emploi/?reference=<ref>&type=<typeOffer>`; one was fetched at
06:27 UTC and served the same title.

**Exit codes:** 2 — page 1 failed or carried no `offers` list, after one re-read; 6 — a later
page failed, or an offer could not be read (the rest is printed).

**Pace:** 2 s between requests; the default run is 5 requests.
