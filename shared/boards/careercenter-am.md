# Board measurement — CareerCenter (`careercenter.am`, Armenia): **open rules and terms with no clause, but the list server-renders only its first 24 jobs (2026-12-19); the rest loads by script, and the route to it was not found**

<!-- verified: 2026-12-19 -->

<!-- hosts: careercenter.am -->
<!-- script: none -->
<!-- countries: AM -->
<!-- terms-read: no-clause · https://careercenter.am/en/terms-and-conditions · 2026-12-19 -->
<!-- content: measured · **`/en/jobs?view=list`, 2026-12-19 15:14:10Z: 24 distinct jobs (`data-cc-list-count="24"`), with title, employer and «Opening Date»; `&page=2` (15:14:20Z) served the same 24; the sitemap (15:13:53Z, 6.9 MB, 14 976 `<loc>`) names 468 `/jobs/` addresses, the newest `lastmod` 2026-11-28** · 2026-12-19 -->
<!-- witness: none — the page states no total · 2026-12-19 -->

**Terms read first**, 2026-12-19 14:56:44Z, found from `/` (14:56:37Z), before any list: `/en/terms-and-conditions` («ProfEx»), read whole. These are terms of sale for paying clients. Clause 15 forbids «the Client» to «reproduce, copy, modify, adapt, publish, transmit, distribute or in any way commercially exploit» protected material. It binds the party to that contract, an employer who buys a posting, and names no automated access. Class: `no-clause`.

**Rules** (`/robots.txt`, 14:56:31Z): `*` gets `Allow: /`. Only SemrushBot and AhrefsBot are refused.

## What was read, 2026-12-19

- **`/en/jobs`** (14:56:58Z, the «modern» view): 15 jobs. Opening dates ran from 04.12 to 18.12, seven of them on 14.12.
- **`/en/jobs?view=list`** (15:14:10Z, the «classic» view): 24 jobs. Each card is an `<a class="job-single">` with `data-job-id`, `data-title`, the employer and «Opening Date».
- **`&page=2`** (15:14:20Z): the same 24 ids. The page names no pager link and no data endpoint, so the rest of the list loads by script.
- **`/sitemap.xml`** (15:13:53Z, 6.9 MB): 468 `/jobs/` addresses among 14 976. Its newest `lastmod` is 2026-11-28, so it lags the list by three weeks.

**Not established:** the call that loads the rest of the list. Finding it means reading the site's script bundle, or watching one tab load the page (no challenge was met). That is the adapter's first step (its issue).

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12), by the search that also named iJob.am (#2511).
