# Board adapter — Раберу (`raberu.ru`, Russia), a general job board by city: **`raberu.py` reads a city's vacancy list, or a specialisation's, against the count its schema.org `ItemList` states** — off by default, its user agreement forbids scripts and parsers

<!-- verified: 2026-12-23 -->

<!-- hosts: raberu.ru -->
<!-- script: raberu.py -->
<!-- countries: RU -->
<!-- terms-read: forbids-automation · https://raberu.ru/info/user-agreement · 2026-12-23 -->
<!-- terms: forbids-automation · § 4.2.2 · 2026-12-23 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script**: `/moscow/vacancies` (14:47Z) states 11 244 with 37 vacancies on its first page and a pager to 40; `?page=41` (14:50:36Z) answers page 1; `/moscow/vacancies/barista` (14:50:39Z) states 90 with 39. `raberu.py`'s parser reads 37 of 37 and 39 of 39 on those saved bodies, each with its payload record. No live run of the script was made: the owner has not yet said how a single reading of an off-by-default adapter is to be made (the pilot's order of 23.12) · 2026-12-23 -->
<!-- witness: the list's `ItemList.numberOfItems` and its heading «Найдено N вакансий» — 11 244 in Moscow, 90 for «Бариста» in Moscow · 2026-12-23 -->

**Found by the RU coverage pass of 23.12** (issue #2797), through a link in Lifehacker's list of Russian job sites (`lifehacker.ru/sajty-poiska-raboty/`). The site is run from Izhevsk and lists vacancies by city and by specialisation.

## Refused in writing by the publisher

The user agreement («Пользовательское соглашение»), linked from the root's footer, § 4.2.2. The user may not:

> «использовать программы, скрипты, боты, парсеры, краулеры и иные автоматизированные средства для сканирования страниц Сайта и извлечения данных о вакансиях (наименование должности, описание, условия, контакты работодателя, заработная плата и иные сведения)»

In English: the user may not use programs, scripts, bots, parsers, crawlers or other automated means to scan the Site's pages and extract data about vacancies (job title, description, conditions, the employer's contacts, salary and other information).

<https://raberu.ru/info/user-agreement>, read 2026-12-23. No penalty is stated for this clause, and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: § 4.2.7 of the same agreement forbids automated data collection (parsing, scraping, bots) without Raberu's prior written consent, and § 7.2 of /info/terms forbids collecting data with parsing and scraping programs and any software other than browsers and the built-in search

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.raberu.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `raberu.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## Rules

`raberu.ru/robots.txt` (14:09:36Z, 1 779 B, three groups):
- `User-agent: *` refuses the filters (`*vacancy_filter*`, `*search_form*`) and the parameters `?sort=`, `?tab=`, `?company=`, `?vacancyId=`, `?utm_` and others.
- It leaves `/<city>/vacancies`, `/<city>/vacancies/<spec>` and `?page=N` open.
- No `Crawl-delay`; the run paces itself at 2 s.

## The route

- **`/<city>/vacancies`** and **`/<city>/vacancies/<spec>`** (the slugs of the site's own links: `moscow`, `barista`, …), pages `?page=N`. They are rendered on the server (Nuxt).
- **Each page carries:**
  - a schema.org `ItemList`: `numberOfItems` is the count the heading states, and `itemListElement` holds the page's vacancies (`/<city>/vacancy/<uuid>` and their names);
  - the Nuxt payload (`__NUXT_DATA__`), with each vacancy's company, city, metro, salary bounds, schedule, employment, experience, specialisation and publication time — **and its recruiter's name, telephone and e-mail, which this script does not keep**.
- **The site's own ceiling:** the pager stops at 40, and `?page=41` answers page 1. A city's whole list (11 244 in Moscow) is therefore not readable to its end; a specialisation's is (90 for «Бариста»).

## The adapter

```
python3 skills/job-scan/scripts/raberu.py list --city <slug> [--spec <slug>] [--pages 40] [--limit N]
```

- **The walk:** follows the pager's link to the next page only.
  - It stops when there is none.
  - It stops at the `--pages` bound (said, exit 0).
  - It stops when a page brings no new vacancy, which is the site's ceiling. The run says how many of the stated count were readable and to narrow with `--spec` (exit 0).
- **The count:** a list read to its end and short of its count is partial (exit 6).
- **The record:**
  - id, address (never opened), title, company (None when the vacancy is anonymous);
  - city, metro;
  - salary bounds with their period and basis;
  - schedule, employment, experience, specialisation, day of publication.
  - **The recruiter's name, telephone and e-mail are left out**, and `withheld_fields` / `contacts_withheld` say so.
- **Exits:**
  - 2: an HTTP error, no `ItemList` (a changed page or a challenge), or no vacancy while the count is above 0.
  - 6: an item without its address or name, or fewer than stated.
  - 7: the board is off, a rule refuses, a slug is malformed, or an address is not a vacancy list.
  - 8: unreadable rules.
