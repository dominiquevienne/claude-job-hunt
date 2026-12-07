# Board measurement — Jobs.lu (`en.jobs.lu`, Luxembourg): the Saongroup board launched in 2007, server-rendered ASP.NET, **«1124 jobs» stated in the footer**, category pages `<category>_jobs.aspx`, no rules file (404) and no sitemap; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: en.jobs.lu, www.jobs.lu -->
<!-- script: none -->
<!-- countries: LU -->
<!-- content: measured · **`https://www.jobs.lu/` redirects to `https://en.jobs.lu/`, 200 ×2 (35 612 / 35 615 B, md5 71b7d866b6cb / 86ec26b5ea06); four language hosts (en, fr, de, lu); server-rendered ASP.NET — category lists `accountancy_finance_jobs.aspx` and 40-odd siblings, region lists (`france_lorraine_jobs.aspx`, `belgium_province_of_luxembourg_jobs.aspx`), application links `ApplyForJob.aspx?Id=<n>`; stylesheet `jobsie-public-css`, Android app id `com.saongroup.jobslu`. `/robots.txt` 404 (absent, certain: no rules) and `/sitemap.xml` 404** · 2026-12-07 -->
<!-- witness: the root states «© 2026 jobs.lu - 1124 jobs» in its footer · 2026-12-07 -->
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('en.jobs.lu', '/')   open, certain (404: no rules file)
GET https://www.jobs.lu/              200 ×2 via en.jobs.lu — see the content line
GET https://en.jobs.lu/sitemap.xml    404
```

*Observed without concluding:* `stepstone.md` lists `www.jobs.ie` — once a Saongroup
sister site — as a StepStone host. Jobs.lu still serves the `.aspx` stack and a
`jobsie` stylesheet; whether it shares the StepStone inventory is unmeasured, so
it keeps its own card.
