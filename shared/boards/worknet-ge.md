# Board measurement — Worknet (`worknet.gov.ge`, Georgia): the labour-market information system of the State Employment Support Agency — **rules read (Cloudflare's managed file: `*` allowed, ClaudeBot refused by name), the site itself timed out on two reads**; no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: worknet.gov.ge, worknet.moh.gov.ge -->
<!-- script: none -->
<!-- countries: GE -->
<!-- terms-read: unreadable · https://worknet.gov.ge/ · 2026-12-26 -->
<!-- content: indeterminate · **`/robots.txt` read (200, 2 676 B, 2026-12-09 08:19:29 UTC): Cloudflare's managed file — `*` `Allow: /` with `Content-Signal: search=yes,ai-train=no,use=reference`, ~30 AI crawlers refused `/` by name (`ClaudeBot`, `anthropic-ai`, `Claude-Web` among them, `Claude-User` not named), so `*` governs this project: `allowed("worknet.gov.ge", "/")` allowed, certain. `/` timed out twice — attempts recorded 08:21:58 and 08:24:38 UTC (`URLError: timed out`)** — no page read · 2026-12-09 -->
<!-- witness: none — no page read · 2026-12-09 -->

**Measured 2026-12-09 for Georgia's level 3; issue #1898.** The host is the one Georgian
employment law names for the labour-market information system (`www.worknet.gov.ge`, in the
FAO copy of the law); a 2025 pilot of the job-seeker portal is reported by the Ministry's
annual report (press: SOVA, bm.ge). Another address, `worknet.moh.gov.ge`, appears only on a
recruitment firm's page and was not asked on 2026-12-09; the Georgia page had measured it on
2026-09-02 as the target of a 301 from `worknet.gov.ge`, itself silent — one service, two
hosts, one card.

**What stays open:** re-measure at a later slot. If `/` answers, read where the vacancy list
gets its data and confront that address with the rules before any route.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the home page timed out to our client and did not load in a tab. Not read is not forbidden.

**Second attempt, 2026-12-26** (`bin/fetch-body.py`, Claude-User, hote-libre 0, #2273): the root redirected to `worknet.moh.gov.ge`, which timed out twice, 08:50:22–08:53:43Z (`URLError: timed out`). The terms are still unread, so the card says `unreadable`. It ships no script, so nothing is withdrawn.
