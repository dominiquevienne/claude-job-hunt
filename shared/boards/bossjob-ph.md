# Board measurement — Bossjob (`bossjob.ph`, Philippines): 403 «contact the site owner» to the client, the tab passes; **since 2026-12-18 a category page renders 10 linked cards a page and the site's own pager (`?page=2` … `?page=45`), no sign-in wall**: a browser recipe, off by default (#2023)

<!-- verified: 2026-12-18 -->

<!-- hosts: bossjob.ph -->
<!-- script: none -->
<!-- route: browser · 10 · 2026-12-18 -->
<!-- countries: PH -->
<!-- terms-read: forbids-automation · https://help.bossjob.com/articles/terms-conditions-of-use-and-privacy-policy · 2026-12-11 -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-18 16:38–16:41 UTC, four pages (`/`, then the category pages `/en-us/onsite-job/philippines/all-job-functions/Part%20Time`, `…/Office%20Staff` and `…/Office%20Staff?page=2`), each `navigate` 200 with no challenge: 10 cards a page, each a link `/en-us/job/<slug>-<id>`, 20 distinct on Office Staff pages 1 and 2; the page writes a pager to `?page=45`; no «Sign In to Unlock» on any of the three; no date on a card, «Sorted by Relevance»; no `/jobs/<id>/view` among the loaded resources** · 2026-12-18 -->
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

## What changed on 2026-12-18, and the recipe (#2023)

**Read once under the owner's Q56 (2026-12-14), by `code-europe`, 2026-12-18 16:38–16:41 UTC:** one tab, four pages, the pause on
`bossjob.ph` lifted by the pilot for that reading and put back after it. Nothing was clicked; no advert page was opened.

**The page is not the one of 2026-12-09.**

| | 2026-12-09 | 2026-12-18 |
|---|---|---|
| a card | not a link | a link `/en-us/job/<slug>-<id>` (class `card-ux-r2`) |
| cards on a category page | 12, then «Sign In to Unlock Exclusive Jobs!» | 10 a page, no sign-in wall on any of the three pages |
| more | no pager, no «load more» | the page's own pager, `?page=2` … `?page=45` on Office Staff |

The page now opens in a «2-Pane» view, with the first card's summary beside the list. No `/bossjob-api-server/jobs/<id>/view`
was among the loaded resources. Its only `bossjob-api-server` calls were `jobs/v3/show/job-counts` and `logs/report/events`.

**What a card says:** title, salary band and its unit («Monthly», «Daily»), «On-site - <city>», experience, education, job type,
employer, the employer's sector and size. **No posting date**, and the list is «Sorted by Relevance». So a sweep cannot keep only
the recent adverts: it reads what the site puts first.

### The recipe a sweep follows

0. **Off by default.** Without `boards.bossjob-ph.terms_acknowledged: true` in the user's `config.yml`, `checked_run.py tab
   bossjob-ph` answers «off», and nothing is opened.
1. `checked_run.py tab bossjob-ph --url <a category page>`, then open that address in the user's browser. Use the category pages that `/` writes
   (`/en-us/onsite-job/philippines/all-job-functions/<Function>`, `/en-us/remote-job/worldwide/all-job-functions/<Function>`).
   **If the page shows a challenge, a captcha or a sign-in wall, stop without clicking:** `checked_run.py browser bossjob-ph --antibot`.
2. Read each `a.card-ux-r2[href^="/en-us/job/"]`. The ledger key is `bossjob-ph:<id>`, the digits ending the address. The card's
   text gives the fields above; `employer` is the card's own.
3. **More: `?page=N` as the page writes it, three pages at most**, 30 cards. A page that adds no new id ends the sweep.
4. `checked_run.py browser bossjob-ph --listed <cards read> --title <first card's title> --url <its address> --list-only` (#2472): the contract is held on the first card, since no advert page is read, and the run says so. The run is declared **«sample N, the site's selection,
   sorted by relevance»**, never the board.

**Never:** an advert page, including the pane's «Full page» link (on 2026-12-09 each fired `/bossjob-api-server/jobs/<id>/view`, a view counter we would
distort), sign-in, the employer side, `/en-us/jobs-hiring`, any `/bossjob-api-server/` call by URL.
