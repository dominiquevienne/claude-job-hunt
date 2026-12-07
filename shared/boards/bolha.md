# Board measurement — Bolha (`www.bolha.com`, Slovenia): the national classifieds site, whose employment category `/zaposlitve` is served and **states «1675 oglasov»**; the rules NAME `Claude-User` in a group that refuses only browsing, contact and comparison paths; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.bolha.com, bolha.com -->
<!-- script: none -->
<!-- countries: SI -->
<!-- content: measured · **`/` 200 ×2 (118 023 / 118 439 B, md5 8cddcb538277 / ce7da3ff9d66), nginx, «Oglasnik bolha.com», a Nuxt front whose menu names «Zaposlitev» at `/zaposlitve`; `/zaposlitve` 200 ×2 (214 512 B, md5 55d3c9e5926e / 32535ee35db1), «Zaposlitve», pager «1 2 3 4 5 6 7-12 Naslednja» and **«1675 oglasov»**, no `JobPosting`. The rules NAME `Claude-User` in a group (with ChatGPT-User, Perplexity-User and others) that refuses image sizes and `/*ctl=browse_ads`, `/*ctl=contact`, `/*ctl=seller_contact`, `/compare-ads`, `/contact-us` — `/zaposlitve` is open to us, certain; `ClaudeBot` and `anthropic-ai` are named in another group; `Sitemap: https://www.bolha.com/sitemap-index.xml`** · 2026-12-07 -->
<!-- witness: the category states «1675 oglasov» · 2026-12-07 -->
**Found on the Slovenia page itself — a host it named that the #1384 search
had not measured — measured 2026-12-07 06:04–06:05 UTC by the declared client,
the guard on the exact path first, `bin/fetch-body.py`, two reads.** *A
measurement, not an adapter.*

```
_robots.allowed('www.bolha.com', '/zaposlitve')   open, certain (the claude-user group)
GET https://www.bolha.com/              200 ×2
GET https://www.bolha.com/zaposlitve    200 ×2 — «1675 oglasov»
```

*A refusal that names us is a decision about us*: the contact paths it closes
are paths an adapter never needs.
