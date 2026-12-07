# Board measurement — Incruit (`job.incruit.com`, Korea): Korea's first online job portal (1998), served behind Cloudflare in **EUC-KR** — **its rules refuse `ClaudeBot` by name (`Disallow: /`) and leave `*` open, so `Claude-User` is open** (a named refusal of ClaudeBot does not bind Claude-User); a job sitemap declared on `lab.incruit.com`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: job.incruit.com -->
<!-- script: none -->
<!-- countries: KR -->
<!-- content: measured · **`/` 200 ×2 (93 775 B, md5 ef56c40d25ac / 282cf5b56839), `server: cloudflare`, no challenge; the body is EUC-KR (the title decodes as mojibake under UTF-8 — a decoder must honour the declared charset). Rules 7 585 B: `ClaudeBot` `Disallow: /`, `Claude-SearchBot` refused common paths, `Claude-User` not named, `*` open on `/` — `identity()` speaks as `claude-user`; `Sitemap: https://lab.incruit.com/sitemaps/job/sitemap.xml`** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('job.incruit.com', '/')   open, certain (ClaudeBot refused by name, Claude-User not)
GET https://job.incruit.com/              200 ×2 (EUC-KR)
```
