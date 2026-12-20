# Board measurement — Diandza (`www.diandza.ga`, Gabon, #2536): the public employment service's offer site (PNPE, formerly ONE), a single-page app on Firestore; HTTP closed by Q60, 15 offers read in a tab

<!-- verified: 2026-12-20 -->

<!-- hosts: www.diandza.ga, diandza.ga -->
<!-- script: none -->
<!-- countries: GA -->
<!-- terms-read: no-clause · https://www.diandza.ga/site/conditionsgenerales · 2026-12-20 -->
<!-- content: measured · a tab (no challenge) on «/», then «Consultez les offres»: **«Offres d'emploi 15»**, 4 a page with «Precedent / Suivant», the address staying «/»; each card gives the sector, number of posts, title, posting day, contract, town, experience, sometimes level, diploma and skills, and «Date de clôture» (18/12 to 21/12/2026 on page one); no employer and no contact (the terms make every offer anonymous). The data comes from Firestore (project `oneapp-f38fb`, collection «offres») with the Firebase web key the bundle carries — **the HTTP route is closed by Q60**, and no request was ever sent to Firestore · 2026-12-20 -->
<!-- witness: the page's own «Offres d'emploi 15» · 2026-12-20 -->
<!-- route: browser · 15 · 2026-12-20 -->

**Found by the pilot's coverage of countries with four adapters** (2026-12-19). Gabon had four
adapters, none of them the public employment service. The Office National de l'Emploi (ONE) became
the Pôle national de promotion de l'emploi (PNPE), and the press names its platform `diandza.ga`
(set up by the employment ministry). The page calls itself «Site Officiel de Publication des Offres
et des Programmes d'Accompagnement à l'Emploi en République Gabonaise». The older `ediandza.ga` has
no DNS (2026-12-19).

## Why no script

- **`robots.txt` is not a rules file:** it answers 200 with the app's HTML shell (4 167 B,
  byte-identical to `/`, 2026-12-19). No rule can be read, so none is honoured or claimed.
- **Nothing is rendered by the server.** `/` is a Nuxt single-page app; the four `_nuxt/*.js`
  bundles (read 2026-12-20, 01:29Z) show no API of the site's own. The offers come from **Firebase /
  Firestore**, project `oneapp-f38fb`, collection «offres», read with the Firebase web key shipped in
  the bundle (`apiKey: "AIza…"`, counted, never copied).
- **Q60 (owner, 2026-12-14):** a key or token taken from the bundle closes the HTTP route. No request
  was sent to Firestore, and the pilot has put the key question to the owner with Q78 (TECHGHIL).
  If the owner opens it, a script reads the same collection the page reads; until then the route is
  the tab.

## What a tab shows

«Consultez les offres» on «/» opens the list in place (the address stays «/»). On 2026-12-20:
**«Offres d'emploi 15»**, 4 a page, «Precedent / Suivant», filters by category and town. Each card:
sector, number of posts, title, posting day, contract (CDI, CDD…), town, required experience, and
sometimes the level of education, the diploma and the wanted skills, then «Date de clôture».
«Lire Plus» opens the offer, «Postuler» an application — **never clicked**.

**No employer, no contact.** The terms (4.2) say every offer is anonymous: the employer gives its
name to the PNPE, not to the reader.

## Terms of use

*Read 2026-12-20 for #2273,* in a tab, on `/site/conditionsgenerales` (the footer's «Règles et
conditions d'utilisation»). They cover company accounts, the job seeker's area, recruitment law, the
rules for publishing offers («L'accès aux offres d'emploi doit être gratuit»), illegal content, links
and liability. Article 7 protects the **Diandza brand** and third parties' images and drawings. **No
clause names automated reading, copying of offers, or artificial intelligence:** `no-clause`.

**Never:** an account, «Inscription», «Connexion», «Postuler», Firestore, or the bundle's key.

**Ticket:** #2536.
