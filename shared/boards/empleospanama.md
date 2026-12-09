# Board measurement — Empleos Panamá, Mitradel (`empleospanama.gob.pa`, Panama): the labour ministry's public job portal — **a GeneXus app whose offers sit behind a button event**; no route until the pilot decides

<!-- verified: 2026-12-09 -->

<!-- hosts: empleospanama.gob.pa -->
<!-- script: none -->
<!-- countries: PA -->
<!-- content: measured · **«Registros: 698» on `/btpvacantecww` once the site's own default filter («Categoria contiene Salud», 9) is cleared by its «Opciones → Limpiar filtros»; «Página 1 de 24», about 30 a page; read in a tab, 2026-12-09 ~20:30 UTC** · 2026-12-09 -->
<!-- content: indeterminate · **`robots.txt` 404 (0 B, 20:18:42Z): no rules, an absence that is certain. `/` 200, 134 250 B, md5 08e74306594c (20:18:44Z), «Bienvenidos al portal de empleado de Panamá», a GeneXus (DVelop / WorkWithPlus) page with no offer and no offer link in the HTML; «Todas las Oportunidades de Empleo» is an `<input type="button" data-gx-evt="5">` whose event posts the page's `GXState` (93 855 B) — the library's own protocol, the Lavoro per te class: never called by script. No tab opened yet** · 2026-12-09 -->
<!-- witness: the list's own «Registros: 698», unfiltered (and «Registros: 9» under the default «Salud» filter) · 2026-12-09 -->

**What it is:** Panama's public job portal, run by the labour ministry (Mitradel). The press says
Mitradel announces its vacancies there every week (TVN, Telemetro, La Prensa, read through search
results on 2026-12-09). **Beware:** Mitradel has warned about a fake look-alike site,
`estascontratado.com`. It is never read and never cited as the portal.

**Measured 2026-12-09, level 5 for Panama.** See `content:`. The home page counters read
«+ 0 usuarios activos diariamente» and «+ 0 empresas registradas», probably filled in by script. This
is not measured as a figure.

**Tab, 2026-12-09 (pilot's yes; one navigation, ONE real click on «Todas las Oportunidades de Empleo»,
no input; closed before 20:24Z):** the page routed itself to **`/btpvacantecww`** («Oportunidades de
empleo»), with no sign-in and no challenge. **The list came pre-filtered by the site itself**:
«Filtrando por Categoria (Contiene Salud)», «Página 1 de 1, Registros: **9**». The offers seen were
occupational-safety posts (WORLD INVESTMENT REALTY, ZPMC PANAMA…), each with category, place and a
mode («PRESENCIAL»). The links are `btpvacantecww?<opaque token>`: a GeneXus state parameter, never
reused. The filter was not touched. **What the unfiltered list holds is not measured.** Removing the
site's filter is an action for the pilot to decide.

**⚠ A TRAP FOR ANY FUTURE MEASURE: the site sets a DEFAULT filter («Categoria contiene Salud»).** Any
count read off `/btpvacantecww` is the count of that filter, not of the board. It was seen twice on
2026-12-09, in two fresh tabs.

**Second tab, 2026-12-09 (closed before 20:26Z):** the same click, the same «Salud» filter. The filter
lives **only in a text field** (`vCATEGORIADESC1` = «Salud»). It has **no cross and no remove
control**; the page offers only «Opciones» («Gestionar filtros», a menu) and «Agregar filtro». As the
pilot ordered, nothing was typed, no field was emptied by hand, and the menu was not opened.

**Third and last tab, 2026-12-09 (pilot's yes, closed before 20:29:02Z):** the same click, then «Opciones»
(«Gestionar filtros»), whose menu offers «Limpiar filtros» and «Guardar filtro como…». **One click on
«Limpiar filtros»**: the «Filtrando por» notice disappeared and the list read **«Página 1 de 24, Registros:
698»**, about 30 cards a page (29 with a «PRESENCIAL…» mode counted on page 1; 24 × 30 ≥ 698), with a
pager «Ant 1 2 3 4 5 Sig» (not clicked). No sign-in was asked for and no challenge appeared. No offer
was opened.

**So the recipe's order is: «Todas las Oportunidades de Empleo», then «Opciones» → «Limpiar filtros»,
then read «Registros: N». Without the second step, every count is the «Salud» filter's.**

**Never:** the GeneXus event by script, registration, the CV, sign-in.
