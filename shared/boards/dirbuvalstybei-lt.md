# Board measurement — Dirbu valstybei (`dirbuvalstybei.vva.lt`, Lithuania): the State's job portal, civil service competitions and contract posts — **Cloudflare challenges our client; a tab, with no challenge, shows 253 adverts on 2026-12-21**

<!-- verified: 2026-12-21 -->

<!-- hosts: dirbuvalstybei.vva.lt -->
<!-- script: none -->
<!-- route: browser · 253 · 2026-12-21 -->
<!-- countries: LT -->
<!-- terms-read: none-found · https://dirbuvalstybei.vva.lt/privacy-policy · 2026-12-21 -->
<!-- content: measured · **one tab, 2026-12-21 04:00–04:03Z, no challenge shown: the list states «Darbo skelbimų skaičius: 253» and shows 12 adverts at first, each with title, institution, type, place, pay range, closing day («Skelbimas galioja iki») and number, at `/job/ds/<number>`; the page calls `/api/search`** · 2026-12-21 -->
<!-- witness: «2026-12-21 Darbo skelbimų skaičius: 253», the portal's own count · 2026-12-21 -->

**What it is:** «Dirbu valstybei», the job portal of the Public Management Agency (Viešojo valdymo agentūra). It carries the civil service competitions and the jobs on employment contracts in State and municipal bodies. The former civil service portal, `portalas.vtd.lt`, redirects here. Added by issue #2657, during the pilot's national pass of 2026-12-21.

**Rules:** none read. On 2026-12-21, `/robots.txt` answered our client 403 with a Cloudflare challenge («Just a moment...»), both here (04:00:02Z) and on `portalas.vtd.lt` (03:59:39Z). A missed reading counts as no rules, `certain: False` (#283). The challenge is served to our client, so the route is a tab (owner, Q40). No `Crawl-delay` could be read.

**Terms:** none found. `/privacy-policy` holds only the cookie notice. No terms of use are linked from the list or the footer.

**In a tab:** the list starts at `/`; each advert is at `/job/ds/<number>`. Applications go through `kandidatuok.dirbuvalstybei.lt`, which needs an account and is never opened.

**No script:** our client is challenged on every path tried. An adapter (the page's own `/api/search`) waits until that changes.
