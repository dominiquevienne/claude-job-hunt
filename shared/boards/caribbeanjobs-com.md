# Board adapter — CaribbeanJobs.com (`www.caribbeanjobs.com`, Jamaica and Trinidad and Tobago): shipped as `caribbeanjobs.py --country JM|TT`: every list a country's landing page links, each with its own pager, deduplicated by advert id — **JM 363, TT 174 emitted; no total stated**; ClaudeBot refused by name, Claude-User under `*`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.caribbeanjobs.com -->
<!-- script: caribbeanjobs.py -->
<!-- countries: JM TT -->
<!-- terms-read: no-clause · https://www.caribbeanjobs.com/about/terms · 2026-12-10 -->
<!-- content: measured · **`caribbeanjobs.py list --country JM`, 2026-12-09 17:23:02–17:25:11Z, exit 0: 36 lists linked by `/Jamaica`, 64 pages read, 0 unread; 1 114 card appearances, 751 of them an advert already met in another list; 363 emitted. `--country TT`, 17:25:11–17:26:34Z, exit 0: 35 lists, 41 pages, 0 unread; 496 appearances, 322 repeats; 174 emitted. 6 adverts are in both countries' lists.** The site states no total. ab's measurement of 15:52Z is kept below. · 2026-12-09 -->
<!-- witness: none — no total stated; the lists overlap across categories and regions · 2026-12-09 -->

**Not `caribbeanjobsonline`:** that card is a different host.

**The route:** `/browse-all` links the country landing pages (`/Jamaica`, `/Trinidad-and-Tobago`,
and 20 locations on `/job-locations`). Each landing page links its category and region lists
(37 for Jamaica). The 6 adverts on a landing page are site-wide features, the same everywhere.
The lists are server-rendered and write their own pager.

**Rules:** ClaudeBot is named and refused. Claude-User is not named, so `*` governs, and it allows
the lists, `?Page=N`, `?PerPage=100` and the adverts.

**Other locations, read the same minute:** `/St-Lucia` (2 sub-lists) and `/Antigua-and-Barbuda`
(1 sub-list). They count only once an adapter has exercised them.

## Shipped 2026-12-09 (#1982): `caribbeanjobs.py`

**The route.** `/<Country>` (the landing page `/browse-all` links), then every list it links:
`/<Country>/<Category-or-Region>-Jobs`, 36 for Jamaica and 35 for Trinidad and Tobago. Each list
is walked with the `?Page=N` it writes, up to the highest page named. `?PerPage=100` is not used.
The six site-wide features on the landing page are not read. **Every URL is guarded with
`agents=("claude-user",)`**, and we present as Claude-User. ClaudeBot is refused by name.

**An advert sits in several lists** (a category and a region). Records are deduplicated by
advert id within a country, and the run line counts the repeats: Jamaica 751 of 1 114 card
appearances, Trinidad and Tobago 322 of 496. **6 adverts appear in both countries' lists.**
Each run emits them under its own `country`, with the same `ledger_id`, so the ledger keeps one.

**The record** comes from the card: id, title, company (55 JM and 35 TT cards hide it), salary as
shown, «Updated DD/MM/YYYY», places, URL. **The card's short description is never emitted**
(#75). No deadline is written on the card, and the lists show live adverts only. Jamaica's oldest
«Updated» date was 2026-02-26 on the day of the run.

`/St-Lucia` and `/Antigua-and-Barbuda` exist too (ab, 15:52Z). **They are not declared** until
the adapter has exercised them.

