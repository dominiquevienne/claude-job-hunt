# Board measurement — Jobs.com.gh (`www.jobs.com.gh`, Ghana): «6157 Job Vacancies Today»; the pager is a WordPress `admin-ajax` POST carrying a nonce, so no script; a declared tab SAMPLE of 130 (#2013)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobs.com.gh, jobs.com.gh -->
<!-- script: none -->
<!-- route: browser · 130 · 2026-12-09 -->
<!-- countries: GH -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09, ended before 16:57:23 UTC, `/jobs-listing/` rendered with no challenge and no sign-in, 13 adverts; the site's pager clicked from «2» to «10» (the first a real click, then `click()` on the site's own page numbers, 1.5 s pause) — «1 - 13» … «118 - 130 Jobs», 130 distinct `/job/<slug>/` out of the «6157 Job Vacancies Today» the page stated (6147 by the end of the walk); the site's selection (its «recent» order), never the whole board** · 2026-12-09 -->
<!-- witness: the board's own «6157 Job Vacancies Today» on `/jobs-listing/` · 2026-12-09 -->

**What it is:** a Ghanaian job board, formerly GhanaCareers, named in search results. It runs on
WordPress with the WP JobSearch plugin.

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path in a separate step. **`robots.txt` names ClaudeBot and refuses it; Claude-User has no group
of its own and falls under `*`, which allows `/` and `/jobs-listing/`.** Every route on this card is
taken under `*`, as Claude-User. `/` returned 200, 218 011 B, at 16:53:55Z, and `/jobs-listing/`
returned 200, 343 909 B, at 16:54:09Z. It shows **13 adverts `/job/<slug>/`** server-rendered, with
«Job Vacancies Here: 1 - 13 Jobs». There is no challenge.

**Why it is not a script.** The page and `wp-content/plugins/wp-jobsearch/js/job-functions.js`
(guard `*`, 200, 35 849 B, 16:55:21Z) were read in read-only mode, and nothing was sent. The page
numbers carry `href="javascript:void(0)"` and
`onclick="jobsearch_job_pagenation_ajax('job_page','2','7002','false','')"`. That function sets the
page and calls `jobsearch_job_content_load()`, which POSTs to `admin-ajax.php` with
**`action=jobsearch_jobs_content&_nonce=` + `jobsearch_comon_script_vars.nonce`**, a nonce printed in
the page. A token, so the stop rule of 08.12 applies. The `?ajax_filter=true&job_page=N…` address is
written afterwards by `history.pushState`; it is not a link of the page, and **it is never loaded
outside the tab**.

**The tab sample (recipe validated by the pilot, 2026-12-09):** one real tab, `navigate` to
`/jobs-listing/` (the list renders without a click). Then **9 page changes, no more**, from «2» to
«10». The first was a real click on «2», the next 8 `click()` on the site's own page number, each
followed by a wait for «Job Vacancies Here» to change and a 1.5 s pause. Each page showed 13 adverts:
«14 - 26» … «118 - 130 Jobs». **130 distinct `/job/<slug>/`, no repeat.** No advert was opened, and no
advert link carried `target=_blank`.

**Open, not explained:** the pager offers 603 pages, and 603 × 13 = 7 839, more than the stated 6157;
the `pushState` address reads `per-page=10`. Which figure counts open adverts is not established.

**Sample 130 of 6157, the site's selection, not the board.**

**Never:** an advert page, `/register/candidate/`, `/user-dashboard/`, `/cv-builder/`, any
`admin-ajax.php` call, any `?job_page=` address by URL.
