# Board adapter — Jobs4dz (`www.jobs4dz.com`, Algeria): shipped as `jobs4dz.py` — **a WordPress blog relaying recruitment notices and public competitions; its declared feed, then its list pages until the first page wholly past a 30-day window — 182 emitted**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobs4dz.com -->
<!-- script: jobs4dz.py -->
<!-- countries: DZ -->
<!-- terms-read: none-found · https://www.jobs4dz.com/ · 2026-12-10 -->
<!-- content: measured · **`jobs4dz.py list`, 2026-12-09 19:27:03–19:27:38Z, exit 0: feed 12 items; 17 list pages read of 1 789 named, 0 unread; 204 distinct posts; set aside 1 result/list/convocation/roundup post, 21 older than the window, 0 with an unreadable date; 182 emitted (100 notices, 82 competitions), dated 2026-11-09 to 2026-12-09.** Earlier measurement (#1992): `/` 200, 189 085 B, 16:06:07Z, Claude-User, no challenge marker · 2026-12-09 -->
<!-- witness: none — the blog states no total; the pager names 1 789 pages of every age · 2026-12-09 -->

**What it is:** «مدونة التوظيف في الجزائر», a WordPress blog (Jannah theme) that relays
recruitment notices and **public competitions** (مسابقة توظيف), mostly from public bodies, and
some from public companies (Air Algérie, Sonelgaz). It is a relay, not the employer: each post
reproduces a notice published elsewhere.

**The rules:** Claude-User and ClaudeBot both fall under `*`, which allows the root, `/feed/` and
`/page/N/`. Each was checked by `allowed()` on the exact path.

**The route:** the root declares its feed (`<link rel="alternate" … /feed/>`). It holds 12 items
with exact `pubDate`s, three days' worth on 2026-12-09, so it is short. The list is walked
too: `/`, then `/page/N/` as the pages write them (to 1 789). **The walk stops after the first page
whose every post is older than the window** (`--days`, 30): 17 pages on 2026-12-09, in 35 s at
2 s a request. A post met in the feed keeps the feed's exact date.

**The dates take two forms.** For about four weeks a card writes a relative date («منذ 7 ساعات»,
«منذ يومين», «منذ 3 أسابيع»). After that it writes the date itself («نوفمبر 2, 2026», page 20).
Both are read, with the Mashriq and the Maghreb month names. **A page on which no date reads stops
the walk and is named.** The first version read only the relative form and ran on for 24 minutes
toward page 1 789 before it was stopped.

**Set aside, and counted:** posts whose title says they are not a vacancy: results («نتائج»),
lists of candidates («قائمة المترشحين / الناجحين / المقبولين»), convocations («استدعاء»), and
the blog's monthly roundups («جميع مسابقات …»).

**The record:** title, URL, the post id, `kind` (`competition` when the title says «مسابقة»,
otherwise `notice`), `posted`, and the date as the card shows it. No post page is opened, so a
deadline written inside a notice is not read. The excerpt is never emitted.
