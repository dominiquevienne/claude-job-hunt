# Board adapter — NGO Jobs in Africa (`ngojobsinafrica.com`, pan-African): non-governmental organisations' vacancies, one page per country — **Central African Republic run on 2026-12-22: 10 jobs, 7 named NGOs, closing 2026-12-26 to 2027-02-27**; adapter `ngojobsinafrica.py` (#2711)

<!-- verified: 2026-12-22 -->

<!-- hosts: ngojobsinafrica.com -->
<!-- script: ngojobsinafrica.py -->
<!-- countries: CF -->
<!-- terms-read: no-clause · https://ngojobsinafrica.com/terms-and-conditions/ · 2026-12-22 -->
<!-- content: measured · **`ngojobsinafrica.py list --country central-african-republic`, 2026-12-22 10:28:52–10:28:53Z, exit 0, under Claude-User — 10 distinct jobs on the page, 10 emitted, 0 past their closing date, 0 that do not read; 9 carry a closing date (2026-12-26 to 2027-02-27), 1 has none and was posted on 2023-08-02 (emitted and counted as likely stale).** Médecins du Monde (3), Action Contre la Faim, COOPI, Finn Church Aid, IMPACT Initiatives, INTERSOS, World Vision International; one without an organisation. The page states no count and renders no «load more» control · 2026-12-22 -->
<!-- witness: none stated — the page gives no count; the absence of a «load more» control is what says the page is whole · 2026-12-22 -->
<!-- route: http · 10 · 2026-12-22 -->

**What it is:** a WordPress board (JobMonster theme) that collects NGO vacancies across Africa: international NGOs
posting field positions, filed by country (`/job-location/<country>/`), by tag (`/job-tag/<place>/`) and by
organisation. Found on 2026-12-22 by a web search during the coverage pass on the Central African Republic (two
adapters: Emploi.cf #1536, Jobscar #1537). The search returned the tag page `/job-tag/bangui/` (one job), which links
the country page the adapter reads. Issue #2711.

**Why it matters for a user in the Central African Republic:** humanitarian NGOs are among the main employers there,
and these are named organisations with closing dates. #195 (09.2026) had once left this host out of South Sudan's
count as an «international aggregator». That was no exclusion, and multi-country boards count per country run (#404).

**`countries: CF`: the countries run, one by one** (#404). The board files jobs for other African countries too. A
slug enters the script's table, and this line, only when its run is on the card.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 10:27:07Z): HTTP 200, 107 B, md5 `9c698323c681`. `*` refuses `/admin` and
  `/login` only and declares a sitemap. **No `Crawl-delay`**; our `Pace` keeps 2 s. `allowed()` opens `/` and the
  country page, `certain: True`. The request goes out under **Claude-User**. Our tool noted that this copy came from
  a cache 392 h old.
- **Terms** (`/terms-and-conditions/`, linked from `/`, 10:27:23Z, 200, 67 155 B, undated): nothing on robots,
  scraping, automated access or AI. They let a subscriber redistribute the alerts. `no-clause`.

## The route

`/job-location/central-african-republic/` (10:27:40Z, 200, 87 947 B) lists its jobs as `<article class="loadmore-item
noo_job …">` blocks. Each has the job page, title, organisation, contract, location and a `<time>` that carries the
posting and closing dates («December 21, 2026 - January 12, 2027»). The list is a «load more» list. When more jobs
exist than the page shows, the theme renders a control that the adapter does not follow, so such a page is a partial
run (exit 6). On 2026-12-22 there was none. A job past its closing date is counted and not emitted. One with no
closing date, posted more than 60 days ago, is emitted and counted as likely stale (the pilote's rule for weak boards:
emit by date, say how many are stale). A page with no job block is INDETERMINATE (exit 6), never a zero. Only the
slugs in the script's table are requested, with no query, and no job page is requested.
