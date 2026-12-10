# Board adapter — Telegrafi Jobs (`jobs.telegrafi.com`, Kosovo): shipped as `telegrafi_jobs.py` — **26 positions from 6 employers on `/jobs`, 26 emitted; the 7 city lists added none**

<!-- verified: 2026-12-09 -->

<!-- hosts: jobs.telegrafi.com -->
<!-- script: telegrafi_jobs.py -->
<!-- countries: XK -->
<!-- terms-read: no-clause · https://jobs.telegrafi.com/terms · 2026-12-10 -->
<!-- content: measured · **`telegrafi_jobs.py list`, 2026-12-09 18:30:51–18:31:06Z, exit 0: `/jobs` shows 26 positions; 7 city lists `/pune/<city>` read, 0 unread, adding 0; 26 emitted from 6 employers.** Earlier measurement (#1990): `/` 200, 507 508 B, 16:04:38Z; `/jobs` 200, 507 730 B, 16:04:51Z, Claude-User, no challenge marker · 2026-12-09 -->
<!-- witness: none — the site states no total; the city lists state their own counts («Punë në Ferizaj, Kosovo (4 pozicione)») · 2026-12-09 -->

**What it is:** the job board of Telegrafi, a Kosovar news site. It is server-rendered Next.js,
with logos on Supabase storage.

**The rules:** Claude-User and ClaudeBot both fall under `*`, which allows `/jobs`, the city lists
and the adverts. Each was checked by `allowed()` on the exact path.

**The route:** `/jobs` shows every position as a card linking
`/companies/<org>/jobs/<slug>-<hex>`, and writes no pager. It links the city lists
`/pune/<city>`. **On 2026-12-09 each of the 7 city lists held only positions already on `/jobs`**
(checked one by one at about 18:25Z). The adapter reads them anyway, and the run line says how
many they added. The category lists (`/pune?category=<uuid>`) are other cuts and are not read. No
data address is used.

**The record** comes from the card: title, employer, place («Filter by location …»), category, and
«N ditë të mbetura» (N days left), written as `closes` = the run's day + N. No advert page is
opened.
