# Board adapter — Gouvernement du Bénin (`www.gouv.bj`, «Opportunités», #2575): the government's job notices on one server-rendered page — **47 job items of 60, 0 open on 2026-12-20**; `gouvbj.py` reads them and never the public procurement

<!-- verified: 2026-12-20 -->

<!-- hosts: www.gouv.bj -->
<!-- script: gouvbj.py -->
<!-- countries: BJ -->
<!-- terms-read: none-found · https://www.gouv.bj/ · 2026-12-20 -->
<!-- content: measured · `/robots.txt` answers 404 (12:00:45Z), so there are certainly no rules. `/opportunites/` (12:01:01Z, 124 695 B) holds **60 items on one page, no pager, newest first: 47 «Offres d'emploi», 13 «Marchés publics»**. Every job item has closed; the newest closed on 18 Nov 2026 à 12:00. **Live run of `gouvbj.py` 12:02:04Z: 0 open, 47 closed, 0 unread, exit 0**, the zero said as the board's own state · 2026-12-20 -->
<!-- witness: none — the page states no total; it is one page, and every item's own closing time decides · 2026-12-20 -->
<!-- route: http · 0 · 2026-12-20 -->

**Found by the pilot's coverage of countries with three adapters** (2026-12-20). Benin's public employment service,
`anpe.bj`, answered 503 on 19.12; its remeasure is due on 21.12 and was not touched. The government portal was found
through its own job notices in search results (`/opportunite/<n>/…`); no address was composed. `/` links
`/opportunites/` as «Toutes les opportunités».

## What the script reads

`gouvbj.py jobs` sends **one GET, `/opportunites/`**. An address guard refuses any other URL. Each `<article>` writes:
- a category and a type: «Offres d'emploi · CDD» (45 on 2026-12-20), «Offres d'emploi · Avis général» (2), or
  «Marchés publics · Manifestation d'intérêt / DRP / Avis général» (13);
- a title linking `/opportunite/<n>/<slug>/`, and a summary;
- «Clôture : 18 Nov 2026 à 12:00», in Benin time (UTC+1).

**Only «Offres d'emploi» items are kept; public procurement is never emitted.** An item is open while its closing time
is now or later. It is emitted with id, URL, title, type and the closing time in UTC (and as shown). Closed items are
counted, and the newest closing date is printed, so that a zero is said as the board's state (#1398). The job items
span April to November 2026: the portal publishes a few a month.
- **Partial (exit 6)** if a job item has no readable id, title or closing time.
- **Broken (exit 2)** if the page answers other than 200 or holds no item.
- No item page is opened, and the summary is not carried.

## What the terms of use say

Read on 2026-12-20: `/` was searched for terms, conditions, legal notices and privacy. **None is linked.** Class: `none-found`.
