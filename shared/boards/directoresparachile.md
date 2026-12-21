# Board measurement — Directores para Chile (`directoresparachile.cl`, Chile): the Servicio Civil's calls for the directors of public schools and education services — **refused to our client (nginx's default 403), served in a tab: «Convocatorias Abiertas 81 resultados encontrados», 81 rows**

<!-- verified: 2026-12-09 -->

<!-- hosts: directoresparachile.cl -->
<!-- script: none -->
<!-- countries: CL -->
<!-- terms-read: none-found · https://directoresparachile.cl/ · 2026-12-21 -->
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

## Terms of use: none found

**The owner decided on 2026-12-21 (Q77): «conditions introuvables».** → `none-found`.

- The root answers **403 to our client** (118 B, 2026-12-13 10:59:40Z and 2026-12-21 03:30:55Z). In a tab
  (no challenge, Q40) it links «Términos y Condiciones de Uso» to
  `/documentos/DocumentosLegales/docs/doc_20130117161514.pdf` (12 pages, Word 2013, 912 772 bytes;
  `fetch-body.py` 403 at 03:31:19Z).
- **That document is not terms of use.** Per the owner's copy, it is the «Anexo 3 – Declaración jurada simple»:
  a sworn-statement form for candidates. It says nothing about how the site may be used. Nothing is copied from it.
- No other terms were found. Found nothing is not forbidden. **The route is unchanged: `browser · 81`.**
