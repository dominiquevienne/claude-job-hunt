# Board measurement — New York State Job Bank on the National Labor Exchange (`myjobsny.usnlx.com`, United States): «214,263 Jobs»; a client-loaded list whose config declares an `x-origin` header; a declared tab SAMPLE of 165

<!-- verified: 2026-12-09 -->

<!-- hosts: myjobsny.usnlx.com -->
<!-- script: none -->
<!-- route: browser · 165 · 2026-12-09 -->
<!-- countries: US -->
<!-- terms-read: personal-use · https://myjobsny.usnlx.com/terms/ · 2026-12-13 -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09, ended before 18:06:04 UTC, `/jobs/` (the site's own search-form action) rendered with no challenge: 15 adverts, then «MORE» clicked 10 times (the first a real click, then `click()` on the site's own button, 1.5 s pause) — 15 → 30 → … → 165 distinct `/<city-st>/<slug>/<GUID>/job/` out of the «214,263 Jobs» the page states; the site's selection, never the whole board** · 2026-12-09 -->
<!-- witness: the board's own «214,263 Jobs» on `/jobs/` · 2026-12-09 -->

**What it is:** New York State's job bank, one instance of the **National Labor Exchange family
`<state>.usnlx.com`**. NLx is run by NASWA and DirectEmployers, and feeds the state job banks and
CareerOneStop. **Only the NY instance is measured**; the other states' instances are named here,
not exercised.

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path in a separate step (`*`, allowed). `/` returned 200, 102 482 B, at 18:02:34Z («Jobs | New
York State Job Bank»), with a search form whose action is `/jobs/`. `/jobs/` returned 200, 91 001 B,
at 18:03:25Z: a Nuxt page with 0 adverts in the HTML.

**Why it is not a script.** The page's `__NUXT__` config declares `source:"solr"`, `"api-proxy":true`
and **`"x-origin":"myjobsny.usnlx.com"`**. **The `x-origin` header is declared in the config and was
not verified in the call**: the scripts were not read, on the pilot's decision, because the tab is
the fallback route either way. A header taken from the bundle falls under the stop rule of 08.12. The
config also holds a Google Maps key, never used.

**The tab sample:** see `content:`. **The New York bank lists other states too**: of the 164 advert
links on the page at the end, the city suffix reads NY 81, NJ 44, CT 25, RI 6, PA 5, MA 3. «214,263»
is not a New York count. **No advert was opened.**

**Never:** an advert page, the NLx API by script, any `x-origin` header, the Maps key, sign-in.

## Terms of use

Read on 2026-12-13 at 11:00:29Z (#2273), at the «Terms & Conditions» link of the home page: the National Labor Exchange's own terms. §&nbsp;8, «License to Use by Job Seekers Users», grants access «only for your personal use seeking employment opportunities for yourself» and a copy «solely for your personal, noncommercial use». No clause names robots, crawlers, scraping or automated means (the extended list of words, searched in full); «applicant harvesting» (§&nbsp;5) is fake job postings, an employer's offence. `robots.txt` (114 bytes) opens `/` to every agent except feeds. Result: `personal-use`.
