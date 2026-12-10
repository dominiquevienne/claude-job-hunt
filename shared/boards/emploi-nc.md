# Board adapter — Emploi.nc (`emploi.nc`, New Caledonia): the government's online employment service («Service en ligne du Gouvernement») — **the application renders on the server: `/offers/search` carries its offers and states their count, and `emploinc.py` reads every page (123 of 123 on 2026-12-08)**

<!-- verified: 2026-12-08 -->

<!-- hosts: emploi.nc -->
<!-- script: emploinc.py -->
<!-- countries: NC -->
<!-- terms-read: no-clause · https://emploi.nc/cgu · 2026-12-10 -->
<!-- content: measured · **2026-12-08 09:16:27Z: `emploinc.py jobs` read 13 pages of `/offers/search` (`?page=N`, the application's own pager; rules `Allow: /`) — 123 offers against «123 résultats trouvés», 0 unreadable; 60 CDI, 49 CDD, 9 contrats aidés; 99 name their employer, 24 «Anonyme». Title, employer, commune, contract, publication, start and closing dates. The 2026-12-07 reading «no offer in the HTML» was of the home page; the search page renders its offers on the server.** · 2026-12-08 -->
<!-- witness: «123 résultats trouvés. Page 1 sur 13» on `/offers/search` · 2026-12-08 -->
**Found by the New Caledonia search of #1381 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:35–08:38 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, each host's `Crawl-delay` honoured.** The
method is written on #1381; no composed host names. *A measurement, not an
adapter.*

```
_robots.allowed('emploi.nc', '/')   open, certain
GET https://emploi.nc/              200 ×2 — an application shell
```

The route an adapter would take is the application's own data call, which is
the next measure.

## The adapter, 2026-12-08 (#1568) — the search page is rendered on the server

The 2026-12-07 measurement read the home page, whose offers are drawn by a script. The
application is React Router with server rendering (`"ssr":true` in its context), and the home
page links `/offers/search`: read once (`bin/fetch-body.py`, 09:15:05Z, 200, 99 677 B), it carries
ten offer cards in its HTML and states «123 résultats trouvés. Page 1 sur 13». The application's
own pager (`public-offers-page-*.js`, read 09:15:33Z) writes `?page=N`; the rules are
`User-agent: *` / `Allow: /`, so every page is open — no data call had to be found.

`emploinc.py jobs` walks the 13 pages and reports what it read against the stated count: **123 of
123, live at 09:16:27Z**. Each card gives the title as written (it often begins with the number of
posts), the employer as the card names it («Anonyme» on 24), the commune, the contract, and the
publication, start and closing dates. The page's loader data also holds advisers' e-mail
addresses; they are never read. The title goes through an e-mail and telephone scrub (six-digit
New Caledonian numbers in pairs); none was found on this run.

