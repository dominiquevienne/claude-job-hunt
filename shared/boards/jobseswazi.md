# Board adapter — Jobs Eswatini (`jobs.eswazi.org`, Eswatini): a local board of public bodies, banks, schools and firms — **run on 2026-12-22: 14 distinct over 2 pages, 13 emitted (13 employers), closing 2026-12-23 to 2027-01-10; 1 the site itself left untitled**; adapter `jobseswazi.py` (#2728)

<!-- verified: 2026-12-22 -->

<!-- hosts: jobs.eswazi.org -->
<!-- script: jobseswazi.py -->
<!-- countries: SZ -->
<!-- terms-read: none-found · https://jobs.eswazi.org/ · 2026-12-22 -->
<!-- content: measured · **`jobseswazi.py list`, 2026-12-22 11:26:57–11:27:07Z, exit 0, under Claude-User — 2 of 2 list pages, 14 distinct jobs: 13 emitted, 0 past their closing date, 1 with no closing date (posted 2026-12-21, not stale), 1 the site left untitled even on its own page (not emitted), 0 cards that do not read.** Employers: the Central Bank of Eswatini, Eswatini Bank, the Teaching Service Commission, the Public Service Pensions Fund, Piggs Peak Town Council, the U.S. Embassy Mbabane, Shoprite, RES Corporation and others. The list states no count · 2026-12-22 -->
<!-- witness: the endpoint's own `max_num_pages` (2), walked to the end; no count stated · 2026-12-22 -->
<!-- route: http · 13 · 2026-12-22 -->

**What it is:** a WordPress board (WP Job Manager) run from Eswatini, with its own contact `jobs@eswazi.org`. It is
**not** a node of the `*jobsearch.com` network. Its `robots.txt` is byte-identical to the network's once the host
name is neutralised, but that file is the WordPress + WooCommerce default, which strangers share. The network's
contacts (+91, `africajobsearch.com`) appear nowhere. Found on 2026-12-22 by a web search during the coverage pass on
Eswatini. Issue #2728.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 11:24:03Z): HTTP 200, 370 B, md5 `496cbbf27028`. `*` refuses the WooCommerce
  internals and `/wp-admin/` (except `admin-ajax.php`), and two sitemaps are declared. **No `Crawl-delay`**; our `Pace`
  keeps 2 s. `allowed()` opens `/jm-ajax/get_listings/` and `/job/<slug>/`. The request goes out under **Claude-User**.
- **Terms:** the site links none. The root's 50 links include `/privacy-policy/` and `/about-us/` but no terms page.
  The privacy policy (11:24:33Z, 200) holds no clause on robots, scraping, automated access, copying or AI.
  `none-found`, at the address that was searched (the root).

## The route

`/find-a-job/` (11:24:44Z, 200) is WP Job Manager rendered by script: its `<ul class="job_listings">` is empty in the
HTML. The page's config writes `ajax_url: /jm-ajax/%%endpoint%%/`, the plugin's own `ajax-filters.js` POSTs
`get_listings`, and the shortcode writes `data-per_page="10"`, `data-orderby="featured"`, `data-order="DESC"`.
**The adapter replays that POST with those four values and the page number, and nothing else.** Under Q60, a public
POST the page sends itself, with no key and no sign-in, may be replayed; no filter of ours is added. The precedent is
`anpemali.py`.

The answer is JSON: `max_num_pages` (2 on the day) and `html`, ten cards a page. Each card gives the job page, the
title, the organisation, the place, the contract, «Closes: <Month d, yyyy>» when written, and `<time datetime>`, the
posting date.

- A job past its closing date is counted and not emitted.
- One with no closing date, posted more than 60 days ago, is emitted and counted as likely stale.
- **A card listed with an empty title** (the featured «Plant Accountant» of Shiselweni Forestry Company on
  2026-12-22) is the one case where the job page is requested. Its JobPosting `title` is read, never a title made
  from the address. That day the site had left it empty there too (`"title":""`, `<title>-</title>`), so the job was
  counted and named and not emitted. That is the site's own gap, not the run's.
- A short page before `max_num_pages`, a failed page or an unreadable card is a partial run (exit 6). A first page
  with no card is INDETERMINATE (exit 6), never a zero.
