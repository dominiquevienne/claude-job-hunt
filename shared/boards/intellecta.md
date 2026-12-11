# Board adapter — Intellecta (`intellecta.is`, Iceland): shipped as `intellecta.py` — **5 positions on `/storf/`, 5 emitted, each with its deadline**; the English list is not read

<!-- verified: 2026-12-10 -->

<!-- hosts: intellecta.is -->
<!-- script: intellecta.py -->
<!-- countries: IS -->
<!-- terms-read: none-found · https://intellecta.is/ · 2026-12-10 -->
<!-- content: measured · **`intellecta.py list`, 2026-12-10 07:17:55–07:18:06Z, exit 0: `/storf/` shows 5 positions, 5 emitted, 0 closed, 0 without a readable deadline, 0 adverts unread.** Earlier measurement (#2043): `/en/storf/` 200, 190 733 B, 2026-12-09 18:41:28Z, 6 adverts · 2026-12-10 -->
<!-- witness: none — the site states no total; the six-advert English list is the only other cut, and it is not read · 2026-12-10 -->

**What it is:** a consulting and recruitment firm; «Laus störf hjá viðskiptavinum» lists the
positions it fills for its clients. Linked from `work.iceland.is`. Server-rendered WordPress.

**The rules:** `*` refuses `/wp-json/` and `/?rest_route=` only. ClaudeBot is refused by name;
Claude-User falls under `*`. **The file ends with a lone `Disallow: /en/`**, after the `Sitemap:`
line. By the letter it belongs to the group above it, `AdsBot`, and `allowed()` opens `/en/`. Written
where it is, it reads as meant for everybody, so the adapter refuses `/en/` itself.

**What that costs:** read once each on 2026-12-10 (07:16Z), before that line was noticed, `/en/storf/`
held 6 adverts and `/storf/` 5. The 5 were the same; the sixth was shown only in English. The run
line says that such an advert can be missing.

**The route:** `/storf/` shows every position as a card, with no pager. The card gives the client
employer, the place and the title. The deadline is only on the advert, in one sentence
(«Umsóknarfrestur er til og með 17. desember 2026»), so each advert is opened once. A passed deadline
is counted and not emitted. An advert without a readable deadline is emitted and counted.

**Never carried:** the advert's text, and the consultants' names, phone and e-mail it ends with.
«Almenn umsókn» (general application) is a form and is not read. Titles and employers are emitted
as written.
