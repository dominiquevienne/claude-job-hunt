# Board measurement — OCC Mundial (`www.occ.com.mx`, Mexico): **our client gets Cloudflare's «Just a moment...» (403 ×2)**; Q40 class, so no route while Q40 is open

<!-- verified: 2026-12-09 -->

<!-- hosts: www.occ.com.mx -->
<!-- script: none -->
<!-- countries: MX -->
<!-- content: indeterminate · **our client: `https://www.occ.com.mx/empleos/en-mexico/temporal/` (a list named in search results) 403 ×2 «Just a moment...» (5 611 B, md5 aa8f6867d336 / 897d32085ad0, moving) at 19:52:03 and 19:52:10 UTC; the guard read no rules (`no-rules-403`, an absence of rules under #283). This is the Q40 case (a challenge to the client): no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** Mexico's largest private job board by its own account (OCC Mundial), with lists by place,
schedule and level under `/empleos/…`, as search results show.

**Measured 2026-12-09, level 5 for Mexico.** A list was read twice and returned the same Cloudflare
interstitial both times, with the md5 moving (two reads before bound 0). **Recorded, never defeated.**

**Q40:** listed in the Q40 inventory (a challenge to the client). The route stays undeclared until the
owner answers Q40.

**Never:** any attempt past the challenge, sign-in, the CV.
