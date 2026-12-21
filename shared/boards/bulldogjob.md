# Board measurement — Bulldogjob (`bulldogjob.pl`, Poland): an IT board — **a real tab is served `/companies/jobs` without a visible challenge: 50 adverts a page, 15 pages**; our client gets Cloudflare's «Just a moment...» (403 ×2), so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: bulldogjob.pl -->
<!-- script: none -->
<!-- countries: PL -->
<!-- terms-read: no-clause · https://bulldogjob.pl/terms/general · 2026-12-21 -->
<!-- content: measured · **a real tab, 2026-12-10: `/companies/jobs` served at 07:22:11 UTC, no challenge shown, «(100+) Oferty pracy IT»; 07:24:19–07:24:23 UTC, through its own pager: page 1 holds 50 advert ids, page 2 holds 50, none in common, page 15 (the last) holds 30.** 100 distinct ids were compared; 14 × 50 + 30 = 730 is a product, not a count · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://bulldogjob.pl/companies/jobs` 403 ×2 «Just a moment...» (5 528 / 5 531 B, md5 531a0456437b / df1a1715457c, moving) at 18:45:09 and 18:45:14 UTC; guard taken in a separate step: `*` group, allowed, certain. This is the Q40 case (a challenge to the client): no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->
<!-- route: browser · 100 · 2026-12-10 -->

**What it is:** a Polish IT job board, cited with No Fluff Jobs and Just Join IT. Its host and the
list path `/companies/jobs` (with `?page=N` and `/s/<filter>,<value>` filters) come from search results
(the dedicated search of 2026-12-09, which the pilot asked for). Nothing was composed.

**Rules:** `*`, allowed and certain. The rules do not refuse us; Cloudflare does.

**Q40:** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**Never:** any attempt past the challenge, sign-in, an advert page.

## The tab of 2026-12-10

**The recipe.** Open `/companies/jobs`; read the advert ids (50 a page); follow the page's own pager,
whose items are buttons. The address then becomes `/companies/jobs/s/page,2`. Stop at the first
challenge or sign-in. **Internships are mixed in** («Staż»), to be counted apart. No advert was opened.

## The terms of use: no clause on automated access

**Read on 2026-12-21 (#2273, Q77), from the PDF the owner downloaded.** «Regulamin Serwisu Internetowego bulldogjob», 12
pages, the document behind the footer's «Regulamin» (`https://bulldogjob.pl/terms/general`). That address answers 403 to
our client (2026-12-13), so it was not requested again.

- **No clause names robots, scraping or automatic means, and no sum is set.**
- **§ 16 ust. 3** (Prawa autorskie Serwisu) is the only restriction on use: «Pracodawca, Użytkownik oraz osoby trzecie nie są
  uprawnione do kopiowania, modyfikowania, reprodukcji, dystrybucji lub pobierania w całości lub części treści Serwisu.»
  (the employer, the user and third parties may not copy, modify, reproduce, distribute or download the Service's content,
  in whole or in part).

**The reading applied** (pilot, 2026-12-21): `no-clause`, with the Kalibrr reading (`shared/reading-terms.md`). § 16 ust. 3
is about the Service's *content*. The recipe keeps only the facts of the record (title, employer, place, date, link), read
from the list for one person's own search. It never keeps or republishes the text of an advert, and never opens an advert page
(see **Never**, above).
