# Board measurement — JobStreet Philippines (`ph.jobstreet.com`, Philippines): the country's first board (SEEK) — **our client gets Cloudflare's «Just a moment...» (403 ×2), and its list shows the challenge in a real tab** (2026-12-10): no route

<!-- verified: 2026-12-10 -->

<!-- hosts: ph.jobstreet.com -->
<!-- script: none -->
<!-- countries: PH -->
<!-- terms-read: forbids-automation · https://ph.jobstreet.com/terms · 2026-12-12 -->
<!-- terms: forbids-automation · § 9 b · 2026-12-12 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:25:10 UTC showed a challenge at first look («Un instant…», on `/accounting-finance-jobs`). The information page had displayed without one at 07:22:56; the list itself did not: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://ph.jobstreet.com/page/find-better-job-matches` (named in search results) 403 ×2 «Just a moment...» (5 626 / 5 619 B, md5 edb8867fbcd6 / 577c6d661183, moving) at 20:27:38 and 20:27:39 UTC; the guard read no rules (`no-rules-403`, an absence of rules under #283). No tab: the same operator's challenge stopped the Indonesian tab on 2026-12-08 (`jobstreet-id.md`), and reopening one would probe the same anti-bot (bound 2). Q40 class: no route until the owner answers Q40** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** SEEK's JobStreet for the Philippines. It is the third JobStreet host after Indonesia
(`jobstreet-id.md`, #1799) and Malaysia (`jobstreet-my.md`, #1802). There is no `jobstreet.py` (checked
on 2026-12-09).

**Measured 2026-12-09, level 5 for the Philippines.** See `content:`. **Recorded, never defeated.**

**Ticket:** #2070 (adapter).

**Never:** any attempt past the challenge, sign-in, the CV.

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ.

## Refused in writing by the publisher

The publisher refuses automated access in its «Website Terms and Conditions», § 9 b:

> «you must not use, or assist anyone to use, any automated process, script, tool, bot, scraper or other technical means to: i) access, query, search, copy, collect, mine or harvest information (including personal information) available through our Services»

<https://ph.jobstreet.com/terms>, read 2026-12-12 in a tab. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.jobstreet-ph.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273, #2070).
