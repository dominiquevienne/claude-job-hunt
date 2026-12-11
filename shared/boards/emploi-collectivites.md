# Board measurement — Emploi-collectivités (`www.emploi-collectivites.fr`, France): local-government jobs — **15 adverts a page in a real tab, no total; our client is refused (403)**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.emploi-collectivites.fr -->
<!-- script: none -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.emploi-collectivites.fr/esp_divers/mentions-legales.htm · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:37:57 UTC: the search button without any filter leads to `/offres-emploi-territorial-mobilite`, 15 adverts with the employer, the place, the category and the trade; no pager was found and no total is stated. Our client gets 403 («Access Denied»)** · 2026-12-10 -->
<!-- content: indeterminate · **a real tab, 08:29:08 then 08:29:56 UTC: the page's title displays («Offres d’emploi Fonction Publique») without a challenge, and 0 advert links were found in it; our client gets 403 (456 bytes, «Access Denied»)** · 2026-12-10 -->
<!-- witness: none — no advert was read · 2026-12-10 -->
<!-- route: browser · 15 · 2026-12-10 -->
<!-- terms: forbids-automation · «Web Scraping» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Web Scraping»:

> «Toute forme d’extraction automatisée de données (ci-après dénommée « Web Scraping »), d’aspiration de contenu, ou d’utilisation de robots, scripts, crawlers, ou outils similaires pour collecter, copier, reproduire, ou exploiter en tout ou partie les données, contenus, interfaces, ou fonctionnalités disponibles sur le Site est strictement interdite, sauf autorisation écrite et préalable expresse»

In English: any automated extraction of data («web scraping»), and any use of robots, scripts, crawlers or
similar tools to collect, copy, reproduce or use all or part of the data or content of the site, is strictly
forbidden without express prior written authorisation.

<https://www.emploi-collectivites.fr/esp_divers/mentions-legales.htm>, read 2026-12-10.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the
user writes `boards.emploi-collectivites.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j),
`checked_run.py tab emploi-collectivites` answers «off»: no tab is opened on it, and the scan report names it as not read, with the
clause. With the line it is read as before, in the user's name. The refusal stands either way (#2315).

**What it is:** A French board for local-government posts, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- The refusal to our client is a plain «Access Denied», not a challenge; the rules file answers 403 as well, an absence of rules, not certain.

## The tab of 2026-12-10

**The recipe.** Open a list, set a trade, a department or a word, click «Rechercher», read the cards.

- **15 is what the page shows, not the board's size**: how the rest is reached is not established.
- The trade list «Animation» says that no offer is open today: a true zero for that trade, not for the board.
- The same posts reach the national public-service portal: never sum.

**Ticket:** #2232 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
