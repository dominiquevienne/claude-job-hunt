# Board measurement — Užimtumo tarnyba (`uzt.lt`, Lithuania): the public employment service — **our client gets Cloudflare's «Just a moment...» (403 ×2), and the rules file a 403 too**; the vacancies' address not established; no adapter

<!-- verified: 2026-12-09 -->

<!-- hosts: uzt.lt -->
<!-- script: none -->
<!-- countries: LT -->
<!-- terms-read: no-clause · https://uzt.lt/salygos-ir-taisykles · 2026-12-13 -->
<!-- content: indeterminate · **a real tab, 2026-12-09 10:22:37 UTC: `https://uzt.lt/` titled «Un instant…» — Cloudflare's challenge in the browser's locale, shown to the user's own Chrome (bound 2): stopped, not waited out, not clicked** — the tab route is closed by the challenge; the vacancies' address still unread · 2026-12-09 -->
<!-- content: indeterminate · **1 host: `uzt.lt/` 403 ×2 «Just a moment...» (5 440 / 5 444 B, md5 moving, Cloudflare) at 23:05:38 and 23:05:42 UTC, and `/robots.txt` 403 (5 483 B) at 23:05:27 UTC** — no list read, no count; the vacancies' address not found by a web search, none composed · 2026-12-08 -->
<!-- witness: none — no page of the service was served to our client · 2026-12-08 -->

**Measured 2026-12-08 23:05:27–23:05:42 UTC, first in the order for Lithuania's
second-adapter level; issue #1849.** The rules could not be read (a 403): since #283 that
is an absence of rules, `certain: False` — the file sets no `Crawl-delay` we could read.
The root's 403 carries Cloudflare's challenge script: a refusal aimed at the client, not a
rule.

**Not established**: whether a real tab is served the site directly (bound 0) or shown the
challenge (bound 2), and at which address the service lists its vacancies. The EU's own
material says EURES carries the national services' vacancies; `eures.py` has no country
filter and `eures.md` does not declare LT — whether to read UŽT's offers that way is
the pilot's call (#1849). Nothing is declared closed.

## The tab of 2026-12-09 (#1849)

One tab, `navigate` only, on `https://uzt.lt/` at 10:22:37 UTC: **the challenge is shown to a
real browser too** («Un instant…», 44 754 B). Bound 2: the tab stopped there — no wait, no
click, no reload. Neither route to UŽT itself is open.

**Lithuania is read through EURES instead** (#1925, d2c7bfea): `eures.py list --country lt` —
the portal's own `locationCodes` filter, exercised by cd 2026-12-09 10:30:26–10:42:28 UTC,
**3 531 of 3 531**, equal to the host's `POSITION_LOCATION` facet and under its declared ceiling
of 10 000. Whether EURES carries UŽT's own vacancies is not established here.

## What the terms of use say

Read on 2026-12-13, in a tab (the declared client gets a Cloudflare challenge), in Lithuanian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Sąlygos ir taisyklės» (terms and rules), Užimtumo tarnyba, § 21: without written consent it is forbidden to copy the system's program code, to decompile it, and to use its content «komerciniais tikslais, kai tai draudžiama teisės aktais» (for commercial purposes where the law forbids it). No robot and no rule on reading the adverts is named.
