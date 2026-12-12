# Board measurement — JobStreet Malaysia (`my.jobstreet.com`, SEEK): the first national board — **a real tab of 2026-12-10 is served `/jobs` without a visible challenge, 30 adverts a page**; our client gets a Cloudflare challenge on its rules, so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: my.jobstreet.com -->
<!-- script: none -->
<!-- countries: MY -->
<!-- terms-read: forbids-automation · https://my.jobstreet.com/terms · 2026-12-12 -->
<!-- terms: forbids-automation · § 7 d · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-10: `/` at 07:26:34 UTC then `/jobs`, no challenge shown; page 1 holds 30 distinct `/job/<id>` links (07:31:36 UTC), page 2 holds 30 through the page's own «Next» (07:31:41 UTC), none in common.** No total was found on the page, so none is given · 2026-12-10 -->
<!-- content: indeterminate · **`/robots.txt` answered a Cloudflare challenge «Just a moment...» to our client (2026-12-08 17:11:55 UTC: no rules, not certain)** — no tab: the same operator's challenge stopped the Indonesian tab at 16:59 UTC (`jobstreet-id.md`), and reopening one would probe the same antirobot (bound 2) · 2026-12-08 -->
<!-- witness: none — no total was found on the page; the ids read are the only count · 2026-12-10 -->
<!-- route: browser · 60 · 2026-12-10 -->

**The second of Malaysia's order of market, measured on its own (not inferred from
Indonesia), 2026-12-08 17:11 UTC; issue #1802.**

## Refused in writing by the publisher

The publisher refuses automated access in its «Website Terms and Conditions», § 7 d:

> «You may not use data mining, robots, screen scraping, or similar automated data gathering, extraction or publication tools on our websites and apps»

<https://my.jobstreet.com/terms>, read 2026-12-12 in a tab. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.jobstreet-my.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273, #2070).

## The tab of 2026-12-10

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/jobs`, read the `/job/<id>` links (30 a page), follow «Next». 60 is what was read,
**not the size of the board**. If the tab shows a challenge, stop and click nothing: the Indonesian tab met one
on 2026-12-08, and the Philippine one on 2026-12-10 (`jobstreet-ph.md`). Whether a clearance kept by the browser
explains a served page is not established.
