# Board adapter — Diandza (`www.diandza.ga`, Gabon, #2536): the public employment service's offer site (PNPE, formerly ONE) — **4 offers closing today or later, of the 15 published on 2026-12-21**; adapter `diandza.py`, the Firestore query the page sends

<!-- verified: 2026-12-21 -->

<!-- hosts: www.diandza.ga, diandza.ga -->
<!-- script: diandza.py -->
<!-- countries: GA -->
<!-- terms-read: no-clause · https://www.diandza.ga/site/conditionsgenerales · 2026-12-20 -->
<!-- content: measured · **`diandza.py jobs`, 2026-12-21 08:00:25–08:00:35Z, exit 0, under Claude-User: the Firebase configuration read from the 4th of the 4 scripts `/` names, then ONE Firestore query — the collection group the page lists, `isPublished == true`, with an explicit projection of the offer's own fields: 15 published offers (the page's «Offres d'emploi 15»), 4 emitted (closing 2026-12-21 to 2026-12-29), 11 past their closing date, 0 undated, 0 unreadable, 0 fields outside the projection** · 2026-12-21 -->
<!-- witness: the page's own «Offres d'emploi 15», against 15 published documents read · 2026-12-21 -->
<!-- route: http · 4 · 2026-12-21 -->
<!-- witness-before: a tab read «Offres d'emploi 15», 4 a page · 2026-12-20 -->

**Found by the pilot's coverage of countries with four adapters** (2026-12-19). Gabon had four
adapters, none of them the public employment service. The Office National de l'Emploi (ONE) became
the Pôle national de promotion de l'emploi (PNPE), and the press names its platform `diandza.ga`
(set up by the employment ministry). The page calls itself «Site Officiel de Publication des Offres
et des Programmes d'Accompagnement à l'Emploi en République Gabonaise». The older `ediandza.ga` has
no DNS (2026-12-19).

## The route: the page's own Firestore query (owner, 2026-12-21, Q80: «oui»)

- **`robots.txt` is not a rules file:** it answers 200 with the app's HTML shell (4 167 B,
  byte-identical to `/`, 2026-12-19). No rule can be read, so none is honoured or claimed.
  `firestore.googleapis.com/robots.txt` answers 404 (2026-12-21): no rules.
- **Nothing is rendered by the server.** `/` is a Nuxt single-page app; its list is read in the
  browser from Firebase / Firestore (project and web key in the page's own bundle).
- **The key is read from the page's configuration on every run** (the scripts `/` names, in its
  order) and is written nowhere in the repository and never printed. Missing → exit 6, Firestore
  not asked.
- **One query, the page's own:** the collection group the list reads (`offreEntreprise`), where
  `isPublished == true` — the page sends it to count «Offres d'emploi N» and pages the same query
  4 at a time. No other collection, no wider query, no sign-in of any kind, no cookie.
- **An explicit projection.** The query asks only for the offer's own fields (title, contract,
  posts, town, closing and posting dates, experience, skills, diplomas, languages). An answer that
  carries any other field stops the run and nothing is emitted.
- **Only offers whose own closing date is today or later are emitted**; the run states that count
  against the published total.

```
diandza.py jobs [--limit N]
```

## Fallback: what a tab shows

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

**Never:** an account, «Inscription», «Connexion», «Postuler», or any Firestore read but the one above.

**Ticket:** #2536.
