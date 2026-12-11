# Board measurement — Bossjob (`bossjob.ph`, Philippines): 403 «contact the site owner» to the client, the tab passes; a category page renders 12 cards, then a sign-in wall (#2023)

<!-- verified: 2026-12-09 -->

<!-- hosts: bossjob.ph -->
<!-- script: none -->
<!-- route: browser · 12 · 2026-12-09 -->
<!-- countries: PH -->
<!-- terms-read: forbids-automation · https://help.bossjob.com/articles/terms-conditions-of-use-and-privacy-policy · 2026-12-11 -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09, ended before 17:42:50 UTC, the category page `/en-us/onsite-job/philippines/all-job-functions/Office%20Staff` that `/` writes, rendered with no challenge: 12 job cards, then «Sign In to Unlock Exclusive Jobs! … Sign in now», with no pager and no «load more»; the recipe stops at the first sign-in, so nothing was clicked; the site's selection, never the whole board** · 2026-12-09 -->
<!-- witness: none — the category page states no total · 2026-12-09 -->
<!-- terms: forbids-automation · the security clause, (iii) · 2026-12-11 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the security clause, (iii):

> «access or search or attempt to access or search the Services by any means (automated or otherwise) other than through our currently available, published interfaces that are provided by us»

<https://help.bossjob.com/articles/terms-conditions-of-use-and-privacy-policy>, read 2026-12-11 in a tab.

Scope: the sentence that follows also forbids scraping the services without prior consent.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.bossjob-ph.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab bossjob-ph`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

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
