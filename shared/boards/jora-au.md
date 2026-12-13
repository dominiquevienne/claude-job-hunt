# Board measurement — Jora Australia (`au.jora.com`): a national board — **its rules let some forty named crawlers in and write `User-agent: * / Disallow: /`**; we fall in `*`, so it is closed in writing to every route

<!-- verified: 2026-12-08 -->

<!-- hosts: au.jora.com -->
<!-- script: none -->
<!-- countries: AU -->
<!-- route: none · refus ECRIT au groupe `*`, ou nous tombons (le fichier nomme `anthropic-ai` dans un groupe de moteurs, pas `Claude-User`) : `Disallow: /` (1 476 B, `state: read`, `certain: True`, HTTP 200, md5 a641232e8b30, lu le 2026-12-08T22:27:55Z) ; borne 1, donc ferme a toutes les voies · `override_robots` disponible · reversible le jour ou le fichier change -->
<!-- content: indeterminate · 1 host, no list read: nothing beyond `/robots.txt` (1 476 B) was requested, since it refuses `/` to `*` · 2026-12-08 -->
<!-- witness: none — the rules close the host before any list could be read · 2026-12-08 -->

**Measured 2026-12-08 22:27:55 UTC, third board tried for Australia; issue #1846.** The
named group (Googlebot, Bingbot, `anthropic-ai`, GPTBot and others) is allowed everything
but the ad and search pages; `*` gets `Disallow: /`. The file sets no `Crawl-delay`. Nothing is declared closed by us.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: its `robots.txt` is `User-agent: * / Disallow: /`, which binds every route, a tab included. Not read is not forbidden.
