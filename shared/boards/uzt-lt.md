# Board measurement — Užimtumo tarnyba (`uzt.lt`, Lithuania): the public employment service — **our client gets Cloudflare's «Just a moment...» (403 ×2), and the rules file a 403 too**; the vacancies' address not established; no adapter

<!-- verified: 2026-12-08 -->

<!-- hosts: uzt.lt -->
<!-- script: none -->
<!-- countries: LT -->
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
