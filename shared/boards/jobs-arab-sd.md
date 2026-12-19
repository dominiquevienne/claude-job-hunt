# Board adapter — Jobs-Arab, Sudan section (`www.jobs-arab.com/sd/`, Sudan): shipped as `jobs_arab.py` — **7 emitted of 29 listed: 22 marked `job--notvalid` by the site itself**, newest posted 2026-12-02; under a 60-day window, a zero says «0 open today» with the newest date

<!-- verified: 2026-12-09 -->

<!-- hosts: www.jobs-arab.com -->
<!-- script: jobs_arab.py -->
<!-- countries: SD -->
<!-- terms-read: none-found · https://www.jobs-arab.com/ · 2026-12-10 -->
<!-- content: measured · **`jobs_arab.py list`, 2026-12-09 18:14:22–18:14:24Z, exit 0: 29 distinct cards on 2 pages, the list states 29; 22 marked `job--notvalid` by the site, 0 unmarked but past the 60-day window, 0 undated; 7 emitted; newest posted 2026-12-02.** · 2026-12-09 -->
<!-- content: measured · **`/sd/job-location/السودان/` (200, 45 609 B, 2026-12-09 15:24:02 UTC, Claude-User, no challenge marker): 17 adverts `/sd/jobs/<n>/` (ids ~849–855), pager `/page/2/`; `/sd/jobs/855/` (200, 33 345 B) is dated 2026-08-02, no JSON-LD; `*` group allows list, pager and adverts** · 2026-12-09 -->
<!-- witness: the list's own JSON-LD `ItemList.numberOfItems` (29 on 2026-12-09 18:14Z), equal to the distinct cards read · 2026-12-09 -->

**What it is:** a multi-country Arabic job site. Each country has a `/<cc>/` section. Only the
Sudan section (`/sd/`) was measured, so `countries:` says SD alone.

**State of the board: dormant** (pilot, 2026-12-09, on the model of `kariyerkktc.md`). The newest
advert on page 1 is dated 2026-08-02, four months before the measurement, so a 60-day window emits
nothing today. The adapter says «0 open today» with that newest date. A zero is the board's
state, not a failure.

**Also searched for SD the same day:** `www.for9a.com/jobs/countries/sd` (200, 234 344 B) shows
courses and opportunity categories, and no advert link of its own. It is not a route.

## Shipped 2026-12-09 (#1973): `jobs_arab.py` — and the board is awake again

**What the adapter met at 18:14Z, against the measurement of 15:24Z.** The same list page now
carries adverts up to id 877, posted 2026-12-02, and its JSON-LD `ItemList` states 29. The
earlier measurement read ids around 849–855 and a newest date of 2026-08-02 (on `/sd/jobs/855/`).
On the 18:14Z page, those ids are the last ten cards of page 1, and every one is marked
`job--notvalid`.

**The site's own mark comes first.** The site writes `<li class="job job--notvalid">` on the
adverts it no longer holds valid: 22 of the 29, posted from 2024-03-07 to 2026-10-18. The 7
unmarked cards were all posted between 2026-11-13 and 2026-12-02. A card marked `job--notvalid` is
never emitted.

**The pilot's 60-day window stays as the second cut** (`--days`). An unmarked card posted before
it is counted apart, and the run line names which cut set each card aside. If nothing is left, the
run says **«0 open today» with the newest date**: the dormant case, as at Kariyer KKTC.

**The record** comes from the card: id, title, place as shown, posted day, URL. **The excerpt is
never emitted** (#75). No advert page is opened. Only `/sd/` is exercised; the site's other
`/<cc>/` sections are not declared.

**2026-12-19 (#2504), two changes to this section's reading.**
- **The age the list writes is now read.** The list writes its freshest cards as «منذ 5 أيام» («5 days ago»), not as a day. Until then, those cards were counted as undated and never emitted: the newest adverts were the ones lost. A run of 14:36:10Z: 17 cards on page 1, the list states 30, 4 emitted, 13 marked `job--notvalid`, 0 undated, newest 2026-12-14.
- **`/page/2/` answers 403 from Cloudflare** (13:36:05Z and 14:36Z), read on 2026-12-09. The run names it and exits 6.
