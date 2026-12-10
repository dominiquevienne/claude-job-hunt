# Board measurement — Bossjob (`bossjob.ph`, Philippines): 403 «contact the site owner» to the client, the tab passes; a category page renders 12 cards, then a sign-in wall (#2023)

<!-- verified: 2026-12-09 -->

<!-- hosts: bossjob.ph -->
<!-- script: none -->
<!-- route: browser · 12 · 2026-12-09 -->
<!-- countries: PH -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09, ended before 17:42:50 UTC, the category page `/en-us/onsite-job/philippines/all-job-functions/Office%20Staff` that `/` writes, rendered with no challenge: 12 job cards, then «Sign In to Unlock Exclusive Jobs! … Sign in now», with no pager and no «load more»; the recipe stops at the first sign-in, so nothing was clicked; the site's selection, never the whole board** · 2026-12-09 -->
<!-- witness: none — the category page states no total · 2026-12-09 -->

**What it is:** a Philippine job board («bossjob AI Job Portal Philippines»), named in search results.

**Rules and transport (2026-12-09):** `robots.txt` allows `/` and the category pages under `*`;
`/en-us/jobs-hiring` is disallowed. **`bin/fetch-body.py` as Claude-User on `/` gets 403, 55 B,
`{"message":"Please contact the site owner for access."}`**, md5 48817d6864f7ec4df565e4ae6240508c,
**identical on two reads** (17:39:43Z, 17:40:26Z).

**Bound 0 (pilot-validated): the tab passes.** One real tab, `navigate` to `/`, rendered «bossjob AI
Job Portal Philippines - Find Job. Talk to Boss», with no challenge. The 403 is aimed at the client,
not at everyone. The page loads its own data from `/bossjob-api-server/api-go/web/search_job_filter_seo`
(read from the page's own loaded resources). **No API call was made outside the page**, and the scripts
were not read: our client is refused, so they would open no route.

**The sample:** see `content:`. Each card shows title, employer, salary band, «On-site - <city>»,
experience, education and job type. The cards are not links.

**Never:** an advert page (each fires `/bossjob-api-server/jobs/<id>/view`, a view counter we would
distort), sign-in, the employer side, `/en-us/jobs-hiring`, any `/bossjob-api-server/` call by URL.
