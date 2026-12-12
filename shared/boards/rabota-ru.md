# Board adapter — Rabota.ru (`www.rabota.ru`, Russia): not the HeadHunter network — shipped as `rabotaru.py`, the vacancy list of the region the site serves by default, 30 schema.org JobPosting cards a page, **a declared sample by default and the walk to the last named page only on `--all`**; no advert page, no street address

<!-- verified: 2026-12-08 -->

<!-- hosts: www.rabota.ru -->
<!-- script: rabotaru.py -->
<!-- countries: RU -->
<!-- terms-read: forbids-automation · https://www.rabota.ru/pages/5231 · 2026-12-12 -->
<!-- content: measured · **`rabotaru.py list` (the default sample) read `/vacancy/` and `/?page=2…4` on 2026-12-08 15:12:54–15:13:06 UTC: 120 distinct cards of the 138 pages the pager names** — title, employer, posted and place on all 120, pay on 63; Moscow 104, remote 12 · 2026-12-08 -->
<!-- witness: none — the markup states no total; the pager's last page (138, 30 a page) bounds the list and is printed beside the run, compared with nothing · 2026-12-08 -->
<!-- terms: forbids-automation · § 7.9 · 2026-12-12 -->

## Refused in writing by the publisher

The publisher refuses automated access in its agreement on the use of the site («Соглашение (оферта) об использовании
сайта»), § 7.9, in the chapter on the use of the site's materials:

> «Не допускается использование программных средств (скриптов, роботов) для считывания информации с Сайта.»

In English: the use of programs (scripts, robots) to read information from the site is not allowed.

<https://www.rabota.ru/pages/5231>, read 2026-12-12, in a tab: the site's rules page (<https://www.rabota.ru/info/>) says that
this agreement binds every user, and its link «Оферты» leads there. The rules page itself forbids, in § 6 of its part on job
seekers' contacts, any interaction with the site's audience by automated means of collecting data, except through the site's
API. No sum and no clause on artificial intelligence was found in what was searched.

**Off by default.** Until the user writes `boards.rabota-ru.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md`
5j), `rabotaru.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the scan report names the
board as not read, with the clause. With the line it reads as before, in the user's name. The refusal stands either way. What
follows was measured before the sentence was found (#2273).

## What was measured

**Found by the search of the countries at zero (the order of 27.09; Russia's only
card was `hh.md`, the HeadHunter network excluded on 14.09), measured 2026-12-08
15:02–15:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1777.** No other issue named the host or the board.

## Not the HeadHunter network

`hh.md` lists the network by its hosts (`api.hh.ru`, `hh.ru`, `hh.kz`, `hh.uz`,
`rabota.by`, `zarplata.ru`); `www.rabota.ru` is not among them, its pages name no
`hh.ru` host, and the operator named on the page is «ООО «РДВ-софт»».

```
rules        /robots.txt          200, 1 322 B — `*`: Disallow /*?, Allow */?page=*; Sitemap declared
the list     /vacancy/            200, 1 427 045 B — «Работа и свежие вакансии в Москве», 30 cards, pager to 138
             /?page=2             200, 1 155 753 B — 30 cards, 2 of them already on page 1 (promoted)
the adapter  rabotaru.py list     120 cards (4 pages), 15:12:54–15:13:06 UTC
```

## What the walk reads, and what it does not

- **The region served by default — Moscow on 2026-12-08.** No regional host and
  no region filter is composed; the list is what the site serves.
- **The pager names `/?page=N`** (not `/vacancy/?page=N`); the walk asks exactly
  what the pager names. The rules refuse every other query (`/*?`): the card's
  own `?search_id=` address is refused and never asked.
- **No total is stated** in the markup: nothing is compared, and no total is
  rebuilt from the sample.

## What is never emitted

- **The advert page** is never opened.
- **The street and the house**: the location line can read «Москва, г Москва,
  Открытое шоссе, д 23 к 6»; only its first part («Москва», «Удалённая работа»)
  is kept.

## Not established

- How the default region is chosen for a client outside Russia (a Moscow default
  was served to ours).
- Whether the sitemap enumerates the vacancies (not read).
- `trudvsem.ru` (the State portal): HTTP 460 by QRATOR, «Портал недоступен для
  просмотра за пределами Российской Федерации» (15:02 UTC) — refused to every
  client outside Russia, not to ours; `opendata.trudvsem.ru` refuses `/` to `*` in
  writing. `gorodrabot.ru`: 429 (162 B) on its root. `www.superjob.ru`: 200, not
  the hh network, not yet measured further.
