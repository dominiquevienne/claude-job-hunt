# Board measurement — TECHGHIL, Agence nationale pour l'emploi (`network.techghil.mr`, Mauritania): **87 offers of less than a month read in a real tab on 2026-12-10**; the 2 488 «ouvertes» it states are mostly past their deadline, so the date filter is part of the route

<!-- verified: 2026-12-10 -->

<!-- hosts: network.techghil.mr, techghil.mr -->
<!-- script: none -->
<!-- countries: MR -->
<!-- terms-read: none-found · https://network.techghil.mr/ · 2026-12-13 -->
<!-- content: measured · **a real tab, 2026-12-10 07:45:53 then about 07:47 UTC: `/fr/jobs` states 2 488 offers «ouvertes»; its own filter «Moins d'un mois» reduces them to 87 (3 months: 285; 6 months: 569), and the «Grille» view lists them with title, city, age, contract, employer and level.** No sign-in, no challenge. The one full read of 2026-12-08 had found 42 of 2 482 still before their deadline · 2026-12-10 -->
<!-- content: indeterminate · **2 482 «ouvertes» stated, 42 with a deadline today or later on 2026-12-08** — one read of the proxy at 17:29:48–17:33:17Z (104/104 pages, 2 482 distinct: 2 321 past their own deadline, 119 not «Validée»). The route sends the page's `x-agent-token` header; that class («a header or key the page itself sends») is with the owner, so no adapter ships and the proxy is not called again until he decides · 2026-12-08 -->
<!-- witness: the page states «2488», then «87 offres sont ouvertes» under the filter · 2026-12-10 -->
<!-- route: browser · 87 · 2026-12-10 -->
<!-- witness-before: the proxy's own `meta.total: 2482` and `maxPage: 104`, read once, before the ruling · 2026-12-08 -->

## The tab of 2026-12-10: the route

The owner decided on 2026-12-10: **read it in Chrome**. The page sends its own value itself; our client never sends it, and it is
not extracted from the tab, printed or stored. No script. At most 10 actions, stop at the first sign-in or visible challenge.

**The recipe.** Open `/fr/jobs`; click «Moins d'un mois»; click «Grille»; scroll the list.

- **«Ouvertes» is the agency's word.** On 2026-12-08, 2 321 of 2 482 offers were past their own deadline. The list does not show
  the deadline: say that it is to be checked on the offer, and never present the 2 488 as open.
- Internships («Stage») are mixed in: count them apart.
- «Déposer mon CV» and «Connexion» are never clicked.

## Before the decision (2026-12-07 and 2026-12-08)

**What the page does.** `techghil.mr` links its offers to `network.techghil.mr/fr/jobs`,
built on HrFlow.ai. That page reads them from the agency's proxy, `/api/hrflow/jobs/`, with
board identifiers from its configuration and one header, `x-agent-token`, whose value is a
literal in the page's bundle. The HrFlow key itself is not served
(`has_secret_key: true`).

**Why nothing ships.** Sending a header the page takes from its own bundle belongs to the
class the pilot has put to the owner (2026-12-08). The adapter written and measured that day
stays off the repository: the decision of 2026-12-10 is the tab.

**The certificate.** The host sends its leaf twice and no intermediate. `_tls` now supplies
the one the leaf's own AIA names (Sectigo DV R36, chained to Root R46), for this host only,
so the rules are read (`User-Agent: *`, `Allow: /`, `Disallow: /dashboard`).

**The apex, `techghil.mr`**, serves our client Cloudflare's «Attention Required!» captcha
(403, on `/` and `/sitemap.xml`, 2026-12-08). It is never defeated.

## What the terms of use say

Read on 2026-12-13, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page. Nothing was found to quote; this is not a permission.
