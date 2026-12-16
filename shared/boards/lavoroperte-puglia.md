# Board measurement — Lavoro per te Puglia (`lavoroperte.regione.puglia.it`, Italy): Apulia's public employment service — **845 results stated and paged in a real tab (2026-12-16), 5 a page**

<!-- verified: 2026-12-16 -->

<!-- hosts: lavoroperte.regione.puglia.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://www.regione.puglia.it/note-legali · 2026-12-16 -->
<!-- content: measured · **a real tab, 08:26:29 UTC: `/offerte-lavoro/vacancy/cerca` states «896 risultati», 180 pages; pages 1 and 2 hold 5 offers each, none in common** · 2026-12-10 -->
<!-- witness: the site's own 845; 169 pages of 5 agree with it · 2026-12-16 -->
<!-- route: browser · 845 · 2026-12-16 -->

**The terms were not read**, on three dates. The portal's home page links its terms to `www.regione.puglia.it/note-legali`, and that host did not answer us:
- **2026-12-10:** the terms address did not answer in time.
- **2026-12-12:** `robots.txt` and `/note-legali` timed out over HTTP (09:16–09:22Z); two Chrome tabs ended on Chrome's error page (09:24–09:26Z).
- **2026-12-16:** `robots.txt` (17:30:05–17:32:41Z) and `/note-legali` (17:35:11–17:37:47Z) timed out over HTTP; one Chrome tab, opened at 17:37:5xZ, ended on Chrome's error page (read 17:40:3xZ) and was closed without a click.

**Work goes on, by the pilot's decision of 2026-12-12 (#2207):** «not read» is not «forbidden», and the portal's own `robots.txt` answers 404, so it sets no rules. The route stays a tab: never a script, never a replay of the page's partial requests (#1936). Read the terms the day the host answers.

**Witness, 2026-12-16** (one real tab, 17:41–17:43Z, no visible challenge, pages turned by the site's own pager): `/offerte-lavoro/vacancy/cerca` states «845 risultati», «1 di 169». Pages 1, 2 and 3 hold 5 offers each, 15 in all, none repeated; all «Pubblicata oggi». **5 of the 15 are «DECRETO FLUSSI»** notices (2 on page 1, 3 on page 2), counted apart. One is a protected-category notice («ART. 18 L. 68/99»), a real vacancy.

**What it is:** The regional employment service (ARPAL Puglia), in no card and no issue before. Same software as Emilia-Romagna's (`lavoroperte-it`), whose route is a tab too.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/offerte-lavoro/vacancy/cerca`, filter with «Affina la tua ricerca», read the cards, follow the numbered pager.

**Traps:**
- **Over plain HTTP the page says «Nessun risultato»: that is not an empty board.**
- The list is filled by the page's own partial requests: never replay them from a client (#1936). The tab turns the pages itself.
- **Some notices serve the immigration quota** («DECRETO FLUSSI», D.P.C.M. 02/10/2025): employers must publish them first. Count them apart.
- 5 a page: filter first.

**Ticket:** #2207 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
