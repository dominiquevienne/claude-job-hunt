# Board adapter — Randstad Argentina (`www.randstad.com.ar`, Argentina, #2953): the staffing agency's public job list, whose page carries its own search result as data; `randstad_bluex.py --site ar` reads every list page

<!-- verified: 2026-12-26 -->

<!-- hosts: www.randstad.com.ar -->
<!-- script: randstad_bluex.py -->
<!-- countries: AR -->
<!-- terms-read: no-clause · https://www.randstad.com.ar/terminos-y-condiciones/ · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:20:02Z, 743 B): `*` with `Allow: /`, refusing search parameters (`/*search=`), filter segments (`/*/km-`, `/*/sa-`, …), `/*/apply/` and `/node/`; `/trabajos/` permitted with `certain: True`, no `Crawl-delay`, so the 2 s are ours. `/trabajos/` (2026-12-26 01:31:06Z, 643 824 B, md5 e1bdc655ae8d): `window.__ROUTE_DATA__` with `hits.total` 383 and 30 hits, each `_id` ending one of the 30 ad links on the page; a `seoPager` linking `/trabajos/page-2/` onwards. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the page's text «383 trabajos encontrados para vos» and `hits.total` 383 on the same page; no run yet, so no emitted count · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Argentina named it «à
construire», with no card and no issue. The same Randstad platform as `randstad-ca.md`, read by
the same script. A staffing **agency** board: the client employer is never named.

## What the script reads

`/trabajos/`, then `/trabajos/page-N/` for as long as the page links the next one (13 pages at 30
a page for the 383 stated on 2026-12-26), 2 s apart.

- **Each hit of `window.__ROUTE_DATA__` becomes one record:** the title, the contract
  (`JobInformation.JobType`: «Tiempo Completo» on all 30 measured), the place (`JobLocation.City`,
  `Region`) and `posted` from `JobDates.DateCreated`.
- **`url`** is the ad link the list page carries for that `_id`.
- **`employer` is null and `agency` names the Randstad entity**: `ClientInformation.ClientName`
  said «Randstad Argentina» on all 30 hits, and `JobIdentity.CompanyName` «Randstad Argentina»
  (28) or «Randstad Professionals» (2). The description is never carried; an e-mail address or a
  telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** as on `randstad-ca.md`.

## Terms of use

*Read 2026-12-25 17:17:37Z* on `/terminos-y-condiciones/`: «Usted podrá descargar, copiar e
imprimir documentos siempre que reconozca la fuente y autoría de Randstad», and any other use,
«en particular la reproducción o publicación total o parcial», needs prior authorisation. No
clause names automated access. The result is `no-clause`: a user reads for their own search,
and every record names its source.
