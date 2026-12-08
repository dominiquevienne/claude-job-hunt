# Board measurement — TECHGHIL, Agence nationale pour l'emploi (`network.techghil.mr`, Mauritania): the job page reads its offers from the agency's own proxy with a header taken from its bundle — the route needs the page's token, decision pending (#1808)

<!-- verified: 2026-12-08 -->

<!-- hosts: network.techghil.mr, techghil.mr -->
<!-- script: none -->
<!-- countries: MR -->
<!-- content: indeterminate · **2 482 «ouvertes» stated, 42 with a deadline today or later on 2026-12-08** — one read of the proxy at 17:29:48–17:33:17Z (104/104 pages, 2 482 distinct: 2 321 past their own deadline, 119 not «Validée»). The route sends the page's `x-agent-token` header; that class («a header or key the page itself sends») is with the owner, so no adapter ships and the proxy is not called again until he decides · 2026-12-08 -->
<!-- witness: the proxy's own `meta.total: 2482` and `maxPage: 104`, read once, before the ruling · 2026-12-08 -->

**What the page does.** `techghil.mr` links its offers to `network.techghil.mr/fr/jobs`,
built on HrFlow.ai. That page reads them from the agency's proxy, `/api/hrflow/jobs/`, with
board identifiers from its configuration and one header, `x-agent-token`, whose value is a
literal in the page's bundle. The HrFlow key itself is not served
(`has_secret_key: true`).

**Why nothing ships.** Sending a header the page takes from its own bundle belongs to the
class the pilot has put to the owner (2026-12-08). The adapter written and measured that day
is kept off the repository, on a local branch, until he decides.

**The certificate.** The host sends its leaf twice and no intermediate. `_tls` now supplies
the one the leaf's own AIA names (Sectigo DV R36, chained to Root R46), for this host only,
so the rules are read (`User-Agent: *`, `Allow: /`, `Disallow: /dashboard`).

**The apex, `techghil.mr`**, serves our client Cloudflare's «Attention Required!» captcha
(403, on `/` and `/sitemap.xml`, 2026-12-08). It is never defeated.
