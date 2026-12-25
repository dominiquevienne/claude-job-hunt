# Board adapter — Armenia, JobFinder.am (`www.jobfinder.am`): **`jobfinder_am.py` reads its whole server-rendered vacancy list, each card with its deadline**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.jobfinder.am -->
<!-- script: jobfinder_am.py -->
<!-- countries: AM -->
<!-- terms-read: no-clause · https://www.jobfinder.am/en/terms-of-use · 2026-12-23 -->
<!-- content: measured · **`jobfinder_am.py list`, 2026-12-23 17:25:25–17:25:40 UTC, exit 0: 151 vacancies on 8 pages**, to the end of the list; deadlines 2026-12-23 to 2027-01-22; 150 in Armenia · 2026-12-23 -->
<!-- witness: none — the site states no count; the pager's last page (8, 20 a page) is the only figure · 2026-12-23 -->

**Found by the AM coverage pass of 23.12** (issue #2843). **The host is attested** by Repat Armenia's guide «Job sites in Armenia», which links `www.jobfinder.am`.

## Rules and terms (2026-12-23)

- **Rules** (17:15:55Z): `User-agent: *` / `Disallow:` (empty), plus a `Sitemap:`. Everything is open; no `Crawl-delay`. The run paces itself at 2 s.
- **Terms** `/en/terms-of-use` (17:23:27Z) and the Armenian `/terms-of-use` (17:23:28Z): a general user agreement with no clause on robots, scraping, copying or AI → `no-clause`.

## The route

- **`/en/jobs?page=N`**: rendered by the server, 20 cards a page, 8 pages on 2026-12-23. The pager doesn't link the current page.
- **A card** has:
  - the title as the employer wrote it (often in Armenian), linking `/en/jobs/<slug>/<id>`;
  - the employer;
  - the schedule («Full Time», «Contract», «Part Time», «Other»);
  - **the deadline** («14/01/2027»);
  - the place («Kotayk / Abovyan»; one card read «Russia / Moscow»).
- The sitemap (an index of six files) is not needed.

## The adapter

```
python3 skills/job-scan/scripts/jobfinder_am.py list [--pages N] [--limit N]
```

- **The whole list** to the pager's last page, or `--pages` (default 30). Every run says which stopped it.
- No job page is opened. The address guard refuses anything but the list pages before sending.
- **The record:** id, address, title, employer, schedule, deadline (ISO), place, country AM when the region is Armenian.
- **Exits:** 2 a page fails or changed; 6 a card without title, employer or deadline; 7 a refused rule or address, or `--pages` below 1; 8 unreadable rules.
