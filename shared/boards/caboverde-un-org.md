# Board adapter — United Nations in Cabo Verde, jobs (`caboverde.un.org`, Cape Verde): the UN country team's jobs page — **no route: the jobs view renders no row, its filters are refused by the rules and carry no option, and no sitemap is declared** (#2702)

<!-- verified: 2026-12-22 -->

<!-- hosts: caboverde.un.org -->
<!-- script: none -->
<!-- countries: CV -->
<!-- terms-read: personal-use · https://www.un.org/en/about-us/terms-of-use · 2026-12-10 -->
<!-- route: none · `/pt/jobs` renders the Drupal view `view-jobs` with no row and no pager; the filters (`?f[0]=…`) are refused in writing by the `*` group; the rules declare no sitemap, and no address is composed · 2026-12-22 -->
<!-- content: indeterminate · **`/pt/jobs` 200 (2026-12-22 10:08:50Z, 44 636 B, md5 `c4a138522c99`, «Empregos | As Nações Unidas em Cabo Verde»), rules certain and the path allowed: 0 `views-row`, no pager, and both filters («Closing date», «Empregos por Agência») render with no option.** On Eritrea's page (#1821) the same «Closing date» filter listed three months; here it lists none. That points to no open job but does not show it: a view that renders no row cannot be counted · 2026-12-22 -->
<!-- witness: none — the view renders no row and its filters no option; no count is claimed -->

**What it is:** the jobs page of the UN country team in Cape Verde. The UN agencies in Praia (UNDP, UNICEF, WHO and the
others) post their national vacancies there, each as a page with a «Data limite». It uses the same Drupal profile
(`undg_country`) as every `<country>.un.org` site. Found on 2026-12-22 by a web search during the coverage pass on Cape
Verde, which has two adapters (PEPE — IEFP, #693; Vagas CV, #694). Issue #2702.

**Why it was measured:** #1821 (Eritrea) left open whether a bare jobs page renders rows on other UN country sites. On
Cape Verde's it does not either: two sites, the same shape, no row. A route found on the template would open both.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 10:08:15Z): HTTP 200, 2 071 B, md5 `2aec5b515dd7`. The Drupal default:
  `*` allows the site and refuses `/admin/`, `/search/`, the user pages and **every facet filter** (`/*?f[0]=*`,
  `/*&f[0]=*` and their encoded forms). **No `Crawl-delay`** and **no `Sitemap:` line**. `allowed()` opens `/`,
  `/pt/jobs` and `/pt/node/<n>`, `certain: True`. The request goes out under **Claude-User**.
- **Terms**: `/` (10:08:26Z, 200, 166 562 B) links «Termos de utilização», `https://www.un.org/en/about-us/terms-of-use`.
  That page answered **403** to our client today (10:08:35Z, 919 B), so it was not read again. The reading of
  2026-12-10 (`eritrea-un-org.md`, the same document) stands: copies are allowed «for the User’s personal,
  non-commercial use», and no robot is named. `personal-use`: read for one user, it forbids nothing here.

## Why there is no route

- `/pt/jobs` holds the view's form, its two filters and the links «Ver todos os concursos» and «Carreiras na ONU»
  (careers.un.org, the UN's global portal). **No job row.**
- The filters are the view's only other addresses, and the rules refuse them in writing. Under borne 1 that binds every
  route, the browser included.
- Each job page (`/pt/node/<n>`) is allowed, but nothing on the site lists them: no row, no sitemap declared. A search
  engine knows some of them, and a list built from search results would be a guess, not a list.
- **Next control:** with the next pass on #1821. If the view ever renders rows, the template opens for both sites.
