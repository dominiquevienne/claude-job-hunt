# Board adapter — Feina Activa (`feinaactiva.gencat.cat`, Spain/Catalonia): the SOC's public job board — shipped as `feinaactiva.py`; the site was REBUILT after 2026-10-05 and its search page now calls a public list that states its own total, read here in an order that is total

<!-- verified: 2026-12-07 -->

<!-- hosts: feinaactiva.gencat.cat -->
<!-- script: feinaactiva.py -->
<!-- host-forms: feinaactiva.gencat.cat -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://feinaactiva.gencat.cat/ca/static/candidate-legal-text · 2026-12-12 -->
<!-- host-forms-basis: read — the APEX serves rules (`state: read`, `certain: True`); `www.feinaactiva.gencat.cat` serves NONE (`state: no-rules`, `certain: False`), so the two forms do not carry the same verdict and the apex is the one to address · 2026-10-05 -->
<!-- content: measured · 5 888 distinct offers read by `feinaactiva.py jobs` on 2026-12-07 22:32–22:42Z, 295 pages of 20 from `GET /api/offers/list` ordered by `reference`, against 5 888 the board states — every one, 0 repeated across pages, 0 pages unreadable (the interface's `date` order had read 5 525 with 363 repeated, 22:21–22:31Z); 5 864 naming an employer, 3 342 with the board's own «Salari» line, 4 033 with a closing date, 292 marked special care; oldest published 2010-08-19; on 2026-10-05 the previous build exposed no public listing · 2026-12-07 -->

<!-- witness: stated — `GET /api/offers/list` answers `total` 5 888 with every page; the sweep reports what it read against it · 2026-12-07 -->

## Shipped 2026-12-07 — `feinaactiva.py`, and the 2026-10-05 verdict was true of a build that is gone

**What changed.** The bundle read on 2026-10-05 was `main.1fee695726017481.js`; on 2026-12-07 the site serves `main-BRHNQKKE.js` and 51 lazy chunks, the declared `sitemap.xml` answers **200** (an index of 295 offer sitemaps, 17 business, 1 static — it answered 404 before), and the search module (`chunk-TWHZYCC3.js`) calls **`GET /api/{e}/list`** with `e = "offers"`. *The finding below was not wrong; it was dated, and the site moved.*

**The route.** `GET /api/offers/list?sort=reference&order=desc&page=N&limit=20` — no account, JSON with `total`, `offset`, `limit`, `included`. Pages are 1-based; the interface asks 20 and `limit=50` answered HTTP 400. The public address is `/search/offers/detail/<reference>` (the interface writes `isAdmin ? externalId : reference`) and `/api/offers/<reference>` is the detail (`ad --reference`); `/api/offers/<externalId>` answers 404.

**Why not the interface's order.** The interface sorts by `date`; a page of 20 under it carried ONE `publishedAt`, and a full sweep in that order read 5 888 stated as 5 525 distinct with 363 repeated across pages and 0 unreadable — nothing looked wrong. Each page read twice was identical; the instability is at page BOUNDARIES under a key that ties. `reference` is unique and the list honours it.

**The employer.** `offerDetail.business.name` is what the public detail page's heading shows a visitor; `hasName` gates only the «other offers» link (read in `chunk-2OEIE3XQ.js`).

**Never carried.** The description and the free-text conditions («Altres …») are counted, not copied; the board's own `Contracte`, `Jornada`, `Salari` lines are carried as text.

**Pace.** The apex's rules declare no `Crawl-delay`; the 2 s between requests are ours (`feinaactiva.py:_PACE`).

**Live run 2026-12-07 22:32–22:42Z:** 295 pages, 5 888 offers emitted, 5 888 distinct references, against 5 888 stated; 0 pages unreadable.

## Measured 2026-10-05 — 138 endpoints read, and the public search is in none of them

```
robots.txt (APEX)        84 o   groupe *, Disallow VIDE, aucun agent d'IA nomme
                                declare sitemap.xml  ->  qui repond 404
robots.txt (www.)         —     AUCUNE regle : state no-rules, certain FALSE
racine            1 458 071 o   Angular, 773 052 o de script inline
                                2 377 caracteres visibles, 0 « oferta », 0 « ofertes »
main.js           1 595 713 o   37 chemins /api
+ 21 chunks sur 22              138 chemins /api au total
offers endpoints                admin/ · private/ · candidate/applications/ · block/
                                claims/ · questionnaire · experience/period
PUBLIC offers list/search       AUCUN sur les 138
```

**Found by the Spain pass of #949.** The country page carried this host as «&nbsp;à construire&nbsp;»
with «&nbsp;Service public de l'emploi de Catalogne (SOC)… le deuxième bassin d'emploi du pays —
Site public, joignable. **Structure non examinée.**&nbsp;» *Joignable is confirmed. The structure is
now examined, and it does not give what the line assumed.*

### The absence is ESTABLISHED, and here is how — because that is what makes it usable

*`shared/robots-policy.md` asks that an absence be established and that the manner be recorded.*
**Read: the main bundle and 21 of the 22 chunks the runtime names, 138 distinct `/api/` paths.**
Every path mentioning an offer is one of:

| family | what it serves |
| :-- | :-- |
| `offers/admin/list`, `offers/admin/${o}` | administration |
| `offers/private`, `offers/private/${n}/applications` | **the employer's own** offers |
| `offers/candidate/applications`, `…/accept`, `…/reject` | **the candidate's own** applications |
| `offers/block/`, `offers/claims`, `offers/questionnaire` | moderation, disputes, forms |

*And the two that read like a search are not one:* **`candidates/searches` is the candidate's SAVED
searches**, and **`cvs/search` searches CVs** on the employer side. **There is no anonymous way in,
in the API the site's own client uses.**

> **A door not found is not a door closed** — so this was pushed as far as it goes: the declared
> sitemap (404), the root for server-rendered content (none), the main bundle, and every lazy chunk
> the runtime names. **The one chunk not read is named below, and it answers 404 too.**

### Two defects of the host itself, worth recording

**The DECLARED sitemap does not exist.** `robots.txt` names
`https://feinaactiva.gencat.cat/sitemap.xml`; the host answers **404**. *A declared door that is not
served — the mirror of «&nbsp;a door not found is not a door closed&nbsp;».*

**And a chunk the runtime names is not served either**: `592.2f970611b9da29d6.js` answers **404 with
a 168 344 B body** — the shell under a 404 code. *`bin/fetch-body.py` refused to save it, which is
the right refusal: a readable body is not an answer, the code decides.* **So the reading is 21 of
22, stated as such and not rounded to «all».**

### Two host forms, two verdicts

**The apex serves rules (`state: read`, `certain: True`); `www.` serves none (`state: no-rules`,
`certain: False`).** *The two forms do not carry the same verdict, so the host to address is the
apex* — and a guard taken on `www.` would be `certain: False` where the apex is certain.

### What remains possible, and it is not for this card to decide

**The offers are visible to a human on this site; they are simply not in the API without an
account.** *So the remaining route is a browser one driven from the candidate's OWN session —
exactly the LinkedIn pattern already delivered here, which the France and Spain pages both note as
«&nbsp;le seul board du lot qui exige d'être connecté&nbsp;».*

**Nothing is declared closed, and that is deliberate:** §2 sexies reserves writing a host off to the
owner, and this is not even a refusal — *it is an account wall on a public employment service, which
is a different thing from a `Disallow` and from a 403.* **We never create an account; a candidate's
own session is the owner's and the candidate's call, not ours.**

**Measured 2026-10-05 by the declared client, the guard on the exact path AND the exact host form
first, `bin/fetch-body.py`, provenance beside every body.** *The content-hashed bundles were fetched
in the same pass as the root and the runtime that name them.* *A measurement, not an adapter.*

```
_robots.verdict('feinaactiva.gencat.cat')      state: read,     certain: True,  delay: None
_robots.verdict('www.feinaactiva.gencat.cat')  state: no-rules, certain: False
GET /                                  200, 1 458 071 B, 2 377 chars visible
GET /sitemap.xml                       404   (declared by robots.txt)
GET /main.*.js · /runtime.*.js         200
GET 22 lazy chunks                     21 x 200, 1 x 404 (592.2f970611b9da29d6.js)
```

## What the terms of use say

Read on 2026-12-12, in a tab (the footer link «Textos legals»): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

The legal notice allows reuse: «la © Generalitat de Catalunya permet la reutilització dels continguts i de les dades sempre
que se'n citi la font, i la data d'actualització i que no es desnaturalitzi la informació». In English: the contents and the
data may be reused if the source and the date of update are cited and the information is not distorted. No robot is named.
