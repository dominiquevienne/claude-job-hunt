# Board adapter — The Gambia Jobs (`www.thegambiajobs.com`, Gambia): a national board of government, NGO, UN and private-sector vacancies — **run on 2026-12-22: 37 stated, 37 read, 33 closed, 4 open (all posted 2026-09-08, likely stale)**; adapter `thegambiajobs.py` (#2714)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.thegambiajobs.com -->
<!-- script: thegambiajobs.py -->
<!-- countries: GM -->
<!-- terms-read: no-clause · https://www.thegambiajobs.com/terms · 2026-12-22 -->
<!-- content: measured · **`thegambiajobs.py list`, 2026-12-22 10:47:31–10:47:34Z, exit 0, under Claude-User — «37 jobs found» stated, 37 distinct read over 2 pages, 0 cards that do not read; 33 carry the board's own «Closed» badge (counted, not emitted), 4 emitted — Wave Mobile Money's Office Manager, Marketing Manager, Merchant Opening Lead and Procurement Admin, all «Posted 8 Sept 2026», so all 4 counted as likely stale.** The closed ones: Public Service Commission, Ministries of Trade and of Public Service, MRC Unit The Gambia, UNDP, Africell, GTBank; posted 2026-05-31 to 2026-10-22 · 2026-12-22 -->
<!-- witness: stated — «37 jobs found» on the list; read 37, met · 2026-12-22 -->
<!-- route: http · 4 · 2026-12-22 -->

**What it is:** a Gambian job board on Next.js. It lists government (Public Service Commission and ministries), NGO,
UN and private-sector vacancies (Wave, Africell, GTBank, Access Bank) with salaries in dalasi. Found on 2026-12-22 by a
web search during the coverage pass on Gambia. A search for the host found no card and no issue. Issue #2714.

**Why it matters, weak as it is:** the board keeps its closed jobs on the list and marks them, so 33 of 37 were closed
on the day of the run, and the four open ones are three months old. Every board gets an adapter (the rule for weak
boards: emit by date and say how many are stale). The run says it, in numbers, each time.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 10:44:20Z): HTTP 200, 235 B, md5 `ddc38113facf`. `*` allows `/` and refuses
  `/dashboard/`, `/admin/`, `/api/`, `/auth/`, `/messages/` and `/onboarding/`. It declares a sitemap. **No
  `Crawl-delay`**; our `Pace` keeps 2 s. `allowed()` opens `/jobs` and `/jobs?page=N`, `certain: True`. The request
  goes out under **Claude-User**.
- **Terms** (`/terms`, linked from `/`, «Last updated: January 2024», read 10:44:32Z). Two clauses touch us:

  > «Scraping, harvesting, or collecting user data without consent»

  https://www.thegambiajobs.com/terms, read 2026-12-22, under «5. Prohibited Conduct».

  > «You may not reproduce, distribute, or create derivative works without our written permission.»

  The same page, «6. Intellectual Property».

  **The reading applied:** the first is about *user data*, the people who hold accounts. That is the `work24.md`
  reading of a clause on automatic means tied to personal data. The second is about copying, not reading (the Kalibrr
  reading). `thegambiajobs.py` reads the public list without an account and emits no description or contact. It keeps
  the identifiers and the fields a match is scored on. Class: `no-clause`.

## The route

`/jobs` states «N jobs found» and links its pages as `/jobs?page=N` (two on 2026-12-22, 20 and 17 jobs). The cards
are not in the HTML in a readable order. Most are streamed as React Suspense chunks. They travel whole in the page's
React Server Components payload (`self.__next_f.push`). The adapter decodes that payload: rows by id, a `T` row by its
declared length in **bytes**. It walks each `job-card` link through its lazy `$L` references. Each card gives:

- the title (`h3`);
- a «Closed» badge when the job is closed;
- the organisation, place, contract and «Posted <d Mon YYYY>» («Sept» is the board's own spelling);
- the salary line.

What the run does with them:

- A closed job is counted and not emitted.
- An open one posted more than 60 days ago is emitted and counted as likely stale.
- The run is whole only when the distinct jobs read equal the stated count. Short of it, with no count, with a linked
  page that fails, or with a card that does not read, it exits 6.
- A first page with no card is INDETERMINATE (exit 6), never a zero.
- Only `/jobs` and `/jobs?page=N` (N ≥ 2) are requested; no job page.
