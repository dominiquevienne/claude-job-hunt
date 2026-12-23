# Board adapter — Jobreef (`www.jobreef.net`, Bahamas): a national job board for Nassau and the Family Islands — **no route: the terms forbid automated access in writing, and the list is drawn in the browser by a call that could not be established under Q56** (#2696)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.jobreef.net, apis.jobreef.net -->
<!-- script: none -->
<!-- countries: BS -->
<!-- terms-read: forbids-automation · https://www.jobreef.net/terms-of-service · 2026-12-22 -->
<!-- terms: forbids-automation · access by automated means, robots, scrapers · 2026-12-22 -->
<!-- route: none · client-rendered: the plain HTTP page `/jobs/search` holds no job, count or JSON-LD, and in a tab the first 8 jobs arrive with the page while the rest load only behind «Load More», which was not clicked; the call that returns the list is not established under Q56, and an adapter would also have to be delivered off (Q46) · 2026-12-22 -->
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

## Why there is no route

- **HTTP** (`/jobs/search`, 2026-12-22 09:27:51Z, 200, 15 550 B, Claude-User): a Next.js shell. No job, count or
  JSON-LD in the body.
- **One tab** (the Q56 session, pilote's recipe as for Bossjob #2023): 8 jobs shown with the page. The requests
  recorded on one reload were the page's scripts, logos on a CloudFront host, prefetches of the legal pages, and
  impression counters (`POST apis.jobreef.net/public/…/track-impression/<id>`, not something to replay). **No
  request returning the list was recorded.** The rest sits behind «Load More», and clicking it was not part of the
  session.
- The host was paused by the pilote after the tab closed (09:29Z). The issue stays open. A later step would be a
  Q56 session that clicks «Load More» once; the pilote has not ordered it.
