# Board measurement — ZRSZ, Iskanje dela (`www.ess.gov.si`, Slovenia): the public employment service's vacancy search, an Angular widget (`app-root`) loaded from `isk-pdm-www-prod-estoritve.apps.ess.gov.si` whose data lives behind a 3scale API gateway (`apigateway-prod-www-prod.apps.ess.gov.si`, routes `iskalnik-po-pdm/v1/delovno-mesto/…`) — **and the gateway answers 403 «Authentication parameters missing» to an anonymous client**; the page is served, the list is not read; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.ess.gov.si, isk-pdm-www-prod-estoritve.apps.ess.gov.si, apigateway-prod-www-prod.apps.ess.gov.si, www.poiscidelo.si -->
<!-- script: none -->
<!-- countries: SI -->
<!-- content: measured · **`/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/` 200 ×2 (53 281 B, md5 0b11f6a1dc51 identical), «Iskanje dela - Zavod Republike Slovenije za zaposlovanje»; no card in the markup — an `<app-root>` fed by `zrzs-iskalnik-po-prostih-delovnih-mestih.js` (read once, 05:51 UTC) whose routes are `ApiUrlPlaceholder3scale/iskalnik-po-pdm/v1/delovno-mesto/{prosta-delovna-mesta-filtri, podrobnosti-prosto-delovno-mesto, stevilo-prostih-delovnih-mest-slovenija, lokacije, drzave, nazivi-delovnih-mest, najbolj-iskani-poklici}` and whose gateway base is `https://apigateway-prod-www-prod.apps.ess.gov.si`; that gateway answers `/robots.txt` with 403, 33 B, «Authentication parameters missing». How the widget authenticates is not measured. `www.poiscidelo.si` (linked by the page as «Iskalci zaposlitve») is the eStoritve ZRSZ sign-in portal (200 ×2, 26 610 B), not a list. Rules of `www.ess.gov.si` (340 B) open the page and refuse `/*?id=*`** · 2026-12-07 -->
<!-- witness: none read — the widget declares a count route (`stevilo-prostih-delovnih-mest-slovenija`) behind the same gateway · 2026-12-07 -->
**Found by the Slovenia search of #1384 (a country never searched), measured
2026-12-07 05:50–05:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1384:
searches naming the public service and the private boards, and the public
service's own page listing the portals; no composed host names. *A measurement,
not an adapter.*

```
_robots.allowed('www.ess.gov.si', '/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/')  open, certain
GET https://www.ess.gov.si/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/   200 ×2
GET https://apigateway-prod-www-prod.apps.ess.gov.si/robots.txt                  403 «Authentication parameters missing»
```

**An authentication wall is neither a refusal of rules nor a closure.** Whether
the page's own widget reaches the gateway with a public key that the page
itself serves is the next measure — read, never guessed.
