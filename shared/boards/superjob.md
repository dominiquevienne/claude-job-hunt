# Board adapter — SuperJob (`www.superjob.ru`, Russia): not the HeadHunter network — shipped as `superjob.py`, **the one search page its rules leave open** (40 cards against the 11 212 its title states), a declared sample bounded by the rules; no advert page, no phone, no street address

<!-- verified: 2026-12-08 -->

<!-- hosts: www.superjob.ru -->
<!-- script: superjob.py -->
<!-- countries: RU -->
<!-- content: measured · **`superjob.py list` read `/vacancy/search/` once on 2026-12-08 at 15:48:46 UTC: 40 cards** — title, pay and place on all 40, the employer on 39; Moscow 11, Moscow region 2, the rest metro stations · 2026-12-08 -->
<!-- witness: the page title states «Поиск работы в Москве. 11212 вакансий» (15:47:11 and 15:48:46 UTC) — printed beside the 40 read; the rules refuse the next page, so the 40 are a sample, never a ratio of coverage · 2026-12-08 -->

**Found by the search of the countries at zero (the order of 27.09; Russia's only
card was `hh.md`, the HeadHunter network excluded on 14.09), measured 2026-12-08
15:03–15:48 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1780.** No other issue named the host (#610 names
SuperJob only in passing, for Tajikistan).

## Not the HeadHunter network

`hh.md` lists the network by its hosts (`api.hh.ru`, `hh.ru`, `hh.kz`, `hh.uz`,
`rabota.by`, `zarplata.ru`); `www.superjob.ru` is not among them, and its root and
search pages name no `hh.ru` host (15:03 UTC).

## The rules bound the reading

```
rules        /robots.txt                   200, 10 419 B — `*`: Allow /vacancy/search/$; Disallow /vacancy/search/*,
                                           /vacancy/, /vacancies/, /*?* ; Allow /*.html?page* (topic pages only)
the search   /vacancy/search/              200, 3 372 594 B — «… 11212 вакансий», 40 cards, an ItemList of 40 URLs
             /vacancy/search/?page=2       REFUSED by `/vacancy/search/*` — never asked
the adapter  superjob.py list              40 cards, one request, 15:48:46 UTC
```

The topic pages (`/vakansii/bez-opyta.html?page=N` …) are paged and open, but
they are filters, not the list: **no sum of topic pages stands for the board**.
The region is the one the site serves by default (Moscow); no regional host is
composed.

## What is never emitted

- **The phone**: each card carries a partly masked number («+7 495 183••••»).
- **The description** and **the advert page** (never opened).
- **The street and the house**: the place line can be a full address («Москва,
  Доброслободская, 21»; «Московская область, муниципальный округ Чехов, село
  Новосёлки, …»); only its first comma-separated part is kept.

## Not established

- Whether the sitemap enumerates the vacancies (declared, not read).
- How the default region is chosen for a client outside Russia.
