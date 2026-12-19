# Board measurement — Kapital.kz, vacancies section (`kapital.kz/info/vakansii-v-kazakhstane/`, Kazakhstan, a business daily): **Cloudflare refused our client on `/` on 2026-12-19 (403), so the terms were not read and no list was requested**

<!-- verified: 2026-12-19 -->

<!-- hosts: kapital.kz -->
<!-- script: none -->
<!-- countries: KZ -->
<!-- terms-read: unreadable · https://kapital.kz/ · 2026-12-19 -->
<!-- content: indeterminate · **`/` answered HTTP 403 (Cloudflare, 5 510 B, 2026-12-19 15:21:52Z); the section `/info/vakansii-v-kazakhstane/period/week` was named by a search, not read** · 2026-12-19 -->
<!-- witness: none — nothing read · 2026-12-19 -->

**Rules** (`/robots.txt`, 15:21:45Z, 200), read whole:
- Cloudflare's managed block: `*` gets `Allow: /` and `Content-Signal: search=yes,ai-train=no,use=reference`.
- `ClaudeBot`, `anthropic-ai`, `Claude-Web`, GPTBot and other training crawlers get `Disallow: /`.
- `Claude-User` is not named, so it falls to `*`, which is open (07.09: a refusal named for ClaudeBot does not bind Claude-User).
- `allowed()`: `/` and the section are open, certain.

**What was read.** `/` (15:21:52Z) answered 403 from Cloudflare, 5 510 B, md5 `326a47ed`. The body was not kept. Without the root, the terms were not found, and so no list was requested.

**Not established:** whether the 403 is aimed at our client (it would need the body fingerprinted twice), and what a tab would show. Under Q40 a tab is permitted if it shows no challenge. Not tried: the board is one newspaper's section.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12), by a search in Russian.
