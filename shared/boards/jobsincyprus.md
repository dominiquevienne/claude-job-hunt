# Board measurement — Jobs In Cyprus (`jobsincyprus.cy`): an aggregator of ingested ads for two markets, Cyprus and Greece — **2 176 ads in its jobs sitemap, a `validThrough` made up at read time, and a «LinkedIn: allow_no_ai» policy in its own config** — no adapter, on the owner's decision of 2026-12-10 (#1918)

<!-- verified: 2026-12-09 -->

<!-- hosts: jobsincyprus.cy -->
<!-- script: none -->
<!-- countries: CY -->
<!-- terms-read: personal-use · https://jobsincyprus.cy/terms · 2026-12-13 -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 10.12.2026, par OBJET et non par classe (§2 sexies), Q38 — the host's own config carries an «allow_no_ai» instruction, written for its LinkedIn source (measured 2026-12-09, #1918) · 2026-12-10 -->
<!-- content: measured · **`/sitemap-jobs.xml` (200, 584 168 B, 2026-12-09 09:49:53 UTC): 2 176 distinct ad URLs `/jobs/<uuid>/<slug>`; slug ends: 1 047 on a Cypriot town, 202 on a Greek one, 927 on neither; two ad pages (09:50:20–09:50:23 UTC) carry a JobPosting with `addressCountry: CY` and `source: "ingest"`, and a `validThrough` equal to the read time plus 30 days** — the count is the sitemap's, never a count of Cypriot ads · 2026-12-09 -->
<!-- witness: none — no adapter; the sitemap's `<loc>` count is not a count of ads (`compte-de-loc` doctrine) · 2026-12-09 -->

**Measured 2026-12-09 at the pilot's request; issue #1918 (decided by the owner on 2026-12-10, below).**
The Cyprus page had carried this host since 2026-09-04 as «claudebot — names us and closes
only one path». **The rules no longer name ClaudeBot** (`/robots.txt`, 200, 196 B, 09:49:21
UTC): `*` allows `/` and refuses `/wma6/`, `/.well-known/`, `/admin/`, `/account/`,
`/leaving` and `/api/public/hooks/`. `allowed()` returns True with certainty on `/`,
`/sitemap.xml`, `/sitemap-jobs.xml` and `/jobs`.

**Two markets.** The page config declares `header_markets.codes: ["CY","GR"]`; 202 slugs end
on a Greek town (Athens 142, Thessaloniki 19). An adapter would filter on the JobPosting's
`addressCountry` and count, never emit, the others.

**265 slugs begin with `at-`.** These are Greek titles the slugifier emptied (LIDL Κύπρου's
«Υποδιευθυντής/τρια Καταστήματος (Ύψωνας)»), not ads without a title.

**`validThrough` is fabricated.** Both ads read gave `2027-01-08T09:50:2x Z`, the read time plus
30 days — including one posted on 2026-09-09. It is never an expiry and must never be emitted.

**`allow_no_ai`.** The site's own config carries `job_source_index_policy: {linkedin:
"allow_no_ai"}`; both ads read say only `source: "ingest"`. Whether to read this
host under that policy was the owner's to decide (#1918): no adapter, 2026-12-10 (below).

## The owner's decision: « sort du faisable »

Decided by the owner on 2026-12-10 (Q38), relayed by the pilot, verbatim: « 24, 26, 28, 29, 37, 38, 43: je suis tes recommendations ». This host leaves the feasible — the host's own config carries an «allow_no_ai» instruction, written for its LinkedIn source (measured 2026-12-09, #1918). The decision bears on this OBJECT, not on a class; every measure above stands, and no adapter is written.

## What the terms of use say

Read on 2026-12-13: the «Terms» and the «Disclaimer»; the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

§ 3, «Use of the Service»: the user agrees not to «Copy, modify, or distribute our content without permission». No robot is named. **The reading applied:** a clause on copying that names no robot is read at its narrowest; one person reading adverts for their own use distributes nothing.
