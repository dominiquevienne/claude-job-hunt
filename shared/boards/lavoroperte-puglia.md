# Board measurement — Lavoro per te Puglia (`lavoroperte.regione.puglia.it`, Italy): Apulia's public employment service — **896 results stated and paged in a real tab, 5 a page**

<!-- verified: 2026-12-10 -->

<!-- hosts: lavoroperte.regione.puglia.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://www.regione.puglia.it/note-legali · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:26:29 UTC: `/offerte-lavoro/vacancy/cerca` states «896 risultati», 180 pages; pages 1 and 2 hold 5 offers each, none in common** · 2026-12-10 -->
<!-- witness: the site's own 896; 180 pages of 5 agree with it · 2026-12-10 -->
<!-- route: browser · 896 · 2026-12-10 -->

**The terms were not read**, 2026-12-10: The terms address did not answer in time. Read them before any script.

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
