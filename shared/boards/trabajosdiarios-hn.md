# Board adapter — Trabajos Diarios Honduras (`hn.trabajosdiarios.com`, Honduras, #2944): the Honduran instance of a regional job-board network; `trabajosdiarios.py` reads the list and the pages it links

<!-- verified: 2026-12-26 -->

<!-- hosts: hn.trabajosdiarios.com -->
<!-- script: trabajosdiarios.py -->
<!-- countries: HN -->
<!-- terms-read: no-clause · https://es.trabajosdiarios.com/terminos-condiciones · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:19:25Z, 79 B): `/` open, `Crawl-delay: 2`. The home page (2026-12-26 03:28:53Z, 169 241 B, md5 6a0086452e48) was read once, only to take its link to `/ofertas-trabajo` (pilot, Q-e). `/ofertas-trabajo` (2026-12-26 03:29:10Z, 282 923 B, md5 e15dd138c983): «Ofertas de Empleo: 1 - 12 de 77 resultados», 12 cards, links to pages 2–7; every card with a company, a place in Honduras and a date (2026-11-26 to 2026-12-22). The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — «de 77 resultados» against 12 cards a page and 7 linked pages · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Honduras named it «à
construire» (and wrongly cited #299, Jobslin Philippines). Only the hn. instance is exercised.
The network's other countries are not declared.

## What the script reads

`/ofertas-trabajo`, then `?page=N+1` only when the page links it (cap 20), paced at the host's
2 s.

- **Each card becomes one record:** title, company (`employer`), place, contract badge
  («Tiempo Completo», «Desde Casa»…), `posted`, and the link `/trabajo/<id>/<slug>` (the id is
  the ledger key).
- The card's excerpt is not carried. An e-mail address or a telephone number in a title or a
  company is withheld and declared.
- **Partial runs (exit 6):** a card with no link or no title, a linked page that fails, the page
  cap reached, or fewer offers than the first page states. A first page with no card is a
  misreading.

## Terms of use

*Read 2026-12-25 17:17:27Z* on the network's `es.trabajosdiarios.com/terminos-condiciones`:
posting rules and data use, with no clause on automated access. The result is `no-clause`.
