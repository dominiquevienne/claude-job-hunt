# Board — Ofertas.cu (`ofertas.cu`, Cuba): a classifieds site with an «Oferta de Empleo» page — **the root answered 500, «Error de la base de datos», on 2026-12-22**; no route until it answers on another day (#2751)

<!-- verified: 2026-12-22 -->

<!-- hosts: ofertas.cu -->
<!-- script: none -->
<!-- countries: CU -->
<!-- terms-read: unreadable · http://ofertas.cu/ · 2026-12-22 -->
<!-- content: indeterminate · **0 pages of the board read on 1 host: `https://ofertas.cu/robots.txt` timed out twice (17:44Z); `http://ofertas.cu/robots.txt` answered 200 with 0 bytes (17:46:10Z); `http://ofertas.cu/` answered 500, 2 456 B, titled «Error de la base de datos» (17:47:45Z).** Neither the terms nor the employment page were read · 2026-12-22 -->
<!-- route: none · the site's own database error on the root (500); not probed further. Remeasure on 2027-01-05: `http://ofertas.cu/` then the terms it links, then the employment page · 2026-12-22 -->

**What it is:** a Cuban classifieds site. A web search on 2026-12-22 returned its page «Oferta de Empleo»
(`?page_id=452`), with vacancies from state bodies (ONAT, Unión Nacional de Juristas de Cuba) dated April–May 2026 in
the search snippets. That page was not read. Issue #2751.

## What was measured

- **HTTPS does not answer:** `https://ofertas.cu/robots.txt` timed out twice (17:44Z). The search gave the site's
  address as plain `http`.
- **HTTP answers:** `http://ofertas.cu/robots.txt` → 200, **0 bytes**: an empty rules file, so nothing is refused.
- **The root fails on the site's side:** `http://ofertas.cu/` → **500**, 2 456 B, titled «Error de la base de datos».
  WordPress could not reach its database. One request; nothing else was sent.

## What would change it

On 2027-01-05, `http://ofertas.cu/` once. If it answers 200: the terms it links, then the employment page, then a route.
If it fails again the same way, the card stays `none` and the date moves.
