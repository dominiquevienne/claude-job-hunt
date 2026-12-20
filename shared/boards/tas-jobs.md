# Board adapter — Tasmanian State Service Careers (`careers.jobs.tas.gov.au`, Australia): the jobs of Tasmania's public service — **158 jobs stated on 2026-12-20, 158 read on 6 pages of 30 and all emitted, from 14 agencies**

<!-- verified: 2026-12-20 -->

<!-- hosts: careers.jobs.tas.gov.au, jobs.tas.gov.au, dpac-external.careerpages.rec-marketing.dc2.pageuppeople.com -->
<!-- script: tas_jobs.py -->
<!-- countries: AU -->
<!-- terms-read: personal-use · https://www.tas.gov.au/codi · 2026-12-20 -->
<!-- content: measured · **`tas_jobs.py list`, 2026-12-20 11:07:34Z–11:08:00Z, exit 0: 6 pages of 30, 158 cards, the site stating 158; 158 jobs emitted, from 14 agencies (Department of Health 100); a yearly salary range on 124; closing between 2026-12-20 and 2028-11-03** · 2026-12-20 -->
<!-- witness: «Displaying 1 - 30 of N in total» on the first page; a pass reads to it · 2026-12-20 -->

**Tasmania's public-service job site.** `www.jobs.tas.gov.au` (the Department of Premier and Cabinet) sends its search to PageUp «career pages». The same application is served on the government's own host, `careers.jobs.tas.gov.au`, and on `dpac-external.careerpages.rec-marketing.dc2.pageuppeople.com`. Added by issue #2562.

**Rules** (2026-12-20):
- `careers.jobs.tas.gov.au/robots.txt` (11:06:21Z) and the PageUp host's (11:00:58Z) are the same file. `bedrockbot` is refused everything. To `*` they refuse `/v1/candidate_details`, `/me/`, `/api/`, `/pages/*/blocks/` and `/jobs/search?query=`, and set **`Crawl-delay: 5`**.
- `www.jobs.tas.gov.au/robots.txt` answered our client with a Cloudflare challenge (403, 10:37:24Z). A tab (11:00:44Z) read it: only the Matrix CMS paths are refused. The adapter never asks that host.

**Terms:** the footer of `www.jobs.tas.gov.au` links «Copyright and disclaimer», `https://www.tas.gov.au/codi`. That page answered our client 403 (11:01:23Z) and was read in a tab without a challenge (11:01:33Z, Q40). It gives users «a licence to download, print and reproduce the information for non-commercial purposes only», and has no clause on robots, scraping or automation. Class: `personal-use`.

## The adapter

- **The route is the list without a query**, `/jobs/search?page=N`, 30 jobs a page, read to the stated count. It is the same product and markup as WA's (`wa-jobs.md`), and the two adapters share `_careerpages.py`. Unlike the employers' sites of `pageup_careersite.py`, this list is in the served HTML.
- **`--query` is never sent**, because the rules refuse `/jobs/search?query=`. It keeps the jobs whose title, agency or category carry its words.
- **No posted day.** The closing time («Closing at: 6 Jan 2027 - 11:55pm AEDT») is the only date, so only a closing day that has passed sets a job aside.
- **The record:** title, agency, employment type, location(s), first category (the rest in `tags`), the award and level («Pay scale», in `tags`), closing day.
- **Pay:** only the yearly range («$131,122 to $138,984 per annum», or «… pro rata, per annum»), on 124 of 158. The site's band («$120k - $149k») is not emitted.
- **The id is the slug** of `/jobs/<slug>`. No job page is opened.

**Tests**: `tests/test_tas_jobs.py`, offline.
