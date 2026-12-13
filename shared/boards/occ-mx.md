# Board measurement — OCC Mundial (`www.occ.com.mx`, Mexico): **our client gets Cloudflare's «Just a moment...» (403 ×2), and a real tab shows the challenge too** (2026-12-10): no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.occ.com.mx -->
<!-- script: none -->
<!-- countries: MX -->
<!-- terms-read: personal-use · https://www.occ.com.mx/terminos-condiciones · 2026-12-13 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:22:01 UTC showed a challenge at first look («Un instant…», Cloudflare). It lifted by itself within seconds, which does not make it less visible: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: indeterminate · **our client: `https://www.occ.com.mx/empleos/en-mexico/temporal/` (a list named in search results) 403 ×2 «Just a moment...» (5 611 B, md5 aa8f6867d336 / 897d32085ad0, moving) at 19:52:03 and 19:52:10 UTC; the guard read no rules (`no-rules-403`, an absence of rules under #283). This is the Q40 case (a challenge to the client): no route and no tab until the owner answers Q40 (pilot, 2026-12-09)** · 2026-12-09 -->
<!-- witness: none — no list was served to our client · 2026-12-09 -->

**What it is:** Mexico's largest private job board by its own account (OCC Mundial), with lists by place,
schedule and level under `/empleos/…`, as search results show.

**Measured 2026-12-09, level 5 for Mexico.** A list was read twice and returned the same Cloudflare
interstitial both times, with the md5 moving (two reads before bound 0). **Recorded, never defeated.**

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one. A later dated re-read may differ.

**Never:** any attempt past the challenge, sign-in, the CV.

## What the terms of use say

Read on 2026-12-13, in a tab (the home page answered 403 to our client): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«Términos y condiciones», 46 607 characters, in Spanish. A candidate may «ver el material del Sitio OCC y Aplicación Móvil
solamente para su uso personal y no para uso comercial con fines de lucro». The one clause on automation, in the rules for
employers, forbids «la utilización de medios automatizados para la consulta y/u obtención masiva de currículos de candidatos
registrados en OCC»: it concerns CVs, not adverts. § I on artificial intelligence governs the site's own tools.
**The reading applied:** one person, their own search, the narrowest clause read as written.
