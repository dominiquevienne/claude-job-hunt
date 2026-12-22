# Board adapter — BelRabota (`www.belrabota.by`, Belarus, #2680): **the first page of each category of the catalogue — a partial sweep by design**: the rules refuse the pager (`?PAGEN_*`), so a category holding more than 30 adverts is read in part (261 read against 554 stated on 2026-12-22)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.belrabota.by -->
<!-- script: belrabota.py -->
<!-- countries: BY -->
<!-- terms-read: personal-use · https://www.belrabota.by/polzovatelskoe-soglashenie · 2026-12-21 -->
<!-- content: measured · **live run of `belrabota.py list`, 2026-12-22 08:11:53–08:12:44Z, exit 0: 261 distinct adverts on the first page of 24 categories, against 554 stated by the catalogue**; five categories hold more than 30 (Промышленность 128, Обслуживающий персонал 90, Автобизнес 79, Строительство 49, Охрана 36); title, address, employer and `updated` on all 261, place on 257, pay on 155; `updated` from 2026-10-28 to 2026-12-22; Minsk 165 · 2026-12-22 -->
<!-- content: measured · `/vacancy/` 2026-12-21: 31 categories, 23 with a count, 545 in all; `/vacancy/promyshlennost-proizvodstvo/` («(122)»): 30 cards and a pager `?PAGEN_1=2…5`; the sitemap (1 031 `<loc>`) names category, city and CV pages, no advert · 2026-12-21 -->
<!-- witness: the catalogue's per-category counts — printed beside the number read on every run; the pager is refused in writing, so the gap is the rules', never a failure · 2026-12-22 -->
<!-- route: http · 261 · 2026-12-22 -->

**Host attested** by the European Training Foundation's document on Belarusian online vacancy
portals (`etf.europa.eu/sites/default/files/2019-11/session_8_ojv_portals_belarus_ru.pdf`, read
2026-12-21). It was found by the coverage pass of 2026-12-21 (Belarus at 2 adapters; praca.by and
belmeta blocked on written refusals, #1783, #1784). No card or issue named it before.

**Rules** (`/robots.txt`, 2026-12-21 18:28Z, 7 074 B): under `*` they refuse `?id=`, `?q=`,
`?set_filter=`, **the pager `/*?PAGEN_*=*`**, `/personal*`, `/blrjob/`, some single files and about
thirty single adverts at `/vacancy/<id>/`. They declare `Sitemap: https://www.belrabota.by/sitemap.xml`.
No `Crawl-delay`.

## Terms, read first

«Пользовательское соглашение», `/polzovatelskoe-soglashenie`, linked from the root's footer, read
2026-12-21 at 18:28:55Z (200, 159 878 B) before any list.

- **§ 4.25** lists among the owner's *rights*: «запретить автоматическое обращение к своему
  Порталу» (to forbid automatic access to its Portal). It is a right reserved, not used: the rules
  file, where it would be used, refuses no agent.
- **§ 8.2** forbids copying the databases of vacancies, CVs and contacts and republishing the
  information «в коммерческих или некоммерческих целях … кроме как для собственного потребления»
  (for commercial or non-commercial ends … other than one's own use).
- No robot or scraper is named as forbidden to the user, and no sum is set.

**Class `personal-use`, owner's decision Q85 (2026-12-21): « q85: usage personnel ».** On by default.

## The adapter (2026-12-22, #2680)

`belrabota.py list` reads `/vacancy/`, takes each category with a count, and reads that
category's first page: 30 `div.list_item_wrapp` cards, newest first.

- **Why the first page only.** The pager is `?PAGEN_1=N`, refused in writing. No query is ever
  sent: the guard refuses every address but `/vacancy/` and `/vacancy/<category>/` (a slug with a
  letter in it, so a single advert `/vacancy/<id>/` is never asked). Every run prints the number
  read beside the catalogue's total and names the categories over 30.
- **The record:** id, address, title, place (`span.vacancy-obl`), pay as printed (only on cards
  that print one), employer, and `updated` from «Обновлено 21 декабря, 10:59». The card gives
  no year, so the year is the latest that does not put the day in the future.
- **No advert page is opened.** The card's `p.preview_text`, the opening of the description, is
  never emitted.
- An advert listed under two categories is emitted once. A first page with fewer cards than its
  category states (under 30) ends the run as partial, exit 6.
