# Board adapter — Umana (`www.umana.it`, Italy): the agency's offers — shipped as `umana.py`, **the jobs sitemap the rules declare (1 149 addresses on 2026-12-08), then each server-rendered advert**

<!-- verified: 2026-10-06 -->

<!-- hosts: www.umana.it, umana.it -->
<!-- script: umana.py -->
<!-- countries: IT -->
<!-- terms-read: forbids-automation · https://www.umana.it/condizioni-d-uso-del-sito/ · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `jobs-sitemap.xml` lists 1 149 advert addresses; `umana.py search --since 2026-12-07` read 79 of the 79 with that lastmod, every field filled, 01:03:49–01:06:33Z.** Earlier: read 2026-10-06 — the root answers 200 with 126 528 B and 6 415 characters of text outside any script, so it is served and not a shell; but of its 171 `href` NOT ONE sits under a vacancy path, the top segments being `per-le-imprese` and `per-le-persone`, so the enumerator of this board is elsewhere and remains to be found · 2026-10-06 -->
<!-- witness: none measured — no board-stated total was read, and the absence of advert links is a statement about the ROOT and never about what the board publishes · 2026-10-06 -->
<!-- terms: forbids-automation · «Condizioni d’uso del sito» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Condizioni d’uso del sito»:

> «È altresì vietato il trasferimento, la copia, la riproduzione, la trasformazione, la pubblicazione, la distribuzione, la memorizzazione o l’estrazione con qualsiasi mezzo, anche automatico, lo sfruttamento economico di parte o di tutto il contenuto di questo Sito senza l’espresso consenso scritto di Umana.»

In English: it is also forbidden to transfer, copy, reproduce, transform, publish, distribute, store or extract by any means, automatic ones included, or to exploit economically, part or all of the content of this site without the express written consent of Umana.

<https://www.umana.it/condizioni-d-uso-del-sito/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The same text also forbids building a database that reproduces substantial parts of the site.

**Off by default.** Until the user writes `boards.umana.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `umana.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Measured 2026-10-06 — the root is served, and it is not the list


Opened under **#949**, tranche 3 — the Italian staffing agencies, the ATS and the
sector board. *The owner opened the campaign by tranches on 2026-10-06, verbatim
« oui, ouvre #949 par tranches, commence par l'Italie ».*

**The guard was taken on EVERY host form separately, in a turn DISTINCT from the
retrieval, because `robots.txt` binds a HOST and not a brand.** Eleven forms were
guarded across this tranche; nine answered `state: read` and two `unrecognised`,
all open, **and not one carries a `Crawl-delay`** — so the pace is ours, and an
absent delay is not an absence of rate limiting. *Retrieval through
`bin/fetch-body.py` under the declared identity, provenance written beside each
body.* No contact value is reproduced anywhere below; counts only.

```
www.umana.it/        200   126 528 B   md5 93d0c0536031
texte hors <script>/<style>        6 415 caracteres       -> servi
href                               171
  per-le-imprese 9 · per-le-persone 9 · chi-siamo 2 · impegno 2   <- aucune annonce
application/ld+json   1       @graph   1
```

**«ZERO ADVERT LINK» IS NOT «ZERO CONTENT», AND THIS CARD REFUSES THAT STEP.**
*A page can carry its list in `data-page` (Inertia), in `__NEXT_DATA__`, in
`self.__next_f`, behind `__doPostBack` with the identity in hidden fields, or in a
JSON inside a `<script>` — **none of those signatures is present here**, which
narrows it without answering it.* **So what is recorded is that the ROOT does not
enumerate, and the enumerator is unfound** — a search form, an XHR, or a sitemap
this reading did not look for.

> **A board whose root does not list is indistinguishable, from here, from a board
> with nothing to list.** *The discriminant is a second path, and it was not taken.*

## What is NOT established

Everything about the vacancies: **none was seen.** No count, no shape, no contact
question. The next measurement is the one that finds the enumerator, and it is a
measurement DUE and not a renouncement.

## Shipped 2026-12-08 — `umana.py` (#1081)

**The enumerator the 2026-10-06 measurement was missing is the sitemap the rules declare.** The offers page, `/per-le-persone/offerte-di-lavoro/`, carries ten offers in a slider (links to a third party, `api.cving.com`) and an **empty** widget; its search form (`job_search.js`) only builds filter addresses. `sitemap.xml` names `jobs-sitemap.xml`: **1 149 addresses, every one `/per-le-persone/offerte-di-lavoro/<slug>/<id>/`, with a `lastmod`** (254 in December).

**The advert is server-rendered without JSON-LD**, and read on its own markup: the title in `<h1>`; «Offerte di lavoro | <province> | <area>», the province linking `/tutti/<region>/<province>`; a hidden block with two dates, published and expiring; «Filiale UMANA di riferimento» and the branch's city. The description is never copied, its length is given; the branch's street address is the agency's and is not carried.

  `discover` — the sitemap, one request. `search --since D` — then each advert (~95 KB; the whole board ~110 MB). **Run 2026-12-08 01:03:49–01:06:33Z, `--since 2026-12-07`: 79 of 79, title, province, region, area, both dates and branch on every one.**

The rules (`*`: `/wp-admin/` and four absolute PDF addresses) refuse none of these paths and set no `Crawl-delay`; 2 s are ours.

