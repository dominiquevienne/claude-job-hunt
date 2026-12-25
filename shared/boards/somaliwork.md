# Board adapter — Somali Work (`somaliwork.info`, Somalia): «CV-based job matching for Somalia» — `somaliwork.py`, through its own sitemap and each job page's JobPosting: **9 job pages against the 9 open its categories state, equal; 9 emitted (2026-12-23)** (#2775)

<!-- verified: 2026-12-23 -->

<!-- hosts: somaliwork.info -->
<!-- script: somaliwork.py -->
<!-- countries: SO -->
<!-- terms-read: none-found · https://somaliwork.info/privacy · 2026-12-23 -->
<!-- content: measured · **`somaliwork.py list`, 2026-12-23 10:04:46–10:05:11Z, exit 0, under Claude-User: the home page's categories state 9 open jobs, the sitemap lists 9 job pages, equal; 9 emitted, 0 past their closing date, 0 likely stale.** Posted 2026-11-03 to 2026-11-11; two of the nine are EOI notices, which no field marks as tenders · 2026-12-23 -->
<!-- witness: stated — the sum of «N open jobs» over the home page's categories (9); the sitemap read 9, equal · 2026-12-23 -->
<!-- route: http · 9 · 2026-12-23 -->

**What it is:** Somali Work, a Next.js site that ranks candidates' CVs against jobs in Somalia («People make every
hiring decision»). Found on 2026-12-23 by a web search during the coverage pass on Somalia. Issue #2775.

## The rules and the terms

- **`robots.txt`** (10:02:51Z, 200, 211 B): `*` may read `/`; `/admin`, `/dashboard`, `/employer`, `/seeker`,
  `/settings` and `/api/` are refused. One sitemap. No `Crawl-delay`; our `Pace` keeps 2 s.
- **Terms:** the home page (10:02:59Z) links only a privacy policy (`/privacy`, «Last updated: 10 October 2026», read
  10:03:08Z, before any list). It says nothing on robots, scraping or automated access: `none-found`.

## The route

**`/jobs` is never asked.** It renders «Searching…» and fills itself from `/api/`, which `robots.txt` refuses. Instead:

1. **`/`**: each category says «N open jobs». Their sum is the witness (9 on 2026-12-23). The home page itself shows 6
   job cards, so it is not the list.
2. **`/sitemap.xml`** (declared in `robots.txt`) lists every job page `/jobs/<24 hex>` (9).
3. **Each job page** carries a JobPosting: title, `datePosted`, `employmentType`, `industry`, `jobLocation`, and
   sometimes `validThrough`. None had a `validThrough` on 2026-12-23.

- **The ledger key is `somaliwork:<24 hex>`.**
- **By date:** a job past `validThrough` is counted and not emitted. One with no `validThrough` posted more than 60 days
  ago is emitted and counted as likely stale.
- **The platform is not an employer:** for jobs Somali Work posts itself, `hiringOrganization` is «somaliwork main». That
  name is not kept as the company.
- **Tenders are not set apart:** nothing in the JobPosting marks an EOI or tender notice.
- A sitemap count that differs from the stated sum, a page with no JobPosting title, or a failed page makes the run
  partial (exit 6). Over 200 job pages, the run stops before walking.
