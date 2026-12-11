# Board adapter — ECyL, Castilla y León (`empleo.jcyl.es`, Spain): the regional employment service's own offers — shipped as `ecyl.py`, the newest page only, because every further page goes through a results engine the host's robots.txt refuses

<!-- verified: 2026-12-07 -->

<!-- hosts: empleo.jcyl.es, empleocastillayleon.jcyl.es -->
<!-- script: ecyl.py -->
<!-- host-forms: empleo.jcyl.es -->
<!-- host-forms-basis: read — `empleo.jcyl.es/robots.txt` 200, 1 899 B, 39 `Disallow` for `*` and a group for its own `YIPPY_JCYL`, no `Crawl-delay` (the 2 s are ours) and no `Sitemap:`; `allowed()` answers `True`, `certain: True` on the search and detail paths; `ecyl.py:HOST`, a single literal · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://empleo.jcyl.es/web/jcyl/Empleo/es/Plantilla100Detalle/1284216458054/Texto%20Generico/1246989714819/Texto · 2026-12-11 -->
<!-- content: measured · 10 offers read by `ecyl.py jobs` on 2026-12-07 22:58Z — the newest page, «Resultados del 1 al 10 de un total de 868»; the other 858 are behind `SEResultadosBuscador17`, refused by the host's robots.txt, and are not read; the Sistema Nacional de Empleo lists 709 Castilla y León offers the same evening (`sne.py`) · 2026-12-07 -->

<!-- witness: stated — the search page states «de un total de 868»; the adapter reads 10 of them and says so on every run and in every record's `listing_scope` · 2026-12-07 -->

## Shipped 2026-12-07 — `ecyl.py`, the newest page and why it stops there

**The route.** `/web/jcyl/Empleo/es/PlantillaBuscadorContenidos/1284872979757/OfertasEmpleo/1284730393895/_`, the form action of «Buscador de ofertas de empleo», answers 200 with the ten newest offers — `<dt>` a link to the detail page and the title, `<dd>` the publisher («ECYL»), the province and a long Spanish date — and states the extent.

**Why it stops.** The next page is `/web/jcyl?idioma=es&pagename=Comun17%2FBuscadores%2FSEResultadosBuscador17&…&posicion=10`. The host writes `Disallow: */SEResultadosBuscador17`. `allowed()` answers `True` on that address only because the query spells the slash `%2F`: **a Disallow with a hole in it, whose intent is to close the results engine, and the intent is honoured.** `ecyl.py` refuses any address naming the engine, encoded or not (exit 7), and never rebuilds the list from filtered first pages — that would be the same circumvention by other means (pilot's decision, 2026-12-07, #1016).

**No other route.** No `Sitemap:` in the rules, no RSS, no export link on the search pages (read 2026-12-07). The detail pages, `Plantilla100Detalle/…/OfertasEmpleo/<id>/Empleo`, are allowed and are each record's `url`.

**Why an adapter at all.** The owner's rule of 03.09: every identified board deserves its adapter, even when another covers it; the measurement only says how. The rest of the 868 is reachable through `override_robots`, which is the user's to set and the owner's to grant.

*Hosts `empleocastillayleon.jcyl.es` joined this card on 2026-12-08 from the grouped card `servicios-regionales-es-2.md`, re-split by #1733 so that no host is declared by two cards (#1102). They were measured there on 2026-10-05.*

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

The general conditions allow reuse, commercial or not, and give examples:

> «actividades como la copia, difusión, modificación, adaptación, extracción, reordenación y combinación de la información»

The source and the date of the last update must be named, and the sense kept. No robot is named.
