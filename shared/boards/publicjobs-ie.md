# Board adapter — publicjobs.ie (`www.publicjobs.ie` → `publicjobs.tal.net`, Ireland): the State's public-service recruitment body — `publicjobs_ie.py list`, **the whole vacancy board walked by its own «Next page» links, 10 s apart as its rules ask**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.publicjobs.ie, publicjobs.tal.net -->
<!-- script: publicjobs_ie.py -->
<!-- countries: IE -->
<!-- terms-read: no-clause · https://www.publicjobs.ie/en/terms-conditions · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`publicjobs_ie.py list` on 2026-12-09 06:41:22–06:42:13 UTC: 6 pages walked, 285 distinct vacancies (264 External Recruiter, 11 publicjobs, 10 State Boards), stopped on no next link — the end of the board; title, vacancy type, organisation, location, advertising and closing dates filled on 285 of 285** (advertised 2026-02-19 → closing up to 2027-05-31); the board states no total · 2026-12-09 -->
<!-- witness: pages walked, distinct tiles, and why the walk stopped — printed by every run · 2026-12-09 -->

**Ireland's fourth adapter, for the country's level 3. Measured 2026-12-09 06:38–06:42 UTC;
issue #1879.** The home page titles itself «Ireland's Premier Public Sector Recruitment
Website» and links three job boards on the Oleeo (TAL.net) host `publicjobs.tal.net`; nothing
was composed.

**The rules.** `www.publicjobs.ie` (244 B) refuses only CMS folders. `publicjobs.tal.net`
(215 B): `*` refuses `/*/agent/`, `/*/ats/`, `/*/channel/` with **`Crawl-delay: 10`**;
`ClaudeBot`, `GPTBot`, `Bytespider`, `ImageSiftBot` and `SemrushBot` are refused `/`.
`Claude-User` is not named and falls under `*` — the job board is allowed (a refusal naming
ClaudeBot does not bind Claude-User, 07.09). The script also refuses the three written paths
itself, before the gate, and paces 10 s.

**The board.** Three boards are linked: `vacancy/3` «Job Search», `vacancy/6` «Job Search»,
`vacancy/7` «Available Appointments». On 2026-12-09 board 3 carried all three vacancy types;
board 6 (8 tiles, all External Recruiter) and board 7 (10, all State Boards) were
single-type subsets with no next page. Board 3 is the one read.

**The page** is server-rendered: tiles `<li … data-oppid="N">` with their own link
`/candidate/so/pm/1/pl/3/opp/<id>-<slug>/en-GB`, title, «Vacancy type», «Department/
Organisation», «Location», «Advertising Date», «Closing Date». 50 per page; the page's own
«Next page» link (`?start=50`, …) is the only way forward taken, and the walk ends when it is
absent. «External Recruiter» vacancies are the ones publicjobs runs for other public bodies.

**The record:** id, url, title, vacancy type, organisation, location, `posted`, `closes`. No
contact or description is on the tile; the vacancy page and its application form are never
read.

**Exit codes:** 2 — the first page failed or carried no tile, after one re-read; 6 — a later
page failed, brought nothing new (a looping pager), or a tile could not be read.
