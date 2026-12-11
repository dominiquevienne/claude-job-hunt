# Board adapter — Sistema Nacional de Empleo (`www.sistemanacionalempleo.es`, Spain): the SEPE's «ofertas en difusión», one PDF per autonomous community — shipped as `sne.py`; one national host serves the regional services' offers, INAEM's among them, and every PDF states its own pages

<!-- verified: 2026-12-07 -->

<!-- hosts: www.sistemanacionalempleo.es -->
<!-- script: sne.py -->
<!-- host-forms: www.sistemanacionalempleo.es -->
<!-- host-forms-basis: read — `robots.txt` 200, 58 B, one `Sitemap:` line and NO group, so `allowed()` answers `True`, `certain: True` on the exact paths; no `Crawl-delay` is declared, so the 2 s between requests are ours; `sne.py:HOST`, a single literal · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://www.sistemanacionalempleo.es/HomeSne/avisoLegal.html · 2026-12-10 -->
<!-- content: measured · 9 187 distinct offers read by `sne.py jobs` on 2026-12-07 22:40–22:41Z from 19 community PDFs, all «a fecha 07/12/2026», every PDF read to the page count it states, 0 failed; Cataluña 3 890, Comunidad Valenciana 1 086, País Vasco 742, Castilla y León 709, Aragón 562, Andalucía 515, Principado de Asturias 455, Galicia 287, Región de Murcia 180, Extremadura 178, Madrid 130, La Rioja 113, Islas Canarias 104, Castilla La Mancha 79, Illes Balears 64, Cantabria 62, Navarra 16, Ceuta 10, Melilla 5; 4 848 with a recruiter's contact withheld from the free text · 2026-12-07 -->

<!-- witness: partial — the host states no count of offers; each PDF states «Página n de m» and its date, and the run checks pages read against «m»; the counts are ours, by identifier · 2026-12-07 -->

## Shipped 2026-12-07 — `sne.py`, and why one card

**Why this host.** Measuring #1016 (ECyL · INAEM · SEF): `inaem.aragon.es/ofertas-de-empleo` hosts no offer and sends the reader here. The SEPE's Sistema Nacional de Empleo lists, per autonomous community, the offers each regional service puts into national diffusion (#1650).

**The route.** `/SNE_ListadoOfertasDifusionWEB/consultarOfertas.do?frame=NO&anularCompFlujo=true` names 19 links `consultarOfertasFrm.do?idFlujo=null&modo=verPDF&filtroCA=<NN>&CA=` (01 Andalucía … 19 Melilla) — read on every run, never hard-coded. Each answers a PDF (FOP 0.20.5, ASCII85 then Flate, Helvetica in WinAnsi) read in memory with the standard library.

**The PDF.** The left column carries the fields — the title in bold, the locality in bold with «( PROVINCE )», «Oferta:» and a 12-digit identifier whose first two digits are the community's code, a date, «Oficina:» and the public employment office — under a bold «Sector Profesional: …» heading. The right column carries the free text. **An offer may straddle a page break**, and a long locality may push «( PROVINCE )» onto the next line; both are read, and the bench holds both.

**The address.** `url` is the offer's own public page, `/OfertaDifusionWEB/detalleOferta.do?modo=inicio&id=<id>` — 200 without a session; it states «Fecha de inicio» (the PDF's date) and «Fecha de fin», which the PDF does not, and `ad --id` reads them.

**Contacts.** The free text holds recruiters' addresses and numbers; each is replaced by a marker and declared in `withheld_fields`. The «@» left in the output is the Spanish gender mark («trabajador@s»), not an address: 0 addresses and 0 nine-digit runs remain on 9 187 records. The office is a public employment office, not a recruiter, and is carried.

**One card, not one per community.** The communities share one host, one script and one country; a card per community would declare the same host under the same script for ES nineteen times, which is exactly what the #1102 guard forbids, and the existing regional cards (`servicios-regionales-es.md`, `servicios-regionales-es-2.md`) already group several services per card. The count per community is in the content line above.

**Overlap.** Galicia (12) and Cataluña (09) are also read by `empregoxunta.py` (#994, 286 offers on 2026-12-07) and `feinaactiva.py` (#973) from the regional boards; the overlap by identifier is not measured yet. «En difusión» is what each service chooses to diffuse nationally, not necessarily its whole stock. 20 identifiers carry another community's code than the PDF that lists them.
