# Board adapter — Kaarobar.net (`www.kaarobar.net`, Afghanistan): shipped as `kaarobar.py` — **the root's list and the 16 pages its pager writes, 232 distinct adverts, 228 emitted; closed and impossible close dates set aside; 85 title-and-employer pairs also on Wazifaha, no `same_as`**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.kaarobar.net -->
<!-- script: kaarobar.py -->
<!-- countries: AF -->
<!-- terms-read: no-clause · https://www.kaarobar.net/our-policy · 2026-12-11 -->
<!-- content: measured · **`kaarobar.py list`, 2026-12-09 19:37:51–19:38:22Z, exit 0: 16 pages read as the pager wrote them, 0 unread; 232 distinct adverts, 0 repeated; set aside 3 past their close date and 1 with an unreadable one («2505-08-27»); 228 emitted, newest id 20044.** Earlier measurement (#1995): `/` 200, 162 844 B, 16:10:11Z, Claude-User, no challenge marker · 2026-12-09 -->
<!-- witness: none — the site states no total · 2026-12-09 -->

**What it is:** a generalist Afghan job board. Its advert pages carry their description in
`class="acbar-jd__rich"`, the markup of ACBAR's own job pages, and it uses the same URL shapes as
Wazifaha (`/jobs/<id>/<slug>`, `/companies/<slug>`), with other ids.

**The rules:** no group of the rules file applies to Claude-User or ClaudeBot, so nothing is
refused. Each path was checked by `allowed()`.

**The route:** `/` shows 15 cards (`<li class="_li">`) and a pager `?page=2 … 16`. Each page
names the pages around it. The walk follows what the pages write, and stops when none names a page
not yet read. No page number is composed. 2 s between requests.

**The dates:** a card writes its close date by hand, in more than one order: `2026-12-17`,
`2026-2-09`, `30-12-2025`, and once `2505-08-27`. Year-first and day-first are both read. **A
year outside [last year, this year + 3] counts as unreadable.** Such an advert is counted and not
emitted, and so is one whose close date has passed. The deep pages still list adverts that closed a
year ago.

**The record:** id, URL, title, employer and its page, place, gender, the posting age as shown
(«8 hours ago»), and `closes`. No advert page is opened.

**The overlap with Wazifaha, measured 2026-12-09:** Kaarobar, 228 emitted at 19:38Z, holds 199
distinct (title, employer) pairs; `wazifaha.py jobs`, 233 records at 19:36Z, holds 210. **85 pairs
are on both**, and 92 employer slugs are shared. Neither board writes the other's id, and the ids
differ (Kaarobar's around 20 000, Wazifaha's around 33 000), so **no record carries `same_as`**:
an advert on both boards is emitted by each. Whether the two share an operator was not
established.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the whole text.

The terms forbid illegal use, false adverts and interfering with the site. Nothing on copying or on robots.
