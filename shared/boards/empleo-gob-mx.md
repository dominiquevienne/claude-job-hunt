# Board measurement — Portal del Empleo, Servicio Nacional de Empleo (`www.empleo.gob.mx`, Mexico): the federal public job board — **«Ofertas de empleo actuales 62,638»; a tab recipe by entity, a declared sample of 150 (3 entities × 50)**. **The page fires a candidate search on its own (`/api/Login/busqueda/candidatos`): we never read, store or emit it**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.empleo.gob.mx -->
<!-- script: none -->
<!-- countries: MX -->
<!-- terms-read: personal-use · https://www.empleo.gob.mx/politicas · 2026-12-19 -->
<!-- route: browser · 150 · 2026-12-09 -->
<!-- content: measured · **«Ofertas de empleo actuales 62,638» on `/PortalDigital`; a declared tab sample of 150 = 3 entities × 50 cards (Ciudad de México 1,521, Jalisco 716, Nuevo León 241 «empleos»), read by the site's own clicks in 8 actions, 2026-12-09, tab closed before 20:05:54 UTC; the page's own candidate search is never read** · 2026-12-09 -->
<!-- content: indeterminate · **served, but empty without its scripts: `/PortalDigital` 200, 10 663 B, md5 725c13ab8aab (19:52:04Z), «Portal del Empleo», an Angular shell with no offer in the HTML. `robots.txt` answers the same 200 HTML shell, so no rules were read (an absence of rules, `certain: False`). The site's own bundle (`main-es2015.567219167c3b4d1395de.js`, 200, 12 759 643 B, 19:52:29Z, read once, read-only) sets `urlService: "/api"` and searches with `this.http.post` on `/api/Login/busquedaSinSesion` and `/api/Login/busqueda/empleos`, detail on `/api/Login/detalleOfertaEmpleo`. Two interceptors: Angular's XSRF one (a cookie token copied into a header on every relative POST) and a JWT one (`Authorization` once signed in). **Never called by us; token class — to the pilot before any route**** · 2026-12-09 -->
<!-- witness: the portal's own «Ofertas de empleo actuales 62,638» and each entity's «N empleos» (CDMX 1,521, Jalisco 716, Nuevo León 241) · 2026-12-09 -->

**What it is:** the federal job board of the Servicio Nacional de Empleo (STPS). According to press
notes read through search results on 2026-12-09, offers can be browsed without an account, and an
ILO document puts it at about 90 000 vacancies a day (an old figure, not measured).

**Measured 2026-12-09, level 5 for Mexico.** See `content:`. The search without a session exists by
name (`busquedaSinSesion`), but it is a POST that the site's XSRF interceptor equips with a token.
**That is the class where we stop and report before reading or coding.**

**Tab, 2026-12-09 (pilot's (a), one navigation, no click; closed before 19:56:21Z):** `/PortalDigital` was
served with no sign-in and no challenge. It shows «Ofertas de empleo actuales **62,638**» and a
`<button>` «list» (no href). The calls the page made itself, read from its `performance` entries, were
`/api/Login/homeSinSesion`, `/api/OfertaEmpleo/consultaOfertasEntidad` and `/api/version`. **No search
call was made**, because nothing was clicked. The list sits behind that button or behind the «¿Qué?
/ ¿Dónde?» form. Neither was used: that is the pilot's decision.

**Second tab, 2026-12-09 (pilot's (a), ONE real click on «list», no input; closed before 19:59:03Z):**
the button only unfolds the **32 federal entities** as `<a href="javascript:void(0)">` links. It makes
**no API call** (none in the page's `performance` entries after the click) and adds no pager and no
count. No sign-in was asked for, and no challenge appeared. **No offer list is reachable without one more
click on an entity or a form search.** Nothing more was clicked.

**Third tab, 2026-12-09 (pilot's (a): «list», then ONE real click on «Ciudad de México», no input;
closed before 20:02:11Z):** the page routed itself to **`/vacantes/ciudad-de-mexico`**, «Empleos - Vacantes
en Ciudad de México». It shows **«1,521 empleos»**, **50 cards a page**, each «Publicado el 9 / 8 de
diciembre de 2026» with a «Ver oferta» link to `/puesto-de-trabajo/vacante/<id>-<SLUG>` (not opened).
Its pager reads 1…10, «...31», «Siguiente» (31 × 50 ≥ 1 521; not clicked). No sign-in was asked for and
no challenge appeared. No JSON-LD.

The calls the page made itself: catalogues (`/api/Entidad/consulta`, `/api/Municipio/consultaPorEntidad`,
…), **`/api/Login/busqueda/empleos`** (the list), **and `/api/Login/busqueda/candidatos`**. The page
fires a candidate search on its own. **We never read, store or emit anything from it.** The list's data
is the POST behind the XSRF interceptor, so the route can only be the tab, where the site makes its own
calls.

**Never:** sign-in, «Busco empleo» registration, the CURP calls, `/Persona/verCV`, candidate searches,
any borrowed header or token.

## The recipe (validated by the pilot, 2026-12-09) and the declared sample

**Read the DOM of the offer cards only, never a network response.** The page's own
`/api/Login/busqueda/candidatos` call is never read, stored or emitted.

1. One navigation to `/PortalDigital` (no input).
2. A real click on the site's «list» button, which unfolds the 32 entities.
3. A click on an entity link. **The entity comes from the site's own link; a slug is never composed.**
   The page routes itself to `/vacantes/<entity>`.
4. Read the 50 cards: «Ver oferta» → `/puesto-de-trabajo/vacante/<id>-<SLUG>` (the id is the record
   key; the advert is not opened), the title, place, «Publicado el …» date and salary as shown, and the
   entity's «N empleos».
5. Go back, then «list», then the next entity. «Siguiente» counts as an action.
6. **At most 10 actions in all**, entity clicks and «Siguiente» included.
7. Run line: «emitted E of N empleos of <entity>, national total 62,638».

**Sample of 2026-12-09, 8 actions, tab closed before 20:05:54Z:** «list», Ciudad de México, back, «list»,
Jalisco, back, «list», Nuevo León.

| Entity (site's click) | Route the page wrote | «N empleos» | Cards read (distinct ids) | Dates shown |
| :-- | :-- | --: | --: | :-- |
| Ciudad de México | `/vacantes/ciudad-de-mexico` | 1,521 | 50 (50) | 8–9 Dec 2026 |
| Jalisco | `/vacantes/jalisco` | 716 | 50 (50) | 8–9 Dec 2026 |
| Nuevo León | `/vacantes/nuevo-leon` | 241 | 50 (50) | 1–9 Dec 2026 |

**150 read, of 2,478 in these three entities and 62,638 nationally.** No sign-in was asked for and no
challenge appeared. Nothing was de-duplicated, and no advert was opened.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the footer links «Políticas y condiciones» (<https://www.empleo.gob.mx/politicas>), but that page answered «403 Forbidden» in a tab. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

Linked from the portal as «Políticas y condiciones». `bin/fetch-body.py` got HTTP 403 (179 B), so it was read in a tab (no challenge) on 2026-12-19: «La copia, descarga y/o impresión de información y/o material incluido en el sitio, que no esté expresamente permitida por el Portal del Empleo, es exclusiva para uso personal y no comercial del usuario». **Nothing names robots, scraping or automated means**, nothing about AI, no sum.
