# Board adapter — Lavoro per te Puglia (`lavoroperte.regione.puglia.it`, Italy): Apulia's public employment service — **845 stated, 845 read in a real tab on 2026-12-16 (57 pages of 15); `route: browser`, no script**

<!-- verified: 2026-12-16 -->

<!-- hosts: lavoroperte.regione.puglia.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://www.regione.puglia.it/note-legali · 2026-12-16 -->
<!-- content: measured · **one real tab, 2026-12-16 18:02–18:05Z: `/offerte-lavoro/vacancy/cerca` set to 15 a page by its own selector, then turned by its own pager to «57 di 57»: 845 cards, 845 distinct advert addresses, none repeated; 51 «DECRETO FLUSSI», 36 «iscrizione elenco» pools, 758 others. Two adverts opened: each carries a `JobPosting` with `validThrough`, and the oldest listed (posted 2025-05-15) runs to 2026-12-17** · 2026-12-16 -->
<!-- witness: the site's own «845 risultati»; 845 distinct cards read, equal · 2026-12-16 -->
<!-- route: browser · 845 · 2026-12-16 -->

**The terms were not read**, on three dates. The portal's home page links its terms to `www.regione.puglia.it/note-legali`, and that host did not answer us:
- **2026-12-10:** the terms address did not answer in time.
- **2026-12-12:** `robots.txt` and `/note-legali` timed out over HTTP (09:16–09:22Z); two Chrome tabs ended on Chrome's error page (09:24–09:26Z).
- **2026-12-16:** `robots.txt` (17:30:05–17:32:41Z) and `/note-legali` (17:35:11–17:37:47Z) timed out over HTTP; one Chrome tab, opened at 17:37:5xZ, ended on Chrome's error page (read 17:40:3xZ) and was closed without a click.

**Work goes on, by the pilot's decision of 2026-12-12 (#2207):** «not read» is not «forbidden», and the portal's own `robots.txt` answers 404, so it sets no rules. The route stays a tab: never a script, never a replay of the page's partial requests (#1936). Read the terms the day the host answers.

**Witness, 2026-12-16** (one real tab, 17:41–17:43Z, no visible challenge, pages turned by the site's own pager): `/offerte-lavoro/vacancy/cerca` states «845 risultati», «1 di 169». Pages 1, 2 and 3 hold 5 offers each, 15 in all, none repeated; all «Pubblicata oggi». **5 of the 15 are «DECRETO FLUSSI»** notices (2 on page 1, 3 on page 2), counted apart. One is a protected-category notice («ART. 18 L. 68/99»), a real vacancy.

**What it is:** The regional employment service (ARPAL Puglia), in no card and no issue before. Same software as Emilia-Romagna's (`lavoroperte-it`), whose route is a tab too.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

## What a session does, from a tab

1. Open `https://lavoroperte.regione.puglia.it/offerte-lavoro/vacancy/cerca`. No sign-in, no challenge (2026-12-16). The page runs its own search on load. **The server remembers the page last shown in the session**, so check «1 di N» and press «Prima Pagina» if needed.
2. Set the page's own «5 / 10 / 15» selector to 15, and filter first with the panel on the left (contract, hours, languages, education, licence, source, «Eures») when only part of the region is wanted.
3. Read each card (`div.job-summary`):
   - the title (`a.job-link`), whose address `/offerte-lavoro/<province>/<slug>/<id>` ends in the **id to record**. The slug names the ISTAT occupation, not the title;
   - the posting date (`time.timeago`, its `datetime`);
   - the publisher (`.company-name`, ARPAL PUGLIA for 843 of 845);
   - the tags: contract, place «Town (XX)», education, language.
4. Turn the page with «Pagina Successiva» and wait until «k di N» changes. **Set what was read against the page's own «N risultati».**
5. **Count apart, never as plain vacancies:**
   - «DECRETO FLUSSI»: the immigration quota (51 of 845);
   - «PR.O.N.T.O. I.D.O. … ISCRIZIONE ELENCO SPECIALIZZATO» and «AVVISO PUBBLICO PER LA FORMAZIONE DELL'ELENCO»: calls to join a pool, not vacancies (36 of 845).
   Traineeships («TIROCINIO», 6) and protected-category notices («ART. 18 L. 68/99», 8) are real openings: keep them, and say which they are.
6. The list held no expired advert on 2026-12-16: the oldest card, posted 2025-05-15, has a `validThrough` of 2026-12-17. The advert page shows «Scade il» and carries a `JobPosting` (`datePosted`, `validThrough`). Read it there when the closing day matters, and drop what has passed it.

**Not only Apulia:** 31 cards carry «(UE)» (EURES, abroad), and 12 are placed in other Italian provinces (PD, RA, VI, MT and others).

**Traps:**
- **Over plain HTTP the page says «Nessun risultato»: that is not an empty board.**
- The list is filled by the page's own partial requests: never replay them from a client (#1936). The tab turns the pages itself.
- **Some notices serve the immigration quota** («DECRETO FLUSSI», D.P.C.M. 02/10/2025): employers must publish them first. Count them apart.
- 5 a page by default: set 15 first.

**Ticket:** #2207 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
