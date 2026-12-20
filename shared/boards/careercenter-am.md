# Board adapter — CareerCenter (`careercenter.am`, Armenia, #2515): **the first page of the list only — a partial sweep by design**: the server renders the newest jobs (23 on 2026-12-20), and the rest loads by a request carrying the page's CSRF token, which Q60 forbids

<!-- verified: 2026-12-20 -->

<!-- hosts: careercenter.am -->
<!-- script: careercenter.py -->
<!-- countries: AM -->
<!-- terms-read: no-clause · https://careercenter.am/en/terms-and-conditions · 2026-12-19 -->
<!-- content: measured · **the pagination is established (2026-12-20, 10:00Z): `loadMoreJobs()` sends a GET `/en/jobs?view=list&offset=N` (batch 15) returning JSON `{jobs:[…]}`, then an «expired» archive — and `$.ajaxSetup` puts the page's `X-CSRF-TOKEN` on it, so Q60 stops it; `page` is ignored by the site.** Live run of `careercenter.py` 10:03:34Z: 23 read, `data-cc-list-count="23"`, opening dates 2026-11-23 to 2026-12-18, exit 0; the list shows the employer only as a logo · 2026-12-20 -->
<!-- content: measured · **`/en/jobs?view=list`, 2026-12-19 15:14:10Z: 24 distinct jobs (`data-cc-list-count="24"`), with title, employer and «Opening Date»; `&page=2` (15:14:20Z) served the same 24; the sitemap (15:13:53Z, 6.9 MB, 14 976 `<loc>`) names 468 `/jobs/` addresses, the newest `lastmod` 2026-11-28** · 2026-12-19 -->
<!-- witness: none — the page states no total; `data-cc-list-count` counts only what this page rendered · 2026-12-20 -->
<!-- route: http · 23 · 2026-12-20 -->

**Terms read first**, 2026-12-19 14:56:44Z, found from `/` (14:56:37Z), before any list: `/en/terms-and-conditions` («ProfEx»), read whole. These are terms of sale for paying clients. Clause 15 forbids «the Client» to «reproduce, copy, modify, adapt, publish, transmit, distribute or in any way commercially exploit» protected material. It binds the party to that contract, an employer who buys a posting, and names no automated access. Class: `no-clause`.

**Rules** (`/robots.txt`, 14:56:31Z): `*` gets `Allow: /`. Only SemrushBot and AhrefsBot are refused.

## What was read, 2026-12-19

- **`/en/jobs`** (14:56:58Z, the «modern» view): 15 jobs. Opening dates ran from 04.12 to 18.12, seven of them on 14.12.
- **`/en/jobs?view=list`** (15:14:10Z, the «classic» view): 24 jobs. Each card is an `<a class="job-single">` with `data-job-id`, `data-title`, the employer and «Opening Date».
- **`&page=2`** (15:14:20Z): the same 24 ids. The page names no pager link and no data endpoint, so the rest of the list loads by script.
- **`/sitemap.xml`** (15:13:53Z, 6.9 MB): 468 `/jobs/` addresses among 14 976. Its newest `lastmod` is 2026-11-28, so it lags the list by three weeks.

**Established 2026-12-20 (see «The adapter» below):** the call that loads the rest carries a CSRF token, so no adapter sends it.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12), by the search that also named iJob.am (#2511).

## The adapter (2026-12-20, #2515)

`careercenter.py jobs` asks for **one address**, `/en/jobs?view=list`, and reads what the server
rendered there: `data-job-id`, `data-slug`, `data-title` and the «Opening Date» of each
`<a class="job-single">`. It checks their number against the page's own `data-cc-list-count`.

- **Why the first page only.** The rest of the list comes from `loadMoreJobs()`: a GET
  `/en/jobs?view=list&offset=N` returning JSON, followed by an «expired» archive. The page sends it
  with the `X-CSRF-TOKEN` header that `$.ajaxSetup` copies from its `<meta name="csrf-token">`.
  **Q60 (owner, 2026-12-14): a CSRF token means stop.** No offset request is ever sent, and the
  guard refuses every address but the one. The site ignores `page`, which is why `&page=2` served
  the same list on 2026-12-19.
- **The pilot's decision (2026-12-20):** ship the first page, say on the card and on every run that
  the sweep is partial, and put the question to the owner (Q81): does a CSRF header on a GET count
  under Q60? If the answer is yes, the offset is added.
- **The record:** id `job_id`; url `/en/jobs/<slug>` (never opened); the title; `opened`. The list
  shows the employer only as a logo, so `employer` is null. No offer page is opened, and no
  description or contact is carried.
- **Live run 2026-12-20, 10:03:34Z:** 23 read, matching `data-cc-list-count="23"`; opening dates
  2026-11-23 to 2026-12-18; exit 0.
