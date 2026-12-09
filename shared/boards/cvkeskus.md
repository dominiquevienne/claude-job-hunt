# Board adapter — CV Keskus (`www.cvkeskus.ee`, Estonia): a national board, the third site of the CV Market platform — `cvmarket.py list --site ee`, **a declared sample of «Tööpakkumised», read from the visible cards: 125 distinct ads on 5 pages; no count is stated**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.cvkeskus.ee, cvkeskus.ee -->
<!-- script: cvmarket.py -->
<!-- countries: EE -->
<!-- content: measured · **`cvmarket.py list --site ee` (the default sample, 5 pages) read `/toopakkumised` and `?start=25…100` on 2026-12-08 23:27:16–23:27:25 UTC: 125 rows, 125 distinct ads** — title, employer and place on all 125, pay on 83, a date on 124 (103 on 2026-12-08, 21 on 2026-12-07); Tallinn 64, Harjumaa 13, Tartu 11 · 2026-12-08 -->
<!-- witness: none stated — the page shows no count; the pager's last page starts at `?start=3150`, a bound read from the pager and printed as such, never the denominator of the sample · 2026-12-08 -->

**Third national source for Estonia's second-adapter level, after the public service
(`tootukassa.py`, #1791, not re-measured) and CV.ee (`cvonline.py`). Measured 2026-12-08
23:25:50–23:27:32 UTC; issue #1852.** Same platform as `cvmarket-lt.md` (#1850) and
`cvmarket-lv.md` (#1851): one script, `--site lt|lv|ee`.

```
rules        /robots.txt          857 B — `*` withholds the CV pages, registration, login, /send-cv/,
                                  /job-questions/; /toopakkumised and ?start=N open (certain)
the feed     /rss-listings.xml    named by the rules: 142 items, link + pubDate + title only — not the route
the list     /toopakkumised       200: 25 ads, the same <article data-component-jobId> card
the pager    ?start=25 … 3150     written by the page; no count stated
```

**What differs**: host, path, ledger `cvkeskus:<id>`, and the relative date in Estonian —
«N tundi tagasi» (hours), «N päeva tagasi» (days), and «päev tagasi» with no number («a day
ago», 21 of 125 on the first run, read as one day). **The 1 undated ad of the measured run
(1068375, page 5, re-read 23:27:32 UTC) shows «2 päeva jäänud» — «2 days left»: the time
before the ad EXPIRES, not its posting date**; it is not turned into a posting date but
**emitted as `valid_through`** = Tallinn's date + N (re-run 2026-12-08 23:30:47–23:30:56
UTC: 1 row, `valid_through: 2026-12-11`, 0 rows with neither date).

**The same trap**: the card's analytics `data-event` named another ad in 21 of 25 cards of
the first page; never read; every title checked against its own slug (25 of 25).

Descriptions, logos, ad pages and CVs never leave; title and employer are scrubbed of
contacts.
