# Board measurement — CaribbeanJobs.com (`www.caribbeanjobs.com`, Jamaica and Trinidad and Tobago): country × category lists server-rendered, 25 adverts a page, `?Page=N` written by the page; ClaudeBot refused by name, Claude-User under `*`; adapter to build (#1982)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.caribbeanjobs.com -->
<!-- script: none -->
<!-- countries: JM TT -->
<!-- content: measured · **`/Jamaica/Accounting-Finance-Jobs` (200, 157 783 B, 2026-12-09 15:52:01 UTC) and `/Trinidad-and-Tobago/Accounting-Finance-Jobs` (200, 160 920 B, 15:52:02 UTC), Claude-User, no challenge marker: 25 adverts `/<slug>-Job-<id>.aspx` each, pager `?Page=2` and `?PerPage=100`; ClaudeBot named and refused, Claude-User under `*`, which allows all of these** · 2026-12-09 -->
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
