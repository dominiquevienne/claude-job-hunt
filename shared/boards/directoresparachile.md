# Board measurement — Directores para Chile (`directoresparachile.cl`, Chile): the Servicio Civil's calls for the directors of public schools and education services — **refused to our client (nginx's default 403), served in a tab: «Convocatorias Abiertas 81 resultados encontrados», 81 rows**

<!-- verified: 2026-12-09 -->

<!-- hosts: directoresparachile.cl -->
<!-- script: none -->
<!-- countries: CL -->
<!-- route: browser · 81 · 2026-12-09 -->
<!-- content: measured · **«Convocatorias Abiertas 81 resultados encontrados» on `/pub/convocatorias/convocatorias.aspx`, read in a real browser tab closed before 20:52:42 UTC: 81 table rows, 81 distinct call links — equal. Our client: `/` 403 ×2, 118 B, md5 bad2e8579dcd identical (nginx's default page), 20:51:57Z and 20:51:58Z; the guard read no rules (`no-rules-403`, an absence of rules under #283)** · 2026-12-09 -->
<!-- witness: the list's own «81 resultados encontrados» against 81 rows · 2026-12-09 -->

**What it is:** a Servicio Civil initiative that publishes the calls for the directors of public
schools («Escuelas y Liceos Públicos») and for heads of education services. Each row is one school:
comuna or local education service (SLE), establishment, application window, mode. It was assessed as
one of five portals in `chile-public-sector.md` on 2026-09-03. Its `robots.txt` then read
`User-agent: * / Disallow: /`; on 2026-12-09 that file answers 403, and no rule is read.

**Measured 2026-12-09, level 6 for Chile:**
- Our client got the same 118-byte nginx 403 twice. The body is stable, so bound 0 holds.
- **One tab, one navigation to `/`**: HTTP 200, «Inicio | Directores para Chile | Servicio Civil», with
  no challenge and no sign-in asked for. It shows a «500 Convocatorias» banner.
- **One click on the site's own «Convocatorias» link** (`/pub/convocatorias/convocatorias.aspx`):
  «Convocatorias Abiertas **81** resultados encontrados», 81 rows, 81 distinct links. Columns:
  «Bases · Comuna / SLE · Establecimiento · Plazos de Postulación · Modalidad · Entrevistas ·
  Postulaciones».
- The same page counts the calls **«En evaluación»** and **«Finalizadas»** by region (for example
  2 138 finished for the Metropolitana). **Those are counted apart, never emitted.**

**The recipe (2 actions):** navigate to `/`, click «Convocatorias», read the open calls' table. Read the
DOM only. No call is opened, and the «Postule aquí» links are never followed.

**Never:** the sign-in («Iniciar Sesión») and account pages, the applications, any finished call.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: `robots.txt` and the home page both answered HTTP 403 (118 bytes, not saved) at 10:59:40Z, so the page that would link the terms was not opened. Not read is not forbidden; it goes to the failure review of 2026-12-16.

**Terms, 2026-12-21 (#2273, `code`), not yet read.**
- The root answers **403 to our client** (118 B, 03:30:55Z).
- In a tab (no challenge, Q40) the root links «Términos y Condiciones de Uso»: `/documentos/DocumentosLegales/docs/doc_20130117161514.pdf`. That is a 12-page PDF made with Word 2013, 912 772 bytes.
- `fetch-body.py` gets 403 on that PDF too (03:31:19Z).
- The tab displays the PDF, but no tool here extracts its text: the viewer exposes none, and decoding it in the page froze the renderer.
- **It stays in `tests/terms-backlog.txt`**, to be read by eye in a tab.
