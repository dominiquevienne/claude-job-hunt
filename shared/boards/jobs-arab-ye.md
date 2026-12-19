# Board adapter — Jobs-Arab, Yemen section (`www.jobs-arab.com/ye/`, Yemen): **the list states 225 adverts on 2026-12-19; page 1 gives 17 cards, 16 emitted (one marked by the site), the newest posted 12-14; `/page/2/` is refused by Cloudflare, so the run ends as partial**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.jobs-arab.com -->
<!-- script: jobs_arab.py -->
<!-- countries: YE -->
<!-- terms-read: none-found · https://www.jobs-arab.com/ · 2026-12-10 -->
<!-- content: measured · **`jobs_arab.py list --section ye`, 2026-12-19 14:36:06Z, exit 6: 17 distinct cards on page 1 of `/ye/job-location/اليمن/`, the list states 225; 16 emitted, 1 marked `job--notvalid`, 0 undated, newest 2026-12-14; `/page/2/` 403 (Cloudflare), named and not read** · 2026-12-19 -->
<!-- witness: 225 · `"numberOfItems":225` in the list page's own JSON-LD `ItemList` · 2026-12-19 -->

**Terms:** the same host as `jobs-arab-sd.md`, where the site was searched for terms on 2026-12-10 (`none-found`).

## The adapter

Added by issue #2504.

- **The list.** `/ye/job-location/اليمن/` (percent-encoded, as its pager writes it), 17 cards a page. The key is `jobs_arab:ye:<n>`.
- **The age, not the day.** 13 of the 17 cards carried «منذ N أيام» instead of a day. Before #2504 they read as undated and were never emitted; the first measurement (13:56:27Z) counted only 4 dated cards for that reason.
- **Page 2 is refused** by Cloudflare, as on the other sections. The reach is page 1.

**Found by the coverage order of 27.09** (Yemen: `yemenhr.md`, `yemenjobs-org.md`, `yemenyp.md`, `tanqeeb.md`, and Mourjan, measured the same day, off by default), by a search in Arabic.
