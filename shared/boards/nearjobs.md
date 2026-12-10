# Board adapter — Nearjobs.lk (`nearjobs.lk`, Sri Lanka): shipped as `nearjobs.py` — **a WordPress blog relaying vacancy notices, mostly public sector; `/jobs/` and its pager, each post opened once for its closing date; open notices only — a 5-page sample gave 30**

<!-- verified: 2026-12-09 -->

<!-- hosts: nearjobs.lk -->
<!-- script: nearjobs.py -->
<!-- countries: LK -->
<!-- terms-read: none-found · https://nearjobs.lk/ · 2026-12-10 -->
<!-- content: measured · **`nearjobs.py list` (default sample), 2026-12-09 20:20:36–20:21:47Z, exit 0: feed 6 items; 5 list pages of 1 293, 0 unread; 30 distinct posts, none set aside, none closed, none outside the 30-day window; 2 emitted without a readable closing date; 30 emitted (government 13, company 9, bank 7, foreign 1), newest 2026-12-09.** Earlier measurement (#2012): `/` 200, 380 946 B, 16:53:57Z; `/government-jobs/` 200, 374 371 B, 16:54:10Z, Claude-User, no challenge · 2026-12-09 -->
<!-- witness: none — the blog states no total; its pager names 1 293 pages of every age since 2021 · 2026-12-09 -->

**What it is:** a WordPress blog relaying vacancy notices: ministries, provinces, universities, banks,
companies, foreign employment. It relays them, with their advertisements and application forms;
it is not the employer.

**The rules:** both tokens fall under `*`, which allows the feed, the lists and the posts. The
«examination», «tools», news and model-application sections are never asked: a post filed there is
set aside by its own path, and `gate()` refuses those paths.

**The route:** the root declares `/feed/`, which held 6 items, so it is short. `/jobs/` is the category
every post carries, 6 posts a page, newest first, with a pager `/jobs/page/N/` written up to 1 293.
**A list card writes no date**, so each new post is opened once, for:
- its JSON-LD `datePublished`;
- its «Closing Date …» line;
- its «Source …» line («uda.gov.lk (2026.12.04)»).

The walk stops after the first list page whose every post was published before the window (`--days`,
30). Because that means one request per post, **the default reads a declared sample of 5 list pages**,
and `--full` walks to the window's end.

**The closing date takes three forms:** a date (`2026-12-14`), «Closing Date –» with nothing after it,
or none at all (an «Open Date» only). A notice whose closing date has passed is counted and never
emitted. One without a readable closing date is emitted with `closes` null, and counted.

**The record:** id, title, URL, section (the post's own path), `posted`, `closes`, and the closing
date and source as written. The post's text, forms and downloads are never emitted.
