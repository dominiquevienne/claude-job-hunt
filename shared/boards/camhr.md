# Board adapter — CamHR (`www.camhr.com`, Cambodia): a national job board — `camhr.py list`, **the newest ads from the public job list its own client calls; never the contact object, the address, age, sex or marital status**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.camhr.com, camhr.com, api.camhr.com -->
<!-- script: camhr.py -->
<!-- countries: KH -->
<!-- route: http -->
<!-- content: measured · **`camhr.py list` (default `--pages 10`) on 2026-12-09 07:34:15–07:34:35 UTC: 10 pages, 100 distinct ads against «totalCount 1071»; title, employer, category, industry, term, salary label, locations and expiry on 100 of 100, level on 96, vacancies on 78, first publication on 88; locations all in Cambodia (Phnom Penh 127 mentions, Takeo 6, Siem Reap 4, Preah Sihanouk 4)** — a declared sample; the stated total is printed, never the denominator · 2026-12-09 -->
<!-- content: indeterminate · **`/robots.txt` read (200, 154 B, 2026-12-09 07:18:27 UTC): `*` refuses `/cgi-bin/` and `/pages/` only, declares `Sitemap: https://camhr.com/sitemap.xml`; that sitemap answers HTTP 404 (07:26:00 UTC); `/` (200, 466 455 B) is a Nuxt app whose `__NUXT__` state carries no job, links `/a/job`, and names no API address** — no list read · 2026-12-09 -->
<!-- witness: the board's `totalCount` printed beside the pages read — never this run's denominator · 2026-12-09 -->

**Cambodia's fourth adapter, for the country's level 3. Measured 2026-12-09 07:18–07:35 UTC;
issue #1887.** Named by the Cambodia page. Nothing was composed: the address is read from the
site's own client bundle.

**The rules.** `www.camhr.com`'s `*` refuses `/cgi-bin/` and `/pages/` only; its declared
sitemap answers 404. `api.camhr.com/robots.txt` answers **401** («Please login first») — an
absence of rules (#201/#283): `allowed()` True, not certain.

**The address**, in `/a/_nuxt/0b0e8ea30d6a8ac6d3e1.js`: `baseUrl:"https://api.camhr.com/v1.0.0"`;
`getJobsList` → `GET /jobs?<params>`, default `{page:1, size:10}`; the router's base `/a/` and
route `/job/:id` give the ad's page `https://www.camhr.com/a/job/<id>`. No token is sent and
none is needed: the list answered 200 without one (07:32:31 UTC).

**The language.** The client sends `Accept-Language` from its own map `{en: "en-US", zh:
"zh-CN", km: "km", …}`. A bare `en` was answered with **Chinese** labels («金边市» for Phnom
Penh); `en-US` gives English. The adapter sends `en-US`.

**What an ad carries — and what the adapter never reads.** id, title, employer {company},
category / industry / level / term / salary as labelled codes, locations[], hirelings,
isurgent, firstPubdate, expdate — and also `address`, `ageFrom`/`ageTo`, `sex`, `marital`, and
a **`contact` object whose fields include `name`, `email`, `telephone`, `fax` and
`imPassword`**. Their values were never read or printed; the raw answer is never kept.

**The record — an allow-list:** id, url, title and employer (scrubbed of telephones and e-mail
addresses), category, industry, level, term, salary (the board's label), locations,
vacancies, urgent, published and expires (dates only).

**Exit codes:** 2 — page 1 failed or carried no `data.result`, after one re-read; 6 — a later
page failed, or an ad could not be read (the rest is printed).
