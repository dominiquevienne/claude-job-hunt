# Board measurement — Werkzoeken.nl (`www.werkzoeken.nl`, Netherlands): **Cloudflare blocks our client (403 ×2) and shows a challenge to the tab, on 2026-12-09 and again on 2026-12-10**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.werkzoeken.nl -->
<!-- script: none -->
<!-- countries: NL -->
<!-- terms-read: unreadable · https://www.werkzoeken.nl/ · 2026-12-26 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:23:15 UTC showed a challenge at first look («Un instant…», Cloudflare): stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://www.werkzoeken.nl/vacatures-voor/` (named in search results) 403 ×2, 5 238 B, md5 247de95a2040 / 6c2b4f2c7aa7 (moving), at 20:14:42 and 20:15:29 UTC, «Attention Required! | Cloudflare» with «you have been blocked»; the guard read no rules (`no-rules-403`, an absence of rules under #283). ONE tab `navigate` (bound 0): «Un instant…», «Vérification de sécurité en cours» — a challenge. This is the Q40 case: no route until the owner answers Q40** · 2026-12-09 -->
<!-- witness: none — no list was served · 2026-12-09 -->

**What it is:** a Dutch job board with lists by occupation (`/vacatures-voor/`), as search results show.

**Measured 2026-12-09, level 5 for the Netherlands.** See `content:`. **Recorded, never defeated.**

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one. A later dated re-read may differ.

**Never:** any attempt past the challenge, sign-in, the CV.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: a browser tab showed a Cloudflare challenge («Un instant…») on the home page, and our client got 403 on `robots.txt` and the home page; stopped there without clicking. Not read is not forbidden.

**Second attempt, 2026-12-26** (`bin/fetch-body.py`, Claude-User, hote-libre 0, #2273): the root answered HTTP 403, a Cloudflare block page («Sorry, you have been blocked. You are unable to access werkzoeken.nl»), 08:50:21Z — a block served to our client, not a challenge. The terms are still unread, so the card says `unreadable`. It ships no script, so nothing is withdrawn.
