# Board measurement — CareerJunction (`www.careerjunction.co.za`, South Africa): a national job board — `/jobs/results` server-rendered, 25 adverts a page, pager `?page=N` written by the page; no challenge; adapter to build (#1976)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.careerjunction.co.za -->
<!-- script: none -->
<!-- countries: ZA -->
<!-- content: measured · **`/jobs/results` (200, 182 877 B, 2026-12-09 15:36:21 UTC, Claude-User, no challenge marker): 25 adverts `/<slug>-job-<id>.aspx`, pager `?page=2…5 … 22`; no stated total found; `*` group allows root and list, ClaudeBot under `*` too** · 2026-12-09 -->
<!-- witness: none — no total stated; the pager's last page × 25 is a bound, not a count · 2026-12-09 -->

**The route:** the root's search form posts to `jobs/results`. That list is server-rendered and
writes its own pager. The adverts are `.aspx` pages ending in `-job-<id>`.

**Also measured for ZA the same day:**
- `www.pnet.co.za`: the root is 200, but a category list (`/jobs/accounting_auditing`) answers a
  1 865-byte «Challenge Validation» page that reloads itself. That is a challenge to the client, the
  Q40 class, so no route.
- `www.careers24.com`: 403 «Attention Required! | Cloudflare» on `/`.
