# Board adapter — Jobscar (`jobscar.info`, Central African Republic): «Job Vacancies in CAR», mostly humanitarian — its job sitemaps are an archive of 1336, so the adapter reads the 133 modified in the last 60 days and **emits the 12 still open** by each page's `validThrough`; no count stated; adapter `jobscar.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: jobscar.info, www.jobscar.info -->
<!-- script: jobscar.py -->
<!-- countries: CF -->
<!-- terms-read: none-found · https://jobscar.info/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1537): the Yoast index carries two `jobs` members, `jobs-sitemap.xml` (1000) and `jobs-sitemap2.xml` (336) — 1336 `/jobs/<slug>/` addresses with lastmods from 2025-03 to today: an archive. `/jobs/` is a 404, the front paginates to `/page/134/` mixing jobs and blog posts, the REST API does not expose the type. Each job page carries a `JobPosting` with `validThrough`. `jobscar.py list` keeps the job addresses whose lastmod falls inside a declared 60-day window (133 of 1336; 1203 before it are counted as unseen), reads each page's `JobPosting` and emits the open ones: run of 13:24–13:27 UTC — 133 pages read, 1 empty `JobPosting` (`{"@type": "JobPosting"}` alone, not emitted), 120 closed, 12 open emitted. The front page's own widget showed 11 offers the same hour. Description scrubbed of e-mails and numbers. Rules 439 B: WooCommerce paths, `add-to-cart`, `/wp-admin/` refused** · 2026-12-07 -->
<!-- witness: none stated — the adapter names, per run, the addresses inside and before the window, the pages read, the empty and the closed postings, and the open ones emitted · 2026-12-07 -->
**Shipped 2026-12-07 for #1537.** Measured 13:20–13:27 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://jobscar.info/sitemap_index.xml       200 — 16 members, two of them `jobs` (http:// written, https:// served)
GET https://jobscar.info/jobs-sitemap.xml         200 — 1 000 <url>, lastmods from 2025-03
GET https://jobscar.info/jobs-sitemap2.xml        200 — 336 <url>, lastmods to 2026-12
GET https://jobscar.info/jobs/                    404
GET https://jobscar.info/wp-json/wp/v2/jobs       404 — the type is not in the REST API
GET https://jobscar.info/jobs/intersos-specialiste-lavage/   200 — JobPosting, validThrough 2026-12-09
jobscar.py list   133 in the 60-day window, 1 203 before it; 133 read — 1 empty JobPosting, 120 closed, 12 open emitted
```

*What the window cannot see:* an offer last modified more than 60 days ago
and still open. `--window-days` widens it (90 days: 210 pages to read).
*What it never gives:* the blog posts and forum topics the site also
carries, and contacts.

## Before the adapter — the country search that found it

**Found by the Central African Republic search of #1367 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:40–07:42 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1367; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('jobscar.info', '/')   open, certain
GET https://jobscar.info/              200 ×2
```

The kind of a page comes from its sitemap member, not its slug: blog posts
and job pages share the front (cf. `guyanajobs-net.md`).
