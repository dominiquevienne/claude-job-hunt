# Board measurement — Ethiojobs (`ethiojobs.net`, Ethiopia): a national job board — `/jobs` server-rendered (Next.js), «total 1458» over 122 pages of 12, pager `?page=N` written by the page; adapter to build (#1980)

<!-- verified: 2026-12-09 -->

<!-- hosts: ethiojobs.net -->
<!-- script: none -->
<!-- countries: ET -->
<!-- content: measured · **`/jobs` (200, 431 418 B, 2026-12-09 15:45:42 UTC, Claude-User, no challenge marker): 12 adverts `/job/<id>-<slug>`, pager `/jobs?page=2 … 122`; its `__NEXT_DATA__` states `meta.total` 1458, `last_page` 122, `per_page` 12; guard `*` for Claude-User (ClaudeBot has its own group, also open)** · 2026-12-09 -->
<!-- witness: the board's own `meta.total` (1458) · 2026-12-09 -->

**Not Ezega:** `ezega.md` covers Ezega's «EthioJobs» pages. This is `ethiojobs.net`, a separate host.

**The route:** `/jobs?page=N` as the page writes it, read as HTML or from that page's own
`__NEXT_DATA__`. `pageProps` also carries a `token` (399 characters). **It is never read or sent**,
and no API call is made with it.
