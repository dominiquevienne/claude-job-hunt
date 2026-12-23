# Board adapter — ShaqoHel (`shaqohel.com`, Somalia): a Somali board of UN, NGO and private jobs — `shaqohel.py`, through the JSON feed the site declares for AI agents: **29 in the feed against «of 29 jobs» on its list, equal; 27 emitted, 2 tenders set apart (2026-12-23)** (#2770)

<!-- verified: 2026-12-23 -->

<!-- hosts: shaqohel.com -->
<!-- script: shaqohel.py -->
<!-- countries: SO -->
<!-- terms-read: no-clause · https://shaqohel.com/terms · 2026-12-23 -->
<!-- content: measured · **`shaqohel.py list`, 2026-12-23 09:46:10–09:46:13Z, exit 0, under Claude-User: `/jobs` states «Showing 1 – 15 of 29 jobs», the feed holds 29 distinct items, equal; 27 emitted, 2 tenders set apart, 0 expired, 0 not OPEN.** Employers: MSF, UNICEF, WFP, banks · 2026-12-23 -->
<!-- witness: stated — «Showing 1 – 15 of 29 jobs» on `/jobs`; the feed read 29, equal · 2026-12-23 -->
<!-- route: http · 27 · 2026-12-23 -->

**What it is:** ShaqoHel, «Somalia Verified Job Vacancies & Opportunities», a Next.js site with jobs, tenders and
humanitarian posts in Somalia and Somaliland. Found on 2026-12-23 by a web search during the coverage pass on Somalia.
Issue #2770.

## The rules and the terms

- **`robots.txt`** (09:44:48Z, 200, 1 175 B): `*` and the named AI agents (ClaudeBot and `anthropic-ai` among them)
  may read `/`, `/jobs` and `/api/feeds/*`. Other `/api/*` paths, accounts and dashboards are refused. `Allow:
  /api/feeds/*` is the longer rule, so the feed is allowed. No `Crawl-delay`; our `Pace` keeps 2 s.
- **Terms** (`/terms`, linked from `/`, «Last Updated: October 2026», read 09:45:03Z, before the list): nothing on
  robots, scraping, automated access or AI. `no-clause`, on by default.

## The route: the site's own feed

`/llms.txt`, a file `robots.txt` names, lists «Real-Time Syndication Feeds for AI Search Bots». The first is
**`/api/feeds/jobs.json`**, a JSON Feed 1.1 «updated on every job publication». Each item has the job page, title,
publication and expiry dates, and `_geo_metadata` (organisation, place, kind, category, status).

`/jobs` states «Showing 1 – 15 of N jobs · Page 1 of 2». Its pager is made of buttons, not links, so the list is read
for **N only**, and the feed is compared with it.

- **The ledger key is `shaqohel:<slug>`** from `/jobs/<slug>`.
- **Tenders** (`employment_type` TENDER) are counted apart and not emitted. So are items past their expiry and items
  whose status is not OPEN.
- A feed count that differs from N, a foreign or untitled item, or a failed request makes the run partial (exit 6).
- The request leaves for `/jobs` and `/api/feeds/jobs.json` only. No job page, no other API path, no query string.
