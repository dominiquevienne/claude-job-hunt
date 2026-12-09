# Board measurement — GoWork (`www.gowork.pl`, Poland): **our client gets Cloudflare's «Just a moment...» (403 ×2)**; Q40 class, so no route while Q40 is open

<!-- verified: 2026-12-09 -->

<!-- hosts: www.gowork.pl -->
<!-- script: none -->
<!-- countries: PL -->
<!-- content: indeterminate · **our client: `https://www.gowork.pl/` 403 ×2 «Just a moment...» (5 483 / 5 482 B, md5 57287c2f3991 / 00bb22c808f3, moving) at 18:42:57 UTC; the guard read no rules (`no-rules-403`, an absence of rules under #283). This is the Q40 case (a challenge to the client): no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** a general Polish job board with employer reviews, named in the government's «seeking
employment» page among the general portals (gov.pl, read through search results on 2026-12-09).

**Measured 2026-12-09, level 5 for Poland.** The rules file itself answered 403, so no rules were read.
The root was read twice and returned the same Cloudflare interstitial both times, with the md5 moving
(two reads before bound 0). **Recorded, never defeated.**

**Q40:** listed in the Q40 inventory (a challenge to the client). The route stays undeclared until the
owner answers Q40.

**Never:** any attempt past the challenge, employer reviews (`opinie`), sign-in.
