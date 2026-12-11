# Board adapter — DRHFPNC, avis de vacance de poste (`drhfpnc.gouv.nc`, New Caledonia): the territorial civil service's vacancy notices — **one page, nine filière tables, 173 notices**, every closing date ahead; no total stated, so the rows read are checked against the rows carried; `Crawl-delay: 10` honoured; adapter `drhfpnc.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: drhfpnc.gouv.nc -->
<!-- script: drhfpnc.py -->
<!-- countries: NC -->
<!-- terms-read: personal-use · https://drhfpnc.gouv.nc/node/1 · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1569): `/avis-vacances-postes-AVP` serves every notice server-side (Drupal) in nine `<table>`s, one per filière (ACDP, SANTE-SOCIALE, TECHNIQUE, CULTURE ET SPORTS, POSTE ET TELECOM, INCENDIE, ENSEIGNEMENT, ADMINISTRATIVE, EMPL. FONCTIONNELS), one `tr.items-row` per notice with cadre, poste, catégorie, employeur, direction, date de clôture and a `data-pdf` key. `drhfpnc.py list` (one request, 12:25 UTC): 173 rows carried, 173 read, 173 distinct keys, every closing date today or later (the latest 01/01/2027) — the first card's 182 counted the nine header rows too. The notice's PDF is opened by the page's script from `data-pdf`; its address is not measured (four of the site's bundles read, at its pace, none names it), so `url` is the list page with the key as fragment. Rules open for this path, `Crawl-delay: 10` honoured** · 2026-12-07 -->
<!-- witness: none stated — the adapter checks the 173 rows it read against the 173 `items-row` the page carries, and exits 6 when they part · 2026-12-07 -->
**Shipped 2026-12-07 for #1569.** Measured 12:23–12:26 UTC by the declared
client, ten seconds apart:

```
GET https://drhfpnc.gouv.nc/avis-vacances-postes-AVP   200, 183 718 B — 9 tables, 173 items-row, 173 data-pdf keys
GET 4 of the page's /sites/default/files/js/js_*.js     200 — none names the PDF route
drhfpnc.py list   173 distinct notice(s) from 173 row(s) — every closing date is today or later
```

*What it never gives:* the notice's text (it is a PDF the page opens by
script) and the contact person.

## Before the adapter — the country search that found it

**Found by the New Caledonia search of #1381 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:35–08:38 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, each host's `Crawl-delay` honoured.** The
method is written on #1381; no composed host names. *A measurement, not an
adapter.*

```
_robots.allowed('drhfpnc.gouv.nc', '/avis-vacances-postes-AVP')   open, certain — Crawl-delay: 10
GET https://drhfpnc.gouv.nc/avis-vacances-postes-AVP              200 ×2 — 182 rows
```

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

> «La reproduction de tout ou partie de ce site sur un support électronique quel qu'il soit est formellement interdite sauf autorisation expresse du directeur de la publication.»

In English: reproducing any part of this site on an electronic medium is forbidden without express permission. A paper
copy is allowed when it is free, unaltered and names the source. No robot is named. **The reading applied:** it restricts
what is kept and published, not the reading: the run gives the reader the address of each notice.
