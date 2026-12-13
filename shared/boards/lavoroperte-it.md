# Board measurement — Lavoro per te (`lavoroperte.regione.emilia-romagna.it`, Italy): the Emilia-Romagna region's employment portal — the root leads to a login, but its PUBLIC search (`/offerte-lavoro/vacancy/cerca`) runs itself in a tab: «357 risultati»; `route: browser`, no script

<!-- verified: 2026-12-09 -->

<!-- hosts: lavoroperte.regione.emilia-romagna.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: no-clause · https://www.agenzialavoro.emr.it/note-legali · 2026-12-13 -->
<!-- content: measured · **a connected tab, 2026-12-09 12:49:13Z, opened `/offerte-lavoro/vacancy/cerca` and the page ran its own search on load — no click, no interstitial — stating «357 risultati», five cards a page, each linking `/offerte-lavoro/<province>/<slug>/<id>`.** The root still leads to a CAS login (`/MyCas/login`, 12:12Z), and that login page links to the public search. Rules (122 B, 12:12:15Z) refuse only `/MyAccount/register/confirm/`. Each advert page carries a `JobPosting` with `validThrough` and shows «Scade il ( DD-MM-YYYY )». · 2026-12-09 -->
<!-- witness: the search's own «357 risultati», read once in a tab — a statement of the board, not our count · 2026-12-09 -->
<!-- route: browser · 357 · 2026-12-09 -->

## Measured 2026-12-09 (#1059): the route is a tab, and why not a script

**The reserve of 2026-10-06 is answered: a public list exists outside `/secure/`.** The CAS
login page that the root leads to links to `/offerte-lavoro`, a public search («Cerca lavoro»).

**Its results are not in the served HTML.** The grid is empty (`rowCount:0`) until the page's
own JSF/PrimeFaces 6.2 partial AJAX request fills it. A script would have to compose that call
itself (`Faces-Request: partial/ajax`, `javax.faces.partial.*`, the library's paging
parameters). **The pilot ruled on 2026-12-09, on the DevExpress precedent: we do not recompose
a library's internals.** A script built that way (PR #1936, 354 of 355 read live 12:18–12:33Z)
was withdrawn before merging. In a tab, the page sends its own request.

**What a tab reading finds on each advert:** a `JobPosting` with `datePosted` and
`validThrough`, and the «Scade il» the page shows. On 2026-12-09 the two dates agreed on every
advert read (354). The advert's `applicationContact` and its description are not to be copied
out. **The portal is not only regional:** 10 of the 354 adverts were placed in Rome, Cuneo and Padua.

## Measured 2026-10-06 under the declared identity, one guard per host

Opened under **#949**, tranche 1 — the five Italian public employment
services. *The owner opened the campaign by tranches on 2026-10-06, verbatim
« oui, ouvre #949 par tranches, commence par l'Italie ».*

**The guard was taken on each host form separately, in a turn distinct from the
retrieval, because `robots.txt` binds a HOST and not a brand.** *That is the
`gva.es` lesson: there a parent's refusal named five of our tokens and did not
bind its child; the same applies to a parent's PERMISSION.*

**No adapter is declared here, and that is the finding rather than an
omission** — what an adapter needs is named in the `content:` line above, and
the issue carries it as its reserve.

## What the terms of use say

Read on 2026-12-13 by `bin/fetch-body.py` (the «Note legali e copyright» that the portal's footer links, on the regional agency's site): the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in Italian too) were searched, then their paragraphs read.

The texts are published under the Creative Commons Attribution 4.0 licence and «possono pertanto essere riprodotti, distribuiti, comunicati, esposti, rappresentati e modificati, per qualsiasi fine, anche commerciale»; only the marks and logos are reserved. No robot is named.
