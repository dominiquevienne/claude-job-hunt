# Board — Mali Baara (`malibaara.com`, Mali): a Malian job board, a React application — **browser route: a tab on `/jobs/search`, the cards read in rendered order against the list's own «Affichage de N offres d'emploi»; 37 stated on 2026-12-31, no pager seen** (#2941)

<!-- verified: 2026-12-31 -->

<!-- hosts: malibaara.com, www.malibaara.com -->
<!-- script: none -->
<!-- countries: ML -->
<!-- terms-read: none-found · https://malibaara.com/ · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge: the menu's «Offres d'emploi» → `/jobs/search`, «Affichage de 37 offres d'emploi», no pager seen; a card gives the title, «Date de Publication: 31 Décembre 2026», «Date Limite: 21 Janvier 2027», a category, a snippet and «Par <employer>»; an ad is `/jobs/details/<numeric id>` (16716). A training item («FORMATION SUR LA POLITIQUE DE REMUNERATION ET GESTION DE LA…») shows among the offers.** No ad page opened · 2026-12-31 -->
<!-- witness: the list's own «Affichage de N offres d'emploi» (37 on 2026-12-31), against the distinct `/jobs/details/<id>` read — trainings set aside are counted apart · 2026-12-31 -->
<!-- route: browser · 37 · 2026-12-31 -->

**Issue #2941.** Mali Baara lists job offers, calls for tenders and trainings for Mali. Its server body is an application shell (React): the list, the rules and the footer render client-side only.

## Rules and terms

**Rules:** `https://malibaara.com/robots.txt` serves the application shell, to our client (2026-12-25) and in a tab (2026-12-31: the home page's menu and footer render), not a rules file. No rules were read: an absence of rules, `certain: False` (#283).

**Terms: none-found** (owner, Q96: «En l'absence de terms of use après recherche, l'adaptateur est mergé»).
- 2026-12-25, `code`: the home page's server body (200, 5 135 B, 17:26:53Z) is the shell, with no link in it.
- 2026-12-31, the pilot's tab: the rendered footer links «Politique de confidentialité» (`/pages/privacyPolicy`) and the archives of offers and tenders, and **no terms of use**. The privacy policy covers personal data and cookies, with **no clause on automated access**.

**On by default.**

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab malibaara --url https://malibaara.com/jobs/search` first (SKILL.md); any exit but 0 → open no tab.
2. Open `https://malibaara.com/` and follow the menu's «Offres d'emploi» (`/jobs/search`), or open `/jobs/search`. **A check that lifts by itself is waited out and read after (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Wait for the list to render (the server body is a shell), then read the head «Affichage de N offres d'emploi» (the witness) and the cards in rendered order.
4. **No pager was seen on 2026-12-31** with 37 offers. If one shows, follow only the site's own controls; no address is composed. If fewer cards render than N states, say «n read of N stated».
5. Each card's own link is the record's address, **as the page gives it**: `/jobs/details/<id>`.

**A card:** the title; «Date de Publication: DD <Mois> YYYY»; «Date Limite: DD <Mois> YYYY» (French month names, «Décembre», «Janvier» …); the category (Administration, Santé - Vétérinaire, Mines - Industrie - Production …); a snippet; «Par <employer>».

**The record:**
- `id` and `ledger_id` `malibaara:<id>`, the numeric id of the card's own link;
- `title`, `employer` (after «Par »), `category`, `url`;
- `posted_at` from «Date de Publication», `closes` from «Date Limite», both read with the French month names; a date that does not parse stays null, and its text is kept;
- the snippet's length only.

**Traps:**
- **Trainings are not offers.** An item «FORMATION SUR LA POLITIQUE DE REMUNERATION ET GESTION DE LA…» shows among the offers on 2026-12-31. A card whose title begins «FORMATION» (or that is not a `/jobs/details/` address) is set aside and counted apart: «n offers, k trainings set aside, of N stated».
- The site also carries calls for tenders and their archives: never read as offers.
- The rendered `robots.txt` looks like the home page: it is not a permission, only an absence of rules.

**Not measured on 2026-12-31:** an ad page (its fields), and whether N counts the training items.

**Never:** an account, a CV, a candidate's page, the archives, a phone number or an e-mail address from an ad.
