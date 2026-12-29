# Board adapter — EPAM Careers (`careers.epam.com`, worldwide): one employer's careers site — `epam.py list --country <X>`, **the jobs of one country, by the listing's own pager, against the listing's own count for that country; no filter of the site ever asked; the recruiters' addresses never emitted**

<!-- verified: 2026-12-29 -->

<!-- hosts: careers.epam.com -->
<!-- script: epam.py -->
<!-- countries: * -->
<!-- terms-read: none-found · https://careers.epam.com/en · 2026-12-29 -->
<!-- route: http -->
<!-- content: measured · **the two listing pages of 2026-12-29 (`/en/jobs`, `/en/jobs/page/2`), read through `epam.py list` offline: `jobs.total` 3 808 then 3 807, 10 jobs a page, the pager linked to page 381, a country facet of 64 countries (Switzerland 32, Ukraine 518, United States of America 217); 13 Ukrainian jobs on the two pages, `contact_email` on 20 of 20 and never emitted; live, `epam.py list --country Switzerland`, 08:59:54–09:34:39Z: **32 found against the facet's 32**, 32 emitted (Zurich 13, Geneva 9, Basel and Zurich 5, Lausanne 1, unnamed 2), no address in the output** · 2026-12-29 -->
<!-- witness: the listing's own country facet (`doc_count`), printed by every run against what the walk found; a run capped by `--pages` says it is partial and is not set against it · 2026-12-29 -->

**What it is.** EPAM Systems is a global IT services firm. `careers.epam.com` is its own careers site, listing **3 807 jobs** in 64 countries on 2026-12-29. Most are in Ukraine (518), the United States (217) and Türkiye (178); Switzerland has 32. An employer's portal: the case for it is the volume and the stable addresses (#2984).

**Rules** (`/robots.txt`, 2026-12-29).
- **The group:** `User-agent: *` / `Allow: /` (LinkedInBot has its own). Neither of our tokens is named.
- **Every filter parameter is refused**, in all its positions (`?country=`, `?city=`, `?search=`, `?query=`, `?skill(s)=`, `?seniority=`, `?sort_by=`, `?vacancy_type=` …), together with `/api`, `/en/application`, `/blog` and `/ai-interviewer`.
- **Open:** `/en/jobs/page/<N>` and `/en/vacancy/…`. `Sitemap: /sitemap.xml.gz`, with 3 808 `/en/vacancy` addresses and no country page.

**Terms: none found** (2026-12-29, Q96).
- **The site:** `/en` links a privacy policy, a cookie policy and an applicant privacy notice, and no terms.
- **A web search:** it found terms for other EPAM properties (SolutionsHub, UpSkill, EPAM Cloud), none for this site.
- **The privacy policy the site links** (`privacy.epam.com`, read 08:45:03Z) says nothing on automated access; only «If you do not agree to the terms of this Privacy Policy, please do not access or use EPAM websites».

## The adapter

- **The route (pilot, Q13 «a», 2026-12-29):** `/en/jobs` serves `__NEXT_DATA__` with `jobs.total`, ten jobs and a country facet.
  - **The pager:** each page links the next, `/en/jobs/page/<N+1>`. That link is read from the page and followed. **Past the last page holding jobs (381), the pager still links a next one, to pages with an empty list**: the first live run followed them to page 999 (618 needless requests, 35 min) and then stopped at page 1000 on «no job list that reads». The walk now ends at the first page with no job.
  - **Only `/en/jobs` and `/en/jobs/page/<N>` are ever requested.** A pager link that carries anything else (a query string) is not followed.
- **The filter is ours.** `--country` keeps the jobs whose `country[]` holds the facet's `id` for that country. **By id, not by name:** the facet says «United States of America» and «Türkiye» where jobs say «USA» and «Turkiye». A job is counted once, by `uid`, even if the moving listing shows it twice.
- **Why no country page:** no page links a `/en/jobs/<country>` address, and none was requested. It is the site's refused `?country=` filter in path form, so it is not built (pilot: «les filtres refusés par robots disent l'intention du site»).
- **An unknown country** is reported after the first page, with the 64 names the facet lists, and nothing more is read. It is never read as the worldwide list (which a wrong path would serve). A facet country with no ISO code in `CODES` is reported too.
- **The witness:** the country's facet count. A whole walk prints «N found against the facet's M — equal / short / more». A walk stopped by `--pages` or a failing page says **PARTIAL** and is not set against it. The run prints the total read on its first and last page, since it moves while the walk runs.
- **The record:**
  - the `uid` and the job's own page as the listing links it (`/en/vacancy/<slug>-<uid>_en`);
  - the title, EPAM Systems as employer, the country's ISO code, the cities the job names in that country;
  - work mode (Remote / Office / Hybrid), seniority and primary skill as tags;
  - `posted` (`created_at`).
  - A job marked `is_expired` is counted and not emitted.
- **Never emitted: `contact_email`**, the recruiters' named addresses, on almost every job. `withheld_fields` says so, and `contacts_withheld` follows from it.
- **Not read:** the job pages themselves (the listing's data carries the full text), `/en/application`, the apply form, `/api`, and the sitemap.

**Cost:** a whole walk is 381 requests at 2 s, about 13 minutes, for any country, since the filter is ours.

**Tests:** `tests/test_epam.py`, offline, on the two listing pages of 2026-12-29 (`tests/fixtures/epam-p1.html`, `epam-p2.html`). Each keeps the page's own pager and vacancy links verbatim, and its `__NEXT_DATA__` cut to `jobs` (total, jobs, country facet). **Every e-mail address was replaced, one for one:** the 31 recruiters' and two office mailboxes in an advert's text.
