# Board adapter — MyJobs (`myjobs.ge`, Georgia): a national job board run by TNET — `myjobs.py list`, **the newest ads from the public list its own client calls; never the description, never an e-mail address**

<!-- verified: 2026-12-09 -->

<!-- hosts: myjobs.ge, www.myjobs.ge, api.myjobs.ge -->
<!-- script: myjobs.py -->
<!-- countries: GE -->
<!-- terms-read: forbids-automation · https://auth.tnet.ge/ka/rules · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`myjobs.py list` (default `--pages 10`) on 2026-12-09 08:27:44–08:28:04 UTC: 10 pages, 100 distinct ads against «total 679»; title, employer, category, employment type, job type, published date and duration on 100 of 100, city on 99 (Tbilisi 57, Batumi 9, Rustavi 5), experience levels on 87, a salary shown on 17; all 100 in Georgia; no e-mail address in the output, where the API's first page serves 27** — a declared sample; the stated total is printed, never the denominator · 2026-12-09 -->
<!-- witness: the board's `meta.total` printed beside the pages read — never this run's denominator · 2026-12-09 -->
<!-- terms: forbids-automation · article 19 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 19:

> «აკრძალვა ვრცელდება მონაცემთა შეგროვების ნებისმიერ მეთოდზე, რაც მოიცავს, მაგრამ არ შემოიფარგლება: ნებისმიერი სახის რობოტის (robot), ვებ-ობობას (spider), სკრეპერის (scraper), ქროულერის (crawler) ან სხვა ავტომატური მოწყობილობის, ალგორითმისა თუ პროგრამის გამოყენებას მონაცემების მოსაპოვებლად (Data Scraping / Web Crawling / Data Extraction).»

In English: the prohibition covers any method of collecting data, including but not limited to any robot, spider, scraper, crawler or other automatic device, algorithm or program used to obtain data.

<https://auth.tnet.ge/ka/rules>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The text is TNET's, for all its platforms. The same article names job adverts among the information nobody may copy or collect
without written consent. The part specific to Myjobs.ge was read in a browser
tab the same day: it says nothing of robots and sets no penalty. The sums the document names concern car rental, trains,
plane tickets, payment by instalments and parcels.

**Off by default.** Until the user writes `boards.myjobs-ge.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `myjobs.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Georgia's fourth adapter, for the country's level 3. Measured 2026-12-09 08:25–08:28 UTC;
issue #1899.** Named by the Georgia page. The public service, Worknet (`worknet-ge.md`, #1898),
timed out twice the same morning. Nothing was composed: the address is read from the site's
own client bundle.

**The rules.** `myjobs.ge/robots.txt` answers **404** — a certain absence of rules;
`api.myjobs.ge/robots.txt` (24 B) is `User-agent: *` / `Disallow:` — nothing refused.

**The address**, in `/_next/static/chunks/08nf2czgl_-yc.js` and `13uq_j0s40vvs.js`:
`API_URL:"https://api.myjobs.ge/api"`; requests are `API_URL + "/" + lang + path`;
`getVacanciesSearch` → `GET /public/vacancies`. The list answered 200 without a token
(08:26:21 UTC). **`/public/vacancies/<id>/view` increments the ad's view count and is never
called.** The ad page is `https://myjobs.ge/ka/vacancy/<id>` (200, titled with the ad);
`/en/vacancy/<id>` redirects to a 404.

**What an ad carries — and what the adapter never reads.** id, title, company {brand_name …},
recruiter_company_name, category_data, country {title, city}, employment / job / hire types,
experience levels, salary with `show_salary`, created_at, duration, status, is_international —
and also the description (HTML), `vacancy_emails`, the company's `vacancy_email` and
`user_id`. Those are never read into a record.

**The record — an allow-list:** id, url, title and employer (scrubbed of telephones and e-mail
addresses; the brand, else the recruiter's name), category, sub-category, city,
`work_country`, employment type, job type, hire types, experience levels, salary (only when
the board shows it), published (date only), `duration_days` as stated, international. An ad
whose status is not `active` is counted, not emitted.

**Exit codes:** 2 — page 1 failed or carried no `data`, after one re-read; 6 — a later page
failed, or an ad could not be read (the rest is printed).
