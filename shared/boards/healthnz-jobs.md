# Board adapter — Health NZ Careers (`jobs.tewhatuora.govt.nz`, New Zealand): the vacancies of Health New Zealand | Te Whatu Ora, the public health service — **1 230 vacancies stated on 2026-12-20, 1 230 read in one answer and all emitted, from 20 agencies**

<!-- verified: 2026-12-20 -->

<!-- hosts: jobs.tewhatuora.govt.nz -->
<!-- script: healthnz_jobs.py -->
<!-- countries: NZ -->
<!-- terms-read: no-clause · https://www.healthnz.govt.nz/copyright · 2026-12-20 -->
<!-- content: measured · **`healthnz_jobs.py list`, 2026-12-20 13:05:01Z–13:05:04Z, exit 0: one answer, 1 230 rows, the site stating 1 230; 1 230 vacancies emitted, from 20 agencies (Auckland 257, Bay of Plenty 130, Waikato 114); 38 standing adverts without a closing day** · 2026-12-20 -->
<!-- witness: «N jobs found» on the results page, the same count as `RASP.JOBS[0].total[0].count` in the list · 2026-12-20 -->

**The public health service's own job site.** It runs on the `jobtools` platform, as SmartJobs QLD (`smartjobs-qld.md`) does, with `in_organid=19739`. Added by issue #2571.

**Rules:** `jobs.tewhatuora.govt.nz/robots.txt` answers 404, so there are certainly no rules (2026-12-20).

**Terms:** the site's footer («Copyright», «Legal & Privacy») leads through `careers.tewhatuora.govt.nz/privacy/` to `www.healthnz.govt.nz`. That host answers 403 to our client, `robots.txt` included (11:44:08Z, recorded without a body). It was read in a tab, which showed no challenge (Q40):
- `/disclaimer` and `/copyright` (11:44–11:45Z) have no clause on robots, scraping or automation.
- The content is under «Creative Commons Attribution 4.0 International», third-party material excepted.
- Class: `no-clause`.

## The adapter

- **The route is the list the results page loads**, `/jobtools/jn_search_xml.pr_get_jobad_search_filters`.
  - It is a GET that the page's `refine-search_wcag.js` sends with its search form: `in_organid=19739`, a fresh `in_usid`, `in_jobdate=All`, `in_exact_phrase_match=Y`, the words in `in_skills`.
  - It answers JSON with **every vacancy in one answer**, whatever `in_maxrows` says, and the count.
  - The results page itself comes without its rows; the browser draws them from this list. Our client asking the results page directly sees «1 jobs found» or none at all.
- **The record:** title, agency, place, region, island, contract, the three levels of expertise (`field` is the second), reference, listing day and closing day (`dd-Mon-yyyy`).
  - The `timestamp` beside the closing day carries the wrong offset (+10:00) and is not read.
  - A field left as the platform's template (`<OCCUPATION>`, `<MULTIH07C>`) is no value.
- **Two forms of address**, as at SmartJobs:
  - `jncustomsearch.viewFullSingle?…&in_jnCounter=<n>`: 857 on 2026-12-20.
  - `/jobs/<reference>`: 373. One of these has two segments (`/jobs/19739/KHJ-OT`) and one a backtick, which is quoted.
- **«01-Jan-2099» is no closing day.** The 38 standing adverts (talent pools) carry it. They are emitted without `closes`, tagged «Ongoing», and kept whatever their age, since the site lists them. «01-Jul-2030» is a real date, kept as such.
- **No job page is opened.** An answer short of its count, or a row that does not read, exits 6.

**Tests**: `tests/test_healthnz_jobs.py`, offline.
