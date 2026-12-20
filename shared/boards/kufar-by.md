# Board measurement — Kufar (`www.kufar.by`, Belarus, a classifieds site with a vacancy section): **`/` answers 403 «access restricted from your location» on 2026-12-20; one request, nothing probed; terms and list unread**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.kufar.by -->
<!-- script: none -->
<!-- countries: BY -->
<!-- terms-read: unreadable · https://www.kufar.by/ · 2026-12-20 -->
<!-- content: indeterminate · **`/` answers HTTP 403 (1 145 B, 11:31:01Z) with «Kufar — Доступ ограничен. Вы вошли из локации, где доступ к сайту ограничен»: a block by the visitor's location. The rules (200, 1 380 B, 11:30:54Z) allow `/` for `*`; the terms and the vacancy section were not read** · 2026-12-20 -->
<!-- witness: none — nothing read · 2026-12-20 -->
<!-- route: none · a geographic block on `/`; one 403, not probed · 2026-12-20 -->

## What was read

**Found by the coverage pass over Belarus** (2 adapters; pilot, 2026-12-20). An ETF report on Belarusian job portals
(2019–2020) classes Kufar as a vacancy aggregator. The host was read from that report, not composed. Measured by `code`
with the declared client, `hote-libre.py` first, `bin/fetch-body.py`. Issue #2567.

```
GET https://www.kufar.by/robots.txt   200, 1 380 B (11:30:54Z)
GET https://www.kufar.by/             403, 1 145 B (11:31:01Z) — «Доступ ограничен. Вы вошли из локации, где доступ к сайту ограничен»
```

- **The rules.** `*` gets `Allow: /` and refuses, among others, `*?cursor=*`, `*&cursor=*`, `*query=*`, `*?size=*`,
  `*&sort=*`, `/account/`, `/user/` and `/login/`. `facebookexternalhit` and `Facebot` are refused everything. Neither
  Claude-User nor ClaudeBot is named.
- **The block.** The page names the visitor's **location**, not the client. It is not a challenge, and a browser tab
  would leave from the same place, so it would change nothing. One 403 was received; it was not fingerprinted twice
  (that would be probing an indeterminate).

**Not established.** Whether the site answers from Belarus or from other locations, and what its terms say.

**What would lift it:** `/` answering 200 from where the plugin runs. Then the terms from `/`, then the vacancy section
as the page links it. **Paging by `cursor=` is refused by the rules, and that intention binds**: an adapter would read
the first pages it is given, not walk a cursor.
