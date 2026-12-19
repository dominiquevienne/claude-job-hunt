# Board adapter — Jobs4BW (`jobs4bw.com`, Botswana): a national job board — **81 open cards on its «All Jobs» list on 2026-12-19, from 32 employers, published 12-01 to 12-19; `jobs4bw.py` reads them, fifteen a page, and opens no advert**

<!-- verified: 2026-12-19 -->

<!-- hosts: jobs4bw.com -->
<!-- script: jobs4bw.py -->
<!-- countries: BW -->
<!-- terms-read: none-found · https://jobs4bw.com/privacy-policy/ · 2026-12-19 -->
<!-- content: measured · **`jobs4bw.py list`, 2026-12-19 12:38:10–12:38:21 UTC, exit 0, 6 requests: 81 cards on 6 pages (the last the pager names), 81 distinct, 0 past their deadline, 0 that do not read, 81 emitted — every card dated, 32 employers, 55 in Gaborone** · 2026-12-19 -->
<!-- witness: none — 81 is the number of cards read on the pages the pager names; the site states no total · 2026-12-19 -->

**No terms of use found**, 2026-12-19 at 12:37:09Z. The home page links no legal page. The pages' own sitemap (`/page-sitemap.xml`, 12:37:01Z) lists `/privacy-policy/` and `/about-us/` among eight pages; both were read whole, and neither says anything of automated access, copying or reuse.

## The adapter

**The reading (2026-12-19, `code-europe`, #2490):** `robots.txt`, `/`, `/sitemap_index.xml`, `/page-sitemap.xml`, `/privacy-policy/`, `/about-us/`, `/jobs/` once each (12:36:39–12:37:24Z), then one run of `jobs4bw.py list`.

**The route.**
- **Rules:** `User-agent: *` refuses only `/wp-admin/` (open, certain).
- **List:** «All Jobs» is `/jobs/` then `/jobs/page/N/`, fifteen `<article class="trj-card">` a page, newest first.
- **What each card carries:** the title and its `/job/<slug>/` address, the employer (`/employer/<slug>/`), the town, «Published» with a `<time datetime>`, and «Deadline DD-MM-YYYY».
- **The home page is not the list:** its cards are *employer* cards («New Jobs (1 Position) at Kansai Plascon») that lead to an employer's page.

**What the adapter does with it.**
- The key is the job's slug. The advert page is not opened.
- A card past its deadline is not emitted. A card without one is kept until it is older than `--max-age`.
- **The walk stops** at the last page the pager names, at the first page whose every card is older than `--max-age`, or after `--pages` (10).
- An employer card met in the list does not read, and is counted as broken (exit 6).
- A first page without a card is a misreading (exit 2). A later page that does not read ends the walk as partial (exit 6).

**Found by the coverage order of 27.09** (Botswana: `jobsbotswana.md`, `caglobalint.md`, `botswanalmo.md`), by a search for Gaborone's job boards.
