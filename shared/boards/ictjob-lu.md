# Board adapter — ictjob.lu (`www.ictjob.lu`, Luxembourg): the IT and digital board (sibling `www.ictjob.be`), **146 adverts in the job sitemap its rules declare, and the board states 146**; described from 19 company pages, the `/*/ajax/` pager refused by the rules and never read; adapter `ictjob_lu.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.ictjob.lu -->
<!-- script: ictjob_lu.py -->
<!-- countries: LU -->
<!-- terms-read: competing-use · https://www.ictjob.lu/en/terms-of-use · 2026-12-18 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1427): `ictjob_lu.py list` enumerates `/en/jobs-sitemap.xml` — 146 `/en/job/<slug>/<n>-<id>`, 146 distinct ids (the key is the number after the dash; the leading counter is 1 on 106, 2 on 32, 3 on 5, 4 on 3) — against the `numResult=146` the search page states, equal (run 10:50:39–10:51:01 UTC). It describes them from the search page and the 19 company pages of `/en/companies-sitemap.xml` (their stated counts sum to 146): up to 20 `li.search-item` in schema.org microdata each — title, employer, «05/12», locality, skills — plus one promotional «Create a Job Alert» `li`, skipped. Page two of any list is drawn by `/en/ajax/SearchResultsContent`, and the rules refuse `/*/ajax/`: 142 of 146 described, the 4 others (Europ IT Services has 24) rebuilt from their slug, `from_slug: true`. The advertisement page did not answer the declared client: read timeouts at 05:42 (25 s), 10:46 (40 s) and 10:48 UTC (120 s), two adverts, while every list page answered in a second — consigned, not worked around** · 2026-12-07 -->
<!-- witness: the search page's own `numResult=146`, read by `ictjob_lu.py` and printed beside the sitemap's distinct ids — «146 in the sitemap, the board states 146 — equal» on 2026-12-07 10:51 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1427.** Measured 10:45–10:51 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://www.ictjob.lu/robots.txt              200, 259 B — Disallow /*/ajax/ and six legal pages, Sitemap: /sitemap.xml
GET https://www.ictjob.lu/en/jobs-sitemap.xml      200 — 146 <loc>, 146 distinct ids
GET https://www.ictjob.lu/en/search-it-jobs        200, 521 891 B — 20 items + 1 promo li, numResult=146, pager «1 / 8» via /en/ajax/
GET https://www.ictjob.lu/en/companies-sitemap.xml 200 — 19 company pages, stated counts summing to 146
GET …/en/job/europ-it-services-testeur-automaticien-ia/2-21323   read timeout at 40 s (10:46 UTC)
GET …/en/job/rcarre-security-operations-engineer/2-19343         read timeout at 120 s (10:48 UTC)
ictjob_lu.py list   146 distinct id(s); 142 described by 20 list page(s), 4 from the slug — 146 in the sitemap, the board states 146 — equal
```

*What it never gives:* the advertisement's text (its page did not answer us)
and recruiter contacts. The four advertisements past a company's twentieth
carry a title rebuilt from the slug («Tech lead», «Developpeur cobol»): no
accents, no place, no date.

## Before the adapter — the country search that found it

**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.ictjob.lu', '/en')   open, certain
GET https://www.ictjob.lu/                200 ×2 via /en
GET https://www.ictjob.lu/en/jobs-sitemap.xml   200 — 146 <url>
```

## What the terms of use say

<https://www.ictjob.lu/en/terms-of-use>, read 2026-12-18 (PDF printed by the owner from this address on 2026-12-18 and read locally (#2273, Q68); no request was sent).

§ 5 c: «use scraping or similar techniques, to collect content to use it for another purpose, to publish it again or use it in a different way than what the Services are intended for»

The clause names scraping, and its whole prohibition is tied to a purpose: using the content for another purpose, republishing it, or using it otherwise than the Services are intended for. The same terms forbid using the Platforms «for the development of other Services». **The reading applied:** one person reading job ads for their own search uses them for what the service is for, and republishes nothing. The board stays on.
