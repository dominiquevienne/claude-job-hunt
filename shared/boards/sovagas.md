# Board adapter — Sovagas (`sovagas.co.mz`, Mozambique): the adverts of its own job sitemaps, read one by one — shipped as `vagasmz.py --host sovagas` (#1921), **98 open of 110 read (2026-12-09)**; its rules refuse ClaudeBot by name, not Claude-User

<!-- verified: 2026-12-09 -->

<!-- hosts: sovagas.co.mz -->
<!-- script: vagasmz.py -->
<!-- countries: MZ -->
<!-- terms-read: personal-use · https://sovagas.co.mz/termos-de-uso/ · 2026-12-10 -->
<!-- content: measured · **98 open adverts emitted of 110 modified in 60 days and read, 12 past their closing date and not emitted, 3 with no closing date anywhere (emitted, `closes: None`), 0 unreadable** — `vagasmz.py jobs --host sovagas`, 2026-12-09 10:10:16–10:14:02Z; `validThrough` is a day EARLIER than the page's «Prazo» on 48 of 92 adverts carrying both, and the earlier is used · 2026-12-09 -->
<!-- witness: none — the site states no total · 2026-12-09 -->

**Found 2026-12-09** by a web search for Mozambique's public employment service. It wasn't on
the Mozambique page and no issue named it.

**Rules, 2026-12-09 09:51:43Z:** a «Bot Traffic Shield v2.0.1» file.
- It whitelists the search engines. Then, under «# Blocked AI Crawlers & Scrapers», it writes
  `Disallow: /` for GPTBot, ChatGPT-User, ClaudeBot, anthropic-ai, Claude-Web,
  Google-Extended and PerplexityBot.
- **It does not name `Claude-User`, and its `*` group is open.** Under the owner's ruling of
  07.09.2026, a refusal naming ClaudeBot does not bind Claude-User, and the intent of a
  `Disallow` is honoured on paths, never on tokens. `_robots.allowed` is open and certain.
- The refusal is quoted in #1921 so that the owner sees what the site wrote.
- The `resume-sitemap.xml` it declares (candidates' CVs) is never read.

## Shipped 2026-12-09 — `vagasmz.py --host sovagas` (#1921)

- **Candidates:** WordPress with WP Job Manager. `sitemap_index.xml` declares 9
  `job_listing-sitemap*.xml` back to 2023. As on emprego.co.mz, the window bounds what is
  read.
- **The closing date is the earliest that is written:**
  - The JobPosting's `validThrough` and the page's «Prazo dezembro 15, 2026» both exist on 92
    adverts: they agree on 44, and `validThrough` is one day earlier on 48. The earlier is
    used, and both are carried.
  - With neither, a «prazo / até / validade … D de <mês> de AAAA» written in the text is read
    (`closes_in_text`). On the first run an advert with neither date said «Prazo para o envio
    das candidaturas: 27 de Outubro de 2026» and was emitted. It is no longer emitted.
  - «no prazo de 30 dias» counted from a publication date is not a calendar date and is not
    computed. That advert and two internships with no date anywhere are emitted with
    `closes: None`, and the run counts them.
- **Live, 10:10:16–10:14:02Z:** 110 read, **98 emitted**, 12 expired, 3 undated, 0
  unreadable, exit 0. Title, employer and place filled on every row.

No advert body is carried, so no contact is carried.
