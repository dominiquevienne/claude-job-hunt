# Board adapter — Державна служба зайнятості (`www.dcz.gov.ua`, Ukraine): the State Employment Service — **its site's vacancy API sits behind a client-side proof-of-work gate (not used); the service publishes the list itself as open data, and the adapter reads its latest dump: 33 324 vacancies on 2026-11-13**; employer not published, contacts never emitted; adapter `dcz_gov_ua.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.dcz.gov.ua, dcz.gov.ua, data.gov.ua -->
<!-- script: dcz_gov_ua.py -->
<!-- countries: UA -->
<!-- terms-read: none-found · https://www.dcz.gov.ua/ · 2026-12-12 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1488): `www.dcz.gov.ua` is an Angular app whose vacancy API (`dczworknowbot.dcz.gov.ua:334/api/vac`, read in its bundle) opens only through a session won by a client-side proof of work — an anti-automation gate, consigned, not defeated. The bundle links the service's organisation on `data.gov.ua`; its dataset «6. Перелік актуальних вакансій станом на дату» (`/dataset/0000000`) carries 1 413 XML dumps `dczvac<stamp>.xml` (2021→) beside monthly spreadsheets (2018→). `dcz_gov_ua.py list` reads the latest: on 2026-12-07 the dump of 2026-11-13 10:08, 24 days old, 117 MB, 33 324 `<job>`, 33 324 distinct ids — equal. Every job filled address, profession, region, salary, registering centre, job type and registration date. `company` is the registering employment-centre branch, not the employer (emitted as `centre`); `expire` repeats `pubdate` and is dropped; **`phone` (33 323 jobs), `email` and the free-text `description` are never emitted**. `data.gov.ua` rules open to `*`** · 2026-12-07 -->
<!-- witness: the `<job>` elements of the dump against the distinct ids read; the dump's date and age printed — a snapshot, not the live list · 2026-12-07 -->
**Shipped 2026-12-07 for #1488.** Measured 22:58–23:15 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET www.dcz.gov.ua/main-CB6HVZKL.js        200 — the vacancy API behind executeWithSession (proof of work)
GET data.gov.ua/dataset/0000000            200 — 1 413 dczvac…xml dumps, latest 20261113100818
GET …/dczvac20261113100818120.xml          200, 117 468 097 B — 33 324 <job>
dcz_gov_ua.py list                         33 324 distinct — the dump of 2026-11-13, 24 days old
```

*What it never gives:* the live list (the dump is a snapshot, its age said
in every run), the employer, contacts (phone, email and description are
dropped at the read).

## Before the adapter — the country search that found it

**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.dcz.gov.ua', '/')   open, certain False (the rules path serves the home page)
GET https://www.dcz.gov.ua/              200 ×2
```

The vacancy search route is the next measure.

## Only what is open is emitted

*(#2168, #2169)* **No age limit by default here, on the service's own words.** It titles the dataset «Перелік
актуальних вакансій станом на дату», the list of current vacancies at a date (title read on
2026-12-07). On 2026-12-10 the dump of 2026-11-13 gave 33 324 vacancies, all emitted, of which 27
545 registered more than 60 days earlier; the run says both figures, `posted` is on every row and
`--max-age 60` applies the limit of the other boards.

## What the terms of use say

Read on 2026-12-12, in a tab: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page, in a tab. Nothing was found to quote; this is not a permission.
