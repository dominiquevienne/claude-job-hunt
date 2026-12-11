# Board adapter — Хабр Карьера (`career.habr.com`, Russia): the IT job board of Habr, outside the hh network — shipped as `habr_career.py`: **the list's server state, page by page as it writes its pager — 1 638 emitted, where the list counts 1 851 but its own pager stops at 66 pages of 25**

<!-- verified: 2026-12-09 -->

<!-- hosts: career.habr.com -->
<!-- script: habr_career.py -->
<!-- countries: RU -->
<!-- terms-read: no-clause · https://career.habr.com/info/legal/agreement · 2026-12-10 -->
<!-- content: measured · **`habr_career.py list`, 2026-12-09 16:18:54–16:21:06Z, exit 0: 66 pages of 66 (`meta.totalPages`), 0 unread, 1 639 list entries, 0 repeated, 1 archived, 1 638 emitted, against `meta.totalResults` 1851 — 213 short, and the cause is the list's: `totalPages` 66 × `perPage` 25 = 1 650, and `/vacancies?page=67&type=all` (200, 16:17Z) answers an empty list, `totalResults: 0`.** Moscow 781, Saint Petersburg 142; 434 remote; a salary shown on 123. ab's measurement of 14:52Z (1 854, 25 a page) is kept below. · 2026-12-09 -->
<!-- witness: the list's own `meta.totalResults`, and the home page's «Сейчас на сайте 1854 вакансии» · 2026-12-09 -->

**Measured 2026-12-09 for Russia's level 2; issue #1964.** Russian reviews of job boards list
Хабр Карьера among the main boards. **The hh network is excluded (owner, 14.09)**, and this
host is not part of it.

**The rules:** `allowed()` returns True, certain, `*`, on `/` and `/vacancies`. There is no
crawl-delay.

**Never read:** the résumé side. The home page's sentence also counts résumés, and none is
touched.

**Avito, the same minutes:** `www.avito.ru/` answers 429 ×2, «Доступ ограничен: проблема с IP»,
a block page with a captcha. That is an anti-bot, so there is no route.

## Shipped 2026-12-09 (#1964): `habr_career.py`

**The route.** `/vacancies`, then `/vacancies?page=N&type=all`: the form the page writes, read on
page 1 before any page beyond it is asked (if the page stops writing it, the run stops, and
nothing is composed), up to the state's own `totalPages`. The record comes from each entry of
`vacancies.list` in the page's SSR state: id, title, company, locations, remote, salary as
shown, published date, qualification, employment, URL. **Only the `KEEP` keys leave** (#75). The
advert pages, the résumé side and contacts are never read. 2 s between requests.

**The list shows fewer than it counts.** 66 pages × 25 = 1 650 can be shown, against 1 851
counted, and page 67 is empty. The run line says so: «213 short: the list's own pager stops at
66 pages of 25 (1650), fewer than it counts». **Splitting the list by filters to reach the rest
is not done.** It would be a route of its own, to be measured and decided separately.

