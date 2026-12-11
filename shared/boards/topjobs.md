# Board adapter — topjobs.lk (`www.topjobs.lk`, Sri Lanka): the first national board — shipped as `topjobs.py`, **its two listing pages merged on the advert's code, 3 267 adverts**: neither page holds them all

<!-- verified: 2026-12-08 -->

<!-- hosts: www.topjobs.lk -->
<!-- script: topjobs.py -->
<!-- countries: LK -->
<!-- terms-read: no-clause · https://www.topjobs.lk/TandC.htm · 2026-12-10 -->
<!-- content: measured · **`topjobs.py list` on 2026-12-08 18:46:05–18:46:16 UTC: 3 267 distinct adverts — the home page's hot-jobs panel 3 008, «All Vacancies» 905, 646 on both** — title, link and employer on all 3 267; opening and closing dates on the 905 of the list, a place on 792 of them · 2026-12-08 -->
<!-- witness: the panel states «3009 new hot jobs» against the 3 008 distinct codes it lists (3 009 links); «and 1000+ more jobs» is not a number and is compared with nothing · 2026-12-08 -->

**The second of Sri Lanka's order of market (the pilot's queue of 2026-12-08; the
country had XpressJobs), measured 2026-12-08 18:43–18:50 UTC; issue #1813.** The
data's address was read in the HTML; no tab was opened.

```
rules        /robots.txt                                     200 with the home page (1.2 MB of HTML): no rule written,
                                                             an absence (#283, not certain)
the panel    /                                               «Hot Jobs: 3009 new hot jobs and 1000+ more jobs»;
                                                             `job-link` spans: title, employer (<h5>), the advert link
the list     /applicant/vacancybyfunctionalarea.jsp?FA=AV    «All Vacancies», 905 numbered rows: code, title (<h2>),
                                                             employer (<h1>), a free-text summary, opened, closes,
                                                             place (towns from the site's picker)
the overlap  646 codes on both, 2 362 on the panel only, 259 on the list only — the union is 3 267
```

## What is never emitted

The list's summary column is free text («Please refer the vacancy», «Please apply
via link.», and on two of 905 rows something shaped like a contact): it never leaves.
Titles and employers are scrubbed of e-mail addresses and telephone numbers (none on
the day) with ASCII boundaries, Sinhala and Tamil letters being `\w` in Python. No
advert page is opened.
