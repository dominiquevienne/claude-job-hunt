# Board measurement — Catho (`www.catho.com.br`, Brazil): the rules permit our path, and the host answers 403 to our client on every path, the root included

<!-- verified: 2026-12-08 -->

<!-- hosts: www.catho.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- content: indeterminate · refused at the transport, not by the rules — `robots.txt` read (200, 1 325 B, 21:06:25Z): `*` permits `/vagas/…` and refuses `/buscar/vagas/` among 30 paths; a named group lets GPTBot, ChatGPT-User, Claude-Web, anthropic-ai, Googlebot… `Allow: /`. Then **403, 118 B, `server: nginx`, md5 `bad2e8579dcdb79399aac2064216a37d`** on `/vagas/recepcionista/` twice (21:07:51Z, 21:08:14Z) and on `/` (21:08:17Z): the same body to the byte · 2026-12-08 -->
<!-- witness: none read — no page came past the refusal · 2026-12-08 -->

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
- **No adapter yet:** a browser-route adapter would read only what an anonymous visitor sees.
  Whether each advert states a deadline has not been read.
