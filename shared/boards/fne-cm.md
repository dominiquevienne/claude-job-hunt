# Board adapter — Fonds National de l'Emploi (`fnecm.org`, Cameroon, #2533): the public employment service's offers, listed by its sitemap and read one `JobPosting` per page; `fne.py` emits those whose last day is not past

<!-- verified: 2026-12-19 -->

<!-- hosts: fnecm.org -->
<!-- script: fne.py -->
<!-- countries: CM -->
<!-- terms-read: none-found · https://fnecm.org/ · 2026-12-19 -->
<!-- content: measured · `robots.txt` (19:01:00Z, 367 B) refuses `/api/`, `/public/ajax/`, the dashboards and `/*?lang=` to `*`, and names `sitemap.xml`; `/offres`, `/offre/…` and the sitemap are open, no `Crawl-delay`. `/offres` (19:14:33Z) states «51 offres disponibles», «80 postes à pourvoir»; `sitemap.xml` (19:14:54Z) lists 51 `/offre/` addresses. **Live run 19:16:11–19:17:56Z: 51 offer pages, 51 emitted, exit 0**; last days 2026-12-22 to 2034-07-02; the `JobPosting` `title` is the job LEVEL on all 51 («Cadre» 13, «Agent d'exécution» 11…), the post is the page's `<h1>` · 2026-12-19 -->
<!-- witness: the «N offres disponibles» of `/offres` (51), and the sitemap listed 51 · 2026-12-19 -->
<!-- route: http · 51 · 2026-12-19 -->

**Found by the pilot's coverage of countries with four adapters** (2026-12-19). Cameroon had four
adapters, none of them the public employment service. The address was not guessed: a registration
guide names `fnecm.org` as the Fonds National de l'Emploi's site.

## What the script reads

Three kinds of address, and only those leave: `/offres` (first page, for the count it states),
`/sitemap.xml` (named by `robots.txt`), then each `/offre/<reference>` the sitemap lists. 53 requests
on 2026-12-19, 2 s apart.

- **Each offer page carries one schema.org `JobPosting`.** The record takes `identifier.value` (the
  id, e.g. `NET-OE-2026-009446`), the town and country from `jobLocation`, `posted`, `closes` (from
  `validThrough`, read in Cameroon's time, UTC+1), `employmentType` and `totalJobOpenings`.
- **`title` is the page's `<h1>`**, because the `JobPosting`'s own `title` holds the job level
  («Cadre», «Agent de maîtrise»…). That level is kept as `level`.
- **`employer` is null:** `hiringOrganization` is the FNE itself, an intermediary. The employer is
  named only in the description, which is never carried. `published_by` names the FNE.
- An offer whose last day is before today (UTC+1) is not emitted. A contact in a title or level is
  withheld and declared.
- **Partial runs (exit 6):** an offer page that does not answer 200, or one with no `JobPosting` or
  heading. A first page or sitemap that does not answer 200 is a broken route (exit 2).

## Terms of use

*Searched 2026-12-19 for #2273,* from «/». The footer links `/mentions-legales` and
`/politique-confidentialite`. **Both answered 404** (19:02:29Z and 19:14:31Z), and no other legal page
is linked. No terms are published, so the result is `none-found`. The text is re-read when the pages
appear.

**Never:** an account, an application, the CV library (`/cvtheque`), `/api/` or `/public/ajax/`.

**Ticket:** #2533.
