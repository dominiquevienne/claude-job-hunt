# Board adapter — Taiwan Jobs (`job.taiwanjobs.gov.tw`, 台灣就業通, Taiwan): the public employment service — shipped as `taiwanjobs.py`, **the 1 000 newest rows its search reaches, every one read**: a declared sample, the cap is the service's

<!-- verified: 2026-12-08 -->

<!-- hosts: job.taiwanjobs.gov.tw -->
<!-- script: taiwanjobs.py -->
<!-- countries: TW -->
<!-- terms-read: no-clause · https://www.wda.gov.tw/cp.aspx?n=158 · 2026-12-11 -->
<!-- content: measured · **`taiwanjobs.py list` on 2026-12-08 18:21–18:40 UTC: 1 000 distinct rows of the 1 000 `totalRowsAll` states, in 6 windows (20 repeats: the list moved under the walk)** — title, employer, city and district, positions, pay and date on all 1 000; a declared sample: a window at `startAt` 1 000 or 5 000 is empty with `totalRowsAll` 0, so 1 000 is a cap of the service, not the market · 2026-12-08 -->
<!-- witness: the service's `totalRowsAll` (1 000), compared with the rows read — equal on 2026-12-08 · 2026-12-08 -->

**The first of Taiwan's order of market (the pilot's queue of 2026-12-08, public
service first; the country had 104), measured 2026-12-08 17:25–18:40 UTC; issue
#1810.** The data's address was read in the page's script before any tab; no tab was
opened.

```
rules        /robots.txt                          `User-Agent: ZoomEye` Disallow / — nothing else; read under `*`
the page     /internet/index/job_search_list.aspx ASP.NET, about 3 minutes to answer; no row in the markup;
                                                  `hidQStamp` and the session cookie
the script   /Internet/Index/job_search_list.js   posts {startAt, pageSize 20, getRow, sortField, specialTag, qStamp}
the data     ajax/job_search_listPage.ashx        {totalRowsAll: 1000, rows}; `startAt` 0 brings 20 whatever it asks,
                                                  later windows 100 and 200 as asked (about 110 s each);
                                                  `startAt` 1000 and 5000: empty, `totalRowsAll` 0
the link     jobQuery_result_statistic.ashx?jl=   the page's own link (a click counter), never opened
```

## What is never emitted

`JOB_DETAIL` (the description) and `APPLY_CD` (how to apply) never leave. The title
is the employer's own text, and on 2026-12-08 one of 1 000 carried a telephone number
and a supervisor's name: it is scrubbed of e-mail addresses and telephone numbers,
with ASCII boundaries (Python's `\w` holds every CJK character, and the number was
glued to the name) and without `/` (a date separator in Taiwan: with it, 116 of the
117 matches on the day's titles were dates). `withheld_fields` and `contacts_withheld`
say so on the record concerned.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

> «以無償、非專屬，得再授權之方式提供公眾使用，使用者得不限時間及地域，重製、改作、編輯、公開傳輸或為其他方式之利用»

In English: the ministry's agency offers the material of its sites to the public free of charge, for any time and place,
to be copied, adapted, edited or transmitted. Two limits: name the source, and follow the personal data act for personal
data. No robot is named. The page is the open data statement that the board's own footer links.
