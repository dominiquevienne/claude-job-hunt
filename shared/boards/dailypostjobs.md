# Board adapter — Daily Post Jobs (`dailypostjobs.vu`, Vanuatu): the Vanuatu Daily Post's board — `dailypostjobs.py list`, **36 = 36 against «36 vacancies» on one page, with type, category, posting and closing dates on every ad — 12 of them not carried by Wok i Kik as Daily Post ads**

<!-- verified: 2026-12-09 -->

<!-- hosts: dailypostjobs.vu -->
<!-- script: dailypostjobs.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://dailypostjobs.vu/ · 2026-12-10 -->
<!-- content: measured · **`dailypostjobs.py list` read `/` on 2026-12-09 04:33:20 UTC: 36 cards, 36 distinct ads, equal to «36 vacancies»** — title, employer, place, type, category, `posted` and `closes` on 36 of 36; 8 featured; full-time 26, contract 8, temporary 1, other 1; posted 2026-10-28 → 2026-12-08, closing up to 2027-02-15; contacts withheld on 0 · 2026-12-09 -->
<!-- content: measured · **against Wok i Kik's run of 04:24:47 UTC (`wokikik.md`): 24 of the 36 are there as «Open DP»; of the other 12, 5 carry a title Wok i Kik shows under another source (LinkPS, or posted on the site itself), and 7 titles are not found in it — «Daerekta Koporet Sevis», «Directeur des services généraux», «Resident Pastor – Efate, Vanuatu», «DIGITAL PRODUCT DEVELOPMENT OFFICER», and three provident-fund managers whose wording may differ there** · 2026-12-09 -->
<!-- witness: «36 vacancies» in `data-result-count`, read equal · 2026-12-09 -->

**Vanuatu's fourth adapter, after `pacificislandjobs`, `psc_vu.py` and `wokikik.py`. Measured
2026-12-09 04:30:38–04:33:20 UTC; issue #1866.** The address comes from Wok i Kik's own cards,
which link this board's ads; nothing was composed.

```
rules        /robots.txt   `*`: Allow: /, Disallow: /admin and /application-document/;
                           Sitemap: /sitemap.xml; no Crawl-delay — the pace is ours, 2 s
the list     /             «36 vacancies» (data-result-count) and 36 `job-card` articles:
                           data-type, data-category, data-posted, data-closing; no pager at 36
the ad page  /vacancy/<slug>/   not opened
```

**Why an adapter when Wok i Kik links this board** (the pilot's rule, 2026-12-09: only if it
brings ads or fields the aggregator lacks). It brings both: the 12 ads Wok i Kik does not carry
as Daily Post ads, of which at least 4 are found nowhere in it — one written in Bislama, one in
French — and, on every ad, the posting date, the type and the category, which Wok i Kik's cards
do not give. **A ledger reading both boards sees the 24 shared ads twice, under two ids**: the
url is the same Daily Post page, which is what to match on.

**Fields.** `id` (the slug) and `ledger_id` (`dailypostjobs:<slug>`), `url`, `title`, `employer`,
`place` (the card's first meta line), `type`, `category`, `posted` (the day of `data-posted`),
`closes`, `featured` (a paid placement, read like the rest). Title and employer are scrubbed of
telephones (Vanuatu's 7-digit plan included, #1829) and e-mails. Logos never leave.

**Exit codes.** 2: the page in error, or no card and no stated zero (read twice, ten seconds
apart). 6: fewer ads than stated, or an unreadable card; the rows read are printed. 7/8: the
rules refuse or cannot be read.
