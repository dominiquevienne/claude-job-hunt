# Board adapter — NGO Jobs in Africa (`ngojobsinafrica.com`, pan-African): non-governmental organisations' vacancies, one page per country — **ten countries run on 2026-12-22, 174 jobs emitted; Eswatini's page indeterminate and not read**; adapter `ngojobsinafrica.py` (#2711)

<!-- verified: 2026-12-22 -->

<!-- hosts: ngojobsinafrica.com -->
<!-- script: ngojobsinafrica.py -->
<!-- countries: AO CD CF EG ET GH KE NG SN ZA -->
<!-- terms-read: no-clause · https://ngojobsinafrica.com/terms-and-conditions/ · 2026-12-22 -->
<!-- content: measured · **`ngojobsinafrica.py list --country <slug>`, 2026-12-22 10:37:08–10:37:53Z, every run exit 0, under Claude-User — Kenya 61, DR Congo 27, Nigeria 26, Ethiopia 24, Senegal 11, Central African Republic 10, Egypt 10, Ghana 3, Angola 1, South Africa 1: 174 emitted, 4 past their closing date and not emitted, 1 the site left untitled (Nigeria), 0 that do not read.** 68 of the 174 carry no closing date and were posted more than 60 days ago (emitted, counted as likely stale). Each run's pages, NGOs and dates are in «The runs» below. The pages state no count · 2026-12-22 -->
<!-- witness: none stated — the pages give no count; the pager they render is walked until no linked page is left unread · 2026-12-22 -->
<!-- route: http · 174 · 2026-12-22 -->
<!-- counts: KE 61 · CD 27 · NG 26 · ET 24 · SN 11 · CF 10 · EG 10 · GH 3 · AO 1 · ZA 1 · 2026-12-22 -->

**What it is:** a WordPress board (JobMonster theme) that collects NGO vacancies across Africa: international NGOs
posting field positions, filed by country (`/job-location/<country>/`), by tag (`/job-tag/<place>/`) and by
organisation. Found on 2026-12-22 by a web search during the coverage pass on the Central African Republic (two
adapters: Emploi.cf #1536, Jobscar #1537). The search returned the tag page `/job-tag/bangui/` (one job), which links
the country page the adapter reads. Issue #2711.

**Why it matters for a user in the Central African Republic:** humanitarian NGOs are among the main employers there,
and these are named organisations with closing dates. #195 (09.2026) had once left this host out of South Sudan's
count as an «international aggregator». That was no exclusion, and multi-country boards count per country run (#404).

**`countries:` lists the countries run, one by one** (#404). The site's pages and its declared sitemap link eleven
country pages. Ten were run and entered; Eswatini's was run and left out (below). A slug enters the script's table,
and that line, only when its run is on the card.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 10:27:07Z): HTTP 200, 107 B, md5 `9c698323c681`. `*` refuses `/admin` and
  `/login` only and declares a sitemap. **No `Crawl-delay`**; our `Pace` keeps 2 s. `allowed()` opens `/` and the
  country page, `certain: True`. The request goes out under **Claude-User**. Our tool noted that this copy came from
  a cache 392 h old.
- **Terms** (`/terms-and-conditions/`, linked from `/`, 10:27:23Z, 200, 67 155 B, undated): nothing on robots,
  scraping, automated access or AI. They let a subscriber redistribute the alerts. `no-clause`.

## The route

`/job-location/<country>/` lists ten jobs a page as `<article class="loadmore-item noo_job …">` blocks. Each has the
job page, title, organisation, contract, location and a `<time>` that carries the posting and closing dates
(«December 21, 2026 - January 12, 2027»). When there are more than ten, the theme renders a «Load More» button **and**
a plain WordPress pager (`<country>/page/N/`, measured on DR Congo, 10:34:15Z). The adapter walks to the
lowest-numbered page linked and not yet read, and never presses the button. The theme keeps the button on the pager's
last page too, so the pager decides: a button with no pager beside it is a partial run (exit 6).

- A job past its closing date is counted and not emitted.
- One with no closing date, posted more than 60 days ago, is emitted and counted as likely stale (the pilote's rule
  for weak boards: emit by date, say how many are stale).
- A job the site itself left untitled (empty link text **and** an empty «Permanent link to: ""») is counted and named,
  not emitted, and does not make the run partial. Any other block that does not read does.
- A first page with no job block is INDETERMINATE (exit 6), never a zero.
- Only the slugs in the script's table and their `page/N/` are requested, with no query. No job page is requested.

## The runs

One run per country, 2026-12-22, under Claude-User, 2 s between requests. «Stale» means no closing date and posted
more than 60 days ago (emitted). Places are the board's own. A few jobs name several countries (regional roles).

| Country (`--country`) | Time (UTC) | Pages | Emitted | Closed | Stale | Named NGOs | No NGO named | Closing from–to |
|---|---|---|---|---|---|---|---|---|
| Kenya (`kenya`) | 10:37:27–10:37:41 | 7 | 61 | 3 | 23 | 12 | 23 | 2026-12-27 – 2027-03-12 |
| DR Congo (`democratic-republic-of-congo`) | 10:37:11–10:37:17 | 3 | 27 | 0 | 8 | 11 | 8 | 2026-12-24 – 2027-03-05 |
| Nigeria (`nigeria`) | 10:37:41–10:37:47 | 3 | 26 | 1 | 10 | 8 | 10 | 2026-12-24 – 2027-06-01 |
| Ethiopia (`ethiopia`) | 10:37:19–10:37:25 | 3 | 24 | 0 | 13 | 10 | 11 | 2026-12-26 – 2027-03-09 |
| Senegal (`senegal`) | 10:37:47–10:37:51 | 2 | 11 | 0 | 7 | 3 | 7 | 2026-12-29 – 2027-01-01 |
| Central African Republic (`central-african-republic`) | 10:37:08–10:37:09 | 1 | 10 | 0 | 1 | 7 | 1 | 2026-12-26 – 2027-02-27 |
| Egypt (`egypt`) | 10:37:17–10:37:19 | 1 | 10 | 0 | 3 | 1 | 3 | 2026-12-23 – 2027-01-05 |
| Ghana (`ghana`) | 10:37:25–10:37:27 | 1 | 3 | 0 | 3 | 0 | 3 | none (all three undated) |
| Angola (`angola`) | 10:37:09–10:37:11 | 1 | 1 | 0 | 0 | 1 | 0 | 2027-03-01 |
| South Africa (`south-africa`) | 10:37:51–10:37:53 | 1 | 1 | 0 | 0 | 1 | 0 | 2026-12-30 |

Here the jobs with no NGO named are the likely-stale ones: every one has no closing date and was posted more than 60 days ago.
Nigeria's run also counted one job the site left untitled (an Islamic Development Bank listing).

**One page run and not read:** `swaziland` (10:37:53–10:37:55Z) answered 200, 63 895 characters, with no job block:
INDETERMINATE, not a zero. Eswatini is neither in the script's table nor in `countries:`.
