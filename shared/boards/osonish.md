# Board adapter — Oson Ish (`osonish.uz`, Uzbekistan): the public employment service's platform — shipped as `osonish.py`, **the national list and the 14 region lists its server renders, 296 distinct rows against the 14 957 the pages state**: a declared sample, the API is refused in writing

<!-- verified: 2026-12-08 -->

<!-- hosts: osonish.uz -->
<!-- script: osonish.py -->
<!-- countries: UZ -->
<!-- terms-read: none-found · https://osonish.uz/ · 2026-12-11 -->
<!-- content: measured · **`osonish.py list` read `/vacancies` and the 14 `/vacancies/by-region/<slug>` pages it links on 2026-12-08 19:45:37–19:46:02 UTC: 296 distinct rows (4 repeats across pages)** — title, employer, pay, region and district, sector badge and date on all 296; a declared sample: every further page comes from `/api/v1`, `Disallow: /api/` · 2026-12-08 -->
<!-- witness: each page's own stated figure (its `<meta name="description">`), printed beside its rows — national 14 957, and the 14 regional figures summed to 14 957 on 2026-12-08; compared with nothing · 2026-12-08 -->

**Uzbekistan's public employment service: the footer writes to `info@mehnat.uz`, the
Ministry of Employment and Poverty Reduction. First in the pilot's order for UZB (the
country had uzjobs and the HeadHunter network, whose hosts the owner excluded on 14.09).
Measured 2026-12-08 19:42–19:46 UTC; issue #1823.** The data's address was read in the
page before any tab; no tab was opened.

```
rules        osonish.uz/robots.txt             `*` Allow / ; Disallow /api/, /admin/, /*/*/edit, /*/*/create,
                                               /*/seeker/, /*/hr/, /resumes/ (CV pages carry the seeker's name);
                                               Crawl-delay 1 ; Sitemap /sitemap.xml
the page     /vacancies                        Nuxt, server-rendered: 20 cards; «14957 ta vakansiya mavjud» in its
                                               description; apiBaseUrl https://osonish.uz/api/v1 — refused (bound 1)
the regions  /vacancies/by-region/<slug>       14, linked from /vacancies and listed in sitemap/static.xml: 20 cards
                                               each, the region's figure in its description («343 ta bo'sh ish o'rni»)
the pager    none                              no link: the next cards come from the refused API
the sitemap  /sitemap/vacancies-1..30.xml      ~15 000 × /vacancies/<id> with lastmod, no title — not read
```

## What is never emitted

No advert page is opened, and `/resumes/` is never touched. The place is the card's own
region and district (no street was printed on the 296 cards of 2026-12-08). Title and
employer are scrubbed of contacts; none was found on the run of 2026-12-08. An employer
can be a sole trader («… YATT»), named as the registry names the business.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: no terms are published.

The footer names a user agreement («Foydalanuvchi kelishuvi») and a privacy policy, but both links lead to `#`: in a
tab, a click opens nothing. There is no text to read.
