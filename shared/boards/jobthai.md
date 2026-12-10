# Board adapter — JobThai (`www.jobthai.com`, Thailand): the first national board — shipped as `jobthai.py`, **the one list page its server renders, 20 rows against the 47 616 its state gives**: a declared sample, the API's rules refuse everything

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobthai.com -->
<!-- script: jobthai.py -->
<!-- countries: TH -->
<!-- terms-read: no-clause · https://www.jobthai.com/th/terms-of-service-jobseeker · 2026-12-10 -->
<!-- content: measured · **`jobthai.py list` read `/th/jobs` on 2026-12-08 17:18:36 UTC: 20 rows from the page's Apollo state, `total` 47 616** — title, employer, district and province, type, pay and date on all 20; a declared sample: `?page=2` is served page 1, and the next pages come from `api.jobthai.com`, `Disallow: /` · 2026-12-08 -->
<!-- witness: the state's own `total` (47 616) printed beside the 20, compared with nothing; the `jobdetail` sitemap names 48 475 advert addresses (not read by the adapter) · 2026-12-08 -->

**The second of Thailand's order of market (the pilot's queue of 2026-12-08; the
country had JobBKK), measured 2026-12-08 17:15–17:19 UTC; issue #1807.** The data's
address was read in the page before any tab; no tab was opened.

```
rules        www.jobthai.com/robots.txt        `*` Allow / ; Disallow /resume/, /findresume/, company pages one by one;
                                               Sitemap /sitemap.xml
             api.jobthai.com/robots.txt        `*` Disallow / — every route refused, a tab included (bound 1)
the page     /th/jobs                          Next.js; __NEXT_DATA__ → apolloState.ROOT_QUERY.searchJobs(page 1,
                                               UPDATED_AT_DESC) = {total: 47616, data: [20]}
the pager    /th/jobs?page=2                   the same page 1 (same ids): the browser fetches the rest from the API
the sitemap  /sitemap/jobdetail/th/1.xml       48 475 × /th/job/<id> with lastmod, no title — not read
```

## What is never emitted

`workLocation` is a free text («a Samsung shop at …», a soi, a road): it never
leaves; the place is the district and the province. No advert page is opened.
