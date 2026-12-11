# Board adapter — Québec emploi (`www.quebecemploi.gouv.qc.ca`, Québec, Canada, #1868): the Québec government's job-posting service — its server-rendered list with each advert's registration deadline, completed from the sitemap because the list's order moves — shipped as `quebecemploi.py`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.quebecemploi.gouv.qc.ca -->
<!-- script: quebecemploi.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.quebecemploi.gouv.qc.ca/conditions-d-utilisation · 2026-12-10 -->
<!-- content: measured · **`--full` run 05:14:37–06:12:46Z: 5 836 distinct read against «5768 postes actuellement offerts»** — 4 683 on the 577 list pages, 1 153 more on their own page from the sitemap's 5 816 (8 of them withdrawn since: 404); 5 789 emitted, 47 past their deadline, 0 unreadable, 0 field withheld. The first run, pager only (04:48:48–05:08:16Z), had read 4 973 of 5 816 · 2026-12-09 -->
<!-- witness: the «N postes actuellement offerts» of the first page, held against the distinct adverts of a `--full` run (≥ 99 %) · 2026-12-09 -->
<!-- terms: forbids-automation · «Utilisation des services en ligne» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Utilisation des services en ligne»:

> «Il est interdit d'avoir recours à des robots ou à tout autre procédé automatisé pour accéder au site Québec emploi ou pour y collecter, extraire, générer ou exploiter des données, notamment dans le but de diffuser des offres d'emploi sur un autre site ou par tout autre moyen, ou encore de créer automatiquement des profils candidats.»

In English: it is forbidden to use robots or any other automated process to access the Québec emploi site, or to collect, extract, generate or use data on it, in particular to publish job adverts on another site or by any other means, or to create candidate profiles automatically.

<https://www.quebecemploi.gouv.qc.ca/conditions-d-utilisation>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.quebec-emploi.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `quebecemploi.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**The rules (2026-12-09):** `User-agent: *` `Allow: /`. Refused: `/api/`, `/candidat/`,
`/connexion/`, the SAG login paths and `/dev/`. `Yandex` is refused entirely; neither of our
tokens is named. No `Crawl-delay`: our 2 s.

**Open = the board's own deadline:** the list's «Date limite d'inscription», or the advert
page's JSON-LD `validThrough` (the same date, checked on 2 adverts). Emitted when it is today
or later **in Québec** (Eastern time, Canada's daylight-saving rule computed). It is carried
as `closes`.

**The list moves.** Every item scores 1 (Azure Search) and no order is asked: page 50 read
twice, 3 s apart, shared 7 adverts of 10. The URL carries no sort (the client's key map:
`q`, `f`, geo keys, `page`). Walking the pager read 4 973 of 5 816. The sitemap lists every
advert, and `--full` reads, each on its own page, those the list did not show.

**Cost, declared:**
- **default:** a SAMPLE, the first 20 list pages (200 adverts, about 40 s). The output says so.
- **`--full`:** the whole board, about 1 400 requests and **about 58 minutes** at 2 s (2026-12-09).

**Telephones:** a body of the North American plan's shapes only (3-3-4, 3-4, optional `+1`).
The shared body withheld 204 of 4 966 adverts on the first run, and not one was a telephone:
numbered companies («9479-7438 Québec inc», «1234567 Canada inc»), job codes («CNP 70010 -
5989»). The class, across the other NANP adapters, is #1870.

**Not used:** `?search=` and `?limit=50` render no list server-side; `/api/` is refused.
