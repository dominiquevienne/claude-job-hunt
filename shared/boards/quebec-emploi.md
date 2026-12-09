# Board adapter — Québec emploi (`www.quebecemploi.gouv.qc.ca`, Québec, Canada, #1868): the Québec government's job-posting service — its server-rendered list with each advert's registration deadline, completed from the sitemap because the list's order moves — shipped as `quebecemploi.py`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.quebecemploi.gouv.qc.ca -->
<!-- script: quebecemploi.py -->
<!-- countries: CA -->
<!-- content: measured · **`--full` run 05:14:37–06:12:46Z: 5 836 distinct read against «5768 postes actuellement offerts»** — 4 683 on the 577 list pages, 1 153 more on their own page from the sitemap's 5 816 (8 of them withdrawn since: 404); 5 789 emitted, 47 past their deadline, 0 unreadable, 0 field withheld. The first run, pager only (04:48:48–05:08:16Z), had read 4 973 of 5 816 · 2026-12-09 -->
<!-- witness: the «N postes actuellement offerts» of the first page, held against the distinct adverts of a `--full` run (≥ 99 %) · 2026-12-09 -->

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
