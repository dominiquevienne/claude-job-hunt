# Board — Expat.com job ads (`www.expat.com/fr/emploi/`, one page per country; measured on Madagascar): **its lists mix employers' offers with job seekers' own posts, and no field tells them apart** — no reader written (#2819)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.expat.com -->
<!-- script: none -->
<!-- countries: MG -->
<!-- terms-read: personal-use · https://www.expat.com/fr/conditions.html · 2026-12-23 -->
<!-- content: measured · **`/fr/emploi/afrique/madagascar/antananarivo/` (linked by the site's own 404 page for the advert a search returned, 15:48:43Z, 200, 108 417 B) shows 14 adverts; their cards carry a title, the poster's name and a category, and no field that says offer or request. 5 of the 14 are worded as a person's own request for work («je cherche du travail», «demande d'emploi», «… disponible»).** A list of offers and CVs that nothing separates · 2026-12-23 -->
<!-- witness: none — the list states no total of its own; 14 adverts were counted on the page, and no reader runs on them · 2026-12-23 -->
<!-- route: none · offers and job seekers' requests share the list unmarked; a reader would have to guess from the wording, and the requests are CVs, which are never read · 2026-12-23 -->

**What it is:** the job section of Expat.com, a forum and classifieds site for expatriates, with a page per country and per
city. Found on 2026-12-23 by a web search during the pilote's coverage pass on Madagascar. Issue #2819.

## The rules and the terms

- **`robots.txt`** (15:47:46Z, 200, 1 757 B): one `*` group. It refuses admin, login, registration, notification, photo,
  newsletter and employer paths and `/forum/*.html$`. `/fr/emploi/` and its country, city and advert pages are open
  (`allowed()`: True, certain). No `Crawl-delay`.
- **Terms** (`/fr/conditions.html`, linked from `/fr/`, 15:48:03Z, ~60 000 characters, read before any list):
  - The content may not be reproduced, modified or exploited without Expat.com's written consent.
  - «Toute copie partielle ou totale, à des fins publicitaire ou commerciale … est strictement interdite».
  - Nothing names robots, scraping, automated access or AI.
  - So: `personal-use`.

## Why there is no route

- **How the list was reached:** the search returned an Antananarivo advert that now answers 404. The site's own 404 page
  links `/fr/emploi/afrique/madagascar/antananarivo/`; `/fr/emploi/` itself links only a few countries, and not Madagascar.
- **Offers and requests share the list unmarked.** That list, «Dernières offres d'emploi à Antananarivo», shows 14 adverts:
  - Each card carries a title, a category and **the poster's own name**.
  - No class, label or field says whether the post is an employer's offer or a person's request for work. The site's
    breadcrumbs say «Demande d'emploi» on some category pages, but not on the cards.
  - **5 of the 14 are worded as requests** («je cherche du travail», «demande d'emploi», «nounou … disponible», «en recherche de poste»).
- **A reader would have to guess.** It would sort the two from the title's wording. That is a semantic defect no predicate
  guards: a request worded like an offer would be emitted, with a private person's name on it. Job seekers' posts are CVs,
  and CVs are never read.
- **So no reader is written.** The card is reopened if the list marks offers and requests apart, for example by a filter
  of its own.
