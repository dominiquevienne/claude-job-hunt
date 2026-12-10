# Board measurement — Praca.by (`praca.by`, Belarus): not the HeadHunter network; **no list of the whole board is open** — the search and the region lists are refused in writing, `/vacancies/` answers 404, and the open catalogue is per category

<!-- verified: 2026-12-08 -->

<!-- hosts: praca.by -->
<!-- script: none -->
<!-- countries: BY -->
<!-- terms-read: forbids-automation · https://praca.by/info/soglasheniye-ob-ispolzovanii-portala/ · 2026-12-10 -->
<!-- content: indeterminate · **2026-12-08 15:03–15:54 UTC: the root 200 (105 KB, «Работа в Беларуси | Поиск свежих вакансий»); `/search/vacancies` and `/region/vacancies` refused by `*`; `/vacancies/` 404; `/catalogue/vacancies/` 200 («Каталог вакансий», categories only, no count)** — no open list of the whole board, and no sum of categories stands for one · 2026-12-08 -->
<!-- witness: none — no count stated on the root or the catalogue · 2026-12-08 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 19:10Z: § 7.7: «Не допускается использование программных средств (скриптов, роботов) для считывания или сбора информации (данных) из Системы.» The user agreement says the same at § 5.1.11. No script is shipped, and no request goes to this host (#2273).

**Named by the Belarus page («Généraliste biélorusse de second rang»), measured
2026-12-08 by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1783 (under #949).** Not in `hh.md`'s hosts; its pages
name no `hh.ru` host.

```
rules        /robots.txt                   200, 2 777 B — `*`: Disallow /search/vacancies, /region/vacancies,
                                           /*?$, /resume/, /employer, /applicant …; Sitemap declared
the root     /                             200, 105 KB — links /catalogue/vacancies/<n>/, /vacancy/<n>/
             /vacancies/                   404
             /catalogue/vacancies/         200, 72 016 B — «Каталог вакансий», categories, no count, no advert
```

## What would make it buildable

A list of the whole board that the rules leave open — not found. Each category
has its own list (`/catalogue/vacancies/<n>/`, paged and open), but the categories
are a partition we cannot verify, and **no sum of categories stands for the
board**. The declared sitemap (not read) may enumerate the vacancies.

## Not established

- Whether the sitemap lists the vacancies, and how many.
