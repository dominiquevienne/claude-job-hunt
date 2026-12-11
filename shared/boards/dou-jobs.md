# Board adapter — DOU Jobs (`jobs.dou.ua`, Ukraine): the IT community's vacancy board, read on its own list and the «more» route its front calls — **5 014 distinct vacancies against the 5 014 the list states**; adapter `dou_jobs.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: jobs.dou.ua -->
<!-- script: dou_jobs.py -->
<!-- countries: UA -->
<!-- terms-read: forbids-automation · https://dou.ua/legal/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1491): `/vacancies/` states «5015 вакансій» (15:55 UTC) and serves 20 cards; the front loads the rest by `POST /vacancies/xhr-load/` with the page's own CSRF token and `count=<shown>` — JSON `html` (40 cards), `num`, `last`. `dou_jobs.py list` (16:41 UTC): the first page and 125 batches, 5 014 distinct vacancy ids against «5014 вакансій» — equal. The RSS feed `/vacancies/feeds/` carries the newest 50 only. Rules 1 632 B: `*` open on `/vacancies/`, AJAX tracking, login and comment endpoints refused; no sitemap. Cards carry title, employer, cities («віддалено» = remote), salary, date, summary; no contact** · 2026-12-07 -->
<!-- witness: the list's own «N вакансій» against the distinct vacancy ids read — 5 014 = 5 014 on 2026-12-07 16:41 UTC · 2026-12-07 -->
<!-- terms: forbids-automation · § 2.5 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 2.5:

> «Зокрема, Ви зобов’язуєтеся не здійснювати доступ до Вебсайту через автоматизовані програмні засоби з метою, з-поміж усього іншого, автоматичного збирання розміщеної на сайті інформації без згоди Адміністрації.»

In English: in particular, you undertake not to access the website through automated software, among other things to collect automatically the information placed on the site, without the administration's consent.

<https://dou.ua/legal/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The sentence before it limits access to the user interface alone.

**Off by default.** Until the user writes `boards.dou-jobs.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `dou_jobs.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Shipped 2026-12-07 for #1491.** Measured 15:52–16:41 UTC by the declared
client, the adapter itself, through `_gated` (#1607):

```
GET  /vacancies/              200 — «5015 вакансій», 20 cards, a `csrftoken` cookie
POST /vacancies/xhr-load/?    count=20 → 200 JSON, 40 cards, last: false
GET  /vacancies/feeds/        200 — RSS, the newest 50 only
dou_jobs.py list              first page + 125 batches — 5 014 distinct, the list states 5 014: equal
```

The «more» route is the board's own, open in its rules, asked one request a
second with the token the list page sets — the cookie lives for the run.
The hot cards repeat (`?from=list_hot`) and count once; the address drops
that query. *What it never gives:* the vacancy page, contacts.

## Before the adapter — the country search that found it

**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('jobs.dou.ua', '/')   open, certain
GET https://jobs.dou.ua/              200 ×2
```
