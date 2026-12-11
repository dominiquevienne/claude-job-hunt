# Board adapter — Njoftime.com, job-offer forums (`www.njoftime.com`, Albania): shipped as `njoftime.py` — forums «ofroj vende pune» (14) and «oferta pune Premium» (44), **never «kerkoj vend pune»**; the country of each thread from the forum's own place list; **an Albanian board: full walk AL 3 172, XK 1**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.njoftime.com -->
<!-- script: njoftime.py -->
<!-- countries: AL -->
<!-- terms-read: no-clause · https://www.njoftime.com/help/terms/ · 2026-12-10 -->
<!-- content: measured · **`njoftime.py list` (default sample, 3 pages a forum), 2026-12-09 18:35:16–18:35:27Z, exit 0: 6 pages, 247 threads, 17 unplaced, emitted AL 230, XK 0. `njoftime.py list --full`, 18:35:33–18:40:14Z, exit 0: 141 pages (132 + 9), 0 unread; 4 261 distinct threads; 997 older than the 60-day window, 91 unplaced; emitted AL 3 172, XK 1 (one «Prishtine» thread, started 2026-10-16).** Earlier measurement (#1991): `/` 200, 138 518 B, 16:05:17Z; forum 14 200, 655 234 B, 16:05:26Z, Claude-User, no challenge marker · 2026-12-09 -->
<!-- witness: none — the forums state no total; the pager names 132 and 9 pages · 2026-12-09 -->

**What it is:** a classifieds forum (XenForo) for Albania and Kosovo. Two of its forums carry job
offers: `/forums/ofroj-vende-pune.14/` and `/forums/oferta-pune-premium.44/`.
**`/forums/kerkoj-vend-pune.35/` is people offering themselves, and is never read**; the adapter
refuses it before the rules are even asked.

**The rules:** ClaudeBot is named and refused; Claude-User falls under `*`, which allows the
forums, their `page-N` and the threads. The forum's filter form is a POST and is never sent.

**The route:** each forum and the `page-N/` it writes. **By default a sample** of the first 3
pages of each forum; `--full` walks every page named (141 pages, about 5 minutes).

**What leaves:** title, place, start date and the thread URL. **Never** the post body, the
snippet, a phone or an e-mail. No thread page is opened.

**The country of a thread** (pilot, 2026-12-09). A row shows its place («Tirane») but no country,
and neither does the thread page. The forum's own place select (`custom_fields[field_3]`) groups
its places under separators: Albanian places first, then «---Kosove---», «---Maqedoni---»,
«---Mal i Zi---». **The adapter reads that grouping from the page on every run:**
- a place before the first country separator → `AL`;
- a place under «Kosove» → `XK`;
- a place under Macedonia or Montenegro → counted, not emitted, since neither is exercised;
- a place in no group («Itali», a bare «Shqiperi», nothing) → **unplaced, counted, not emitted**.

`cities` is the place as read.

**Kosovo:** the pilot ruled that KOS is counted only if the sample finds a Kosovar thread. **The
sample found none.** The full walk found one in 3 173 («Prishtine», 2026-10-16). So
`countries:` says AL. **This is an Albanian board.**

**Age:** each row writes its start date. A thread started before the window (`--days`, 60) is
counted apart and not emitted.
