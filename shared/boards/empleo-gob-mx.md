# Board measurement — Portal del Empleo, Servicio Nacional de Empleo (`www.empleo.gob.mx`, Mexico): the federal public job board — **an Angular app whose offers come from a POST API behind an XSRF interceptor**; no route until the pilot decides

<!-- verified: 2026-12-09 -->

<!-- hosts: www.empleo.gob.mx -->
<!-- script: none -->
<!-- countries: MX -->
<!-- content: indeterminate · **served, but empty without its scripts: `/PortalDigital` 200, 10 663 B, md5 725c13ab8aab (19:52:04Z), «Portal del Empleo», an Angular shell with no offer in the HTML. `robots.txt` answers the same 200 HTML shell, so no rules were read (an absence of rules, `certain: False`). The site's own bundle (`main-es2015.567219167c3b4d1395de.js`, 200, 12 759 643 B, 19:52:29Z, read once, read-only) sets `urlService: "/api"` and searches with `this.http.post` on `/api/Login/busquedaSinSesion` and `/api/Login/busqueda/empleos`, detail on `/api/Login/detalleOfertaEmpleo`. Two interceptors: Angular's XSRF one (a cookie token copied into a header on every relative POST) and a JWT one (`Authorization` once signed in). **Never called by us; token class — to the pilot before any route**** · 2026-12-09 -->
<!-- witness: none — no list was read · 2026-12-09 -->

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

**Second tab, 2026-12-09 (pilot's (a), ONE real click on «list», no input; closed before 20:00Z):**
the button only unfolds the **32 federal entities** as `<a href="javascript:void(0)">` links. It makes
**no API call** (none in the page's `performance` entries after the click) and adds no pager and no
count. No sign-in was asked for, and no challenge appeared. **No offer list is reachable without one more
click on an entity or a form search.** Nothing more was clicked.

**Never:** sign-in, «Busco empleo» registration, the CURP calls, `/Persona/verCV`, candidate searches,
any borrowed header or token.
