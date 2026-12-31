# Board — Isarta (`isarta.com`, Canada — Québec): the Québec board for communication, marketing, web and sales jobs — **browser route: a tab on the site's own «Canada» list (`/cgi-bin/emplois/jobs.cgi?…&rpp=100`), newest first, about 100 cards on 2026-12-31 (30/12/2026 back to 19/12/2026); the site states no total** (#2907)

<!-- verified: 2026-12-31 -->

<!-- hosts: isarta.com, www.isarta.com -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: no-clause · https://isarta.com/emplois/politique.php · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge: `isarta.com` opens a site chooser (Canada / France); its «Canada» link is a GET address on `/cgi-bin/emplois/jobs.cgi` with `rpp=100`, sorted by update date, newest first; «TOUS LES EMPLOIS», about 100 cards, dated 30/12/2026 back to 19/12/2026; category tabs and a list/map view; «Voir plus d'offres d'emploi» at the bottom is an element with no `href` (script). A card gives title, employer, city, contract type, a salary when present and «Publiée :» or «Actualisée :» with a DD/MM/YYYY date; its link is `/emplois/?job=<id>`, which redirects to `/cgi-bin/emplois/pm.cgi?action=display&login=<id>`, the full text in an `<article>`.** No total stated in the text read · 2026-12-31 -->
<!-- witness: none stated — the list prints no total; report «n read, newest DD/MM/YYYY, oldest DD/MM/YYYY», a sample of the newest, never «all» · 2026-12-31 -->
<!-- route: browser · 100 · 2026-12-31 -->

**Issue #2907.** Isarta is a Québec job board for communication, marketing, web, IT and sales. The same site has a French edition (the chooser's «France»); this card reads only the Canadian list.

## Rules and terms

**Rules** (`bin/fetch-body.py` as Claude-User, 2026-12-25 17:01:30Z: 200, 1 417 B, md5 4cf5ae10dd53; re-read in the pilot's tab, 2026-12-31): `User-agent: *`, `Allow: /`, four sitemaps. Among the `Disallow` lines: `/cgi-bin/emplois/search_ca.cgi*`, `/cgi-bin/emplois/search_qc.cgi*`, `/cgi-bin/jobs_legacy*`, `/cgi-bin/emplois/candidature_externe.cgi*`, `*monopage=1`, and a few `*login=<id>` values for particular ads. **`/cgi-bin/emplois/jobs.cgi` and `/emplois/?job=` are not refused.**

**Terms: no-clause.**
- `/employment/terms.php` (read by `code`, 2026-12-25 17:11:54Z): the only robot clause is «use a robot or similar program that may damage the operation of the site».
- `/emplois/politiques` → `/emplois/politique.php` (the Canadian footer's own link, read in the pilot's tab, 2026-12-31; «Dernière mise à jour : 27 septembre 2025»): § 6 forbids only «utiliser un robot ou programme similaire pouvant endommager le fonctionnement du site». **A ban conditioned on harm is not a ban on automated reading** (`shared/reading-terms.md`). Its other bans cover collecting information about other users and copying the user directory, not ads. § 4 allows downloading «à des fins personnelles» and forbids commercial redistribution without permission: a scan for the user is personal use, and nothing is redistributed.

**On by default.**

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab isarta --url https://isarta.com/` first (SKILL.md); any exit but 0 → open no tab.
2. Open `https://isarta.com/`, which shows the site chooser, and follow its **«Canada»** link. Its address is the site's own (a `jobs.cgi` GET with `choix=QC`, `sortby=sortable_update_date`, `reverse=yes`, `rpp=100`); **no parameter is changed or added by us**. **A check that lifts by itself is waited out and read after (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Read the cards in rendered order. The list prints no total: the run says how many it read and the date span.
4. **More than the first 100:** «Voir plus d'offres d'emploi» is the site's own control (a script, no `href`). It was not clicked on 2026-12-31, so what it loads is not measured. The default is the first page only, a declared sample of the newest.
5. Each card's own link is the record's address, **as the page gives it**: `/emplois/?job=<id>`. Never the address it redirects to, and never an address whose `login=` the rules refuse.

**A card:** title, employer, city, contract type («Permanent - Temps plein» …), a salary when present («De 65000 $ à 72000 $ par an», «À partir de 29 $ par heure»), and «Publiée : DD/MM/YYYY» or «Actualisée : DD/MM/YYYY».

**The record:**
- `id` and `ledger_id` `isarta:<id>`, the number after `?job=`;
- `title`, `employer`, `place` (the city), `contract`, `url`;
- the salary as printed, with its amount(s), currency CAD and period («par an», «par heure») when the phrase gives them;
- `posted_at` from «Publiée :»; **«Actualisée :» is an update, not a publication**: it goes to `updated_at` and `posted_at` stays null.

**Traps:**
- **The list is sorted by update date**, so a renewed old ad sits at the top beside a new one. «Actualisée» marks it.
- **`*login=<id>` refusals are per ad:** an ad whose redirected address carries a refused `login=` is not opened (its card may still be listed).
- `*monopage=1` and the `search_*.cgi` paths are refused: the search form is never used.
- The France edition is another country: never mixed into the Canadian list.

**Not measured on 2026-12-31:** what «Voir plus d'offres d'emploi» loads, an ad's `<article>` fields, and whether the server body of the list carries the cards (a plain-HTTP route is likely, the list being CGI, but no server body was read). «API et intégrations» (`/recrutement/xml_integration.php`) was not read.

**Never:** an account, the CV bank, the external-application CGIs, the search CGIs, a phone number or an e-mail address from an ad.
