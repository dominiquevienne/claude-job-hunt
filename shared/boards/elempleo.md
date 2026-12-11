# Board adapter — elempleo.com (`www.elempleo.com`, Colombia and Costa Rica): shipped as `elempleo.py` — **CO: the pages its own pager helper writes, `/co/ofertas-empleo/N`, a 5-page sample by default and `--full` for the 1 193; CR: page 1 only, because its pager writes no address; repeats dropped and counted**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.elempleo.com -->
<!-- script: elempleo.py -->
<!-- countries: CO CR -->
<!-- terms-read: forbids-automation · https://www.elempleo.com/robots.txt · 2026-12-10 -->
<!-- content: measured · **`elempleo.py list --country CO,CR`, 2026-12-10 07:59:07–08:01:19Z (one run after the other for the three boards of the 60-day cut), exit 0: CO 5 pages of 1 202 (a sample), 87 distinct, 87 emitted, `totalRecords` 24 036; CR page 1 of 9, 50 emitted; 0 posted more than 60 days ago on either.** **`elempleo.py list --country CO --full`, 2026-12-09 19:58:53–20:44:01Z, exit 6: 1 193 pages, 693 unread (501–1 193, HTTP 500 ×687 and 504 ×6 — no page past 500 is served); 8 172 distinct, 1 828 repeated and dropped, 8 172 emitted, 6 629 of them dated only in weeks (`posted` null); `totalRecords` 23 846.** **`elempleo.py list --country CO,CR`, 2026-12-09 19:58:32–19:58:43Z, exit 0: CO 5 pages of 1 193 (a sample), 77 distinct, 23 repeated and dropped, 77 emitted, `totalRecords` 23 846; CR page 1 of 9, 50 emitted, `totalRecords` 445.** Earlier (ab, #2003): **`/co/ofertas-empleo/` (200, 731 460 B, 16:30:26 UTC) and `/co/ofertas-empleo/2` (200, 730 797 B, 16:34:53 UTC), plain GETs by `fetch-body.py` as Claude-User with no other header: 20 adverts each, server-rendered, `pageIndex` 2, `pageResultSize` 20, `totalPages` 1188, `totalRecords` 23749; page 2's address is a link the page itself writes in its rendered pager; 11 of page 2's 20 were already on page 1 read 4 min earlier — cause not established** · 2026-12-10 -->
<!-- witness: the board's own «23754 ofertas de empleo» (tab, 16:33 UTC) and `totalRecords` 23749 (page 2, 16:34 UTC) · 2026-12-09 -->
<!-- terms: forbids-automation · comment in robots.txt · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in a comment of its `robots.txt`:

> «Use of any device, tool, or process designed to data mine or scrape the content, using automated means, it is prohibited without prior written permission from ELEMPLEO»

<https://www.elempleo.com/robots.txt>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.elempleo.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `elempleo.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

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

## Shipped 2026-12-09 — `elempleo.py` (#2003)

**CO, the route read in the page's own script.** The page carries its state in `data-pagination`
(`pageIndex`, `pageResultSize`, `totalPages`, `totalRecords`). It renders its pager client-side with
the Handlebars helper `newPage`, defined in its own `ResultJobOffers.min.js`. The helper takes the
list's path, drops a trailing `/N`, appends `/<N>` clamped to [1, `totalPages`], and returns the bare
path for page 1. **So `/co/ofertas-empleo/N` is exactly what the pager writes.** The default reads a
declared sample of 5 pages; `--full` reads every page up to `totalPages` (about 40 min at 2 s).

**The server serves no page past 500.** The full CO walk ran on 2026-12-09 from 19:58:53 to
20:44:01Z and exited 6:
- pages 1–500 were read, giving **8 172 distinct adverts emitted** (1 828 repeats dropped) of
  `totalRecords` 23 846;
- **every page from 501 to 1 193 answered HTTP 500 (687) or 504 (6)**, though the pager writes them.

So a walk now stops after 3 server errors in a row. It names the pages it does not ask, counts them
unread and exits partial (6). A 404 between readable pages does not start the count. Whatever lies
past page 500 is not reachable by this route.

**CR is another front end, and its pager writes no address.** Its `ResultJobOffers.min.js` (other
paths, 15 scripts against CO's 26) registers no `newPage`, and every pager click calls the search
request, which is never asked. So **only CR's page 1 is read**: 50 of 445 on 2026-12-09, and the run
line says so.

**Never asked:** sign-in, `GetLoginUrlForOffer`, the alert form and its reCAPTCHA, CV pages, and the
search request with its anti-forgery token. The sign-in, `GetLoginUrlForOffer` and alert addresses are
refused in `gate()` before any request.

**The record** comes from the visible card: title, employer, place, salary, contract and modality
(CO), and the posting date as shown («Hoy», «Publicado 9 Dic 2026»). **A date shown only in
weeks («Hace 2 semanas») gives no day, so `posted` stays null** with the text kept as shown. That was
6 629 of the 8 172 in the full walk, and the run line counts them apart. It never uses the
`data-ga4-offerdata` analytics. Each CO card is rendered twice (the card and a hover copy), and is
read once. The list moves while it is read: in the 5-page sample, 23 cards came back on a later page;
they are dropped and counted. No close date is written, so an advert posted more than `--max-age`
days ago (60 by default) is counted apart and not emitted. «Hace N semanas» is read as 7N days, its most recent
reading. In the full walk of 2026-12-09 the oldest age shown was «Hace 3 semanas», so the cut sets nothing aside there.
