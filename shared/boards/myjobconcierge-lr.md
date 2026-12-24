# Board adapter — My Job Concierge (`lr.myjobconcierge.com`, Liberia): the Liberia instance of an African job aggregator — `myjobconcierge.py`: **6 read against «6 jobs found in Liberia», equal; 6 emitted, 0 past their deadline (2026-12-23)** (#2762)

<!-- verified: 2026-12-23 -->

<!-- hosts: lr.myjobconcierge.com -->
<!-- script: myjobconcierge.py -->
<!-- countries: LR -->
<!-- terms-read: no-clause · https://lr.myjobconcierge.com/terms/ · 2026-12-23 -->
<!-- content: measured · **`myjobconcierge.py list`, 2026-12-23 09:03:34–09:03:35Z, exit 0, under Claude-User: the list states «6 jobs found in Liberia», 6 cards read, equal; 6 emitted, 0 past their deadline, 0 untitled.** Employers: the US Embassy Monrovia, ArcelorMittal (3), a consultancy, UN Women · 2026-12-23 -->
<!-- witness: stated — «6 jobs found in Liberia»; read 6, equal · 2026-12-23 -->
<!-- route: http · 6 · 2026-12-23 -->

**What it is:** My Job Concierge, operated by Phoenix Fortunes (SMC) Limited, an aggregator with one subdomain per
country (`lr.` for Liberia). Its `robots.txt` says the apex sitemap covers every country subdomain. Only the Liberia
instance is exercised here. Found on 2026-12-23 by a web search during the coverage pass on Liberia. Issue #2762.

## The rules and the terms

- **`robots.txt`** (09:02:29Z, 200, 2 120 B, md5 `a47bf639ee6f`): «every major AI crawler is explicitly welcomed».
  ClaudeBot, `anthropic-ai`, `claude-web` and `*` all get `Allow: /`, with `/admin/`, `/api/`, `/accounts/` and
  `/checkout/` refused. So the JSON API is never asked; the HTML list is. No `Crawl-delay`; our `Pace` keeps 2 s.
- **Terms** (`/terms/`, linked from `/`, «Last updated: 28 April 2026», read 09:02:43Z, before the list): nothing on
  robots, scraping, automated access or AI agents. Clause 6 says users must not «Attempt to reverse-engineer, copy, or
  resell any part of the platform». That limits copying and reselling the platform, not reading its list (the Kalibrr
  reading). `no-clause`, on by default.

## The route

`/jobs/` (linked from `/`) states «N jobs found in Liberia» and shows every card on one page; there is no pager. A card
is `<a href="/jobs/<slug>/" class="job-card">` with the title, the company, maybe a place, a relative age («2 days, 22
hours ago», «1 month ago») and maybe «Deadline: Mon D, YYYY». Slugs end in upper-case hex (`…-4EC2F8`).

- **The ledger key is `myjobconcierge:<slug>`.**
- **By date:** a card whose deadline is before today is stale. It's counted and not emitted. A card with no deadline is
  emitted with `deadline: null` and its age as the page says it.
- The card count is compared with the stated number. A mismatch, an untitled card or a failed page makes the run
  partial (exit 6). A stated zero with no card is a zero (exit 0). A stated number with no card is INDETERMINATE (exit 6).
- The request leaves for `/jobs/` only: no offer page, no API, no query string.
