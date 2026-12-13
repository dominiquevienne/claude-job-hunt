# Board measurement — MTSS, Ministerio de Trabajo y Seguridad Social (`www.mtss.gob.cu`, Cuba): the public employment service — its offers page timed out, and its «Trabajar en Cuba» host refuses every IP outside an allowlist (#1932)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.mtss.gob.cu, trabajarencuba.xutil.net -->
<!-- script: none -->
<!-- countries: CU -->
<!-- terms-read: none-found · https://www.mtss.gob.cu/ · 2026-12-13 -->
<!-- content: indeterminate · **5 reads, 2 answers: the rules (open) and the root (200, ~1 min); `/ofertas_empleo` and the app host's rules timed out, and `trabajarencuba.xutil.net/inicio` answered 403 «Tu dirección IP no está autorizada… Solo el personal autorizado puede acceder»** — an IP allowlist, not an antirobot, so no browser route either; 2026-12-09 11:42–11:48Z; re-read `/ofertas_empleo` on 2026-12-16 · 2026-12-09 -->
<!-- witness: none read · 2026-12-09 -->

**Why this board:** the MTSS publishes Cuba's state and non-state job offers through its
«Trabajar en Cuba» application (CubaNet, OnCuba). Its portal links two addresses for them:
`/ofertas_empleo` («Ofertas de empleo») and `trabajarencuba.xutil.net/inicio`. Both were read
from the home page, not composed.

**Measured 2026-12-09, declared client (`bin/fetch-body.py`), one read each:**
- `www.mtss.gob.cu/robots.txt` 200 (11:42:27Z): `User-agent: *` with an empty `Disallow:`,
  so everything is open. `/` 200 (11:43:24Z, 39 438 B), but the read took about a minute.
- **`/ofertas_empleo`: timed out.**
- `trabajarencuba.xutil.net/robots.txt`: timed out, so it counts as no rules (`certain:
  False`, #283).
- **`trabajarencuba.xutil.net/inicio`: 403** (11:48:04Z, 3 452 B, nginx), titled «Acceso
  Denegado (403)»: «Tu dirección IP no está autorizada para acceder a este sitio. Solo el
  personal autorizado puede acceder.»

**The 403 is an allowlist of addresses.** It refuses every address outside the list, whatever
the client says it is. A browser tab on this machine would leave from the same address, so it
would get the same answer: there is no route that respects the site. The two hosts sit in the
same block (181.225.233.215 and .209). The bare `mtss.gob.cu` does not resolve.

**Not closed.** It is `blocked` as a public employment service that does not answer us. One
re-read of `/ofertas_empleo` on 2026-12-16; if it serves offers, their address is confronted
with the rules before any adapter.

## What the terms of use say

Read on 2026-12-13: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the ministry's home page. Nothing was found to quote; this is not a permission.
