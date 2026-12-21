# Board adapter — TECHGHIL, Agence nationale pour l'emploi (`network.techghil.mr`, Mauritania): **13 offers with a deadline today or later, of the 2 500 the page calls «ouvertes» (2026-12-21)**; adapter `techghil.py` (#1808, Q78)

<!-- verified: 2026-12-21 -->

<!-- hosts: network.techghil.mr, techghil.mr -->
<!-- script: techghil.py -->
<!-- countries: MR -->
<!-- terms-read: none-found · https://network.techghil.mr/ · 2026-12-13 -->
<!-- content: measured · **`techghil.py jobs`, 2026-12-21 07:24:43–07:28:54Z, exit 0, under Claude-User: the `x-agent-token` value read from the page's own bundle (20 of its 37 scripts read), then 105 of 105 pages of the agency's proxy, 2 500 distinct (= `meta.total`): 13 emitted («Validée», deadline 2026-12-21 to 2027-11-06), 2 368 past their own deadline, 119 not «Validée», 0 without a deadline, 0 unreadable.** No e-mail and no telephone in the 13 records · 2026-12-21 -->
<!-- witness: the answer's own `meta.total: 2500` (the number the page prints as «N offres sont ouvertes») and `maxPage: 105`, against 2 500 distinct keys read · 2026-12-21 -->
<!-- route: http · 13 · 2026-12-21 -->

## The route: the page's own query (owner, 2026-12-21, Q78: «oui»)

The adapter sends the agency's proxy, `/api/hrflow/jobs/`, the browse query that `/fr/jobs` itself sends, with
the one header the page adds, `x-agent-token`. The owner allowed it on 2026-12-21 (Q78), for this proxy only.

- **The value is read from the page's own bundle on every run**, and it is written nowhere in the repository.
  The adapter reads the scripts `/fr/jobs` names, in the page's order, until it has the one that spells the
  header's name and the one whose tenant configuration (`message:"Tenant configuration",data:{key:<name>`) names
  the literal `<name>="…"`. On 2026-12-21 those were the 18th (configuration) and 20th (header) of 37.
- The configuration served in the page carries the same word. **If the two differ, or either is missing, the run
  exits 6 and the proxy is not asked.** The value is never printed.
- **No HrFlow key** (`has_secret_key: true`; the key is not served), no cookie, no account. `board_keys` come
  from the page's configuration, on every run.
- **Only offers «Validée» with a deadline today or later are emitted.** Every run states that count against the
  «ouvertes» the page shows. The list is sorted by creation, not by deadline, so every page is read (≈ 105
  requests, 2 s apart, about 4 minutes).
- Each record: title, employer, place, wilaya, contract, posts, publication date, deadline, the agency's
  reference and its address (`techghil.mr/offres/show/…`). **The description is counted, never copied**, so no
  contact is carried.

```
techghil.py jobs [--limit N]
```

## Fallback: the tab (owner, 2026-12-10)

If the run stops (the bundle changed, the proxy refuses), the vacancies can still be read in a tab, where the page
sends its own value itself. At most 10 actions; stop at the first sign-in or visible challenge.

**The recipe.** Open `/fr/jobs`; click «Moins d'un mois»; click «Grille»; scroll the list. On 2026-12-10 this
showed 87 offers (3 months: 285; 6 months: 569) of 2 488 «ouvertes».

- **«Ouvertes» is the agency's word.** On 2026-12-21, 2 368 of 2 500 offers were past their own deadline. The
  list does not show the deadline: say that it is to be checked on the offer, and never present the total as open.
- Internships («Stage») are mixed in: count them apart.
- «Déposer mon CV» and «Connexion» are never clicked.

## The host

**What the page does.** `techghil.mr` links its offers to `network.techghil.mr/fr/jobs`, built on HrFlow.ai.
That page reads them from the agency's proxy with board identifiers from its configuration and the header above.
The first full read (2026-12-08 17:29–17:33Z, before any ruling) had found 42 of 2 482 still before their deadline.

**The certificate.** The host sends its leaf twice and no intermediate. `_tls` now supplies
the one the leaf's own AIA names (Sectigo DV R36, chained to Root R46), for this host only,
so the rules are read (`User-Agent: *`, `Allow: /`, `Disallow: /dashboard`).

**The apex, `techghil.mr`**, serves our client Cloudflare's «Attention Required!» captcha
(403, on `/` and `/sitemap.xml`, 2026-12-08). It is never defeated.

## What the terms of use say

Read on 2026-12-13, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page. Nothing was found to quote; this is not a permission.
