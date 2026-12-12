# Board measurement — JobStreet Indonesia (`id.jobstreet.com`, SEEK): the first national board — **a real tab of 2026-12-10 is served `/jobs` without a visible challenge, 30 adverts a page**; our client gets a Cloudflare challenge on its rules, so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: id.jobstreet.com -->
<!-- script: none -->
<!-- countries: ID -->
<!-- terms-read: forbids-automation · https://id.jobstreet.com/id/terms · 2026-12-12 -->
<!-- terms: forbids-automation · § 7 d · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-10: `/` at 07:26:33 UTC then `/jobs`, no challenge shown; page 1 holds 30 distinct `/job/<id>` links (07:31:31 UTC), page 2 holds 30 through the page's own «Next» (07:31:35 UTC), none in common.** No total was found on the page, so none is given · 2026-12-10 -->
<!-- content: indeterminate · **`/robots.txt` answered a Cloudflare challenge «Just a moment...» to our client (2026-12-08 ~16:58 UTC: no rules, not certain), and a tab on `/` navigated by itself mid-reading (~16:59 UTC)** — the signature of a challenge resolving; stopped at the interstitial, no reload, nothing read (bound 2) · 2026-12-08 -->
<!-- witness: none — no total was found on the page; the ids read are the only count · 2026-12-10 -->
<!-- route: browser · 60 · 2026-12-10 -->

**The second of Indonesia's order of market, measured 2026-12-08 16:58–17:00 UTC;
issue #1799.**

A challenge that resolves itself in a browser is still a challenge: an antirobot
is never defeated (§2 quater, bound 2), so the tab was closed at the first sign
of it. JobStreet's other countries (Malaysia, the Philippines, Singapore) belong
to the same operator and are measured on their own before any conclusion by class.

## Refused in writing by the publisher

The publisher refuses automated access in its «Syarat & Ketentuan», § 7 d:

> «Anda tidak boleh menggunakan penambangan data (data mining), robot, screen scraping, atau alat otomatis serupa untuk pengumpulan, ekstraksi, atau publikasi data pada situs web dan aplikasi kami»

In English: you may not use data mining, robots, screen scraping or similar automated tools to gather, extract or publish data on our websites and apps.

<https://id.jobstreet.com/id/terms>, read 2026-12-12 in a tab. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.jobstreet-id.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273, #2070).

## The tab of 2026-12-10

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/jobs`, read the `/job/<id>` links (30 a page), follow «Next». 60 is what was read,
**not the size of the board**. If the tab shows a challenge, stop and click nothing: the Indonesian tab met one
on 2026-12-08, and the Philippine one on 2026-12-10 (`jobstreet-ph.md`). Whether a clearance kept by the browser
explains a served page is not established.
