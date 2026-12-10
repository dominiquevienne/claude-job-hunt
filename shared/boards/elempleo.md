# Board measurement — elempleo.com (`www.elempleo.com`, Colombia): «23754 ofertas de empleo»; the pager's own links `/co/ofertas-empleo/N` are server-rendered, 20 a page, 1 188 pages; adapter to build (#2003)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.elempleo.com -->
<!-- script: none -->
<!-- countries: CO -->
<!-- content: measured · **`/co/ofertas-empleo/` (200, 731 460 B, 16:30:26 UTC) and `/co/ofertas-empleo/2` (200, 730 797 B, 16:34:53 UTC), plain GETs by `fetch-body.py` as Claude-User with no other header: 20 adverts each, server-rendered, `pageIndex` 2, `pageResultSize` 20, `totalPages` 1188, `totalRecords` 23749; page 2's address is a link the page itself writes in its rendered pager; 11 of page 2's 20 were already on page 1 read 4 min earlier — cause not established** · 2026-12-09 -->
<!-- witness: the board's own «23754 ofertas de empleo» (tab, 16:33 UTC) and `totalRecords` 23749 (page 2, 16:34 UTC) · 2026-12-09 -->

**What it is:** named in search results as Colombia's largest job search engine, a member of the
Servicio Público de Empleo network.

**Rules (2026-12-09):** the guard was taken on each exact path in a separate step. `/co/ofertas-empleo/`
and `/co/ofertas-empleo/2 … /6` fall under `*`, and ClaudeBot and Claude-User are both allowed.

**The search XHR is not the route.** Filters and search go through `$.ajax({method:"POST",
headers:{__RequestVerificationToken:e.seurityApiToken},url:A,…})` (`ResultJobOffers.min.js`), where
`A` is `data-webapi-search`. That is an anti-forgery token, so the stop rule of 08.12 applies. It is
never sent.

**The route is the pager the page writes.** In a tab (16:33 UTC, no challenge, no `target=_blank`
advert), the rendered pager links `/co/ofertas-empleo/2 … /6` and «Next» → `/co/ofertas-empleo/2`. A
plain GET of `/co/ofertas-empleo/2`, validated by the pilot and read once, returns **20 adverts
server-rendered**, plus the page's own state: `pageIndex` 2, `pageResultSize` 20, `totalPages` 1188,
`totalRecords` 23749. Adverts are `/co/ofertas-trabajo/<slug>-<id>`, listed in a JSON-LD
`ItemList` (`numberOfItems: 20`).

**Unexplained:** 11 of page 2's 20 adverts were already on page 1, read 4 minutes earlier (16:30:26
→ 16:34:53). The order is newest first and the total moved (23754 in the tab, 23749 on page 2). The
cause is not established. **The adapter dedupes by id and prints emitted against `totalRecords`.**

**Constraints:** a full walk is ~1 188 pages, so sample by default and walk them all only under
`--full`. Never `/co/iniciar-sesion`, `GetLoginUrlForOffer`, the alert form (its reCAPTCHA is the
form's, never touched), or CV pages.
