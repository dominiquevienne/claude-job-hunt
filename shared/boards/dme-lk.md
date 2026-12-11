# Board adapter — DME+ Job Search Portal (`domeskilltests.lk`, Sri Lanka): the Department of Manpower and Employment's portal — shipped as `dme_lk.py`, **every vacancy in the one table its page asks for on load**

<!-- verified: 2026-12-08 -->

<!-- hosts: domeskilltests.lk, dme.lk, www.dome.gov.lk, dome.gov.lk -->
<!-- script: dme_lk.py -->
<!-- countries: LK -->
<!-- terms-read: none-found · https://dme.lk/ · 2026-12-08 -->
<!-- content: measured · **`dme_lk.py list` on 2026-12-08 18:47:57 UTC: 42 vacancies** — title, employer, district, category, deadline and link on all 42; the table states no total and has no pager · 2026-12-08 -->
<!-- witness: none — the table states no total and the portal no figure; the 42 are compared with nothing · 2026-12-08 -->

**The first of Sri Lanka's order of market (public service first), measured
2026-12-08 18:43–18:48 UTC; issue #1814.** The data's address was read in the
page's script before any tab; no tab was opened.

```
dome.gov.lk        /robots.txt 404; the root redirects (meta refresh) to dme.lk
dme.lk             /robots.txt 404; the department's site, whose «Job Search» opens the portal
domeskilltests.lk  /robots.txt 404; /DME_Career_Go_v8/search.php, «DME+ Job Search Portal»
the data           on load the page posts {vacancy_title: "", location: "", industry: ""} to
                   search_vacancies.php and receives an HTML table: 42 rows, link view_jobs.php?id=N
```

No vacancy page is opened. Titles and employers are scrubbed of e-mail addresses and
telephone numbers (none on the day).
