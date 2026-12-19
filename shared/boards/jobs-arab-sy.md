# Board adapter — Jobs-Arab, Syria section (`www.jobs-arab.com/sy/`, Syria): **20 cards on page 1 on 2026-12-19, all within the window, the newest posted 12-18; `jobs_arab.py list --section sy` reads page 1 and ends as partial, `/page/2/` being refused by Cloudflare**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.jobs-arab.com -->
<!-- script: jobs_arab.py -->
<!-- countries: SY -->
<!-- terms-read: none-found · https://www.jobs-arab.com/ · 2026-12-10 -->
<!-- content: measured · **`jobs_arab.py list --section sy`, 2026-12-19 14:36:04Z, exit 6: 20 distinct cards on page 1 of `/sy/`, 20 emitted, 0 undated, newest 2026-12-18; `/sy/page/2/` 403 (Cloudflare), named and not read; the section states no count** · 2026-12-19 -->
<!-- witness: none — the section root states no `numberOfItems`; its pager names page 30 · 2026-12-19 -->

**Terms:** the same host as `jobs-arab-sd.md`, where the site was searched for terms on 2026-12-10 (`none-found`).

## The adapter

Added by issue #2504.

- **The list.** Syria has no country-wide list: its `/sy/job-location/` links name towns only (Damascus, Homs, Aleppo, Latakia). The section root `/sy/` is read instead. It is the same template, with `/sy/page/N/`.
- **The cards** read as on the other sections (title, `/sy/jobs/<n>/`, place, day). The key is `jobs_arab:sy:<n>`.
- **The age, not the day.** 14 of the 20 cards on 2026-12-19 carried their age, «منذ 5 أيام», instead of a day. Before #2504 the script read them as undated and dropped them, which was the newest adverts. They now read against the run's day.
- **Page 2 is refused.** `/page/2/` answers 403 from Cloudflare to the declared client, as on `/ly/` and `/sd/` (`jobs-arab-ly.md`). A tab shows a visible challenge (Q40: stop, nothing clicked). Page 1 is the reach.

**Found by the coverage order of 27.09** (Syria: `jobsyria.md`, `wazefnisy.md`, `hirefromsyria.md`, `tanqeeb.md`), by a search in Arabic.
