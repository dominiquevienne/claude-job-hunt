# Board measurement — SEEK (`au.seek.com`, formerly `www.seek.com.au`, Australia): a national board — **our client gets Cloudflare's «Just a moment... | SEEK» (403 ×2)**; the tab route is not measured; the rules close the ad pages and every query string but `?keywords`

<!-- verified: 2026-12-09 -->

<!-- hosts: au.seek.com, www.seek.com.au -->
<!-- script: none -->
<!-- countries: AU -->
<!-- content: measured · **one client read on 2026-12-09 at 15:30:45 UTC (pilot's order): `https://au.seek.com/jobs` 403, 5 317 B, «Just a moment... | SEEK»; guard taken in a separate step: `*` group, token `claude-user`. This is the Q40 case (a challenge to the client), so no route, no tab, until the owner answers Q40** · 2026-12-09 -->
<!-- content: indeterminate · **our client: `https://au.seek.com/jobs` 403 ×2 «Just a moment... | SEEK» (5 317 / 5 316 B, md5 moving, `server: cloudflare`) at 22:27:35 and 22:27:44 UTC**; no count read; the tab route not tried — no route declared until it is · 2026-12-08 -->
<!-- witness: none — no list was served to our client · 2026-12-08 -->

**Measured 2026-12-08 22:27 UTC, second board tried for Australia; issue #1846.**
`www.seek.com.au` redirects to `au.seek.com`, whose rules (853 B, read 22:27:21Z) we read
under `*`:

```
User-agent: *
Disallow: */job/            the ad pages
Disallow: *?                every query string …
Allow: *?keywords           … but a keyword search
Allow: *?advertiserid
Disallow: /graphql
Disallow: /api/jobsearch/   the search API
```

**Decided by the pilot, 2026-12-08 (honouring the intent of a holed rule):** `Allow: *?keywords`
opens **page 1 of a keyword search, not its pagination** — `allowed()` passes
`/jobs?keywords=X&page=2` by that rule, but a file that closes every other query string does
not mean to open a walk. **Not established**: whether a real tab is served the list directly
(bound 0) or shown the challenge (bound 2); no route exists until a tab is measured, and that
is not urgent.
