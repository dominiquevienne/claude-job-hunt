# Board adapter — SEF, Región de Murcia (`sefoficinavirtual.carm.es`, Spain): the regional employment service's own offers, on its virtual office rather than its portal — shipped as `sefmurcia.py`; the table states its own count and is paged by its own paginator

<!-- verified: 2026-12-07 -->

<!-- hosts: sefoficinavirtual.carm.es, www.sefcarm.es, sefcarm.es -->
<!-- script: sefmurcia.py -->
<!-- host-forms: sefoficinavirtual.carm.es -->
<!-- host-forms-basis: read — `sefoficinavirtual.carm.es/robots.txt` answers 404, state `absent`, `certain: True`: no file, so no rules and no `Crawl-delay`, and the 2 s between requests are ours; `sefmurcia.py:HOST`, a single literal · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.sefcarm.es/aviso-legal · 2026-12-11 -->
<!-- content: measured · 177 distinct offers read by `sefmurcia.py jobs` on 2026-12-07 22:52Z, 9 pages of 20, against `rowCount` 177 stated by the page's own table — every one, 0 unreadable rows; 175 of the 177 identifiers are also in the Sistema Nacional de Empleo's Murcia PDF (`sne.py`, 180 offers the same evening) · 2026-12-07 -->

<!-- witness: stated — the PrimeFaces table's widget call states `rowCount:177` and the paginator «1 de 9 (177 resultados)»; the run reports what it read against it · 2026-12-07 -->

## Shipped 2026-12-07 — `sefmurcia.py`, and where the offers live

**Where.** The portal `www.sefcarm.es` (rules read 2026-12-07: `Disallow:` empty — on 2026-10-05 the same host answered 404, see `servicios-regionales-es.md`) has «Ofertas de empleo» at `/ciudadania/busco-empleo/ofertas-de-empleo`, which links «Ofertas de trabajo en la Región de Murcia» to the virtual office, `sefoficinavirtual.carm.es/sefoficinavirtual/public/oferta/ofertas.xhtml`. *The portal's root links no offer; the offers are one host further.*

**The route.** The GET answers the first 20 rows and the table's widget call, `PrimeFaces.cw("DataTable", …, {id:"formListado:tablaListado", paginator:{rows:20, rowCount:177}})`. The next pages are the paginator's own ajax post — the table as source, execute and render, `_pagination`, `_first`, `_rows`, the form and its `javax.faces.ViewState` — with the GET's session cookie; each answer carries the next ViewState.

**Each row.** «Número Oferta» (12 digits, the national numbering — the same identifiers as the SNE's PDF), «Descripción» (the trade), «Municipio». `url` is the detail page, `detalle-oferta.xhtml?id=<id>`, a GET without a session. Nothing else is carried, so no contact can be.

**Why its own adapter when the SNE lists it.** The owner's rule of 03.09: every identified board deserves its adapter, even when another covers it — and this host serves its OWN offers (177 here against 180 in the national PDF, 175 shared, 2026-12-07).

*Hosts `www.sefcarm.es`, `sefcarm.es` joined this card on 2026-12-08 from the grouped card `servicios-regionales-es.md`, re-split by #1733 so that no host is declared by two cards (#1102). They were measured there on 2026-10-05.*

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

> «Se autoriza la reproducción total o parcial de los contenidos del sitio, siempre que se cite expresamente su origen.»

> «Sólo está autorizado el uso personal no-comercial.»

In English: reproduction is allowed when the source is named; only personal, non-commercial use is allowed. No robot is named.
