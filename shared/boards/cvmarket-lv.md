# Board adapter — CV Market Latvia (`www.cvmarket.lv`): a national board on the same platform as `cvmarket.lt` — `cvmarket.py list --site lv`, **a declared sample of «Darba piedāvājumi», read from the visible cards: 125 distinct ads on 5 pages; no count is stated**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.cvmarket.lv, cvmarket.lv -->
<!-- script: cvmarket.py -->
<!-- countries: LV -->
<!-- content: measured · **`cvmarket.py list --site lv` (the default sample, 5 pages) read `/darba-piedavajumi` and `?start=25…100` on 2026-12-08 23:18:50–23:18:59 UTC: 125 rows, 125 distinct ads** — title, employer and place on all 125, pay on 124, a date on 123 (109 on 2026-12-08, 14 on 2026-12-07), 2 in a form not read; Rīga 92, Ropažu novads 7, Mārupe 5 · 2026-12-08 -->
<!-- witness: none stated — the page shows no count; the pager's last page starts at `?start=1500`, a bound read from the pager and printed as such, never the denominator of the sample · 2026-12-08 -->

**Second national board for Latvia's second-adapter level; the public service is read by
`cvvp.py` (#1792). Named on the Latvia page; measured 2026-12-08 23:16:53–23:18:59 UTC;
issue #1851.** The Lithuanian site is `cvmarket-lt.md` (#1850): one platform, one script,
`--site lt|lv`.

```
rules        /robots.txt            `*` opens /darba-piedavajumi and ?start=N (certain)
the list     /darba-piedavajumi     200: 25 ads, the same <article data-component-jobId> card as cvmarket.lt
the pager    ?start=25 … 1500       written by the page; no count stated
```

**What differs from Lithuania**: the host and path; the ids, a separate sequence (1664580
here, 2312552 in LT on the same evening) — so the ledger is `cvmarket-lv:<id>`; and the
relative date in Latvian («pirms 10 stundām», «pirms 3 dienām», «vakardien» = yesterday,
16 of 125 on the first run). A form not recognised is emitted without a date. **The 2
undated ads of the measured run (1662453, 1662454, page 2, re-read 2026-12-08 23:23:39 UTC)
show «atlikušas 3 dienas» — «3 days remaining»: the time left before the ad EXPIRES, not
when it was posted**; it is not turned into a posting date. **It is emitted as
`valid_through`** = Riga's date + N (a deadline the board writes; re-run 2026-12-08
23:30:38–23:30:47 UTC: 2 rows, `valid_through: 2026-12-12`, 0 rows with neither date).

**The same trap as in Lithuania**: the card's analytics `data-event` named another ad in 20
of 25 cards of the first page; it is never read, and every title was checked against its
own link's slug (25 of 25). See `cvmarket-lt.md`.

Descriptions, logos, ad pages and CVs never leave; title and employer are scrubbed of
contacts — none was found on the run.
