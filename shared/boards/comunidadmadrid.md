# Board adapter — Comunidad de Madrid (`oficinavirtualempleo.comunidad.madrid`, Spain): the regional employment service's public offers, every one in one server-rendered table — shipped as `comunidadmadrid.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: oficinavirtualempleo.comunidad.madrid -->
<!-- script: comunidadmadrid.py -->
<!-- host-forms: oficinavirtualempleo.comunidad.madrid -->
<!-- host-forms-basis: read — `oficinavirtualempleo.comunidad.madrid/robots.txt` answers 404, state `absent`, `certain: True`: no rules and no `Crawl-delay` on this host, so the 2 s are ours; the portal `www.comunidad.madrid` (95 `Disallow`, `Crawl-delay: 10`) never names it; `comunidadmadrid.py:HOST`, a single literal · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: no-clause · http://comunidad.madrid/servicios/informacion-atencion-ciudadano/aviso-legal-privacidad · 2026-12-10 -->
<!-- content: measured · 159 offers read by `comunidadmadrid.py jobs` on 2026-12-07 23:06Z in one GET, 159 distinct identifiers, 0 unreadable; 62 of them in the Sistema Nacional de Empleo's Madrid PDF the same evening (`sne.py`); 314 rows on 2026-10-05 · 2026-12-07 -->

<!-- witness: none — the page states no total; the table is paged in the browser, so 159 is what was served, not a count the host confirms · 2026-12-07 -->

## Shipped 2026-12-07 — `comunidadmadrid.py`

**The route.** `GET /AreaPublica/Ofertas/` renders every offer server-side in `#tablaTodasOfertas`, a DataTables table paged client-side: one request is the list.

**The columns are found by their header**, accents and case folded, never by position: «Título» is declared and empty on every row, which made a first reading shift the columns on 2026-10-05. A header that no longer names «Identificador», «Ocupación», «Fecha de publicación» or «Localización» stops the run (exit 6) instead of guessing. The occupation stands in for the empty title.

**The address.** Each row links `DetalleOferta/?id=<uuid>&uag=<uuid>`; the detail answers by `id` alone and shows the row's identifier and occupation (read 2026-12-07), so `url` drops `uag`, which recurs across rows (30 values on 159) and names the office.

**Overlap.** The identifier is the national 12-digit numbering; 62 of 159 were in the national diffusion PDF the same evening, so 97 are Madrid's own.

**Contacts.** Nothing beyond the table is read; no free text, no contact.

*Correction, 2026-12-08 (#1733): the apex `comunidad.madrid` was moved here by the re-split and is taken back out. It redirects to `www.comunidad.madrid` (measured 2026-10-05), and the country page's generator compares hosts without their `www.`, so it read the apex as the host `bolsas-sanitarias-es.md` declares: a new #1091 «DOUBLON DE HOTE». The portal belongs to `bolsas-sanitarias-es.md`, which declares its `www.` form.*
