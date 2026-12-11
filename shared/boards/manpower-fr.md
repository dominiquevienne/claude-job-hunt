# Board measurement — Manpower France (`www.manpower.fr`): the staffing network's French board — the declared client still gets a Cloudflare challenge, and a connected tab is served the list directly: «10 offres sur 12432»; `route: browser`, no script

<!-- verified: 2026-12-08 -->

<!-- hosts: www.manpower.fr, manpower.fr -->
<!-- script: none -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.manpower.fr/conditions-generales-d-utilisation · 2026-12-10 -->
<!-- content: measured · **a connected tab, 2026-12-08 13:05:40Z (`/`) and 13:06:07Z (`/offre-emploi`), was served both pages directly — no interstitial** (title «Découvrez plus de 20 000 offres d'emploi», a marketing line); the list states **«12432 offres»** and «10 offres sur 12432», ten advert links of the shape `/offers/<7 characters>/<10 digits>`; no JSON-LD `JobPosting`, no `__NEXT_DATA__`. The declared client got «Just a moment...» (403) the same morning (01:33Z, #1112). `Crawl-delay: 10` was honoured between the two pages (≥ 20 s) · 2026-12-08 -->
<!-- witness: the list's own «12432 offres», read once in a tab — a statement of the board, not our count · 2026-12-08 -->
<!-- route: browser · 12432 · 2026-12-08 -->
<!-- content-2026-10-09: indeterminate · **THE RULES OPEN AND THE HOST SETS ITS OWN RATE — `Crawl-delay: 10`**, read on 1 661 B (`state: read`, `certain: True`, group `*`, in a turn distinct from every retrieval): the 32 refusals are the Drupal default on assets (`/misc/*.css$`, `/modules/*.js?`, …) and **not one of them names a path a board would serve**, so nothing written refuses the adverts. **AND THE TRANSPORT ANSWERS 403 WITH AN ANTIROBOT CHALLENGE**: `GET /` returned **HTTP 403, 5 641 B**, and the identity of the body is what decided — `<title>Just a moment...</title>`, the words `Cloudflare` and `challenge` present. **THE FINGERPRINT MOVES BETWEEN TWO FETCHES OF THE SAME URL AND I CHECKED THAT BEFORE COMPARING ANYTHING**: md5 50b0cac02753 then 356d96172b9c at the same 5 641 B, and the diff is **two lines, both a CSP nonce** (`nonce-oeCNP123oUXT1ozwA94J0m` against `nonce-GoRHY1CkDMMeDH1aMOvZnc`) — so any comparison of this body's md5 against another host's is void, which is exactly why the two fetches came before the comparison and not after. **WHY THE BROWSER ROUTE DOES NOT OPEN HERE**: the decision of 07.09.2026 drives the browser when the rules open and the infrastructure refuses — but borne 2 comes first, and a control titled «Just a moment...» with a moving fingerprint is an antirobot challenge, which is never defeated and is never handed to the plugin's user to defeat. **TWO REQUESTS, TEN SECONDS APART BECAUSE THE HOST ASKED FOR TEN, AND NOTHING RETRIED.** This is a measurement to redo the day something changes on the host's side — never a renunciation, and never a verdict on the board. METHOD: guard on the exact URL in a turn distinct from the retrievals; `bin/fetch-body.py`, both refusals kept under `--allow-refusal` so their status travels in their record** · 2026-10-09 -->
<!-- terms: forbids-automation · article 6.4 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 6.4:

> «Utiliser des systèmes automatisés ou des logiciels (tels que, sans s’y limiter, des bots, robots ou tout autre moyen) visant à effectuer du screen scraping, web scraping et/ou tout autre outil pour accéder, interroger, collecter, copier, extraire les données du Site, à moins qu’une telle utilisation des Services soit explicitement autorisée par Manpower»

In English: it is forbidden to use automated systems or software (bots, robots or any other means) to access,
query, collect, copy or extract the data of the site, unless Manpower explicitly allows it.

<https://www.manpower.fr/conditions-generales-d-utilisation>, read 2026-12-10.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the
user writes `boards.manpower-fr.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j),
`checked_run.py tab manpower-fr` answers «off»: no tab is opened on it, and the scan report names it as not read, with the
clause. With the line it is read as before, in the user's name. The refusal stands either way (#2315).

## Measured 2026-10-09 — open rules, a ten-second rate, and a challenge

```
robots.txt        1 661 o   state read, certain True · groupe *
  Crawl-delay          10   <- l'allure de L'HOTE, pas la notre
  32 refus                  le defaut Drupal sur les ASSETS : /misc/*.css$ /modules/*.js? ...
                            aucun ne nomme un chemin qu'un board servirait
  sitemaps                  aucun declare
/ (racine)                  **HTTP 403**, 5 641 o
  title                     « Just a moment... »        <- le discriminant
  marqueurs                 Cloudflare · challenge
  empreinte MOUVANTE        md5 50b0cac02753 puis 356d96172b9c, meme taille
  la cause                  2 lignes : un nonce CSP (nonce-oeCNP... / nonce-GoRHY...)
```

**Pourquoi ce n'est pas la route navigateur.** La décision du 07.09 ouvre le navigateur quand les règles ouvrent et que l'infrastructure refuse — **mais la borne 2 passe devant** : un contrôle antirobot ne se déjoue pas, et il n'est jamais demandé à l'utilisateur du plugin de le déjouer. *Donc INDÉTERMINÉ, deux requêtes, aucun réessai.*

**Ce qui reste à établir :** tout, et la mesure se refait le jour où l'hôte a changé — pas en réessayant celle-ci.

## Tab measurement, 2026-12-08

Lot du pilote du 08.12 (cd), règle d'`ab` : un onglet connecté, `navigate` seul, sans rechargement, interstitiel, widget ni case cochée — page servie = borne 0 et la route navigateur compte ; « Un instant… » / Turnstile = borne 2, onglet abandonné. Garde prise sur l'URL exacte (`allowed()` True) dans un appel distinct, avant l'onglet. `/` and `/offre-emploi` (`allowed()` True, `certain: True`, `crawl_delay: 10`) were served without any challenge, 13:05:40Z and 13:06:07Z. Count stated: **12432 offres**, 10 per page. The HTTP client is still refused (#1112, 01:33Z). No adapter: the browser route counts (pilot's rule of 08.12).
