# Board adapter — SmartJobs (`smartjobs.qld.gov.au`, Australia): the job site of the Queensland Government — **1821 jobs stated on 2026-12-20, 1810 served on 92 pages and all emitted, from 49 agencies; page 16 is served with 9 results instead of 20**

<!-- verified: 2026-12-20 -->

<!-- hosts: smartjobs.qld.gov.au -->
<!-- script: smartjobs_qld.py -->
<!-- countries: AU -->
<!-- terms-read: no-clause · https://www.qld.gov.au/legal/copyright/ · 2026-12-20 -->
<!-- content: measured · **`smartjobs_qld.py list`, 2026-12-20 10:09:35Z–10:12:40Z, exit 0: 92 pages of 20, 1810 results served, the site stating 1821; page 16 held 9 results (the same in the run of 10:06:18Z); 1810 jobs emitted, from 49 agencies (Queensland Health 1075); pay on 706; 7 without a closing day («Ongoing»)** · 2026-12-20 -->
<!-- witness: «Displaying search results 1–20 of N matching jobs» on the first page of each pass; a pass reads to it, and names any page served short before the last · 2026-12-20 -->

**The Queensland Government's own job site**: the departments, Queensland Health and the schools («Teach Queensland») post on it. Added by issue #2547.

**Terms** (the search page's links to `www.qld.gov.au/legal/copyright/` and `/legal/disclaimer/`, read on 2026-12-20): no clause names robots, scraping, crawling or automated means. The material is «licensed under a Creative Commons Attribution 4.0 International licence (CC BY 4.0)». Class: `no-clause`.

**Rules:** `smartjobs.qld.gov.au/robots.txt` answers HTTP 404, so there are no rules, and that is certain (#283).

## The adapter

- **The route is the site's own search form**, a public POST that needs no account (the owner's Q60). `/` redirects by script to `/jobtools/jncustomsearch.jobsearch?in_organid=14904`. Its form posts `jncustomsearch.searchResults` (`in_organid=14904`, the words in `in_skills`). Each next page posts `jncustomsearch.searchAction` with `in_pg` (the offset) and `in_nav=next_set`, as the page's own pager does. 20 results a page. Plain HTTP.
- **A pass reads to the stated count.** On 2026-12-20 the site served 1810 of the 1821 it stated: **page 16 held 9 results**, the same in two runs three minutes apart, and no result came twice. The run names such a page.
- **No posted day.** A result carries only its closing day (`<time class="date-closes">`), so a job is set aside only when that day has passed. «closes Ongoing» (dated 2049-12-31 in the markup) is no closing day: the job gets the tag `ongoing`.
- **Two forms of address.** `jncustomsearch.viewFullSingle?in_organid=14904&in_jnCounter=<n>` has `n` as its id. `/jobs/QLD-<reference>` (694 of 1810) has the reference as its id; that address opens the job (checked on 2026-12-20).
- **The record:** title and agency, type («Fixed Term Temporary Part-time»), regions, classification (in `tags`), closing day. **Pay** is the yearly range the page's script carries (`sal1`, `sal2`), on 706 of 1810. The summary is never emitted: it can name a contact.
- **`--query` goes to the site** as `in_skills`, one pass per query.
- **No job page is opened.**

**Tests**: `tests/test_smartjobs_qld.py`, offline.
