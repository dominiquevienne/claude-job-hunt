# Board adapter — Agence Emploi Jeunes (`agenceemploijeunes.ci`, Côte d'Ivoire, #2531): the public employment agency's offer list, rendered by the server page after page; `aej.py` reads every page and emits the offers whose last day is not past

<!-- verified: 2026-12-19 -->

<!-- hosts: agenceemploijeunes.ci, www.agenceemploijeunes.ci -->
<!-- script: aej.py -->
<!-- countries: CI -->
<!-- terms-read: no-clause · https://agenceemploijeunes.ci/conditions-generales · 2026-12-19 -->
<!-- content: measured · `robots.txt` (19:00:47Z, 24 B): `User-agent: *` with an empty `Disallow:`, so everything is open, certain; no `Crawl-delay`, so the 2 s are ours. `/offres-emploi?show_all=1` (19:03Z), the address the page writes as `all_offers_url`: a Laravel paginator in the page's `data-page`, 12 a page, `last_page: 14`, `total: 167`, `postes 1408`. **Live run 19:04:24–19:06:39Z: 14 pages, 167 distinct references read, 167 emitted, exit 0**; last days 2026-12-20 to 2028-07-28; 122 traineeships («STAGE…»), 42 with the employer withheld by the site · 2026-12-19 -->
<!-- witness: the paginator's own `total` (167), and the run read 167 distinct references · 2026-12-19 -->
<!-- route: http · 167 · 2026-12-19 -->

**Found by the pilot's coverage of countries with four adapters** (2026-12-19). Côte d'Ivoire had four
adapters, none of them the public employment service. The address was not guessed: a directory of
Ivorian public services and the press name `www.agenceemploijeunes.ci` (it answers on the bare name).
The agency is the State's employment agency for young people. Its home page states 1 533 open posts
across 54 165 offers since it began.

## What the script reads

`/offres-emploi?show_all=1`, then the `next_page_url` each page writes, for as long as it writes one
(at most 40 pages). The site is a Laravel + Inertia app, and the server renders the page's data into
its `data-page` attribute. So a plain GET carries the list, and no request of the app's is replayed.
14 pages on 2026-12-19, 2 s apart.

- **Each row becomes one record:** the reference (the id, e.g. `YOPO-182308-12-2026`), the title,
  the employer, the contract, the sector, the level of education, the place, the regional agency,
  the number of posts, `posted` (`date_publication`) and `closes` (`date_fin`). A row whose last day
  is before today (UTC, Côte d'Ivoire's time all year) is not emitted.
- **`url`** is `/offres-emploi/<reference>`, the page's own route `offres-emploi.show`. It is never
  opened.
- **The list carries no contact.** No offer page is opened.
- **Partial runs (exit 6):** the page cap reached with a next page still written, a later page
  without the list, or a next address outside the list. A first page without the list is a broken
  route (exit 2).

**What to know about the fields.**
- **Most offers are traineeships:** 122 of 167 on 2026-12-19 («STAGE DE QUALIFICATION» 97,
  «STAGE DE VALIDATION» 17, «STAGE» 8). They are real openings of the agency's programmes, so they
  are emitted, and `traineeship: true` says which ones they are.
- **The employer is withheld by the site** on 42 of 167 («Entreprise confidentielle»). `employer` is
  then null.
- **The site writes empty values as the text `None`.** Those are read as no value.

## Terms of use

*Read 2026-12-19 for #2273,* on `/conditions-generales` (the page's own component, read in full).
They bind account holders: give true information, do not impersonate anyone, keep credentials
private, do not use the platform for illegal ends, «Respecter les droits de propriété intellectuelle
de l'AEJ», post nothing offensive. No clause names automated reading, copying or artificial
intelligence. The result is `no-clause`.

**Never:** an account, an application («postuler»), the quiz, a CV or a candidate area.

**Ticket:** #2531.
