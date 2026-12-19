# Board measurement — GoWork (`www.gowork.pl`, Poland): **our client gets Cloudflare's «Just a moment...» (403 ×2), and a real tab shows the challenge too** (2026-12-10): no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.gowork.pl -->
<!-- script: none -->
<!-- countries: PL -->
<!-- terms-read: unreadable · https://www.gowork.pl/ · 2026-12-19 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:22:06 UTC showed a challenge at first look («Un instant…», Cloudflare). It was still there 4 s later: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://www.gowork.pl/` 403 ×2 «Just a moment...» (5 483 / 5 482 B, md5 57287c2f3991 / 00bb22c808f3, moving) at 18:42:57 UTC; the guard read no rules (`no-rules-403`, an absence of rules under #283). This is the Q40 case (a challenge to the client): no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** a general Polish job board with employer reviews, named in the government's «seeking
employment» page among the general portals (gov.pl, read through search results on 2026-12-09).

**Measured 2026-12-09, level 5 for Poland.** The rules file itself answered 403, so no rules were read.
The root was read twice and returned the same Cloudflare interstitial both times, with the md5 moving
(two reads before bound 0). **Recorded, never defeated.**

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one. A later dated re-read may differ.

**Never:** any attempt past the challenge, employer reviews (`opinie`), sign-in.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: a browser tab showed a Cloudflare challenge («Un instant…») on the home page, and our client got 403 on `robots.txt` and the home page; stopped there without clicking. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

One attempt by `code-europe`, `hote-libre` first, never asked again. The root answered **403** to our client (09:43:40Z, not kept), and a tab showed Cloudflare's «Vérification de sécurité en cours» (403, 09:49:06Z): a visible challenge, so nothing was clicked. Not asked again. Not read is not forbidden, and nothing is declared closed.
