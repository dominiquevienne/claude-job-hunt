# Board measurement — SEEK (`nz.seek.com`, formerly `www.seek.co.nz`, New Zealand): the country's first board — **refused in writing (§ 7 d), off by default; our client gets Cloudflare's «Attention Required!» (403); a tab displayed the list, 32 cards, without a visible challenge**

<!-- verified: 2026-12-20 -->

<!-- hosts: nz.seek.com, www.seek.co.nz -->
<!-- script: none -->
<!-- countries: NZ -->
<!-- terms-read: forbids-automation · https://nz.seek.com/terms · 2026-12-20 -->
<!-- terms: forbids-automation · § 7 d: robots, scraping · 2026-12-20 -->
<!-- content: measured · **one tab on `https://nz.seek.com/jobs`, 2026-12-20 13:21Z: «Jobs in All New Zealand | SEEK», 32 cards, no challenge on the page and no `challenge-platform` resource loaded; the first read was cut by a navigation, so a challenge that lifted by itself before the look is not excluded. No count is printed on the page** · 2026-12-20 -->
<!-- content: indeterminate · **our client: `https://www.seek.co.nz/jobs` and `/terms` 403 «Attention Required! | Cloudflare» (4 571 B) at 13:20:23–13:20:24Z, recorded without a body** · 2026-12-20 -->
<!-- witness: none — no count is printed on the list · 2026-12-20 -->

**Measured 2026-12-20, issue #2578.** SEEK's New Zealand site, run by the operator of SEEK Australia (`seek-au.md`). `www.seek.co.nz` redirects to `nz.seek.com`. Its rules (853 B, read 13:21:05Z) are the same file as AU's; under `*`:

```
User-agent: *
Disallow: */job/            the ad pages
Disallow: *?                every query string …
Allow: *?keywords           … but a keyword search
Allow: *?advertiserid
Disallow: /graphql
Disallow: /api/jobsearch/   the search API
```

**The pilot's decision for SEEK AU (2026-12-08) holds here, since the file is the same:** `Allow: *?keywords` opens **page 1 of a keyword search, not its pagination**. `allowed()` passes `/jobs?keywords=X&page=2` by that rule, but a file that closes every other query string does not mean to open a walk.

## Refused in writing by the publisher

The publisher refuses automated access in its «Website Terms and Conditions» («Last updated on 20 July 2026»), § 7 d:

> «You may not use data mining, robots, screen scraping, or similar automated data gathering, extraction or publication tools on our websites and apps»

<https://nz.seek.com/terms>, read 2026-12-20 in a tab with no challenge (Q40). No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.seek-nz.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board. The scan report names it as not read, with the clause. With the line, it is read in the user's name, page 1 of each keyword search only. The refusal stands either way (#2273).
