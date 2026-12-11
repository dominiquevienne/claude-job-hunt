# Board adapter — ZRSZ, Iskanje dela (`www.ess.gov.si`, Slovenia): the public employment service's vacancy search — shipped as `zrsz.py`, **the widget's own search with the gateway key the page sends every visitor (owner's decision 2026-12-08, Q23), 3 275 of the 3 275 stated on 2026-12-08, the count route's 3 248 in Slovenia equal to the list's facet**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.ess.gov.si, isk-pdm-www-prod-estoritve.apps.ess.gov.si, apigateway-prod-www-prod.apps.ess.gov.si, www.poiscidelo.si -->
<!-- script: zrsz.py -->
<!-- countries: SI -->
<!-- terms-read: forbids-automation · https://www.ess.gov.si/splosni-pogoji/ · 2026-12-10 -->
<!-- content: measured · **`zrsz.py list`, 2026-12-08 11:13:23–11:14:33 UTC: 34 pages of 100 from `POST …/prosta-delovna-mesta-filtri`, 3 275 distinct vacancies against the 3 275 the list states (53 repeats met — the list moved under the walk), 27 of them EURES relays abroad** · 2026-12-08 -->
<!-- content: measured · (2026-12-07, before the adapter) **`/iskalci-zaposlitve/iskanje-zaposlitve/iskanje-dela/` 200 ×2 (53 281 B, md5 0b11f6a1dc51 identical), «Iskanje dela - Zavod Republike Slovenije za zaposlovanje»; no card in the markup — an `<app-root>` fed by `zrzs-iskalnik-po-prostih-delovnih-mestih.js` (read once, 05:51 UTC) whose routes are `ApiUrlPlaceholder3scale/iskalnik-po-pdm/v1/delovno-mesto/{prosta-delovna-mesta-filtri, podrobnosti-prosto-delovno-mesto, stevilo-prostih-delovnih-mest-slovenija, lokacije, drzave, nazivi-delovnih-mest, najbolj-iskani-poklici}` and whose gateway base is `https://apigateway-prod-www-prod.apps.ess.gov.si`; that gateway answers `/robots.txt` with 403, 33 B, «Authentication parameters missing». How the widget authenticates is not measured. `www.poiscidelo.si` (linked by the page as «Iskalci zaposlitve») is the eStoritve ZRSZ sign-in portal (200 ×2, 26 610 B), not a list. Rules of `www.ess.gov.si` (340 B) open the page and refuse `/*?id=*`** · 2026-12-07 -->
<!-- witness: the count route `stevilo-prostih-delovnih-mest-slovenija` states 3 248 vacancies in Slovenia, equal to the list's own `SI` facet (3 248); the list states 3 275 in all, 3 275 read · 2026-12-08 -->
<!-- witness: none read — the widget declares a count route (`stevilo-prostih-delovnih-mest-slovenija`) behind the same gateway · 2026-12-07 -->
<!-- terms: forbids-automation · «Splošni pogoji» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Splošni pogoji»:

> «Prepovedana je uporaba avtomatskih posegov, poizvedb ali drugih robotov, ki avtomatsko pridobivajo podatke s spletnih strani Zavoda, iz spletnih aplikacij, portalov ali programov Zavoda ali na drugačen način avtomatsko posegajo v spletne strani, aplikacije, portale ali programe ali komunicirajo z njimi.»

In English: automated operations, queries or other robots that automatically obtain data from the Employment Service's web pages, web applications, portals or programs, or otherwise act on them or communicate with them automatically, are forbidden.

<https://www.ess.gov.si/splosni-pogoji/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The text covers the Employment Service's applications and portals as well as its web pages, so the gateway this adapter asks
is inside it. The next sentence forbids meta-search, except through general search engines.

**Off by default.** Until the user writes `boards.ess-gov-si.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `zrsz.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## The adapter, 2026-12-08 (#1431) — the owner's decision on the key

**Decision of the owner, 2026-12-08, word for word (Q23): «construit pour la 23».**
The search page loads the widget bundle
`isk-pdm-www-prod-estoritve.apps.ess.gov.si/zrzs-iskalnik-po-prostih-delovnih-mestih.js`,
which carries the gateway address and a 3scale `user_key` in plain text; its HTTP
interceptor adds that key as a query parameter to every gateway call, from every
visitor's browser, without login. `zrsz.py` sends it **the way the page does, and
only under these terms**:

- the key is **read again from the bundle the page serves, on every run** — the
  page names the bundle, the bundle names the gateway and the key;
- it is **never written into the repository, never printed, never put in a record
  or a message** (every message the script writes is scrubbed of it, and the test
  asserts it);
- it is sent **to the gateway only**, never to the page or the bundle host;
- if the bundle stops carrying a key, the run stops: no stored key, no fallback.

The decision covers ZRSZ alone (the Nortempo question, Q17, is a separate one).

```
list     POST /iskalnik-po-pdm/v1/delovno-mesto/prosta-delovna-mesta-filtri
         body as the widget builds it: every filter empty, stran 1…, stZadetkov 100,
         urejevalniPojem 0 (the page's default sort), vrniFiltre true
count    GET  /iskalnik-po-pdm/v1/delovno-mesto/stevilo-prostih-delovnih-mest-slovenija
address  …/iskanje-dela/#/pdm/<id> — the widget's own side panel; no detail call is made
```

**Run of 2026-12-08 11:13:23–11:14:33 UTC**: 3 275 distinct read = 3 275 stated by
the list; the count route's 3 248 = the list's Slovenia facet; 27 EURES relays
(Austria 21, Poland 2, Norway 2, the Netherlands 1, Switzerland 1, by the list's
facet at 11:12). No detail was opened: it carries the way to apply, with its contact.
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
