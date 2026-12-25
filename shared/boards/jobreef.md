# Board measurement — Jobreef (`www.jobreef.net`, Bahamas): a national job board for Nassau and the Family Islands — **a tab recipe, off by default: the terms forbid automated access in writing, and the recipe reads only the «Featured Jobs» rows the page shows on load, never «Load More»** (#2696)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.jobreef.net, apis.jobreef.net -->
<!-- script: none -->
<!-- countries: BS -->
<!-- terms-read: forbids-automation · https://www.jobreef.net/terms-of-service · 2026-12-22 -->
<!-- terms: forbids-automation · access by automated means, robots, scrapers · 2026-12-22 -->
<!-- route: browser · 8 · 2026-12-22 -->
<!-- content: measured · **8 jobs seen, not emitted: one tab on `/jobs/search` in the owner's Chrome, 2026-12-22 09:28–09:29Z, no click, nothing typed, no challenge — «Featured Jobs» shows 8 jobs, all in Nassau, with «Apply By» dates from 2026-12-30 to 2027-12-30, then «Load More». No count is stated.** · 2026-12-22 -->
<!-- witness: none — the page states no count, and the 8 are what the first screen showed, not a total -->

**What it is:** a job board for the Bahamas run by Jobreef Ltd: named employers in Nassau post there, with skills
and an «Apply By» date on each job. Found during the coverage pass on the Bahamas (two adapters). Issue #2696.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:27:06Z): **404**, so there are no rules (`certain: True`, no
  `Crawl-delay`).
- **Terms** (`/terms-of-service`, 2026-12-22 09:27:20Z, «Updated: July 28th, 2025»; linked from `/`): **forbid
  automation in writing.** Users undertake not to access the Services «through automated or non-human means, whether
  through a bot, script or otherwise», and not to use or develop «any spider, robot, cheat utility, scraper, or
  offline reader». No sum of money and no clause on AI. Under Q46 an adapter would ship **off by default**, with
  `terms_acknowledged: true` turning it on, and Q56 allows one reading session of a few pages to write it.

## Refused in writing by the publisher

The publisher refuses automated access in its «Terms of Service» («Updated: July 28th, 2025»), among the undertakings
of every user:

> «you will not access the Services through automated or non-human means, whether through a bot, script or otherwise»

<https://www.jobreef.net/terms-of-service>, read 2026-12-22 by `bin/fetch-body.py`. In English: no bot, script or
other automated access. The same terms add that no one may use or develop «any spider, robot, cheat utility, scraper,
or offline reader» except as the result of standard search engine or browser use. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes
`boards.jobreef.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this
board and the scan report names it as not read, with the clause. Today there is no route either way (below).

## The route, and its bound (pilot's ruling, 2026-12-23)

- **HTTP** (`/jobs/search`, 2026-12-22 09:27:51Z, 200, 15 550 B, Claude-User): a Next.js shell. No job, count or
  JSON-LD in the body, so there is no script.
- **One tab** (the Q56 session, 2026-12-22 09:28–09:29Z, pilote's recipe as for Bossjob #2023): no challenge.
  «Featured Jobs» showed **8 jobs** with the page, all in Nassau, «Apply By» from 2026-12-30 to 2027-12-30, then a
  «Load More» button. The requests recorded on one reload were the page's scripts, logos on a CloudFront host,
  prefetches of the legal pages, and impression counters (`POST apis.jobreef.net/public/…/track-impression/<id>`).
  **No request returning the list was recorded**, and the rest of the list sits behind «Load More».
- **The ruling (pilot, 2026-12-23):** no second session and no click. The route is the tab, reading **only the rows
  the page shows on load** — the same pattern as the Québec card (#2222, option A). No request was sent for this
  change; it rests on the 2026-12-22 tab reading quoted above.

### The recipe a sweep follows

0. **Off by default.** Without `boards.jobreef.terms_acknowledged: true` in the user's `config.yml`, `checked_run.py tab
   jobreef` answers «off», and nothing is opened.
1. `checked_run.py tab jobreef --url https://www.jobreef.net/jobs/search`, then open that address in the user's browser.
   **If the page shows a challenge, a captcha or a sign-in wall, stop without clicking:** `checked_run.py browser jobreef --antibot`.
2. Read the «Featured Jobs» rows the page shows on load: title, employer, place, «Apply By». The ledger key is
   `jobreef:` followed by the last segment of the address the row links. A row that links nothing is named in the
   report, not emitted. A row whose «Apply By» has passed is counted apart.
3. **Never click «Load More»**, never scroll for more, never open an advert page: each one fires an impression
   counter we would distort.
4. `checked_run.py browser jobreef --listed <rows read> --title <first row's title> --url <its address> --list-only`.
   **Every run states its bound: «featured rows only, the rest is behind a button»** (8 rows on 2026-12-22), never the board.

**Never:** «Load More», an advert page, sign-in, the employer side, any `apis.jobreef.net` call by URL.

**Not established on 2026-12-22:** the markup of a row and the address it links. The session recorded what the rows
showed, not their elements; the first run that reads a row says what it found, and a row without an address is named.
