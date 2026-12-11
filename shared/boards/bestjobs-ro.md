# Board adapter — BestJobs (`www.bestjobs.eu`, Romania): a national job board — `bestjobs_ro.py list`, **the ads of the Romanian jobs sitemap its rules declare, each read from its page's `job` object; never the list, which is sorted by the client's IP, never a description**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.bestjobs.eu -->
<!-- script: bestjobs_ro.py -->
<!-- countries: RO -->
<!-- terms-read: forbids-automation · https://www.bestjobs.eu/legal/terms · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`bestjobs_ro.py list` (default `--ads 20`) on 2026-12-09 07:07:01–07:07:43 UTC: 2 151 ad URLs in `sitemap.jobs.ro.xml`, the first 20 asked in sitemap order, 20 read, 0 gone; title, employer, workplace, locations (all in Romania) and vacancies filled on 20 of 20, employment types on 10, career levels on 3, the board's estimated salary on 11** — a declared sample; no date is on the ads · 2026-12-09 -->
<!-- witness: the sitemap's URL count against the ads read, gone and unreadable — printed by every run · 2026-12-09 -->
<!-- terms: forbids-automation · § 3 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3:

> «Strict interzise: Frauda, hărțuirea, discriminarea, informațiile false, colectarea neautorizată de date (scraping), testarea vulnerabilităților sistemului, hacking-ul și transmiterea de malware.»

In English: strictly forbidden: fraud, harassment, discrimination, false information, unauthorised collection of data (scraping), testing the system's vulnerabilities, hacking and sending malware.

<https://www.bestjobs.eu/legal/terms>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The next sentence makes one exception: the official technical integrations (API, webhooks) BestJobs gives its users.
This adapter uses none of them.

**Off by default.** Until the user writes `boards.bestjobs-ro.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `bestjobs_ro.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Romania's fourth adapter, for the country's level 3. Measured 2026-12-09 07:05–07:07 UTC;
issue #1883.** The Moldovan address of the same board (`bestjobs-md.md`, #1503) left the
Moldova page by the owner's decision (Q22, 08.12); this card is the Romanian inventory.
Nothing was composed.

**The rules** (884 B, 07:05:07 UTC): `*` reads `Disallow:` — nothing refused; a dozen SEO
crawlers are refused `/`; two sitemaps declared.

**Why not the list.** `/ro/locuri-de-munca` (redirected to `/locuri-de-munca`) renders 24
cards from `__NEXT_DATA__` and pages by an opaque `nextCursor`; its default order is the
distance from coordinates the server derives from the client's IP. A list read would be
biased toward wherever the client runs, and the adapter never reads it.

**The sitemap.** `/sitemap/sitemap.xml` lists 13 files; `sitemap.jobs.ro.xml` (408 162 B)
held 2 151 `/loc-de-munca/<slug>` URLs, every `lastmod` 2026-12-08 — a rebuild date, so the
order is the sitemap's and not a recency.

**The ad page** has no JSON-LD; `__NEXT_DATA__` → `pageProps.job` carries jobId, title,
active, state, expired, employer {employerName, confidential}, workplace, locations
{name, tooltip, geoLocation}, employment types, career levels, remote flags, vacancies,
`estimatedSalary` (the board's estimate) and the description — and no date of any kind.

**The record:** id, url, title and employer (scrubbed of telephones and e-mail addresses;
employer and workplace withheld when the ad is `confidential`), workplace, locations («City,
Country», never coordinates), employment types, career levels, remote flags, vacancies,
`estimated_salary` with `salary_is_the_boards_estimate`. **Never the description.** An
expired or inactive ad is counted `gone`.

**Exit codes:** 2 — the sitemap failed, or held no ad URL after one re-read; 6 — an ad page
carried no `job` object (the rest is printed).
