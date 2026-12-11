# Board adapter — National Job Bank (`jobs.gov.gy`, Guyana): the Ministry of Labour's free national board — the PHP site was replaced, and `jobsgovgy.py` reads the new one through the two public calls its own page makes: 92 read, 92 stated, 92 emitted on 2026-12-10

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.gov.gy -->
<!-- hosts-source: the one outbound link of the ministry's `/jobs-bank/` page («View National Job Bank Portal», `labour-gov-gy.md`), read 2026-09-21 06:33 UTC · 2026-09-21 -->
<!-- script: jobsgovgy.py -->
<!-- countries: GY -->
<!-- terms-read: none-found · https://jobs.gov.gy/ · 2026-12-10 -->
<!-- content: measured · 92 read, the site states 92, **92 emitted**, none past its closing date; `jobsgovgy.py list`, 08:24:14–08:24:17 UTC, 2 requests; a closing date, a title and an employer on 92 of 92, a job type on 80, a salary on 33; the filter «Drivers» 7 of 7; one advert read with `ad`; an identifier the site does not have answers 404 · 2026-12-10 -->
<!-- content: measured · **2026-09-21 06:33–07:28 UTC, the declared client, the guard on each path. Rules (1 181 B, `User-agent: *`): the application's directories refused — `/language/`, `/jscript/`, `/css/`, `/uploads/`, `/resume/`… — `/job_search.php`, `/job_search_by_industry.php`, `/<id>/<slug>.html`, `/rss/` open; no Crawl-delay (the name on 1.1.1.1 and 8.8.8.8 — 104.18.18.199 / 104.18.19.199, Cloudflare, no challenge). The root 200 ×2 (31 693 B) — five recent jobs, «14090 Job Seekers — 890 Employers — 2564 Jobs»; the form its «See all jobs» button submits — `POST /job_search.php`, `action=search`, nothing else — **«187 Jobs Found»**, twenty `div.previewBox#<id>` cards (title, employer, region, type, salary in GYD as the site prints it — «000 GYD» and «1 GYD» are the site's own text, 15 and 18 of 187 —, experience bracket, teaser, «Posted: 18th Sep, 2026 — Ends : 01st Nov, 2026»; two of twenty print an empty type span), a pager «of 10». **The pager is `jobsearch_pagination(20, …)` in `/language/english/jscript/page.js` — under `Disallow: /language/`: the script was not read, its parameter not guessed** (twelve plausible field names posted 07:02–07:10 UTC all answered page 1). The «By Category» page (`/job_search_by_industry.php`, 200) lists 89 categories with live counts, 57 non-empty, the largest 20 (Drivers), each a form `job_category[]=<id>` to the same search — `jobsgovgy.py list` live 07:21:57–07:27 UTC: **the first page then 57 category searches, 187 distinct ids — «187 emitted — the site states 187: equal»**, the counts summing to 214 (a job carries several categories); no category above twenty, so no shortfall named. The RSS (`/rss/all_jobs.xml` 30 items; `/rss/<n>.xml` ten at most, 89 feeds → 162 distinct) links `/<id>/<slug>.html` with ids of another numbering that answer the home page — not the route. The advert (`/2591/Assistant.html`, 200, ~35 KB): a `JobPosting` — title, `hiringOrganization.name` + logo, `datePosted`, `baseSalary.value`, `employmentType`, `addressCountry: GY`, `description` HTML entity-escaped inside the JSON — and the page's labelled fields (location «Georgetown, Guyana», Experience, Job category, Salary, Apply before, Job Type, Posted Date); **an id the site does not have answers 200 with the home page** — no JobPosting, exit 3 (`/563/Facilities-Support-Engineer.html`, an RSS id)** · 2026-09-21 -->
<!-- witness: the `total` the site's own search answers, printed beside the listings read on every run · 2026-12-10 -->
<!-- witness: the site's own «187 Jobs Found» on the search its button submits — `jobsgovgy.py list` prints it beside the union of its category walk («187 emitted — the site states 187: equal»; «short» with the categories beyond one page named when the pager would have been needed) · 2026-09-21 -->
<!-- route: http · 92 · 2026-12-10 -->

## The site was replaced

*Read 2026-12-10.* `/job_search.php`, which this adapter posted to, answers **404** (08:13 UTC). In
its place stands a Frappe application: `/job-bank` is an empty page that the
browser fills from two public calls.

```
robots.txt                                                                 200 — `*`: Allow: /, Content-Signal: search=yes, ai-train=no, use=reference ; `ClaudeBot` named and refused ; no Crawl-delay
GET /api/method/job_bank_website.portal.search_jobs?start=0&page_length=50  200, JSON — jobs, total 92, page_length, has_more
GET /api/method/job_bank_website.portal.get_public_job?job_posting=<id>     200, JSON — the advert ; an unknown identifier: 404
```

**These are the calls the page makes for a visitor who is not signed in**, by
GET, with no key, token, cookie or header; the addresses are read in the site's
own script (`job_bank_portal.js`), which sends its CSRF token on the calls that
write and on neither of these. The requests go out as `Claude-User`, which the
rules do not name.

- **`page_length` is capped at 50 in silence**: 100 asked, 50 given. The walk
  advances by what came back.
- **The ledger key is now `JOB-2026-02622`.** The old numbers name nothing here,
  and the old site's adverts are not established to be among these.
- **A listing past `closes_on` is set aside and counted**, in Guyana's time; one
  without a closing date is emitted only within `--max-age` days of its
  publication (60). Neither occurred on the day.
- **Salaries are the site's stored number, with no period stated.** 0 and 1 stand
  for «none given» and are emitted as null. One value of the day, 140000160000,
  reads like a range written without its dash; it is emitted as stored.
- **Withheld:** e-mail addresses and telephone numbers in any text; the logo, the
  banner and the employer's postal address are never emitted.

```
jobsgovgy.py list                        # 92 read — the site states 92: equal; … 92 emitted.
jobsgovgy.py list --category Drivers     # the site's own filter; --search WORDS for its search box
jobsgovgy.py ad --url "https://jobs.gov.gy/job?job=JOB-2026-02622"
```

Tests: `GuyanasJobBankIsReadThroughThePublicCallsItsNewPageMakes` in
`tests/test_sante_lecteurs_b.py`.

## What it is

The «National Job Bank» of the Government of Guyana, by its Ministry of Labour —
free to job seekers and employers, presented as the online expansion of the
Central Recruitment and Manpower Agency (founded 1944). Employers post
themselves.

## The site of 2026-09-21, gone

A PHP job board found behind the ministry's «Jobs Bank» page during the control
of `labour-gov-gy.md` (#314). Its search stated «187 Jobs Found» and showed
twenty; its pager was a script under `Disallow: /language/`, not read, so the
adapter walked the site's 57 non-empty categories and united the identifiers:
187 of 187. Neither the pages nor that rule exist any more.
