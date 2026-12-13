# Board measurement — SEPE, ofertas de emprego (`sepe.gov.ao/emprego`, Angola): the government's public portal, «Consulte livremente»; the list is a Next.js Server Action, so the route is a tab (#1997)

<!-- verified: 2026-12-09 -->

<!-- hosts: sepe.gov.ao -->
<!-- script: none -->
<!-- route: browser · 138 · 2026-12-09 -->
<!-- countries: AO -->
<!-- terms-read: none-found · https://sepe.gov.ao/ · 2026-12-13 -->
<!-- content: measured · **one tab, 2026-12-09 16:14–16:16 UTC: `/emprego` rendered with no challenge, no sign-in request and no interstitial, «148 ofertas abertas», «A mostrar 1–5 de 148»; the site's own pager walked to «A mostrar 146–148 de 148», «Página seguinte» disabled at the end — 138 distinct `/emprego/<id>` read out of the 148 the page states, the gap of 10 NOT explained** · 2026-12-09 -->
<!-- witness: the board's own «148 ofertas abertas» and «A mostrar N–M de 148» · 2026-12-09 -->

**What it is:** SEPE, the Angolan government's electronic public-services portal, named in search
results as the official portal for public-sector vacancies. Its `/emprego` page lists job offers and
public competitions (concursos públicos de ingresso), e.g. Ministry of Health posts in Luanda with
their number of places, education level and application deadline. The page says: «Consulte
livremente — só precisa de iniciar sessão para se candidatar.» Filters: Estado «Abertas (148)» /
«Encerradas (802)», and Província.

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path in a separate step, and no rules group applies. `/` returned 200, 56 986 B, at 16:10:57Z,
and `/emprego` returned 200, 30 466 B, at 16:11:05Z. Neither had a challenge. The served HTML of
`/emprego` shows «A carregar ofertas de emprego…»: the list is not in it.

**Why it is not a script.** The 16 chunks of `/emprego` were read in read-only mode with the guard
taken, and nothing was sent. The list component calls

`let l=(0,r.createServerReference)("40d79ae78890d3f7261fa975452acc4213fb896426",r.callServer,…,"searchOfertas")`

as `l({status, limit, facets:[…]})`. This is a Next.js **Server Action**. Replaying it means a POST
carrying the `Next-Action` header with a hash taken from the bundle, inside the library's internal
RSC protocol. That is the stop rule of 08.12 (a header taken from the bundle), and the class of
`lavoroperte-it.md` (#1936). No other address exists: the root only links `/emprego`, and each
`/emprego/<id>` is reachable only through the ids the list supplies.

**The tab route (recipe validated by the pilot, 2026-12-09):**
1. One real tab. `navigate` to `https://sepe.gov.ao/emprego`, and nothing else. The list renders
   without a click (bound 0): «148 ofertas abertas», 5 offers a page, a pager 1…30.
2. Filter «Abertas» only. It is the default, so it is not clicked. **«Encerradas» is never read.**
3. The first «Seguinte» was a **real click**. The element reference then went stale at each render,
   so the next 28 were triggered by **`click()` on the site's own «Página seguinte» button**, in the
   same tab. Between two clicks: a 1.5 s pause, and a wait for «A mostrar N–M» to change. It is the
   site's own handler, and nothing is sent off the site.
4. Stop at the first challenge or sign-in request (none was met), or when «Página seguinte» is
   disabled (met at «146–148 de 148»).
5. **Never click an offer.** No offer link carries `target` (0 seen), and none was opened.

**Count:** 138 distinct ids `/emprego/<id>`. That is 5 on page 1 (1037–1041), then 133 over pages
2–30 (ids 1–1036). **The page states 148. The 10 missing are NOT explained.** Possible causes,
neither of them established: the order shifting during the walk, or a page read before its render
completed.

**Never:** sign-in, «Criar conta», an application, an offer's own page, the closed offers.

## What the terms of use say

Read on 2026-12-13: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page (it links a privacy policy only). Nothing was found to quote; this is not a permission.
