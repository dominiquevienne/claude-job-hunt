# Board adapter — CareerMine (`www.careermine.com`, worldwide): a job board for the mining industry, one page per country — **Eritrea run on 2026-12-22: «2 Jobs in Eritrea», 2 of 2 emitted**; adapter `careermine.py` (#2684)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.careermine.com -->
<!-- script: careermine.py -->
<!-- countries: ER -->
<!-- terms-read: none-found · https://www.careermine.com/ · 2026-12-22 -->
<!-- content: measured · **`careermine.py list --country eritrea`, 2026-12-22 01:32:07–01:32:09Z, exit 0, under Claude-User — the page's own `result_count: 2` («2 Jobs in Eritrea»), 2 distinct, 2 emitted (Bisha Mining, expiring 2026-12-30; Asmara Mining Share Company, expiring 2027-01-24), 0 past their expiry, 0 not published, 0 unreadable.** Each record names its employer · 2026-12-22 -->
<!-- witness: the page's own `result_count`, printed as «2 Jobs in Eritrea», against the distinct job ids read · 2026-12-22 -->
<!-- route: http · 2 · 2026-12-22 -->

**What it is:** an international job board for mining, from exploration to processing: operators, contractors and
suppliers post there, and each job is filed under its country. Found on 2026-12-22 by a web search during the coverage
pass on the countries with one adapter. Eritrea had Eritrea Job Search (#549, with signs of fabricated content) and the
UN country page (#1821, indeterminate). Issue #2684.

**Why it matters for a user in Eritrea:** mining (the Bisha and Asmara projects) is one of the few sectors there that
recruits in the open, and these are named operators with dated postings.

**`countries: ER`: the countries run, one by one.** The board is worldwide, but under the standing rules
(#404, 13.09) a multi-country adapter counts in each country it is run on, and `countries:` carries only the instances
exercised. Q82 (`countries: *`) is the owner's exception for UN aggregators and is not extended to sector boards: the
pilote settled this on #2684 on 2026-12-22, with no question to the owner. A country page run later is added here when
its run is on the card.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 01:30:15Z): HTTP 200, 162 B, md5 `7059511a9a74`. `*` allows `/`, refuses only
  `/api/gmapi`, declares two sitemaps, and asks for **`Crawl-delay: 10`**. `allowed()` opens `/` and `/jobs/eritrea`,
  `certain: True`, `crawl_delay: 10.0`. The adapter's `Pace` applies those 10 s. The request goes out under
  **Claude-User**.
- **Terms** (read from `/`, 2026-12-22 01:30:34Z, 200, 301 779 B): the page as served links no terms, conditions or
  privacy page; its only account links are login and registration. `none-found`.

## The route

`/jobs/eritrea` (2026-12-22 01:30:58Z, 200, 216 053 B) is a Next.js page. Its `__NEXT_DATA__` carries
`props.pageProps.data.jobs`: `result_count` and the jobs themselves, each with id, title, organisation, job page,
publication and expiry dates, address, occupational fields and remote options. The adapter reads that object; it
requests no job page. Only the country slugs in the script's table are requested (today `eritrea`, as the search
returned it), never a composed one. A country whose stated count exceeds the jobs its page holds is a partial run,
and no pager is guessed. A job past its expiry, or whose state is not «published», is counted apart and not emitted.
