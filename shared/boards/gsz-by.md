# Board adapter — ГСЗ, gsz.gov.by (Belarus): the public employment portal, the national vacancy bank — shipped as `gsz.py`, its server-rendered search read 50 a page, **a declared sample by default and the whole walk only on `--all`**; not the HeadHunter network; no advert page, no street address

<!-- verified: 2026-12-08 -->

<!-- hosts: gsz.gov.by -->
<!-- script: gsz.py -->
<!-- countries: BY -->
<!-- terms-read: none-found · https://gsz.gov.by/registration/legal-information/public/list/ · 2026-12-11 -->
<!-- content: measured · **`gsz.py list` (the default sample) read `/registration/vacancy-search/?paginate_by=50&page=1…4` on 2026-12-08 15:05:34–15:05:41 UTC: 200 distinct rows of the 1 629 pages the pager names (≤ 81 450 rows)** — title, pay, employer, rate, positions, education and place on all 200, the profession on 130 (70 rows carry none); 567 positions; Minsk city 49, Grodno region 39, Minsk region 30 · 2026-12-08 -->
<!-- witness: the bare search page states «Количество заявленных вакансий: 124833» (15:03:39 UTC) — neither the row count the pager gives (≤ 81 450) nor a sum of positions (186 on one page of 50); printed beside the run, compared with nothing · 2026-12-08 -->

**Found by the search of the countries at zero (the order of 27.09; the pilot's
list of 2026-12-08: Belarus's cards were the HeadHunter network's, excluded on
14.09), measured 2026-12-08 15:02–15:04 UTC by the declared client, the guard on
the exact path first, `bin/fetch-body.py`; issue #1776.** No other issue named
the host or the board.

## Not the HeadHunter network

`hh.md` lists the network by its hosts (`api.hh.ru`, `hh.ru`, `hh.kz`, `hh.uz`,
`rabota.by`, `zarplata.ru`); this host is not among them. It is the State's own
portal («ГСЗ», the State employment service), and its root and search pages name
neither `hh.ru` nor HeadHunter (0 occurrences, 15:02 UTC).

```
rules        /robots.txt                                   200, 1 627 B — `*` `Allow: /`; refused: print-chosen, resume
                                                           search, professiogram, /ru/, /applicant/…; Sitemap declared
the root     /                                             200, 215 059 B — «Республика Беларусь 124828 вакансии»
the search   /registration/vacancy-search/                 200, 146 836 B — 10 rows, «… заявленных вакансий: 124833»
             /registration/vacancy-search/?paginate_by=50&page=2   200, 281 822 B — 50 rows, pager to 1 629
the adapter  gsz.py list                                   200 rows (4 pages), 15:05:34–15:05:41 UTC
```

## Why a sample by default

The whole walk is about 1 629 requests — near an hour at two seconds apart. The
default reads four pages and **says it is a sample** («A SAMPLE: the first 4
page(s); `--all` walks to page 1629»); `--all` walks to the last page the pager
names. **No total is rebuilt from the sample**, and the stated figure is never
used as a denominator: it matches neither the rows nor the positions.

## What is never emitted

- **The advert page** is never opened: it carries the contact block
  (`#contact-info-anchor`).
- **The street and the house number**: the workplace address is cut to its
  region, district and locality (`обл.`, `р-н`, `г.`, `аг.`, `д.` …). «д.»
  followed by a digit is a house (дом) and is dropped; without one it is a
  village (деревня) and is kept. The real run of 2026-12-08 carried no `ул.`,
  `пр-т`, `пер.` and no «д. <digit>» in 200 places.

## Not established

- What «Количество заявленных вакансий» counts.
- Whether the sitemap enumerates the vacancies (not read).
