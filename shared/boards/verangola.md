# Board measurement — VerAngola Empregos (`empregos.verangola.net`, Angola): **our client gets Cloudflare's «Just a moment...» (403 ×2), and a real tab shows the challenge too** (2026-12-10): no route

<!-- verified: 2026-12-10 -->

<!-- hosts: empregos.verangola.net -->
<!-- script: none -->
<!-- countries: AO -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:22:38 UTC showed a challenge at first look («Un instant…», Cloudflare). It lifted by itself within seconds, which does not make it less visible: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://empregos.verangola.net/` 403 ×2 «Just a moment...» (5 494 / 5 496 B, md5 f6ca605c9617 / b35cdbe8bbd0, moving) at 19:23:50 and 19:23:57 UTC. The rules WERE read (`robots.txt` 200, 2 676 B, Cloudflare's managed file): `*` allows our paths (guard: `*`, allowed, certain); a named `ClaudeBot` group says `Disallow: /`, which does not bind Claude-User (07.09). The refusal is at the transport: the Q40 case (a challenge to the client), so no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** the job section of the Angolan news site Ver Angola, named in a 2026 guide to Angolan
job sites (reclameaqui.ao, read through search results on 2026-12-09). Search results show its advert
paths as `/<category>/<slug>_i<n>`, with dates from 2021 to 2024 in their snippets. **Whether it is
still live is not measured**: no list was served.

**Measured 2026-12-09, level 5 for Angola.** The root was read twice and returned the same Cloudflare
interstitial both times, with the md5 moving (two reads before bound 0). **Recorded, never defeated.**

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one. A later dated re-read may differ.

**Never:** any attempt past the challenge, sign-in, the CV.
