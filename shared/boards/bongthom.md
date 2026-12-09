# Board adapter — BongThom (`www.bongthom.com`, Cambodia): a jobs and classifieds site — shipped as `bongthom.py`, read through **the site's own RSS feed** (the pages are a client shell): **257 of 257 items on 2026-12-09**, each advert read for its closing date

<!-- verified: 2026-12-09 -->

<!-- hosts: www.bongthom.com -->
<!-- script: bongthom.py -->
<!-- countries: KH -->
<!-- content: measured · **`bongthom.py jobs` read the 257 items of `/rss.xml` and each advert page, 2026-12-09 13:29:02–13:37:39Z, exit 0: 257 emitted, every one with a «Closing Date» (2026-12-09 to 2027-01-07), none already closed.** The feed states no total, so the count is the feed's, not the site's inventory. `/` and `/job_list.html` are the same 6 035 B shell, and the client bundle names no list API. Rules (88 B) refuse `/switch_language/`, `/job_embed/`, `/*?print=true` only. · 2026-12-09 -->
<!-- witness: the feed's own 257 `<item>`s, printed beside the count emitted — a statement of the feed, not of the site · 2026-12-09 -->

## Shipped 2026-12-09 (#1888): the data address, read before any tab

**The shell links its own feed.** `/` (6 035 B) carries no job link, `/job_list.html` is the same
shell, and the client bundle (`app.bundle.js?version=4.1.0`, 1.49 MB) names page paths but no
list API. The shell's `<head>` links **`/rss.xml`**, the site's «Job Listings»: 257 items
(13:28:02Z), each a title, a link `/job_detail/<slug>_<id>.html` and a `pubDate`. These are plain
GETs of a published feed and of server-rendered pages, with no library call composed.

**Each advert page** is server-rendered: «Closing Date» as `<time datetime="YYYY-MM-DD">`,
Location, Career Category, Schedule, Salary, and the employer («with Sipar», linking
`/company_detail/…`). **An advert already closed is not emitted.**

| 2026-12-09, live | |
|---|--:|
| feed items | 257 |
| emitted | 257 |
| closed, not emitted | 0 |
| closing dates | 2026-12-09 → 2027-01-07 |
| «Invitation for Bids» (calls for tenders, filed by the site in the same feed) | 18 |
| schedule / salary not written | 38 |

**Calls for tenders** are emitted with the category the site gives them, never filtered by guess.

**Never emitted:** the «Contact Details» block (office address, e-mail, telephone), the
«Announcement Description» (which carries them too), and the feed item's own `<description>`.

## Measured 2026-12-09 07:18Z (ab)

**Measured 2026-12-09 for Cambodia's level 3; named by the Cambodia page; issue #1888.** The address is
the board's own; nothing was composed. **What stays open:** read the shell's data address
(its client bundle) and confront it with the rules before any route.
