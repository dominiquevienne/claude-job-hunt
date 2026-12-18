# Board adapter — JobLab.by (`joblab.by`, Belarus): not the HeadHunter network — shipped as `joblab.py`, **the one list page its rules leave open** (30 rows against the 12 741 it states), a declared sample bounded by the rules; no advert page, no description

<!-- verified: 2026-12-08 -->

<!-- hosts: joblab.by -->
<!-- script: joblab.py -->
<!-- countries: BY -->
<!-- terms-read: no-clause · https://joblab.by/about.php · 2026-12-18 -->
<!-- content: measured · **`joblab.py list` read `/vacancy.php` once on 2026-12-08 at 15:55:39 UTC: 30 rows** — title, pay, city, employer, terms and date on all 30; Minsk 11, Brest 4 · 2026-12-08 -->
<!-- witness: the page states «12741 вакансия» (15:54:50 and 15:55:39 UTC) — printed beside the 30 read; the rules refuse the pager, so the 30 are a sample, never a ratio of coverage · 2026-12-08 -->

**Found by the search of the countries at zero (the order of 27.09; Belarus's
cards were the HeadHunter network's, excluded on 14.09), measured 2026-12-08
15:03–15:55 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1782.** No issue named the host or the board before.

## Not the HeadHunter network

`hh.md` lists the network by its hosts (`api.hh.ru`, `hh.ru`, `hh.kz`, `hh.uz`,
`rabota.by`, `zarplata.ru`); `joblab.by` is not among them, and its root and list
pages name no `hh.ru` host (15:03 UTC).

## The rules bound the reading

```
rules        /robots.txt          200, 709 B — `*`: Disallow /*?*, /search_vacancy.php, /resume/, /employers/;
                                  Bingbot, Amazonbot, PetalBot, CCBot refused /; Sitemap declared
the list     /vacancy.php         200, 59 790 B — «Поиск вакансий в Беларуси», 30 rows, «12741 вакансия»
             /vacancy.php?&page=2 REFUSED by `/*?*` (so are ?&maxThread=60/90 and ?&submit=rss) — never asked
the adapter  joblab.py list       30 rows, one request, 15:55:39 UTC
```

## What is never emitted

- **The description** (`p.descr2`): posters write phone numbers and addresses
  into it.
- **The advert page**: never opened.

## Not established

- Whether the declared sitemap enumerates the vacancies (not read).

## praca.by, measured the same afternoon

`praca.by` (not the hh network either): its rules refuse `/search/vacancies` and
`/region/vacancies`; `/vacancies/` answers 404; `/catalogue/vacancies/` (200,
«Каталог вакансий») lists categories, each with its own paged list. **No list of
the whole board was found open**, and no sum of categories stands for one — no
adapter is built for it from this measurement.

## What the terms of use say

<https://joblab.by/about.php>, read 2026-12-18 (PDF printed by the owner from this address on 2026-12-18 and read locally (#2273, Q68); no request was sent).

The agreement sets rules for posting adverts (§ 4: no duplicates, no wrong category, no contact details in the wrong field) and for the site's own processing of personal data (§ 5.7 speaks of processing «с использованием средств автоматизации» — by the site, not by a reader). No clause names robots, scraping, copying, artificial intelligence or a sum. The board stays on.
