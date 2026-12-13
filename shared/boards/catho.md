# Board measurement — Catho (`www.catho.com.br`, Brazil): the rules permit our path, and the host answers 403 to our client on every path, the root included

<!-- verified: 2026-12-09 -->

<!-- hosts: www.catho.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: forbids-automation · https://www.catho.com.br/pagamento-candidato/termos-de-uso/ · 2026-12-13 -->
<!-- terms: forbids-automation · § 4.1 (vi): robots, crawlers, scraping · 2026-12-13 -->
<!-- content: measured · **re-measured 2026-12-09 (level 5, pilot's order, bound 0): `fetch-body.py` on `/vagas/` 403, 118 B, md5 bad2e8579dcd, `server: nginx`, twice (19:04:14Z, 19:05:46Z); then ONE tab `navigate` on `/vagas/`, no interstitial: «1.434.381 resultados», 20 advert links `/vagas/<slug>/<id>`, a pager `/vagas/?page=N` written by the page up to 10006, and «Cadastre-se agora para visualizar todas» (the anonymous share, as on 2026-12-08). The guard allows `/vagas/?page=2` and the advert paths under `*`. The identical 118 B body on Empleate is the stock nginx 403 page, NOT a shared provider: Empleate answers `server: awselb/2.0`, and the same md5 is also recorded on `rabota-md` — an observation; any group link between the two boards is not verified** · 2026-12-09 -->
<!-- content: indeterminate · refused at the transport, not by the rules — `robots.txt` read (200, 1 325 B, 21:06:25Z): `*` permits `/vagas/…` and refuses `/buscar/vagas/` among 30 paths; a named group lets GPTBot, ChatGPT-User, Claude-Web, anthropic-ai, Googlebot… `Allow: /`. Then **403, 118 B, `server: nginx`, md5 `bad2e8579dcdb79399aac2064216a37d`** on `/vagas/recepcionista/` twice (21:07:51Z, 21:08:14Z) and on `/` (21:08:17Z): the same body to the byte · 2026-12-08 -->
<!-- witness: none read — the «6.209 resultados» the tab DISPLAYS is not read whole and is not a denominator (pilot, 2026-12-08) · 2026-12-08 -->
<!-- route: browser · 20 · 2026-12-08 -->

**The route, as measured (2026-12-08):** the ANONYMOUS share only: 20 cards read on page 1 of `/vagas/recepcionista/` in the tab (21:41–21:42Z), no interstitial; the page shows «Muito mais vagas!» / «Cadastre-se agora para visualizar todas as oportunidades e se candidatar.» and its pager stops at page 142. No login, ever.

**The refusal is at the transport, not in the rules.** The rules permit `/vagas/…` to
everyone, and name AI clients only to allow them. The refusal is one 118-byte nginx body,
identical on three requests and two paths.

**Not done:**
- **Bound 0 is unsettled:** whether this 403 targets our client or everyone. No other client
  was tried.
- **Browser route, measured 2026-12-08 21:19–21:21Z** (pilot's order: bound 0, stop at any interstitial).
  `/vagas/recepcionista/` in the tab: **no interstitial**, the document answers 200 and is
  rendered server-side, so the 403 targets our HTTP client, not every visitor. The page states
  **6 209 results**. A banner reads «Muito mais vagas! Cadastre-se agora para visualizar todas as
  oportunidades»: **part of the list is reserved for registered users.** The tab also posts to
  `api-collector.catho.com.br/offer/search` and `/offer/detail`, which looks like analytics. Not
  sent by us.
- **Second reading, 21:41–21:42Z (pilot's order: a `route: browser` card, no adapter):** page 1
  holds **20 cards** (ids 39554158 … 39606958), each with a title, an employer (or «Empresa
  Confidencial»), a city, a number of posts and a salary, and **a publication date («Publicada
  Hoje», «Atualizada Ontem»), never a deadline**. The pager runs to **page 142**, about 2 840 cards
  at 20 a page against the 6 209 displayed: that fits the banner, verbatim «Muito mais vagas!
  Cadastre-se agora para visualizar todas as oportunidades e se candidatar.»
- **What this card declares:** only the anonymous share is read. 6 209 is displayed, not read,
  and is no denominator. **No login, ever.** No adapter.

## Refused in writing by the publisher

The publisher refuses automated access in its «Termos e Condições de Uso», § 4.1 (vi):

> «utilizar dispositivos, softwares, scripts, ou qualquer outro mecanismo de mineração de dados na Plataforma Catho, como robot, crawler, data mining, data scraping, além de outro aqui não tipificado que atue de modo similar»

In English: using devices, software, scripts or any other data-mining mechanism on the Catho platform, such as a robot, crawler, data mining or data scraping.

<https://www.catho.com.br/pagamento-candidato/termos-de-uso/>, read 2026-12-13 in a tab. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.catho.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).
