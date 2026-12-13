# Board measurement — SEEK (`au.seek.com`, formerly `www.seek.com.au`, Australia): a national board — **our client gets Cloudflare's «Just a moment... | SEEK» (403 ×2)**; the tab route is not measured; the rules close the ad pages and every query string but `?keywords`

<!-- verified: 2026-12-10 -->

<!-- hosts: au.seek.com, www.seek.com.au -->
<!-- script: none -->
<!-- countries: AU -->
<!-- terms-read: forbids-automation · https://au.seek.com/terms · 2026-12-13 -->
<!-- terms: forbids-automation · § 7 d: robots, scraping · 2026-12-13 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:23:01 UTC showed a challenge at first look («Un instant…», «We need to check your connection before you continue to SEEK»). It lifted by itself within seconds, which does not make it less visible: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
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

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ.

## Refused in writing by the publisher

The publisher refuses automated access in its «Website Terms and Conditions», § 7 d:

> «You may not use data mining, robots, screen scraping, or similar automated data gathering, extraction or publication tools on our websites and apps»

<https://au.seek.com/terms>, read 2026-12-13 in a tab. No sum of money is named.

The same terms (§ 9 b) add that the sites «are designed for individual human use» and forbid «any automated process, script,
tool, bot, scraper or other technical means» to access or collect their information. It is the text of SEEK's JobStreet
and JobsDB sites, read on 2026-12-12.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.seek-au.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).
